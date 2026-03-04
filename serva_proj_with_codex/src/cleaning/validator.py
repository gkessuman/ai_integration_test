"""Validation functions for required columns and unique identifiers."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd


@dataclass
class ValidationResult:
    """Validation outcomes captured for reporting and logging."""

    missing_required_columns: list[str]
    duplicate_key_rows: int
    null_key_rows: int


class ValidationError(ValueError):
    """Raised for blocking validation failures."""


def validate_required_columns(df: pd.DataFrame, required_columns: list[str] | None) -> None:
    """Enforce required column presence."""
    if not required_columns:
        return

    missing = [col for col in required_columns if col not in df.columns]
    if missing:
        raise ValidationError(f"Required columns missing: {missing}")


def validate_unique_identifier(
    df: pd.DataFrame,
    unique_identifier: dict[str, Any] | None,
) -> ValidationResult:
    """Validate duplicate/null behavior for configured unique identifier columns."""
    if not unique_identifier:
        return ValidationResult([], 0, 0)

    key_cols: list[str] = unique_identifier.get("columns", [])
    if not key_cols:
        return ValidationResult([], 0, 0)

    allow_nulls = bool(unique_identifier.get("allow_nulls", False))
    action = unique_identifier.get("action", "flag")

    null_key_mask = df[key_cols].isna().any(axis=1)
    dup_mask = df.duplicated(subset=key_cols, keep=False)

    null_key_rows = int(null_key_mask.sum())
    duplicate_key_rows = int(dup_mask.sum())

    if not allow_nulls and null_key_rows > 0 and action == "error":
        raise ValidationError(
            f"Unique identifier contains nulls on {null_key_rows} rows for key columns {key_cols}"
        )

    if duplicate_key_rows > 0 and action == "error":
        raise ValidationError(
            f"Unique identifier duplicates detected: {duplicate_key_rows} rows for key columns {key_cols}"
        )

    return ValidationResult([], duplicate_key_rows, null_key_rows)
