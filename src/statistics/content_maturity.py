"""Song-level content maturity feature table (excluding artwork and unverified popularity)."""

from __future__ import annotations

import pandas as pd


def build_content_maturity_features(
    song_master: pd.DataFrame,
    spells_df: pd.DataFrame,
) -> pd.DataFrame:
    """Build song-level content maturity dataset combining metadata and spell metrics."""
    first_spells = (
        spells_df[spells_df["spell_number"] == 1][
            [
                "song_id",
                "first_position",
                "best_position",
                "observed_days",
                "left_censored",
                "right_censored",
                "confirmed_exit",
            ]
        ]
        .rename(columns={"observed_days": "first_spell_days"})
    )
    spell_counts = (
        spells_df.groupby("song_id", as_index=False)["spell_number"]
        .max()
        .rename(columns={"spell_number": "total_spells"})
    )
    out = (
        song_master.merge(first_spells, on="song_id", how="left")
        .merge(spell_counts, on="song_id", how="left")
    )
    out["duration_sec"] = out["duration_ms"] / 1000.0
    out["has_reentry"] = out["total_spells"] > 1
    return out
