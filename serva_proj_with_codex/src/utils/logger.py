"""Logging utilities for deterministic structured pipeline logs."""

from __future__ import annotations

import logging
from typing import Optional


LOG_FORMAT = (
    "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)


def get_logger(name: str, level: int = logging.INFO) -> logging.Logger:
    """Return a configured logger instance.

    The logger is configured once per process. Repeated calls reuse handlers.
    """
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    logger.setLevel(level)
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter(LOG_FORMAT))
    logger.addHandler(handler)
    logger.propagate = False
    return logger


def log_row_count(
    logger: logging.Logger,
    operation: str,
    before: int,
    after: int,
    dataset: Optional[str] = None,
) -> None:
    """Emit a standardized row count log entry."""
    dataset_text = f" dataset={dataset}" if dataset else ""
    logger.info(
        "ROW_COUNT%s operation=%s before=%s after=%s delta=%s",
        dataset_text,
        operation,
        before,
        after,
        after - before,
    )
