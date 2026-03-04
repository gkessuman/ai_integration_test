"""Header and workbook sheet handling utilities."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd


@dataclass
class DatasetBatch:
    """An extracted dataset from a source workbook."""

    dataset_name: str
    source_file: str
    sheet_name: str
    dataframe: pd.DataFrame
    sheet_config: dict[str, Any]


def load_batches(config: dict[str, Any]) -> list[DatasetBatch]:
    """Load workbook data according to sheet strategy and header configuration."""
    source = config["source"]
    metadata = config["metadata"]
    header_cfg = config["header"]

    path = source["path"]
    strategy = source["sheet_strategy"]
    dataset_name = metadata["dataset_name"]

    if strategy == "single":
        sheet_name = source.get("sheet_name", 0)
        df = _read_sheet(path, sheet_name, header_cfg)
        return [
            DatasetBatch(
                dataset_name=dataset_name,
                source_file=Path(path).name,
                sheet_name=str(sheet_name),
                dataframe=df,
                sheet_config={},
            )
        ]

    if strategy == "merge":
        sheets = source.get("sheets", [])
        if not sheets:
            raise ValueError("source.sheets is required for merge strategy")

        frames: list[pd.DataFrame] = []
        for sheet in sheets:
            frames.append(_read_sheet(path, sheet, header_cfg))

        merged = pd.concat(frames, ignore_index=True)
        dedup_key = source.get("merge_dedup_key")
        if dedup_key:
            merged = merged.drop_duplicates(subset=[dedup_key])

        return [
            DatasetBatch(
                dataset_name=dataset_name,
                source_file=Path(path).name,
                sheet_name=",".join(str(s) for s in sheets),
                dataframe=merged,
                sheet_config={},
            )
        ]

    if strategy == "split":
        sheet_defs = source.get("sheets", [])
        if not sheet_defs:
            raise ValueError("source.sheets is required for split strategy")

        batches: list[DatasetBatch] = []
        for sheet_def in sheet_defs:
            sheet_name = sheet_def["name"]
            output_name = sheet_def["output_name"]
            sheet_header_cfg = sheet_def.get("header", header_cfg)
            df = _read_sheet(path, sheet_name, sheet_header_cfg)
            batches.append(
                DatasetBatch(
                    dataset_name=output_name,
                    source_file=Path(path).name,
                    sheet_name=str(sheet_name),
                    dataframe=df,
                    sheet_config=sheet_def,
                )
            )
        return batches

    raise ValueError(f"Unsupported sheet_strategy: {strategy}")


def _read_sheet(path: str, sheet_name: str | int, header_cfg: dict[str, Any]) -> pd.DataFrame:
    header_type = header_cfg.get("type", "single")
    skip_rows = int(header_cfg.get("skip_rows", 0))

    if header_type == "multi":
        header_rows = header_cfg.get("header_rows")
        if not header_rows:
            raise ValueError("header.header_rows is required when type=multi")

        df = pd.read_excel(
            path,
            sheet_name=sheet_name,
            header=header_rows,
            skiprows=skip_rows,
            engine="openpyxl",
        )
        df.columns = [_flatten_multi_col(col, header_cfg.get("separator", "_")) for col in df.columns]
    else:
        header_row = int(header_cfg.get("header_row", 0))
        df = pd.read_excel(
            path,
            sheet_name=sheet_name,
            header=header_row,
            skiprows=skip_rows,
            engine="openpyxl",
        )

    if header_cfg.get("remove_repeated"):
        df = _remove_repeated_headers(df)

    return df.reset_index(drop=True)


def _flatten_multi_col(col: Any, separator: str) -> str:
    if not isinstance(col, tuple):
        return str(col)
    parts = [str(part).strip() for part in col if str(part).strip() and str(part).strip().lower() != "nan"]
    return separator.join(parts)


def _remove_repeated_headers(df: pd.DataFrame) -> pd.DataFrame:
    normalized_cols = [_norm_text(col) for col in df.columns]

    def is_repeated_header(row: pd.Series) -> bool:
        comparisons = [
            _norm_text(value) == normalized_cols[idx]
            for idx, value in enumerate(row.tolist())
            if idx < len(normalized_cols)
        ]
        if not comparisons:
            return False
        match_ratio = sum(comparisons) / len(comparisons)
        return match_ratio >= 0.8

    mask = df.apply(is_repeated_header, axis=1)
    return df.loc[~mask].copy()


def _norm_text(value: Any) -> str:
    text = str(value).strip().lower()
    text = re.sub(r"\s+", " ", text)
    return text
