"""Playlist rotation, churn, Jaccard similarity, and rank movement engine."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class ChurnOutputs:
    """Container for all churn-related outputs."""

    daily: pd.DataFrame
    monthly: pd.DataFrame
    quarterly: pd.DataFrame
    rank_movements: pd.DataFrame
    summary: dict[str, Any]


def compute_churn_metrics(
    chart_obs: pd.DataFrame,
    obs_calendar: pd.DataFrame,
) -> ChurnOutputs:
    """Compute gap-aware daily, monthly, quarterly churn and rank movements."""
    valid_dates = sorted(chart_obs["date_standardized"].unique())
    cal_map = obs_calendar.set_index("date")["is_eligible_for_primary_analysis"].to_dict()

    date_sets: dict[str, set[str]] = {
        d: set(grp["song_id"]) for d, grp in chart_obs.groupby("date_standardized")
    }
    top10_sets: dict[str, set[str]] = {
        d: set(grp.loc[grp["position"] <= 10, "song_id"])
        for d, grp in chart_obs.groupby("date_standardized")
    }

    daily_rows: list[dict[str, Any]] = []
    for i, curr_d in enumerate(valid_dates):
        curr_set = date_sets[curr_d]
        if i == 0:
            daily_rows.append(
                {
                    "date": curr_d,
                    "prev_date": None,
                    "transition_status": "boundary_censored",
                    "chart_size": len(curr_set),
                    "retained_count": np.nan,
                    "entries_count": np.nan,
                    "exits_count": np.nan,
                    "jaccard_similarity": np.nan,
                    "replacement_ratio": np.nan,
                    "top10_retained_count": np.nan,
                }
            )
            continue

        prev_d = valid_dates[i - 1]
        d1 = pd.to_datetime(prev_d)
        d2 = pd.to_datetime(curr_d)
        day_diff = (d2 - d1).days
        is_consecutive = day_diff == 1 and bool(cal_map.get(prev_d, False)) and bool(cal_map.get(curr_d, False))

        prev_set = date_sets[prev_d]
        retained = len(curr_set & prev_set)
        entries = len(curr_set - prev_set)
        exits = len(prev_set - curr_set)
        union_len = len(curr_set | prev_set)
        jaccard = retained / union_len if union_len > 0 else np.nan
        repl_ratio = entries / len(curr_set) if len(curr_set) > 0 else np.nan
        top10_ret = len(top10_sets[curr_d] & top10_sets[prev_d])

        daily_rows.append(
            {
                "date": curr_d,
                "prev_date": prev_d,
                "transition_status": "confirmed_continuous" if is_consecutive else "uncertain_gap",
                "chart_size": len(curr_set),
                "retained_count": retained if is_consecutive else np.nan,
                "entries_count": entries if is_consecutive else np.nan,
                "exits_count": exits if is_consecutive else np.nan,
                "jaccard_similarity": jaccard if is_consecutive else np.nan,
                "replacement_ratio": repl_ratio if is_consecutive else np.nan,
                "top10_retained_count": top10_ret if is_consecutive else np.nan,
            }
        )

    daily_df = pd.DataFrame(daily_rows)
    daily_df["rolling_7d_replacement_ratio"] = (
        daily_df["replacement_ratio"].rolling(7, min_periods=3).mean()
    )

    confirmed = daily_df[daily_df["transition_status"] == "confirmed_continuous"].copy()
    confirmed["month"] = confirmed["date"].str.slice(0, 7)
    confirmed["quarter"] = pd.to_datetime(confirmed["date"]).dt.to_period("Q").astype(str)

    monthly_df = (
        confirmed.groupby("month", as_index=False)
        .agg(
            confirmed_transitions=("date", "size"),
            total_entries=("entries_count", "sum"),
            total_exits=("exits_count", "sum"),
            mean_replacement_ratio=("replacement_ratio", "mean"),
            mean_jaccard_similarity=("jaccard_similarity", "mean"),
        )
        .sort_values("month")
        .reset_index(drop=True)
    )

    quarterly_df = (
        confirmed.groupby("quarter", as_index=False)
        .agg(
            confirmed_transitions=("date", "size"),
            total_entries=("entries_count", "sum"),
            total_exits=("exits_count", "sum"),
            mean_replacement_ratio=("replacement_ratio", "mean"),
            mean_jaccard_similarity=("jaccard_similarity", "mean"),
        )
        .sort_values("quarter")
        .reset_index(drop=True)
    )

    # Rank movements for retained songs on confirmed_continuous transitions
    obs_sorted = chart_obs.sort_values(["song_id", "date_standardized"]).copy()
    obs_sorted["prev_date"] = obs_sorted.groupby("song_id")["date_standardized"].shift(1)
    obs_sorted["prev_position"] = obs_sorted.groupby("song_id")["position"].shift(1)
    day_gap = (pd.to_datetime(obs_sorted["date_standardized"]) - pd.to_datetime(obs_sorted["prev_date"])).dt.days
    obs_sorted["is_consecutive_song_day"] = day_gap == 1
    obs_sorted["rank_movement"] = np.where(
        obs_sorted["is_consecutive_song_day"],
        obs_sorted["prev_position"] - obs_sorted["position"],
        np.nan,
    )
    rank_movements_df = obs_sorted.loc[
        obs_sorted["is_consecutive_song_day"],
        ["song_id", "date_standardized", "prev_date", "prev_position", "position", "rank_movement"],
    ].reset_index(drop=True)

    summary = {
        "total_valid_dates": int(len(daily_df)),
        "confirmed_continuous_transitions": int(len(confirmed)),
        "uncertain_gap_transitions": int((daily_df["transition_status"] == "uncertain_gap").sum()),
        "mean_daily_entries": float(confirmed["entries_count"].mean()),
        "mean_daily_exits": float(confirmed["exits_count"].mean()),
        "mean_jaccard_similarity": float(confirmed["jaccard_similarity"].mean()),
        "mean_replacement_ratio": float(confirmed["replacement_ratio"].mean()),
        "mean_rank_movement": float(rank_movements_df["rank_movement"].mean()),
        "median_rank_movement": float(rank_movements_df["rank_movement"].median()),
    }

    return ChurnOutputs(
        daily=daily_df,
        monthly=monthly_df,
        quarterly=quarterly_df,
        rank_movements=rank_movements_df,
        summary=summary,
    )
