"""YAML config loading and environment variable resolution."""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any

import yaml


_ENV_PATTERN = re.compile(r"\$\{([^}]+)\}")


class ConfigError(ValueError):
    """Raised when cleaning configuration is invalid."""


def _resolve_env_in_string(value: str) -> str:
    def replace(match: re.Match[str]) -> str:
        key = match.group(1)
        if key not in os.environ:
            raise ConfigError(f"Missing required environment variable: {key}")
        return os.environ[key]

    return _ENV_PATTERN.sub(replace, value)


def _resolve_env_recursive(value: Any) -> Any:
    if isinstance(value, dict):
        return {k: _resolve_env_recursive(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_resolve_env_recursive(item) for item in value]
    if isinstance(value, str):
        return _resolve_env_in_string(value)
    return value


def load_config(config_path: str | Path) -> dict[str, Any]:
    """Load and validate a YAML cleaning configuration."""
    path = Path(config_path)
    if not path.exists():
        raise ConfigError(f"Config file not found: {path}")

    with path.open("r", encoding="utf-8") as fh:
        data = yaml.safe_load(fh)

    if not isinstance(data, dict):
        raise ConfigError("YAML root must be a mapping")

    resolved = _resolve_env_recursive(data)
    _validate_required_sections(resolved)
    return resolved


def _validate_required_sections(config: dict[str, Any]) -> None:
    required_top = ["metadata", "source", "header", "output"]
    missing = [section for section in required_top if section not in config]
    if missing:
        raise ConfigError(f"Missing required config sections: {missing}")

    metadata = config["metadata"]
    for key in ["dataset_name", "department"]:
        if key not in metadata:
            raise ConfigError(f"metadata.{key} is required")

    source = config["source"]
    for key in ["path", "sheet_strategy"]:
        if key not in source:
            raise ConfigError(f"source.{key} is required")

    output = config["output"]
    if "csv" not in output or "parquet" not in output:
        raise ConfigError("output.csv and output.parquet sections are required")

    if not output["csv"].get("enabled") or not output["parquet"].get("enabled"):
        raise ConfigError("Both output.csv.enabled and output.parquet.enabled must be true")
