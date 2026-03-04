"""CLI entrypoint for the generic cleaning pipeline."""

from __future__ import annotations

import argparse

from src.cleaning.pipeline import run_pipeline
from src.utils.logger import get_logger


def main() -> None:
    logger = get_logger("cleaning.cli")
    parser = argparse.ArgumentParser(description="Run generic YAML-driven cleaning pipeline")
    parser.add_argument("--config", required=True, help="Path to dataset YAML config")
    args = parser.parse_args()

    outcomes = run_pipeline(args.config)
    for out in outcomes:
        logger.info(
            "PIPELINE_OUTCOME dataset=%s csv=%s parquet=%s profile=%s source_rows=%s output_rows=%s",
            out.dataset_name,
            out.output_csv,
            out.output_parquet,
            out.profile_report,
            out.row_count_source,
            out.row_count_output,
        )


if __name__ == "__main__":
    main()
