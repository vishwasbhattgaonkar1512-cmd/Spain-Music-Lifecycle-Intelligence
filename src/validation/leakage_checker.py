"""Automated temporal leakage audit checks."""

from __future__ import annotations

from typing import Any

import pandas as pd


FORBIDDEN_COLUMNS: set[str] = {
    "popularity",
    "spell_end_date",
    "confirmed_exit",
    "right_censored",
    "exit_within_1_valid_day",
    "exit_within_3_valid_days",
    "exit_within_7_valid_days",
}


def audit_feature_leakage(features_df: pd.DataFrame) -> dict[str, Any]:
    """Verify no forbidden future/provenance-unsafe columns exist in feature matrix."""
    present_forbidden = sorted(FORBIDDEN_COLUMNS & set(features_df.columns))
    has_nulls = {
        c: int(features_df[c].isna().sum())
        for c in features_df.columns
        if features_df[c].isna().sum() > 0
    }
    return {
        "forbidden_columns_present": present_forbidden,
        "leakage_check_passed": len(present_forbidden) == 0,
        "columns_with_nulls": has_nulls,
    }
