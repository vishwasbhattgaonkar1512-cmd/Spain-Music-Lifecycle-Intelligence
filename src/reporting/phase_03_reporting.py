"""Phase 03 analytical orchestrator and figure generator."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from src.churn.churn_engine import compute_churn_metrics
from src.lifecycle.archetype_analysis import assign_descriptive_archetypes
from src.lifecycle.lifecycle_engine import classify_song_date_lifecycle, run_lifecycle_sensitivity
from src.lifecycle.reentry_analysis import analyze_reentries
from src.lifecycle.spell_engine import build_song_spells
from src.statistics.content_maturity import build_content_maturity_features
from src.statistics.hypothesis_testing import run_hypothesis_tests
from src.survival.survival_analysis import (
    compute_kaplan_meier,
    logrank_test_two_groups,
    prepare_survival_dataset,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def _generate_figures(
    fig_dir: Path,
    churn_daily: pd.DataFrame,
    churn_monthly: pd.DataFrame,
    spells_df: pd.DataFrame,
    lifecycle_summary: pd.DataFrame,
    km_all: pd.DataFrame,
    km_album: pd.DataFrame,
    km_single: pd.DataFrame,
) -> None:
    """Generate publication-quality static figures for Phase 03."""
    fig_dir.mkdir(parents=True, exist_ok=True)
    conf = churn_daily[churn_daily["transition_status"] == "confirmed_continuous"]

    # 1. Daily Jaccard Similarity
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(pd.to_datetime(conf["date"]), conf["jaccard_similarity"], linewidth=1.0, color="#1f77b4")
    ax.set_title("Daily Spain Top 50 Jaccard Similarity (Confirmed Transitions)")
    ax.set_xlabel("Date")
    ax.set_ylabel("Jaccard Similarity")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(fig_dir / "01_daily_jaccard_similarity.png", dpi=150)
    plt.close(fig)

    # 2. Monthly Turnover
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.bar(churn_monthly["month"], churn_monthly["total_entries"], alpha=0.8, label="Entries")
    ax.set_title("Monthly Confirmed Chart Entries (Spain Top 50)")
    ax.set_xlabel("Month")
    ax.set_ylabel("Total Entries")
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(fig_dir / "02_monthly_entries.png", dpi=150)
    plt.close(fig)

    # 3. Spell Duration Distribution
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.hist(spells_df["observed_days"], bins=30, color="#2ca02c", edgecolor="white")
    ax.set_title("Song-Spell Observed Duration Distribution")
    ax.set_xlabel("Observed Days in Spell")
    ax.set_ylabel("Number of Spells")
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(fig_dir / "03_spell_duration_distribution.png", dpi=150)
    plt.close(fig)

    # 4. Lifecycle Stage Composition
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.barh(lifecycle_summary["lifecycle_stage"], lifecycle_summary["share_pct"], color="#ff7f0e")
    ax.set_title("Song-Date Lifecycle Stage Composition (%)")
    ax.set_xlabel("Share of Song-Date Observations (%)")
    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    fig.savefig(fig_dir / "04_lifecycle_stage_composition.png", dpi=150)
    plt.close(fig)

    # 5. Kaplan-Meier Survival Curve (Overall + Album vs Single)
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.step(km_all["time_days"], km_all["survival_prob"], where="post", label="All (Non-Left-Censored)", color="black")
    ax.fill_between(km_all["time_days"], km_all["ci_lower_95"], km_all["ci_upper_95"], step="post", alpha=0.15, color="black")
    ax.step(km_album["time_days"], km_album["survival_prob"], where="post", label="Album", linestyle="--")
    ax.step(km_single["time_days"], km_single["survival_prob"], where="post", label="Single", linestyle=":")
    ax.set_title("Kaplan-Meier First-Spell Survival Curve")
    ax.set_xlabel("Observed Days on Chart")
    ax.set_ylabel("Survival Probability")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(fig_dir / "05_kaplan_meier_survival.png", dpi=150)
    plt.close(fig)


def run_phase_03(
    processed_dir: str | Path = "data/processed",
    reports_dir: str | Path = "reports",
) -> dict[str, Any]:
    """Execute all Phase 03 analytical modules and export datasets and figures."""
    p_dir = Path(processed_dir)
    r_dir = Path(reports_dir)
    r_dir.mkdir(parents=True, exist_ok=True)

    chart_obs = pd.read_csv(p_dir / "chart_observations.csv")
    song_master = pd.read_csv(p_dir / "song_master.csv")
    obs_calendar = pd.read_csv(p_dir / "observation_calendar.csv")

    # 1. Churn
    churn_out = compute_churn_metrics(chart_obs, obs_calendar)
    churn_out.daily.to_csv(p_dir / "daily_churn_metrics.csv", index=False)
    churn_out.monthly.to_csv(p_dir / "monthly_churn_metrics.csv", index=False)
    churn_out.quarterly.to_csv(p_dir / "quarterly_churn_metrics.csv", index=False)
    churn_out.rank_movements.to_csv(p_dir / "song_rank_movements.csv", index=False)

    # 2. Spells & Re-entry
    spells_df, spell_summary = build_song_spells(chart_obs, obs_calendar)
    spells_df.to_csv(p_dir / "song_spells.csv", index=False)

    reentry_df, reentry_summary = analyze_reentries(spells_df)
    reentry_df.to_csv(p_dir / "song_reentry_metrics.csv", index=False)

    # 3. Lifecycle & Sensitivity & Archetypes
    lc_df, lc_sum_df, lc_meta = classify_song_date_lifecycle(chart_obs, spells_df)
    lc_df.to_csv(p_dir / "song_date_lifecycle.csv", index=False)
    lc_sum_df.to_csv(p_dir / "song_lifecycle_summary.csv", index=False)
    sens_df = run_lifecycle_sensitivity(chart_obs, spells_df)
    sens_df.to_csv(p_dir / "lifecycle_sensitivity_summary.csv", index=False)

    _, arch_summary = assign_descriptive_archetypes(song_master, spells_df)
    arch_summary.to_csv(p_dir / "lifecycle_archetypes_summary.csv", index=False)

    # 4. Content Maturity & Hypothesis Testing
    content_df = build_content_maturity_features(song_master, spells_df)
    content_df.to_csv(p_dir / "content_maturity_features.csv", index=False)

    hyp_df = run_hypothesis_tests(content_df, reentry_df)
    hyp_df.to_csv(p_dir / "statistical_test_results.csv", index=False)

    # 5. Survival Analysis
    surv_df = prepare_survival_dataset(spells_df, song_master)
    surv_df.to_csv(p_dir / "survival_analysis_dataset.csv", index=False)

    km_all, km_all_sum = compute_kaplan_meier(surv_df["duration_days"], surv_df["event_observed"], "all")
    km_alb, km_alb_sum = compute_kaplan_meier(
        surv_df.loc[surv_df["album_type"] == "album", "duration_days"],
        surv_df.loc[surv_df["album_type"] == "album", "event_observed"],
        "album",
    )
    km_sng, km_sng_sum = compute_kaplan_meier(
        surv_df.loc[surv_df["album_type"] == "single", "duration_days"],
        surv_df.loc[surv_df["album_type"] == "single", "event_observed"],
        "single",
    )
    km_all.to_csv(p_dir / "kaplan_meier_estimates.csv", index=False)
    lr_album = logrank_test_two_groups(
        surv_df["duration_days"], surv_df["event_observed"], surv_df["album_type"], "album", "single"
    )

    # 6. Figures
    _generate_figures(
        r_dir / "figures" / "phase_03",
        churn_out.daily,
        churn_out.monthly,
        spells_df,
        lc_sum_df,
        km_all,
        km_alb,
        km_sng,
    )

    summary = {
        "churn": churn_out.summary,
        "spells": spell_summary,
        "reentry": reentry_summary,
        "lifecycle": lc_meta,
        "survival": {
            "all": km_all_sum,
            "album": km_alb_sum,
            "single": km_sng_sum,
            "logrank_album_vs_single": lr_album,
        },
        "hypothesis_tests": hyp_df.to_dict(orient="records"),
        "archetypes": arch_summary.to_dict(orient="records"),
    }
    with (r_dir / "phase_03_summary.json").open("w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    logger.info("Phase 03 analytical pipeline completed successfully.")
    return summary


if __name__ == "__main__":
    run_phase_03()
