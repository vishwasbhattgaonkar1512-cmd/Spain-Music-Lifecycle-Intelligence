"""Provisional song and artist identity resolution (non-destructive)."""

from __future__ import annotations

import re
import unicodedata
from typing import Any

import pandas as pd


def normalize_text(value: Any) -> str:
    """Apply NFKC normalization, trim, lowercase, and collapse internal whitespace."""
    if pd.isna(value):
        return ""
    text = unicodedata.normalize("NFKC", str(value)).strip().lower()
    return re.sub(r"\s+", " ", text)


def resolve_song_identities(
    df: pd.DataFrame,
    song_col: str = "song",
    artist_col: str = "artist",
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """Create normalized_song, normalized_artist, and provisional song_id."""
    out = df.copy()
    out["normalized_song"] = out[song_col].map(normalize_text)
    out["normalized_artist"] = out[artist_col].map(normalize_text)
    out["song_id"] = out["normalized_song"] + "||" + out["normalized_artist"]

    mapping = (
        out.groupby(["song_id", "normalized_song", "normalized_artist"], as_index=False)
        .agg(
            original_song=("song", lambda s: " | ".join(sorted(set(s.astype(str))))),
            original_artist=("artist", lambda s: " | ".join(sorted(set(s.astype(str))))),
            raw_title_variants=("song", "nunique"),
            raw_artist_variants=("artist", "nunique"),
            observation_count=("song_id", "size"),
        )
        .sort_values("song_id")
        .reset_index(drop=True)
    )
    mapping["review_status"] = mapping.apply(
        lambda r: "needs_review"
        if (r["raw_title_variants"] > 1 or r["raw_artist_variants"] > 1)
        else "auto_ok",
        axis=1,
    )
    mapping["merge_rationale"] = mapping["review_status"].map(
        {
            "auto_ok": "Single exact raw spelling",
            "needs_review": "Merged via NFKC/case/whitespace normalization",
        }
    )

    summary = {
        "raw_unique_songs": int(out[song_col].nunique()),
        "normalized_unique_songs": int(out["normalized_song"].nunique()),
        "raw_unique_artists": int(out[artist_col].nunique()),
        "normalized_unique_artists": int(out["normalized_artist"].nunique()),
        "provisional_song_ids": int(len(mapping)),
        "variants_needing_review": int((mapping["review_status"] == "needs_review").sum()),
    }
    return out, mapping, summary
