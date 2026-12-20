"""Date standardization, calendar completeness, and observation-gap validation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd


@dataclass(frozen=True)
class DateValidationResult:
    """Container for date validation outputs."""

    df: pd.DataFrame
    date_audit: pd.DataFrame
    observation_calendar: pd.DataFrame
    summary: dict[str, Any]


def parse_and_validate_dates(
    df: pd.DataFrame,
    date_col: str = "date",
    date_format: str = "%d-%m-%Y",
    expected_daily_rows: int = 50,
    quarantined_dates: set[str] | None = None,
) -> DateValidationResult:
    """Parse dates, audit daily counts, and build the gap-aware observation calendar."""
    quarantined = quarantined_dates or set()
    out = df.copy()
    parsed = pd.to_datetime(out[date_col], format=date_format, errors="coerce")
    out["date_parsed"] = parsed

    invalid_count = int(parsed.isna().sum())
    valid_dates = parsed.dropna()
    min_date = valid_dates.min()
    max_date = valid_dates.max()
    is_monotonic = bool(valid_dates.is_monotonic_increasing)

    full_range = pd.date_range(min_date, max_date, freq="D")
    daily_counts = valid_dates.dt.normalize().value_counts().sort_index()

    cal_rows: list[dict[str, Any]] = []
    for d in full_range:
        d_str = d.strftime("%Y-%m-%d")
        cnt = int(daily_counts.get(d, 0))
        is_observed = cnt > 0
        is_missing = not is_observed
        is_quarantined = d_str in quarantined
        is_valid_snapshot = is_observed and (cnt == expected_daily_rows) and not is_quarantined
        is_eligible = is_valid_snapshot

        if is_missing:
            reason = "missing_calendar_date"
        elif is_quarantined:
            reason = "quarantined_double_snapshot"
        elif cnt != expected_daily_rows:
            reason = f"unexpected_row_count_{cnt}"
        else:
            reason = "valid"

        cal_rows.append(
            {
                "date": d_str,
                "is_observed": is_observed,
                "is_missing": is_missing,
                "observed_row_count": cnt,
                "is_valid_snapshot": is_valid_snapshot,
                "is_eligible_for_primary_analysis": is_eligible,
                "status_reason": reason,
            }
        )

    calendar_df = pd.DataFrame(cal_rows)
    calendar_df["prev_day_missing"] = calendar_df["is_missing"].shift(1, fill_value=False)
    calendar_df["next_day_missing"] = calendar_df["is_missing"].shift(-1, fill_value=False)
    calendar_df["is_observation_gap_adjacent"] = (
        calendar_df["prev_day_missing"] | calendar_df["next_day_missing"]
    )

    date_audit_df = calendar_df[calendar_df["is_observed"]].copy().reset_index(drop=True)
    missing_dates = calendar_df.loc[calendar_df["is_missing"], "date"].tolist()

    summary = {
        "invalid_date_count": invalid_count,
        "min_date": min_date.strftime("%Y-%m-%d") if pd.notna(min_date) else None,
        "max_date": max_date.strftime("%Y-%m-%d") if pd.notna(max_date) else None,
        "calendar_days": int(len(full_range)),
        "observed_dates": int(len(date_audit_df)),
        "missing_dates_count": int(len(missing_dates)),
        "missing_dates": missing_dates,
        "is_chronologically_ordered": is_monotonic,
        "days_with_unexpected_row_count": int(
            (date_audit_df["observed_row_count"] != expected_daily_rows).sum()
        ),
    }

    return DateValidationResult(
        df=out,
        date_audit=date_audit_df,
        observation_calendar=calendar_df,
        summary=summary,
    )


def classify_transition_across_gap(
    prev_date: str | None,
    curr_date: str | None,
    observation_calendar: pd.DataFrame,
) -> str:
    """Classify a transition between two dates as 'consecutive', 'uncertain_gap', or 'confirmed_absence'."""
    if prev_date is None or curr_date is None:
        return "boundary_censored"
    cal = observation_calendar.set_index("date")
    d1 = pd.to_datetime(prev_date)
    d2 = pd.to_datetime(curr_date)
    if (d2 - d1).days == 1:
        return "consecutive"
    between = pd.date_range(d1 + pd.Timedelta(days=1), d2 - pd.Timedelta(days=1), freq="D")
    between_strs = [d.strftime("%Y-%m-%d") for d in between]
    if any(bool(cal.loc[b, "is_missing"]) for b in between_strs if b in cal.index):
        return "uncertain_gap"
    return "confirmed_absence"
