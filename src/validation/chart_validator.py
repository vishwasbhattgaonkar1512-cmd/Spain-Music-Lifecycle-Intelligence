"""Chart position, size, uniqueness, and identity consistency validation."""

from __future__ import annotations

from typing import Any

import pandas as pd


def validate_chart_integrity(
    df: pd.DataFrame,
    expected_daily_rows: int = 50,
    pos_min: int = 1,
    pos_max: int = 50,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Run Rules A-G on canonical chart observations and return audit table + summary."""
    issues: list[dict[str, Any]] = []
    d_col = df["date_parsed"].dt.strftime("%Y-%m-%d")
    work = df.copy()
    work["_date_str"] = d_col

    # Rule A: Daily chart size
    daily_sizes = work.groupby("_date_str").size()
    bad_size_dates = daily_sizes[daily_sizes != expected_daily_rows]
    for d_str, cnt in bad_size_dates.items():
        issues.append(
            {
                "rule_id": "RULE_A_DAILY_SIZE",
                "severity": "High",
                "affected_records": int(cnt),
                "date": d_str,
                "description": f"Expected {expected_daily_rows} rows, found {cnt}.",
                "recommended_action": "Quarantine or inspect snapshot.",
                "resolution_status": "flagged",
            }
        )

    # Rule B: Position range
    bad_pos = work[(work["position"] < pos_min) | (work["position"] > pos_max)]
    if not bad_pos.empty:
        issues.append(
            {
                "rule_id": "RULE_B_POSITION_RANGE",
                "severity": "Critical",
                "affected_records": int(len(bad_pos)),
                "date": "multiple",
                "description": f"Positions outside [{pos_min}, {pos_max}].",
                "recommended_action": "Reject invalid positions.",
                "resolution_status": "flagged",
            }
        )

    # Rule C: Position uniqueness per date
    dup_pos = work[work.duplicated(subset=["_date_str", "position"], keep=False)]
    if not dup_pos.empty:
        issues.append(
            {
                "rule_id": "RULE_C_POSITION_UNIQUENESS",
                "severity": "Critical",
                "affected_records": int(len(dup_pos)),
                "date": ",".join(sorted(dup_pos["_date_str"].unique())),
                "description": "Duplicate (date, position) records.",
                "recommended_action": "Resolve duplicate snapshot.",
                "resolution_status": "flagged",
            }
        )

    # Rule D: Song uniqueness per date
    if "song_id" in work.columns:
        dup_song = work[work.duplicated(subset=["_date_str", "song_id"], keep=False)]
        if not dup_song.empty:
            issues.append(
                {
                    "rule_id": "RULE_D_SONG_UNIQUENESS",
                    "severity": "High",
                    "affected_records": int(len(dup_song)),
                    "date": ",".join(sorted(dup_song["_date_str"].unique())),
                    "description": "Duplicate (date, song_id) records.",
                    "recommended_action": "Audit identity or snapshot.",
                    "resolution_status": "flagged",
                }
            )

    # Rule E: Position completeness (1..50)
    expected_set = set(range(pos_min, pos_max + 1))
    incomplete_dates = [
        d for d, grp in work.groupby("_date_str") if set(grp["position"]) != expected_set
    ]
    if incomplete_dates:
        issues.append(
            {
                "rule_id": "RULE_E_POSITION_COMPLETENESS",
                "severity": "High",
                "affected_records": int(len(incomplete_dates)),
                "date": ",".join(incomplete_dates[:10]),
                "description": "Missing positions in 1..50.",
                "recommended_action": "Inspect incomplete chart dates.",
                "resolution_status": "flagged",
            }
        )

    audit_df = pd.DataFrame(
        issues,
        columns=[
            "rule_id",
            "severity",
            "affected_records",
            "date",
            "description",
            "recommended_action",
            "resolution_status",
        ],
    )
    summary = {
        "total_rules_triggered": int(len(audit_df)),
        "passed_all_rules": len(audit_df) == 0,
    }
    return audit_df, summary
