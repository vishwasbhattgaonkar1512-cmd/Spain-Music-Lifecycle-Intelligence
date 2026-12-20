"""Gap-aware song playlist spell construction."""

from __future__ import annotations

from typing import Any

import pandas as pd


def build_song_spells(
    chart_obs: pd.DataFrame,
    obs_calendar: pd.DataFrame,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Construct continuous playlist spells per song_id, respecting observation gaps."""
    valid_dates = sorted(chart_obs["date_standardized"].unique())
    first_valid_date = valid_dates[0]
    last_valid_date = valid_dates[-1]

    cal_invalid = set(
        obs_calendar.loc[~obs_calendar["is_eligible_for_primary_analysis"], "date"]
    )

    spell_rows: list[dict[str, Any]] = []
    for song_id, grp in chart_obs.groupby("song_id"):
        g = grp.sort_values("date_standardized").reset_index(drop=True)
        dates = g["date_standardized"].tolist()

        # Split into spells whenever consecutive observed dates are separated by >1 day
        splits: list[list[int]] = [[0]]
        for idx in range(1, len(dates)):
            d_prev = pd.to_datetime(dates[idx - 1])
            d_curr = pd.to_datetime(dates[idx])
            if (d_curr - d_prev).days == 1:
                splits[-1].append(idx)
            else:
                splits.append([idx])

        for s_num, idxs in enumerate(splits, start=1):
            sub = g.iloc[idxs]
            start_d = str(sub["date_standardized"].iloc[0])
            end_d = str(sub["date_standardized"].iloc[-1])
            obs_days = int(len(sub))
            cal_span = int((pd.to_datetime(end_d) - pd.to_datetime(start_d)).days + 1)

            left_cens = start_d == first_valid_date
            right_cens = end_d == last_valid_date

            # Check if day immediately after end_d is an invalid/missing date
            next_cal_d = (pd.to_datetime(end_d) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
            end_gap_uncertain = (not right_cens) and (next_cal_d in cal_invalid)

            # Check if day immediately before start_d is an invalid/missing date
            prev_cal_d = (pd.to_datetime(start_d) - pd.Timedelta(days=1)).strftime("%Y-%m-%d")
            start_gap_uncertain = (not left_cens) and (prev_cal_d in cal_invalid)

            boundary_uncertain = end_gap_uncertain or start_gap_uncertain
            confirmed_exit = (not right_cens) and (not end_gap_uncertain)

            if left_cens and right_cens:
                status = "left_and_right_censored"
            elif left_cens:
                status = "left_censored"
            elif right_cens:
                status = "right_censored"
            elif boundary_uncertain:
                status = "uncertain_boundary"
            else:
                status = "completed_confirmed"

            spell_rows.append(
                {
                    "song_id": song_id,
                    "spell_id": f"{song_id}__S{s_num:02d}",
                    "spell_number": s_num,
                    "spell_start_date": start_d,
                    "spell_end_date": end_d,
                    "first_position": int(sub["position"].iloc[0]),
                    "last_position": int(sub["position"].iloc[-1]),
                    "best_position": int(sub["position"].min()),
                    "worst_position": int(sub["position"].max()),
                    "mean_position": float(sub["position"].mean()),
                    "median_position": float(sub["position"].median()),
                    "observed_days": obs_days,
                    "calendar_span_days": cal_span,
                    "spell_status": status,
                    "left_censored": left_cens,
                    "right_censored": right_cens,
                    "boundary_uncertain": boundary_uncertain,
                    "confirmed_exit": confirmed_exit,
                }
            )

    spells_df = pd.DataFrame(spell_rows).sort_values(["song_id", "spell_number"]).reset_index(drop=True)
    summary = {
        "total_spells": int(len(spells_df)),
        "unique_songs": int(spells_df["song_id"].nunique()),
        "completed_confirmed_spells": int((spells_df["spell_status"] == "completed_confirmed").sum()),
        "right_censored_spells": int(spells_df["right_censored"].sum()),
        "left_censored_spells": int(spells_df["left_censored"].sum()),
        "uncertain_boundary_spells": int(spells_df["boundary_uncertain"].sum()),
        "median_observed_days": float(spells_df["observed_days"].median()),
    }
    return spells_df, summary
