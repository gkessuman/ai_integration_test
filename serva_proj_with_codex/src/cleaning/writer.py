"""Output writers for CSV and Parquet with row-count verification."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd


@dataclass
class OutputPaths:
    """Filesystem paths for generated outputs."""

    csv_path: Path
    parquet_path: Path


def write_outputs(
    df: pd.DataFrame,
    base_path: str,
    dataset_name: str,
    csv_encoding: str,
    parquet_compression: str,
) -> OutputPaths:
    """Write CSV and Parquet outputs under base_path using dataset_name."""
    output_dir = Path(base_path)
    output_dir.mkdir(parents=True, exist_ok=True)

    csv_path = output_dir / f"{dataset_name}.csv"
    parquet_path = output_dir / f"{dataset_name}.parquet"

    df.to_csv(csv_path, index=False, encoding=csv_encoding)
    df.to_parquet(parquet_path, index=False, engine="pyarrow", compression=parquet_compression)

    return OutputPaths(csv_path=csv_path, parquet_path=parquet_path)


def verify_parquet_row_count(source_row_count: int, parquet_path: Path) -> tuple[bool, int]:
    """Re-read parquet and compare row count against source count."""
    out_df = pd.read_parquet(parquet_path, engine="pyarrow")
    out_rows = len(out_df)
    return source_row_count == out_rows, out_rows
