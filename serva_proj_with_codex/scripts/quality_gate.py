#!/usr/bin/env python3
"""Run dataset-level quality gate checks against generated artifacts."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
import yaml


REQUIRED_LOGICAL_CHECKS = [
    "required_columns",
    "unique_identifier",
    "output",
    "profiling",
]


def load_config(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def validate_config_sections(config: dict) -> list[str]:
    missing = [key for key in REQUIRED_LOGICAL_CHECKS if key not in config and key != "profiling"]
    if "profiling" not in config and not any("profiling" in s for s in config.get("source", {}).get("sheets", [])):
        missing.append("profiling")
    return missing


def check_single_dataset(config: dict, dataset_name: str, department: str) -> list[str]:
    errors: list[str] = []
    base_path = Path(config["output"]["base_path"])
    csv_path = base_path / f"{dataset_name}.csv"
    parquet_path = base_path / f"{dataset_name}.parquet"
    profile_path = Path(f"reports/profiling/{department}/{dataset_name}.md")

    if not csv_path.exists():
        errors.append(f"Missing CSV output: {csv_path}")
    if not parquet_path.exists():
        errors.append(f"Missing Parquet output: {parquet_path}")
    if not profile_path.exists():
        errors.append(f"Missing profiling report: {profile_path}")

    if csv_path.exists() and parquet_path.exists():
        csv_rows = len(pd.read_csv(csv_path))
        parquet_rows = len(pd.read_parquet(parquet_path, engine="pyarrow"))
        if csv_rows != parquet_rows:
            errors.append(
                f"Row-count mismatch for {dataset_name}: csv={csv_rows} parquet={parquet_rows}"
            )

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Run quality gate checks")
    parser.add_argument("--config", required=True, help="YAML config path")
    args = parser.parse_args()

    config_path = Path(args.config)
    config = load_config(config_path)

    section_missing = validate_config_sections(config)
    if section_missing:
        print("Config missing required sections:")
        for m in section_missing:
            print(f" - {m}")
        return 1

    department = config["metadata"]["department"]
    errors: list[str] = []

    source = config["source"]
    if source.get("sheet_strategy") == "split":
        for sheet in source.get("sheets", []):
            dataset_name = sheet["output_name"]
            output_cfg = sheet.get("output", config["output"])
            merged = dict(config)
            merged["output"] = output_cfg
            errors.extend(check_single_dataset(merged, dataset_name, department))
    else:
        dataset_name = config["metadata"]["dataset_name"]
        errors.extend(check_single_dataset(config, dataset_name, department))

    if errors:
        print("QUALITY GATE FAILED")
        for err in errors:
            print(f" - {err}")
        return 1

    print("QUALITY GATE PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
