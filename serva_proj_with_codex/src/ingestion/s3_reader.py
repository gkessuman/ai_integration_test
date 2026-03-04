"""S3 reader placeholder for DATA_ENV=s3 mode."""

from __future__ import annotations


def not_implemented_s3_reader() -> None:
    """S3 integration is intentionally deferred to a dedicated ingestion task."""
    raise NotImplementedError("S3 ingestion is not implemented yet")
