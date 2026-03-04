"""Date normalization to MM/DD/YYYY."""

from __future__ import annotations

import pandas as pd


def standardize_dates(df: pd.DataFrame, date_columns: list[str] | None) -> pd.DataFrame:
    """Standardize date columns to MM/DD/YYYY string representation."""
    if not date_columns:
        return df

    out = df.copy()
    for col in date_columns:
        if col not in out.columns:
            continue
        parsed = pd.to_datetime(out[col], errors="coerce")
        out[col] = parsed.dt.strftime("%m/%d/%Y")
    return out
