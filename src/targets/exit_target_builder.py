"""Gap-aware exit target builder for horizons H = 1, 3, 7 valid observation days."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd


def build_exit_targets(
    chart_obs: pd.DataFrame,
    horizons: tuple[int, ...] = (1, 3, 7),
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Construct confirmed exit targets for each (song_id, date_standardized) and horizon H."""
    valid_dates = sorted(chart_obs["date_standardized"].unique())
    date_to_idx = {d: i for i, d in enumerate(valid_dates)}
    parsed_dates = pd.to_datetime(valid_dates)

    # Precompute whether (t_{k-1} -> t_k) is a 1-day consecutive valid transition
    is_consec = [False] * len(valid_dates)
    for k in range(1, len(valid_dates)):
        is_consec[k] = (parsed_dates[k] - parsed_dates[k - 1]).days == 1

    date_song_sets: list[set[str]] = [set() for _ in valid_dates]
    for d, grp in chart_obs.groupby("date_standardized"):
        date_song_sets[date_to_idx[d]] = set(grp["song_id"])

    out = chart_obs[["song_id", "date_standardized"]].copy()

    for h in horizons:
        col_name = f"exit_within_{h}_valid_day" + ("s" if h > 1 else "")
        labels: list[float] = []
        for row in out.itertuples(index=False):
            i = date_to_idx[row.date_standardized]
            if i + h >= len(valid_dates):
                labels.append(np.nan)
                continue

            label: float = 0.0
            for k in range(i + 1, i + h + 1):
                if not is_consec[k]:
                    label = np.nan
                    break
                if row.song_id not in date_song_sets[k]:
                    label = 1.0
                    break
            labels.append(label)
        out[col_name] = labels

    summary: dict[str, Any] = {"total_rows": int(len(out))}
    for h in horizons:
        col_name = f"exit_within_{h}_valid_day" + ("s" if h > 1 else "")
        valid_s = out[col_name].dropna()
        summary[col_name] = {
            "eligible_rows": int(len(valid_s)),
            "excluded_rows": int(len(out) - len(valid_s)),
            "positive_exits": int((valid_s == 1.0).sum()),
            "prevalence": float(valid_s.mean()) if len(valid_s) > 0 else 0.0,
        }
    return out, summary
