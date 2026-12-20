"""Automated test suite for Phase 04 predictive intelligence & leakage prevention."""

from __future__ import annotations

import pandas as pd

from src.features.exit_risk_features import FEATURE_COLUMNS, build_exit_risk_features
from src.targets.exit_target_builder import build_exit_targets
from src.validation.leakage_checker import audit_feature_leakage
from src.validation.temporal_splitter import assign_chronological_splits


def test_exit_target_gap_exclusion() -> None:
    obs = pd.DataFrame([
        {"date_standardized": "2025-02-28", "position": 10, "song_id": "s1"},
        {"date_standardized": "2025-03-02", "position": 12, "song_id": "s1"},
        {"date_standardized": "2025-03-03", "position": 15, "song_id": "s2"},
    ])
    targets, _ = build_exit_targets(obs, horizons=(1,))
    # 2025-02-28 -> 2025-03-02 has a gap (March 1 missing/quarantined) => NaN
    assert pd.isna(targets.loc[0, "exit_within_1_valid_day"])
    # 2025-03-02 -> 2025-03-03 is consecutive, s1 absent => confirmed exit (1.0)
    assert targets.loc[1, "exit_within_1_valid_day"] == 1.0


def test_leakage_checker_blocks_forbidden() -> None:
    df = pd.DataFrame({"position": [1], "popularity": [80]})
    res = audit_feature_leakage(df)
    assert res["leakage_check_passed"] is False
    assert "popularity" in res["forbidden_columns_present"]


def test_chronological_splitter_embargo() -> None:
    dates = pd.Series([f"2025-01-{i:02d}" for i in range(1, 31)])
    splits, info = assign_chronological_splits(dates, train_frac=0.6, val_frac=0.2, embargo_valid_days=2)
    assert (splits == "embargo").sum() == 4
    assert info["embargo_valid_days"] == 2


def test_features_no_future_leakage_on_real_schema() -> None:
    obs = pd.DataFrame([
        {
            "song_id": "s1", "date_standardized": "2025-01-01", "position": 10,
            "duration_ms": 180000, "album_type": "single", "total_tracks": 1, "is_explicit": False,
        },
        {
            "song_id": "s1", "date_standardized": "2025-01-02", "position": 12,
            "duration_ms": 180000, "album_type": "single", "total_tracks": 1, "is_explicit": False,
        },
    ])
    churn = pd.DataFrame([
        {"date": "2025-01-01", "entries_count": 2.0, "exits_count": 2.0, "jaccard_similarity": 0.9, "rolling_7d_replacement_ratio": 0.04},
        {"date": "2025-01-02", "entries_count": 1.0, "exits_count": 1.0, "jaccard_similarity": 0.95, "rolling_7d_replacement_ratio": 0.03},
    ])
    lc = pd.DataFrame([
        {"song_id": "s1", "date_standardized": "2025-01-01", "lifecycle_stage": "New Entry"},
        {"song_id": "s1", "date_standardized": "2025-01-02", "lifecycle_stage": "Decline"},
    ])
    feat = build_exit_risk_features(obs, churn, lc)
    assert list(feat.columns) == ["song_id", "date_standardized"] + FEATURE_COLUMNS
    assert audit_feature_leakage(feat)["leakage_check_passed"] is True
