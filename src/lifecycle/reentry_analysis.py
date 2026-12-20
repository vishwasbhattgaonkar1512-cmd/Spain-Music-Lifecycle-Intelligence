"""Song re-entry intelligence distinguishing confirmed re-entries from gap artifacts."""

from __future__ import annotations

from typing import Any

import pandas as pd


def analyze_reentries(spells_df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Compute song-level and event-level re-entry metrics from confirmed spells."""
    rows: list[dict[str, Any]] = []
    for song_id, grp in spells_df.groupby("song_id"):
        g = grp.sort_values("spell_number").reset_index(drop=True)
        if len(g) < 2:
            continue
        for i in range(1, len(g)):
            prev_s = g.iloc[i - 1]
            curr_s = g.iloc[i]
            gap_days = int(
                (pd.to_datetime(curr_s["spell_start_date"]) - pd.to_datetime(prev_s["spell_end_date"])).days - 1
            )
            is_confirmed = bool(prev_s["confirmed_exit"]) and (not bool(curr_s["boundary_uncertain"]))
            rows.append(
                {
                    "song_id": song_id,
                    "reentry_spell_number": int(curr_s["spell_number"]),
                    "prev_spell_end_date": prev_s["spell_end_date"],
                    "reentry_start_date": curr_s["spell_start_date"],
                    "gap_days": gap_days,
                    "prev_spell_days": int(prev_s["observed_days"]),
                    "reentry_spell_days": int(curr_s["observed_days"]),
                    "reentry_first_position": int(curr_s["first_position"]),
                    "reentry_best_position": int(curr_s["best_position"]),
                    "reentry_type": "confirmed_reentry" if is_confirmed else "uncertain_reappearance",
                }
            )

    reentry_df = pd.DataFrame(rows)
    if reentry_df.empty:
        return reentry_df, {"confirmed_reentry_events": 0, "songs_with_confirmed_reentry": 0}

    conf = reentry_df[reentry_df["reentry_type"] == "confirmed_reentry"]
    unc = reentry_df[reentry_df["reentry_type"] == "uncertain_reappearance"]
    summary = {
        "total_reappearance_events": int(len(reentry_df)),
        "confirmed_reentry_events": int(len(conf)),
        "uncertain_reappearance_events": int(len(unc)),
        "songs_with_confirmed_reentry": int(conf["song_id"].nunique()),
        "median_gap_days_confirmed": float(conf["gap_days"].median()) if not conf.empty else None,
        "median_prev_spell_days": float(conf["prev_spell_days"].median()) if not conf.empty else None,
        "median_reentry_spell_days": float(conf["reentry_spell_days"].median()) if not conf.empty else None,
    }
    return reentry_df, summary
