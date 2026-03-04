"""Column normalization and generic cleaning rules."""

from __future__ import annotations

import re
from typing import Any

import pandas as pd


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize column headers to lowercase snake_case."""
    df = df.copy()
    df.columns = [_to_snake_case(col) for col in df.columns]
    return df


def apply_column_renames(df: pd.DataFrame, renames: dict[str, str]) -> pd.DataFrame:
    """Apply YAML-driven renames after normalizing both sides to snake_case."""
    if not renames:
        return df

    normalized_mapping = {_to_snake_case(src): _to_snake_case(dest) for src, dest in renames.items()}
    return df.rename(columns=normalized_mapping)


def apply_strip_whitespace(df: pd.DataFrame, columns: str | list[str]) -> pd.DataFrame:
    """Strip leading/trailing whitespace and collapse internal double spaces."""
    df = df.copy()

    if columns == "all":
        target_cols = [col for col in df.columns if pd.api.types.is_string_dtype(df[col]) or df[col].dtype == object]
    else:
        target_cols = [_to_snake_case(col) for col in columns]

    for col in target_cols:
        if col not in df.columns:
            continue
        df[col] = (
            df[col]
            .astype("string")
            .str.strip()
            .str.replace(r"\s{2,}", " ", regex=True)
        )

    return df


def apply_standardize_nulls(
    df: pd.DataFrame,
    null_values: list[str],
    columns: str | list[str],
) -> pd.DataFrame:
    """Normalize configured null tokens to pandas NA."""
    df = df.copy()
    normalized_nulls = {str(v).strip().lower() for v in null_values}

    if columns == "all":
        target_cols = list(df.columns)
    else:
        target_cols = [_to_snake_case(col) for col in columns]

    for col in target_cols:
        if col not in df.columns:
            continue
        series = df[col].astype("string")
        mask = series.str.strip().str.lower().isin(normalized_nulls)
        df.loc[mask, col] = pd.NA

    return df


def _to_snake_case(value: Any) -> str:
    text = str(value).strip().lower()
    text = re.sub(r"[^a-z0-9]+", "_", text)
    text = re.sub(r"_+", "_", text)
    return text.strip("_")
