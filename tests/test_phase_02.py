"""Automated test suite for Phase 02 data engineering & validation."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from src.data.loader import DataLoadError, load_raw_dataset, validate_required_columns
from src.preprocessing.identity_resolution import normalize_text, resolve_song_identities
from src.preprocessing.pipeline import run_pipeline
from src.validation.chart_validator import validate_chart_integrity
from src.validation.date_validator import (
    classify_transition_across_gap,
    parse_and_validate_dates,
)
from src.validation.metadata_validator import validate_metadata
from src.validation.snapshot_audit import apply_snapshot_policy, audit_double_snapshot


def _make_sample_df(rows: list[dict]) -> pd.DataFrame:
    base = {
        "date": "18-05-2024",
        "position": 1,
        "song": "Test Song",
        "artist": "Test Artist",
        "popularity": 80,
        "duration_ms": 180000,
        "album_type": "single",
        "total_tracks": 1,
        "is_explicit": False,
        "album_cover_url": "https://example.com/a.jpg",
    }
    data = [{**base, **r} for r in rows]
    df = pd.DataFrame(data)
    df["_raw_row_id"] = range(len(df))
    return df


def test_loader_file_not_found(tmp_path: Path) -> None:
    with pytest.raises(DataLoadError):
        load_raw_dataset(tmp_path / "missing.csv")


def test_loader_missing_columns() -> None:
    df = pd.DataFrame({"date": ["18-05-2024"], "position": [1]})
    with pytest.raises(DataLoadError):
        validate_required_columns(df)


def test_date_parsing_and_missing_gap_policy() -> None:
    df = _make_sample_df([
        {"date": "01-03-2025", "position": 1},
        {"date": "03-03-2025", "position": 1},
        {"date": "04-03-2025", "position": 1},
    ])
    res = parse_and_validate_dates(df, expected_daily_rows=1)
    assert res.summary["missing_dates"] == ["2025-03-02"]
    assert classify_transition_across_gap("2025-03-03", "2025-03-04", res.observation_calendar) == "consecutive"
    assert classify_transition_across_gap("2025-03-01", "2025-03-03", res.observation_calendar) == "uncertain_gap"
    assert classify_transition_across_gap(None, "2025-03-01", res.observation_calendar) == "boundary_censored"


def test_snapshot_audit_and_policy() -> None:
    rows_a = [{"date": "01-03-2025", "position": i, "song": f"S{i}", "artist": "A"} for i in range(1, 51)]
    rows_b = [{"date": "01-03-2025", "position": i, "song": f"S{i}", "artist": "B"} for i in range(1, 51)]
    df = _make_sample_df(rows_a + rows_b)
    df["date_parsed"] = pd.to_datetime(df["date"], format="%d-%m-%Y")
    audit = audit_double_snapshot(df, target_date="2025-03-01")
    assert audit.total_rows == 100
    assert audit.summary["materially_different"] is True

    kept_q, rej_q = apply_snapshot_policy(df, target_date="2025-03-01", treatment="quarantine")
    assert len(kept_q) == 0 and len(rej_q) == 100

    kept_f, rej_f = apply_snapshot_policy(df, target_date="2025-03-01", treatment="keep_first")
    assert len(kept_f) == 50 and len(rej_f) == 50


def test_identity_resolution_normalization() -> None:
    assert normalize_text("  Supernova  ") == "supernova"
    df = _make_sample_df([
        {"song": "Supernova", "artist": "Saiko"},
        {"song": "  supernova ", "artist": "SAIKO"},
    ])
    out, mapping, summary = resolve_song_identities(df)
    assert summary["provisional_song_ids"] == 1
    assert mapping.loc[0, "review_status"] == "needs_review"


def test_chart_integrity_detects_duplicates() -> None:
    df = _make_sample_df([
        {"date": "18-05-2024", "position": 1, "song_id": "a||b"},
        {"date": "18-05-2024", "position": 1, "song_id": "a||b"},
    ])
    df["date_parsed"] = pd.to_datetime(df["date"], format="%d-%m-%Y")
    audit, summary = validate_chart_integrity(df, expected_daily_rows=2, pos_min=1, pos_max=2)
    assert summary["passed_all_rules"] is False
    assert "RULE_C_POSITION_UNIQUENESS" in audit["rule_id"].values


def test_metadata_validation_flags() -> None:
    df = _make_sample_df([
        {"popularity": 0, "duration_ms": 30000, "album_type": "single", "total_tracks": 3},
    ])
    flagged, pop0, summary = validate_metadata(df)
    assert summary["popularity_zero_count"] == 1
    assert summary["duration_outlier_count"] == 1
    assert summary["single_multitrack_count"] == 1
    assert len(pop0) == 1


def test_pipeline_deterministic(tmp_path: Path) -> None:
    m1 = run_pipeline("config/data_quality.yaml")
    p1 = Path("data/processed/chart_observations.csv").read_bytes()
    m2 = run_pipeline("config/data_quality.yaml")
    p2 = Path("data/processed/chart_observations.csv").read_bytes()
    assert m1["output_row_counts"] == m2["output_row_counts"]
    assert p1 == p2
