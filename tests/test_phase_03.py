"""Automated test suite for Phase 03 analytical engines."""

from __future__ import annotations

import pandas as pd

from src.churn.churn_engine import compute_churn_metrics
from src.lifecycle.lifecycle_engine import classify_song_date_lifecycle
from src.lifecycle.reentry_analysis import analyze_reentries
from src.lifecycle.spell_engine import build_song_spells
from src.survival.survival_analysis import compute_kaplan_meier


def _obs(rows: list[tuple[str, int, str]]) -> pd.DataFrame:
    return pd.DataFrame(
        [{"date_standardized": d, "position": p, "song_id": s} for d, p, s in rows]
    )


def _cal(dates: list[tuple[str, bool]]) -> pd.DataFrame:
    return pd.DataFrame(
        [{"date": d, "is_eligible_for_primary_analysis": ok} for d, ok in dates]
    )


def test_churn_gap_awareness() -> None:
    obs = _obs([
        ("2025-02-28", 1, "s1"),
        ("2025-03-02", 1, "s2"),
    ])
    cal = _cal([
        ("2025-02-28", True),
        ("2025-03-01", False),
        ("2025-03-02", True),
    ])
    out = compute_churn_metrics(obs, cal)
    assert out.daily.loc[1, "transition_status"] == "uncertain_gap"
    assert pd.isna(out.daily.loc[1, "exits_count"])


def test_spell_and_reentry_boundary_rules() -> None:
    obs = _obs([
        ("2025-01-01", 1, "s1"),
        ("2025-01-02", 2, "s1"),
        # 2025-01-03 is valid & absent -> confirmed exit
        ("2025-01-04", 3, "s1"),
        # 2025-01-05 is missing -> uncertain boundary
    ])
    cal = _cal([
        ("2025-01-01", True),
        ("2025-01-02", True),
        ("2025-01-03", True),
        ("2025-01-04", True),
        ("2025-01-05", False),
    ])
    spells, _ = build_song_spells(obs, cal)
    assert len(spells) == 2
    assert bool(spells.loc[0, "confirmed_exit"]) is True
    assert bool(spells.loc[1, "right_censored"]) is True

    re_df, re_sum = analyze_reentries(spells)
    assert re_sum["confirmed_reentry_events"] == 1


def test_lifecycle_no_future_leakage() -> None:
    obs_short = _obs([
        ("2025-01-01", 20, "s1"),
        ("2025-01-02", 15, "s1"),
        ("2025-01-03", 10, "s1"),
    ])
    obs_long = _obs([
        ("2025-01-01", 20, "s1"),
        ("2025-01-02", 15, "s1"),
        ("2025-01-03", 10, "s1"),
        ("2025-01-04", 50, "s1"),
    ])
    cal = _cal([(f"2025-01-0{i}", True) for i in range(1, 5)])
    sp_s, _ = build_song_spells(obs_short, cal)
    sp_l, _ = build_song_spells(obs_long, cal)
    lc_s, _, _ = classify_song_date_lifecycle(obs_short, sp_s)
    lc_l, _, _ = classify_song_date_lifecycle(obs_long, sp_l)
    assert lc_s["lifecycle_stage"].tolist() == lc_l["lifecycle_stage"].iloc[:3].tolist()


def test_kaplan_meier_basic() -> None:
    km, summary = compute_kaplan_meier([1, 2, 3, 4], [1, 0, 1, 0])
    assert summary["n_subjects"] == 4
    assert summary["n_events"] == 2
    assert 0.0 <= km["survival_prob"].iloc[-1] <= 1.0
