"""Generic YAML-driven cleaning pipeline orchestrator."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd

from src.cleaning.column_normalizer import (
    apply_column_renames,
    apply_standardize_nulls,
    apply_strip_whitespace,
    normalize_columns,
)
from src.cleaning.date_standardizer import standardize_dates
from src.cleaning.header_handler import DatasetBatch, load_batches
from src.cleaning.type_caster import cast_data_types
from src.cleaning.validator import ValidationError, validate_required_columns, validate_unique_identifier
from src.cleaning.writer import verify_parquet_row_count, write_outputs
from src.profiling.profiler import profile_dataset
from src.profiling.report_generator import write_profile_report
from src.utils.config_loader import load_config
from src.utils.logger import get_logger, log_row_count


@dataclass
class PipelineOutcome:
    """Pipeline summary for one generated dataset."""

    dataset_name: str
    output_csv: str
    output_parquet: str
    profile_report: str | None
    row_count_source: int
    row_count_output: int


def run_pipeline(config_path: str) -> list[PipelineOutcome]:
    """Execute pipeline in the required deterministic order."""
    logger = get_logger("cleaning.pipeline")

    # 1-2. Load YAML + resolve env vars
    config = load_config(config_path)
    metadata = config["metadata"]

    logger.info("START dataset=%s department=%s", metadata["dataset_name"], metadata["department"])

    # 3-5. Load workbook/sheets and apply header handling
    batches = load_batches(config)

    outcomes: list[PipelineOutcome] = []
    for batch in batches:
        outcomes.append(_run_batch(batch, config, logger))

    return outcomes


def _run_batch(batch: DatasetBatch, config: dict[str, Any], logger: Any) -> PipelineOutcome:
    metadata = config["metadata"]
    effective_cfg = _build_effective_config(config, batch.sheet_config, batch.dataset_name)
    output_cfg = effective_cfg["output"]
    profiling_cfg = effective_cfg.get("profiling", {"enabled": False})

    df = batch.dataframe.copy()
    source_rows = len(df)
    log_row_count(logger, "load_source", source_rows, len(df), dataset=batch.dataset_name)

    # 6. Remove repeated headers is handled in header_handler (if enabled)

    # 7. Normalize columns
    before = len(df)
    df = normalize_columns(df)
    log_row_count(logger, "normalize_columns", before, len(df), dataset=batch.dataset_name)

    # 8. Apply column renames
    before = len(df)
    df = apply_column_renames(df, effective_cfg.get("column_renames", {}))
    log_row_count(logger, "apply_column_renames", before, len(df), dataset=batch.dataset_name)

    # 9. Validate required columns
    required_columns = effective_cfg.get("required_columns", [])
    try:
        validate_required_columns(df, required_columns)
        required_result = "PASS"
        required_detail = ""
    except ValidationError as exc:
        required_result = "FAIL"
        required_detail = str(exc)
        raise

    # 10. Cast types
    before = len(df)
    df = cast_data_types(df, effective_cfg.get("data_types"))
    log_row_count(logger, "cast_data_types", before, len(df), dataset=batch.dataset_name)

    # 11. Standardize dates
    before = len(df)
    date_columns = effective_cfg.get("date_columns", [])
    df = standardize_dates(df, date_columns)
    log_row_count(logger, "standardize_dates", before, len(df), dataset=batch.dataset_name)

    # 12. Cleaning rules
    rules = effective_cfg.get("cleaning_rules", {})
    df = _apply_cleaning_rules(df, rules, logger, batch.dataset_name)

    # 13. Validate unique identifier
    unique = validate_unique_identifier(df, effective_cfg.get("unique_identifier"))
    unique_status = "PASS" if unique.duplicate_key_rows == 0 and unique.null_key_rows == 0 else "WARN"
    unique_detail = f"duplicates={unique.duplicate_key_rows}, null_key_rows={unique.null_key_rows}"

    # 14-15. Write CSV and Parquet
    base_path = _render_template_path(
        output_cfg["base_path"],
        metadata["department"],
        batch.dataset_name,
    )
    csv_encoding = output_cfg.get("csv", {}).get("encoding", "utf-8-sig")
    compression = output_cfg.get("parquet", {}).get("compression", "snappy")
    outputs = write_outputs(
        df=df,
        base_path=base_path,
        dataset_name=batch.dataset_name,
        csv_encoding=csv_encoding,
        parquet_compression=compression,
    )

    # 16. Verify row count
    parquet_ok, parquet_rows = verify_parquet_row_count(len(df), outputs.parquet_path)
    parquet_status = "PASS" if parquet_ok else "FAIL"
    parquet_detail = f"source={len(df)}, parquet={parquet_rows}"
    if not parquet_ok:
        raise ValidationError(f"Parquet row count mismatch: {parquet_detail}")

    # 17. Profiling (non-blocking)
    report_path: str | None = None
    if profiling_cfg.get("enabled", False):
        try:
            report_path = _render_template_path(
                profiling_cfg["output_path"],
                metadata["department"],
                batch.dataset_name,
            )
            validation_status = {
                "required_columns": required_result,
                "required_columns_detail": required_detail,
                "unique_identifier": unique_status,
                "unique_identifier_detail": unique_detail,
                "parquet_row_count": parquet_status,
                "parquet_row_count_detail": parquet_detail,
            }
            key_cols = effective_cfg.get("unique_identifier", {}).get("columns", [])
            if key_cols:
                validation_status["distinct_primary_key_count"] = str(df[key_cols].drop_duplicates().shape[0])
            profile = profile_dataset(
                df=df,
                dataset_name=batch.dataset_name,
                department=metadata["department"],
                source_file=batch.source_file,
                sheet_name=batch.sheet_name,
                date_columns=date_columns,
                validation_status=validation_status,
                duplicate_key_rows=unique.duplicate_key_rows,
            )
            write_profile_report(profile, report_path)
        except Exception as exc:  # pragma: no cover - non-blocking by design
            if profiling_cfg.get("non_blocking", True):
                logger.warning("PROFILING_FAILED dataset=%s error=%s", batch.dataset_name, exc)
            else:
                raise

    # 18. Summary metrics
    logger.info(
        "SUMMARY dataset=%s source_rows=%s output_rows=%s duplicates_key=%s null_key_rows=%s",
        batch.dataset_name,
        source_rows,
        len(df),
        unique.duplicate_key_rows,
        unique.null_key_rows,
    )

    return PipelineOutcome(
        dataset_name=batch.dataset_name,
        output_csv=str(outputs.csv_path),
        output_parquet=str(outputs.parquet_path),
        profile_report=report_path,
        row_count_source=source_rows,
        row_count_output=len(df),
    )


def _apply_cleaning_rules(df: pd.DataFrame, rules: dict[str, Any], logger: Any, dataset: str) -> pd.DataFrame:
    out = df.copy()

    strip_rule = rules.get("strip_whitespace", {})
    if strip_rule.get("enabled"):
        before = len(out)
        out = apply_strip_whitespace(out, strip_rule.get("columns", "all"))
        log_row_count(logger, "strip_whitespace", before, len(out), dataset=dataset)

    empty_rule = rules.get("remove_empty_rows", {})
    if empty_rule.get("enabled"):
        before = len(out)
        out = out.dropna(how="all")
        log_row_count(logger, "remove_empty_rows", before, len(out), dataset=dataset)

    nulls_rule = rules.get("standardize_nulls", {})
    if nulls_rule.get("enabled"):
        before = len(out)
        out = apply_standardize_nulls(
            out,
            null_values=nulls_rule.get("null_values", []),
            columns=nulls_rule.get("columns", "all"),
        )
        log_row_count(logger, "standardize_nulls", before, len(out), dataset=dataset)

    negative_rule = rules.get("flag_negative_values", {})
    if negative_rule.get("enabled"):
        columns = negative_rule.get("columns", [])
        for col in columns:
            if col not in out.columns:
                continue
            series = pd.to_numeric(out[col], errors="coerce")
            flagged = int((series < 0).sum())
            if flagged:
                logger.warning(
                    "DATA_QUALITY_ANOMALY dataset=%s column=%s anomaly_type=negative_values affected_rows=%s action=flagged_not_removed",
                    dataset,
                    col,
                    flagged,
                )

    return out


def _render_template_path(template: str, department: str, dataset_name: str) -> str:
    """Render template placeholders for department and dataset names."""
    return (
        template.replace("{department}", department)
        .replace("{dataset_name}", dataset_name)
    )


def _build_effective_config(
    base_config: dict[str, Any],
    sheet_config: dict[str, Any],
    dataset_name: str,
) -> dict[str, Any]:
    """Create the effective config for a split-sheet batch with overrides."""
    effective = dict(base_config)

    for key in [
        "column_renames",
        "required_columns",
        "data_types",
        "date_columns",
        "unique_identifier",
        "cleaning_rules",
        "output",
        "profiling",
    ]:
        if key in sheet_config:
            effective[key] = sheet_config[key]

    effective["metadata"] = dict(base_config["metadata"])
    effective["metadata"]["dataset_name"] = dataset_name

    return effective
