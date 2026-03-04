"""Local file reader helpers for ingestion phase."""

from __future__ import annotations

from pathlib import Path


def ensure_local_file(path: str) -> Path:
    """Validate local file exists and return resolved path."""
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"Source file not found: {path}")
    return file_path.resolve()
