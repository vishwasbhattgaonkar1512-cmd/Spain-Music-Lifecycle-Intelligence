"""Data loading and schema validation utilities for SMLI."""

from __future__ import annotations

import hashlib
import logging
from pathlib import Path
from typing import Any

import pandas as pd

logger = logging.getLogger(__name__)

DEFAULT_REQUIRED_COLUMNS: tuple[str, ...] = (
    "date",
    "position",
    "song",
    "artist",
    "popularity",
    "duration_ms",
    "album_type",
    "total_tracks",
    "is_explicit",
    "album_cover_url",
)


class DataLoadError(Exception):
    """Raised when the raw dataset cannot be loaded or fails schema checks."""


def compute_file_sha256(path: str | Path) -> str:
    """Compute SHA-256 checksum of a file for lineage tracking."""
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def validate_required_columns(
    df: pd.DataFrame,
    required_columns: tuple[str, ...] | list[str] = DEFAULT_REQUIRED_COLUMNS,
) -> dict[str, list[str]]:
    """Validate that all required columns are present and report unexpected columns."""
    actual = list(df.columns)
    missing = [c for c in required_columns if c not in actual]
    unexpected = [c for c in actual if c not in required_columns]
    if missing:
        raise DataLoadError(f"Missing required columns: {missing}")
    if unexpected:
        logger.warning("Unexpected columns detected: %s", unexpected)
    return {"missing": missing, "unexpected": unexpected}


def inspect_dataset_schema(df: pd.DataFrame) -> dict[str, Any]:
    """Return a summary of column names, dtypes, and missing counts."""
    return {
        "row_count": int(len(df)),
        "column_count": int(df.shape[1]),
        "columns": {
            col: {
                "dtype": str(df[col].dtype),
                "missing_count": int(df[col].isna().sum()),
                "unique_count": int(df[col].nunique(dropna=True)),
            }
            for col in df.columns
        },
    }


def get_dataset_metadata(path: str | Path, df: pd.DataFrame) -> dict[str, Any]:
    """Return file-level and dataframe-level metadata for lineage."""
    p = Path(path)
    return {
        "filename": p.name,
        "path": str(p),
        "size_bytes": int(p.stat().st_size),
        "sha256": compute_file_sha256(p),
        "row_count": int(len(df)),
        "column_count": int(df.shape[1]),
    }


def load_raw_dataset(
    path: str | Path,
    required_columns: tuple[str, ...] | list[str] = DEFAULT_REQUIRED_COLUMNS,
    encoding: str = "utf-8",
) -> pd.DataFrame:
    """Safely load raw CSV, preserve original values, and add _raw_row_id."""
    p = Path(path)
    if not p.exists():
        raise DataLoadError(f"Dataset file not found: {p}")
    if not p.is_file():
        raise DataLoadError(f"Path is not a file: {p}")

    try:
        df = pd.read_csv(p, encoding=encoding, low_memory=False)
    except Exception as exc:
        raise DataLoadError(f"Failed to parse CSV '{p}': {exc}") from exc

    if df.empty:
        raise DataLoadError(f"Dataset '{p}' is empty.")

    validate_required_columns(df, required_columns=required_columns)
    df = df.copy()
    df["_raw_row_id"] = range(len(df))
    logger.info("Loaded %d rows x %d cols from %s", len(df), df.shape[1] - 1, p)
    return df
