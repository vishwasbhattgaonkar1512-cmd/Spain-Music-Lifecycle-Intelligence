"""Point-in-time song-date lifecycle classification engine (zero future leakage)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd


def classify_song_date_lifecycle(
    chart_obs: pd.DataFrame,
    spells_df: pd.DataFrame,
    window: int = 7,
    slope_threshold: float = 0.5,
    peak_tolerance: int = 2,
    min_history: int = 3,
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, Any]]:
    """Classify each song-date using ONLY observations on or before that date."""
    obs = chart_obs.sort_values(["song_id", "date_standardized"]).copy()
    first_valid_date = obs["date_standardized"].min()

    # Map spell_number and left_censored onto song-date
    spell_lookup = spells_df[["song_id", "spell_number", "spell_start_date", "spell_end_date", "left_censored"]].copy()

    # Point-in-time features per song_id
    obs["obs_index"] = obs.groupby("song_id").cumcount() + 1
    obs["best_pos_to_date"] = obs.groupby("song_id")["position"].cummin()
    obs["pos_change_3d"] = obs.groupby("song_id")["position"].shift(3) - obs["position"]
    obs["pos_change_w"] = obs.groupby("song_id")["position"].shift(window - 1) - obs["position"]
    obs["rolling_median_pos"] = (
        obs.groupby("song_id")["position"]
        .transform(lambda s: s.rolling(window, min_periods=min_history).median())
    )
    obs["rolling_mean_slope"] = obs["pos_change_w"] / max(window - 1, 1)

    # Determine spell_number for each row by date_standardized
    obs = obs.merge(spell_lookup, on="song_id", how="left")
    obs = obs[
        (obs["date_standardized"] >= obs["spell_start_date"])
        & (obs["date_standardized"] <= obs["spell_end_date"])
    ].copy()

    stages: list[str] = []
    for row in obs.itertuples(index=False):
        if row.left_censored and row.obs_index < min_history:
            stages.append("Unclassified")
        elif row.spell_number > 1 and row.date_standardized == row.spell_start_date:
            stages.append("Re-entered")
        elif row.spell_number == 1 and row.date_standardized == row.spell_start_date and not row.left_censored:
            stages.append("New Entry")
        elif row.obs_index < min_history:
            stages.append("Unclassified")
        elif row.position <= row.best_pos_to_date + peak_tolerance and (
            pd.isna(row.rolling_mean_slope) or abs(row.rolling_mean_slope) < slope_threshold
        ):
            stages.append("Peak")
        elif pd.notna(row.rolling_mean_slope) and row.rolling_mean_slope >= slope_threshold:
            stages.append("Growth")
        elif pd.notna(row.rolling_mean_slope) and row.rolling_mean_slope <= -slope_threshold:
            stages.append("Decline")
        else:
            stages.append("Mature")

    obs["lifecycle_stage"] = stages

    out_cols = [
        "song_id",
        "date_standardized",
        "position",
        "spell_number",
        "obs_index",
        "best_pos_to_date",
        "pos_change_3d",
        "rolling_median_pos",
        "rolling_mean_slope",
        "lifecycle_stage",
    ]
    lifecycle_df = obs[out_cols].sort_values(["date_standardized", "position"]).reset_index(drop=True)

    summary_df = (
        lifecycle_df["lifecycle_stage"]
        .value_counts()
        .rename_axis("lifecycle_stage")
        .reset_index(name="song_date_count")
    )
    summary_df["share_pct"] = (summary_df["song_date_count"] / len(lifecycle_df) * 100).round(2)

    meta = {
        "window": window,
        "slope_threshold": slope_threshold,
        "peak_tolerance": peak_tolerance,
        "min_history": min_history,
        "total_classified_rows": int(len(lifecycle_df)),
        "stage_counts": dict(zip(summary_df["lifecycle_stage"], summary_df["song_date_count"])),
    }
    return lifecycle_df, summary_df, meta


def run_lifecycle_sensitivity(
    chart_obs: pd.DataFrame,
    spells_df: pd.DataFrame,
) -> pd.DataFrame:
    """Compare stage distributions across alternative window and slope_threshold settings."""
    configs = [
        (5, 0.3, 2, 3),
        (7, 0.5, 2, 3),
        (7, 0.8, 2, 3),
        (10, 0.5, 2, 4),
    ]
    rows: list[dict[str, Any]] = []
    for w, st, pt, mh in configs:
        _, sum_df, _ = classify_song_date_lifecycle(
            chart_obs, spells_df, window=w, slope_threshold=st, peak_tolerance=pt, min_history=mh
        )
        rec: dict[str, Any] = {
            "window": w,
            "slope_threshold": st,
            "peak_tolerance": pt,
            "min_history": mh,
        }
        for r in sum_df.itertuples(index=False):
            rec[f"pct_{r.lifecycle_stage}"] = r.share_pct
        rows.append(rec)
    return pd.DataFrame(rows)
