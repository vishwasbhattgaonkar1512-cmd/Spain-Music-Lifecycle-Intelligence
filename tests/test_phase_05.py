"""Automated tests for Phase 05 data service and application artifacts."""

from __future__ import annotations

import pytest

from app.services.data_service import has_csv, load_csv, load_h7_model, load_json_report


def test_data_service_loads_core_datasets() -> None:
    obs = load_csv("chart_observations.csv")
    assert len(obs) == 27700
    preds = load_csv("final_holdout_predictions.csv")
    assert "y_prob_calibrated" in preds.columns


def test_data_service_missing_file_raises() -> None:
    with pytest.raises(FileNotFoundError):
        load_csv("non_existent_file.csv")


def test_model_and_reports_load() -> None:
    model = load_h7_model()
    assert hasattr(model, "predict_proba")
    p4 = load_json_report("phase_04_summary.json")
    assert p4["leakage_audit"]["leakage_check_passed"] is True


def test_has_csv_available_and_missing() -> None:
    assert has_csv("song_master.csv") is True
    assert has_csv("non_existent_file.csv") is False
