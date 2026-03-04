"""Data type casting helpers driven by YAML config."""

from __future__ import annotations

from typing import Any

import pandas as pd


class TypeCastingError(ValueError):
    """Raised when explicit type casting fails."""


def cast_data_types(df: pd.DataFrame, data_types: dict[str, str] | None) -> pd.DataFrame:
    """Cast dataframe columns based on YAML-declared types."""
    if not data_types:
        return df

    result = df.copy()

    for col, dtype_name in data_types.items():
        if col not in result.columns:
            continue

        if dtype_name == "str":
            result[col] = result[col].astype("string")
        elif dtype_name == "int":
            result[col] = pd.to_numeric(result[col], errors="coerce").astype("Int64")
        elif dtype_name == "float":
            result[col] = pd.to_numeric(result[col], errors="coerce")
        elif dtype_name == "bool":
            result[col] = _cast_to_bool(result[col])
        elif dtype_name in {"date", "datetime"}:
            result[col] = pd.to_datetime(result[col], errors="coerce")
        else:
            raise TypeCastingError(f"Unsupported data type: {dtype_name} for column: {col}")

    return result


def _cast_to_bool(series: pd.Series) -> pd.Series:
    normalized = series.astype("string").str.strip().str.lower()
    true_vals = {"true", "1", "yes", "y"}
    false_vals = {"false", "0", "no", "n"}

    out = pd.Series(pd.NA, index=series.index, dtype="boolean")
    out.loc[normalized.isin(true_vals)] = True
    out.loc[normalized.isin(false_vals)] = False
    return out
