"""Metadata quality validation for popularity, duration, album_type, total_tracks, is_explicit, and URLs."""

from __future__ import annotations

from typing import Any

import pandas as pd


def validate_metadata(
    df: pd.DataFrame,
    valid_album_types: tuple[str, ...] = ("single", "album"),
    duration_min_warn: int = 60_000,
    duration_max_warn: int = 600_000,
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """Add non-destructive quality flags and return (flagged_df, popularity_zero_audit, summary)."""
    out = df.copy()
    out["flag_popularity_zero"] = out["popularity"] == 0
    out["flag_duration_outlier"] = (out["duration_ms"] < duration_min_warn) | (
        out["duration_ms"] > duration_max_warn
    )
    out["flag_single_multitrack"] = (out["album_type"] == "single") & (out["total_tracks"] > 1)
    out["flag_unexpected_album_type"] = ~out["album_type"].isin(valid_album_types)
    out["flag_invalid_total_tracks"] = out["total_tracks"] < 1
    out["flag_invalid_explicit"] = ~out["is_explicit"].isin([True, False])
    out["flag_invalid_cover_url"] = ~out["album_cover_url"].astype(str).str.startswith("http")

    pop_zero_audit = (
        out.loc[
            out["flag_popularity_zero"],
            [
                "_raw_row_id",
                "date",
                "position",
                "song",
                "artist",
                "popularity",
                "album_type",
                "total_tracks",
            ],
        ]
        .copy()
        .reset_index(drop=True)
    )

    summary = {
        "popularity_zero_count": int(out["flag_popularity_zero"].sum()),
        "duration_outlier_count": int(out["flag_duration_outlier"].sum()),
        "single_multitrack_count": int(out["flag_single_multitrack"].sum()),
        "unexpected_album_type_count": int(out["flag_unexpected_album_type"].sum()),
        "invalid_total_tracks_count": int(out["flag_invalid_total_tracks"].sum()),
        "invalid_explicit_count": int(out["flag_invalid_explicit"].sum()),
        "invalid_cover_url_count": int(out["flag_invalid_cover_url"].sum()),
    }
    return out, pop_zero_audit, summary
