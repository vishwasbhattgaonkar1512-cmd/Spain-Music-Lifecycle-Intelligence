"""Descriptive trajectory archetype classification for song lifecycles."""

from __future__ import annotations

import pandas as pd


def assign_descriptive_archetypes(
    song_master: pd.DataFrame,
    spells_df: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Assign transparent rule-based trajectory archetypes at the song level."""
    spell_agg = (
        spells_df.groupby("song_id", as_index=False)
        .agg(
            spell_count=("spell_number", "max"),
            best_position=("best_position", "min"),
            first_position=("first_position", "first"),
            left_censored=("left_censored", "any"),
            right_censored=("right_censored", "any"),
        )
    )
    df = song_master.merge(spell_agg, on="song_id", how="left")

    archetypes: list[str] = []
    for r in df.itertuples(index=False):
        if r.left_censored:
            archetypes.append("Left-Censored Cohort")
        elif r.spell_count > 1:
            archetypes.append("Re-entry Trajectory")
        elif r.observed_chart_days <= 7:
            archetypes.append("Short-Lived Appearance (<=7d)")
        elif r.observed_chart_days >= 60 and r.best_position <= 10:
            archetypes.append("Long-Persisting Top-10 Hit (>=60d)")
        elif r.observed_chart_days >= 30:
            archetypes.append("Sustained Mid-Run (30-59d)")
        else:
            archetypes.append("Moderate Run (8-29d)")

    df["archetype"] = archetypes
    summary = (
        df.groupby("archetype", as_index=False)
        .agg(
            song_count=("song_id", "size"),
            median_observed_days=("observed_chart_days", "median"),
            median_best_position=("best_position", "median"),
        )
        .sort_values("song_count", ascending=False)
        .reset_index(drop=True)
    )
    return df, summary
