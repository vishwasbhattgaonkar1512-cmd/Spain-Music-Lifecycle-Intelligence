"""Kaplan-Meier survival estimation and log-rank testing for first playlist spells."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from scipy import stats


def prepare_survival_dataset(
    spells_df: pd.DataFrame,
    song_master: pd.DataFrame,
) -> pd.DataFrame:
    """Prepare first-spell survival dataset excluding left-censored songs."""
    first = spells_df[spells_df["spell_number"] == 1].copy()
    first = first[~first["left_censored"]].copy()
    first["event_observed"] = first["confirmed_exit"].astype(int)
    first["duration_days"] = first["observed_days"].astype(int)
    meta = song_master[["song_id", "album_type", "is_explicit", "duration_ms", "total_tracks"]]
    return first.merge(meta, on="song_id", how="left").reset_index(drop=True)


def compute_kaplan_meier(
    durations: pd.Series | np.ndarray,
    events: pd.Series | np.ndarray,
    group_label: str = "all",
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Compute exact Kaplan-Meier survival curve with Greenwood 95% CIs."""
    t = np.asarray(durations, dtype=int)
    e = np.asarray(events, dtype=int)
    unique_times = np.sort(np.unique(t))

    n_total = len(t)
    s_prob = 1.0
    greenwood_sum = 0.0
    rows: list[dict[str, Any]] = [
        {
            "group": group_label,
            "time_days": 0,
            "at_risk": n_total,
            "events": 0,
            "survival_prob": 1.0,
            "ci_lower_95": 1.0,
            "ci_upper_95": 1.0,
        }
    ]

    for time_val in unique_times:
        at_risk = int(np.sum(t >= time_val))
        ev = int(np.sum((t == time_val) & (e == 1)))
        if at_risk > 0 and ev > 0:
            s_prob *= 1.0 - ev / at_risk
            if at_risk > ev:
                greenwood_sum += ev / (at_risk * (at_risk - ev))
        se = s_prob * np.sqrt(greenwood_sum) if s_prob > 0 else 0.0
        ci_low = max(0.0, s_prob - 1.96 * se)
        ci_high = min(1.0, s_prob + 1.96 * se)
        rows.append(
            {
                "group": group_label,
                "time_days": int(time_val),
                "at_risk": at_risk,
                "events": ev,
                "survival_prob": float(s_prob),
                "ci_lower_95": float(ci_low),
                "ci_upper_95": float(ci_high),
            }
        )

    km_df = pd.DataFrame(rows)
    below_half = km_df[km_df["survival_prob"] <= 0.5]
    median_surv = int(below_half["time_days"].iloc[0]) if not below_half.empty else None

    summary = {
        "group": group_label,
        "n_subjects": int(n_total),
        "n_events": int(np.sum(e)),
        "n_censored": int(n_total - np.sum(e)),
        "median_survival_days": median_surv,
    }
    return km_df, summary


def logrank_test_two_groups(
    durations: pd.Series | np.ndarray,
    events: pd.Series | np.ndarray,
    groups: pd.Series | np.ndarray,
    group_a: Any,
    group_b: Any,
) -> dict[str, Any]:
    """Perform a two-sample Mantel-Haenszel log-rank test."""
    t = np.asarray(durations, dtype=int)
    e = np.asarray(events, dtype=int)
    g = np.asarray(groups)

    mask_a = g == group_a
    mask_b = g == group_b
    t_all = np.sort(np.unique(t[e == 1]))

    o_a = 0.0
    e_a = 0.0
    var_a = 0.0
    for tv in t_all:
        n_a = float(np.sum(t[mask_a] >= tv))
        n_b = float(np.sum(t[mask_b] >= tv))
        n = n_a + n_b
        if n <= 1:
            continue
        d_a = float(np.sum((t[mask_a] == tv) & (e[mask_a] == 1)))
        d_b = float(np.sum((t[mask_b] == tv) & (e[mask_b] == 1)))
        d = d_a + d_b
        if d == 0:
            continue
        o_a += d_a
        e_a += d * (n_a / n)
        var_a += (n_a * n_b * d * (n - d)) / (n * n * (n - 1))

    chi2 = ((o_a - e_a) ** 2) / var_a if var_a > 0 else 0.0
    p_val = float(1.0 - stats.chi2.cdf(chi2, df=1))
    return {
        "group_a": str(group_a),
        "group_b": str(group_b),
        "chi2_statistic": float(chi2),
        "p_value": p_val,
    }
