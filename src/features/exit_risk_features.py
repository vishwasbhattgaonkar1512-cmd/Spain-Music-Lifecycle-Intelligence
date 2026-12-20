"""Point-in-time feature engineering for exit-risk prediction (zero future leakage)."""

from __future__ import annotations

import numpy as np
import pandas as pd


FEATURE_COLUMNS: list[str] = [
    "position",
    "prev_position",
    "rank_change_1d",
    "rank_change_3d",
    "rank_change_7d",
    "rolling_mean_pos_7d",
    "rolling_median_pos_7d",
    "rolling_std_pos_7d",
    "best_pos_to_date",
    "worst_pos_to_date",
    "hist_total_obs_days",
    "current_spell_days",
    "hist_spell_count",
    "is_reentry",
    "market_entries_count",
    "market_exits_count",
    "market_jaccard_7d",
    "market_repl_ratio_7d",
    "duration_ms",
    "total_tracks",
    "is_explicit_int",
    "is_album",
    "lifecycle_stage_code",
]


def build_exit_risk_features(
    chart_obs: pd.DataFrame,
    daily_churn: pd.DataFrame,
    lifecycle_df: pd.DataFrame,
) -> pd.DataFrame:
    """Construct strictly point-in-time features on (song_id, date_standardized)."""
    df = chart_obs.sort_values(["song_id", "date_standardized"]).copy()

    # Rank features (positive rank_change = improvement)
    df["prev_position"] = df.groupby("song_id")["position"].shift(1).fillna(df["position"])
    df["rank_change_1d"] = df["prev_position"] - df["position"]
    df["rank_change_3d"] = df.groupby("song_id")["position"].shift(3).fillna(df["position"]) - df["position"]
    df["rank_change_7d"] = df.groupby("song_id")["position"].shift(7).fillna(df["position"]) - df["position"]
    df["rolling_mean_pos_7d"] = df.groupby("song_id")["position"].transform(
        lambda s: s.rolling(7, min_periods=1).mean()
    )
    df["rolling_median_pos_7d"] = df.groupby("song_id")["position"].transform(
        lambda s: s.rolling(7, min_periods=1).median()
    )
    df["rolling_std_pos_7d"] = (
        df.groupby("song_id")["position"].transform(lambda s: s.rolling(7, min_periods=2).std()).fillna(0.0)
    )
    df["best_pos_to_date"] = df.groupby("song_id")["position"].cummin()
    df["worst_pos_to_date"] = df.groupby("song_id")["position"].cummax()

    # Point-in-time persistence & spell features (no future spell_end_date used)
    df["hist_total_obs_days"] = df.groupby("song_id").cumcount() + 1
    prev_dt = pd.to_datetime(df.groupby("song_id")["date_standardized"].shift(1))
    curr_dt = pd.to_datetime(df["date_standardized"])
    is_new_spell = (prev_dt.isna()) | ((curr_dt - prev_dt).dt.days > 1)
    df["hist_spell_count"] = is_new_spell.groupby(df["song_id"]).cumsum()
    df["is_reentry"] = (df["hist_spell_count"] > 1).astype(int)
    df["current_spell_days"] = df.groupby(["song_id", "hist_spell_count"]).cumcount() + 1

    # Market context (point-in-time on date_standardized)
    churn_cols = daily_churn[["date", "entries_count", "exits_count", "jaccard_similarity", "rolling_7d_replacement_ratio"]].copy()
    churn_cols = churn_cols.rename(
        columns={
            "date": "date_standardized",
            "entries_count": "market_entries_count",
            "exits_count": "market_exits_count",
            "rolling_7d_replacement_ratio": "market_repl_ratio_7d",
        }
    )
    churn_cols["market_jaccard_7d"] = churn_cols["jaccard_similarity"].rolling(7, min_periods=1).mean()
    df = df.merge(
        churn_cols[["date_standardized", "market_entries_count", "market_exits_count", "market_jaccard_7d", "market_repl_ratio_7d"]],
        on="date_standardized",
        how="left",
    )
    for c in ["market_entries_count", "market_exits_count", "market_jaccard_7d", "market_repl_ratio_7d"]:
        df[c] = df[c].fillna(df[c].median())

    # Content metadata (excluding popularity)
    df["is_explicit_int"] = df["is_explicit"].astype(int)
    df["is_album"] = (df["album_type"] == "album").astype(int)

    # Point-in-time lifecycle stage
    stage_map = {
        "New Entry": 0,
        "Growth": 1,
        "Peak": 2,
        "Mature": 3,
        "Decline": 4,
        "Re-entered": 5,
        "Unclassified": 6,
    }
    lc_sub = lifecycle_df[["song_id", "date_standardized", "lifecycle_stage"]].copy()
    lc_sub["lifecycle_stage_code"] = lc_sub["lifecycle_stage"].map(stage_map).fillna(6).astype(int)
    df = df.merge(lc_sub[["song_id", "date_standardized", "lifecycle_stage_code"]], on=["song_id", "date_standardized"], how="left")
    df["lifecycle_stage_code"] = df["lifecycle_stage_code"].fillna(6).astype(int)

    keep_cols = ["song_id", "date_standardized"] + FEATURE_COLUMNS
    return df[keep_cols].sort_values(["date_standardized", "song_id"]).reset_index(drop=True)
