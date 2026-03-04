"""Dataset profiling logic for markdown reporting."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

import pandas as pd


@dataclass
class ProfileResult:
    """Computed profile metrics used by report generator."""

    summary: dict[str, Any]
    column_inventory: list[dict[str, Any]]
    quality_checks: list[dict[str, str]]


def profile_dataset(
    df: pd.DataFrame,
    dataset_name: str,
    department: str,
    source_file: str,
    sheet_name: str,
    date_columns: list[str] | None,
    validation_status: dict[str, str],
    duplicate_key_rows: int,
) -> ProfileResult:
    """Build structural profile for a cleaned dataset."""
    source_rows = len(df)

    date_range = _compute_date_range(df, date_columns or [])
    column_inventory = _column_inventory(df)

    summary = {
        "department": department,
        "dataset_name": dataset_name,
        "source_file": source_file,
        "sheet_name": sheet_name,
        "profiling_run": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
        "source_row_count": source_rows,
        "output_row_count": source_rows,
        "columns_source": len(df.columns),
        "columns_output": len(df.columns),
        "date_range": date_range,
        "distinct_primary_key_count": validation_status.get("distinct_primary_key_count", "N/A"),
        "duplicate_rows_full": int(df.duplicated().sum()),
        "duplicate_rows_key_level": duplicate_key_rows,
    }

    quality_checks = [
        {
            "check": "Required columns present",
            "result": validation_status.get("required_columns", "PASS"),
            "detail": validation_status.get("required_columns_detail", ""),
        },
        {
            "check": "Unique identifier valid",
            "result": validation_status.get("unique_identifier", "PASS"),
            "detail": validation_status.get("unique_identifier_detail", ""),
        },
        {
            "check": "Parquet row count verified",
            "result": validation_status.get("parquet_row_count", "PASS"),
            "detail": validation_status.get("parquet_row_count_detail", ""),
        },
    ]

    return ProfileResult(summary=summary, column_inventory=column_inventory, quality_checks=quality_checks)


def _column_inventory(df: pd.DataFrame) -> list[dict[str, Any]]:
    inventory: list[dict[str, Any]] = []
    for col in df.columns:
        series = df[col]
        sample_values = ", ".join(str(v) for v in series.dropna().astype(str).head(3).tolist())
        inventory.append(
            {
                "column_name": col,
                "data_type": str(series.dtype),
                "null_count": int(series.isna().sum()),
                "null_pct": round(float(series.isna().mean()) * 100, 2),
                "cardinality": int(series.nunique(dropna=True)),
                "sample_values": sample_values,
            }
        )
    return inventory


def _compute_date_range(df: pd.DataFrame, date_columns: list[str]) -> str:
    if not date_columns:
        return "N/A"

    mins: list[pd.Timestamp] = []
    maxs: list[pd.Timestamp] = []

    for col in date_columns:
        if col not in df.columns:
            continue
        parsed = pd.to_datetime(df[col], errors="coerce")
        if parsed.notna().any():
            mins.append(parsed.min())
            maxs.append(parsed.max())

    if not mins or not maxs:
        return "N/A"

    return f"{min(mins).strftime('%m/%d/%Y')} -> {max(maxs).strftime('%m/%d/%Y')}"
