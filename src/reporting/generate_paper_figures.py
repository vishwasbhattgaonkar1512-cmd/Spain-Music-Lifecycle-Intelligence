"""Generate 16 publication-quality 300 DPI figures for the SMLI research paper."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.calibration import calibration_curve
from sklearn.metrics import precision_recall_curve

from src.survival.survival_analysis import compute_kaplan_meier

OUT_DIR = Path("reports/research_paper/figures")
P_DIR = Path("data/processed")


def _save(fig: plt.Figure, name: str) -> None:
    fig.tight_layout()
    fig.savefig(OUT_DIR / name, dpi=300, bbox_inches="tight")
    plt.close(fig)


def _draw_flow(name: str, title: str, boxes: list[str]) -> None:
    fig, ax = plt.subplots(figsize=(12, 2.8))
    ax.set_xlim(0, len(boxes) * 2.2)
    ax.set_ylim(0, 2.2)
    ax.axis("off")
    for i, label in enumerate(boxes):
        x = i * 2.2 + 0.1
        rect = patches.FancyBboxPatch((x, 0.5), 1.8, 1.1, boxstyle="round,pad=0.06", facecolor="#f0f4f8", edgecolor="#1f4e79", lw=1.4)
        ax.add_patch(rect)
        ax.text(x + 0.9, 1.05, label, ha="center", va="center", fontsize=8, fontweight="bold", color="#102a43")
        if i < len(boxes) - 1:
            ax.annotate("", xy=(x + 2.1, 1.05), xytext=(x + 1.9, 1.05), arrowprops=dict(arrowstyle="->", color="#1f4e79", lw=1.4))
    ax.set_title(title, fontsize=11, fontweight="bold", pad=8)
    _save(fig, name)


def generate_all() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 9, "axes.titlesize": 11, "axes.labelsize": 9})

    # Fig 1: Methodology
    _draw_flow("figure_01_methodology.png", "Figure 1: SMLI Research Methodology Workflow", [
        "Raw Chart\n(27,800)", "Quality Audit\n& Quarantine", "Identity\nResolution", "Canonical\n(27,700)",
        "Churn &\nLifecycle", "Survival &\nStats", "Exit-Risk\nModel (H7)", "Streamlit\nDashboard"
    ])

    # Fig 2: Temporal Coverage
    cal = pd.read_csv(P_DIR / "observation_calendar.csv")
    cal["dt"] = pd.to_datetime(cal["date"])
    fig, ax = plt.subplots(figsize=(10, 3))
    ax.plot(cal["dt"], cal["observed_row_count"], lw=0.9, color="#1f77b4", label="Observed Rows")
    miss = cal[cal["is_missing"]]
    ax.scatter(miss["dt"], miss["observed_row_count"], color="red", zorder=5, label="Missing Dates (4)")
    q = cal[cal["status_reason"] == "quarantined_double_snapshot"]
    ax.scatter(q["dt"], q["observed_row_count"], color="orange", zorder=5, label="Quarantined (2025-03-01, 100)")
    ax.set_title("Figure 2: Dataset Temporal Coverage (2024-05-18 to 2025-11-27)")
    ax.set_xlabel("Date")
    ax.set_ylabel("Daily Row Count")
    ax.legend()
    ax.grid(alpha=0.3)
    _save(fig, "figure_02_temporal_coverage.png")

    # Fig 3: Jaccard Similarity
    churn = pd.read_csv(P_DIR / "daily_churn_metrics.csv")
    conf = churn[churn["transition_status"] == "confirmed_continuous"].copy()
    conf["dt"] = pd.to_datetime(conf["date"])
    fig, ax = plt.subplots(figsize=(10, 3.5))
    ax.plot(conf["dt"], conf["jaccard_similarity"], lw=0.9, color="#1f77b4", label="Daily Jaccard Similarity")
    ax.axhline(conf["jaccard_similarity"].mean(), color="red", ls="--", lw=1, label=f"Mean ({conf['jaccard_similarity'].mean():.4f})")
    ax.set_title("Figure 3: Playlist Stability Over Time (Confirmed Transitions, n=548)")
    ax.set_xlabel("Date")
    ax.set_ylabel("Jaccard Similarity")
    ax.legend()
    ax.grid(alpha=0.3)
    _save(fig, "figure_03_playlist_stability.png")

    # Fig 4: Daily Entries & Exits
    fig, ax = plt.subplots(figsize=(10, 3.5))
    ax.plot(conf["dt"], conf["entries_count"], lw=0.8, alpha=0.8, label="Daily Entries")
    ax.set_title("Figure 4: Daily Confirmed Playlist Entries (Mean = 1.72/day)")
    ax.set_xlabel("Date")
    ax.set_ylabel("Song Count")
    ax.legend()
    ax.grid(alpha=0.3)
    _save(fig, "figure_04_daily_rotation.png")

    # Fig 5: Replacement Ratio Distribution
    fig, ax = plt.subplots(figsize=(7, 3.8))
    ax.hist(conf["replacement_ratio"].dropna(), bins=20, color="#2ca02c", edgecolor="white")
    ax.axvline(conf["replacement_ratio"].mean(), color="red", ls="--", label=f"Mean = {conf['replacement_ratio'].mean():.4f}")
    ax.set_title("Figure 5: Daily Replacement Ratio Distribution")
    ax.set_xlabel("Replacement Ratio (Entries / Chart Size)")
    ax.set_ylabel("Frequency (Days)")
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    _save(fig, "figure_05_replacement_ratio.png")

    # Fig 6: Lifecycle Distribution
    lc_sum = pd.read_csv(P_DIR / "song_lifecycle_summary.csv")
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.barh(lc_sum["lifecycle_stage"], lc_sum["song_date_count"], color="#ff7f0e")
    ax.set_title("Figure 6: Song-Date Lifecycle Stage Distribution (N=27,700)")
    ax.set_xlabel("Song-Date Observations")
    ax.grid(axis="x", alpha=0.3)
    _save(fig, "figure_06_lifecycle_distribution.png")

    # Fig 7: Lifecycle Composition Over Time
    lc = pd.read_csv(P_DIR / "song_date_lifecycle.csv")
    lc["month"] = lc["date_standardized"].str.slice(0, 7)
    piv = lc.groupby(["month", "lifecycle_stage"]).size().unstack(fill_value=0)
    fig, ax = plt.subplots(figsize=(10, 4))
    piv.plot(kind="bar", stacked=True, ax=ax, width=0.8)
    ax.set_title("Figure 7: Monthly Lifecycle-Stage Composition")
    ax.set_xlabel("Month")
    ax.set_ylabel("Song-Date Observations")
    ax.legend(bbox_to_anchor=(1.01, 1), loc="upper left", fontsize=7)
    _save(fig, "figure_07_lifecycle_over_time.png")

    # Fig 8: Spell Duration Distribution
    spells = pd.read_csv(P_DIR / "song_spells.csv")
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.hist(spells["observed_days"], bins=30, color="#9467bd", edgecolor="white")
    ax.axvline(spells["observed_days"].median(), color="red", ls="--", label=f"Median = {spells['observed_days'].median():.1f}d")
    ax.set_title("Figure 8: Song Appearance Spell Duration Distribution (n=1,243)")
    ax.set_xlabel("Observed Days in Spell")
    ax.set_ylabel("Number of Spells")
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    _save(fig, "figure_08_spell_duration.png")

    # Fig 9: Re-entry Gap Distribution
    re = pd.read_csv(P_DIR / "song_reentry_metrics.csv")
    re_c = re[re["reentry_type"] == "confirmed_reentry"]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.hist(re_c["gap_days"], bins=25, color="#17becf", edgecolor="white")
    ax.axvline(re_c["gap_days"].median(), color="red", ls="--", label=f"Median Gap = {re_c['gap_days'].median():.1f}d")
    ax.set_title("Figure 9: Confirmed Re-entry Gap Duration (n=386 events)")
    ax.set_xlabel("Days Absent Before Re-entry")
    ax.set_ylabel("Frequency")
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    _save(fig, "figure_09_reentry_gaps.png")

    # Fig 10: Kaplan-Meier Survival Curves
    surv = pd.read_csv(P_DIR / "survival_analysis_dataset.csv")
    km_all, _ = compute_kaplan_meier(surv["duration_days"], surv["event_observed"], "All")
    km_alb, _ = compute_kaplan_meier(surv.loc[surv["album_type"] == "album", "duration_days"], surv.loc[surv["album_type"] == "album", "event_observed"], "Album")
    km_sng, _ = compute_kaplan_meier(surv.loc[surv["album_type"] == "single", "duration_days"], surv.loc[surv["album_type"] == "single", "event_observed"], "Single")
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.step(km_all["time_days"], km_all["survival_prob"], where="post", color="black", label="All (n=525, median=7d)")
    ax.fill_between(km_all["time_days"], km_all["ci_lower_95"], km_all["ci_upper_95"], step="post", alpha=0.15, color="black")
    ax.step(km_alb["time_days"], km_alb["survival_prob"], where="post", ls="--", label="Album (n=271, median=6d)")
    ax.step(km_sng["time_days"], km_sng["survival_prob"], where="post", ls=":", label="Single (n=254, median=13d)")
    ax.set_title("Figure 10: Kaplan-Meier First-Spell Survival Curves")
    ax.set_xlabel("Observed Chart Days")
    ax.set_ylabel("Survival Probability S(t)")
    ax.legend()
    ax.grid(alpha=0.3)
    _save(fig, "figure_10_kaplan_meier.png")

    # Fig 11: Archetype Distribution
    arch = pd.read_csv(P_DIR / "lifecycle_archetypes_summary.csv")
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.barh(arch["archetype"], arch["song_count"], color="#8c564b")
    ax.set_title("Figure 11: Song Behaviour Archetype Distribution")
    ax.set_xlabel("Number of Songs")
    ax.grid(axis="x", alpha=0.3)
    _save(fig, "figure_11_archetypes.png")

    # Fig 12: Predictive Performance Comparison
    with open("reports/phase_04_summary.json", "r", encoding="utf-8") as f:
        p4 = json.load(f)
    horizons = ["1d", "3d", "7d"]
    keys = ["exit_within_1_valid_day", "exit_within_3_valid_days", "exit_within_7_valid_days"]
    rocs = [p4["horizon_summaries"][k]["test_metrics_calibrated"]["roc_auc"] for k in keys]
    prs = [p4["horizon_summaries"][k]["test_metrics_calibrated"]["pr_auc"] for k in keys]
    x = np.arange(len(horizons))
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(x - 0.18, rocs, width=0.35, label="ROC-AUC")
    ax.bar(x + 0.18, prs, width=0.35, label="PR-AUC")
    ax.set_xticks(x)
    ax.set_xticklabels(horizons)
    ax.set_ylim(0, 1.05)
    ax.set_title("Figure 12: Holdout ROC-AUC vs PR-AUC by Horizon")
    ax.set_xlabel("Prediction Horizon (Valid Days)")
    ax.set_ylabel("Score")
    ax.legend()
    ax.grid(axis="y", alpha=0.3)
    _save(fig, "figure_12_predictive_comparison.png")

    # Fig 13 & 14: PR Curve & Calibration Curve (H7 Holdout)
    hp = pd.read_csv(P_DIR / "final_holdout_predictions.csv")
    y_t, y_p = hp["y_true"].to_numpy(), hp["y_prob_calibrated"].to_numpy()
    prec, rec, _ = precision_recall_curve(y_t, y_p)
    fig, ax = plt.subplots(figsize=(6, 4.5))
    ax.plot(rec, prec, label=f"PR-AUC = {p4['horizon_summaries']['exit_within_7_valid_days']['test_metrics_calibrated']['pr_auc']:.4f}")
    ax.axhline(y_t.mean(), color="k", ls="--", label=f"Prevalence = {y_t.mean():.4f}")
    ax.set_title("Figure 13: Holdout Precision-Recall Curve (H=7)")
    ax.set_xlabel("Recall")
    ax.set_ylabel("Precision")
    ax.legend()
    ax.grid(alpha=0.3)
    _save(fig, "figure_13_pr_curve_h7.png")

    prob_true, prob_pred = calibration_curve(y_t, y_p, n_bins=8, strategy="quantile")
    fig, ax = plt.subplots(figsize=(6, 4.5))
    ax.plot(prob_pred, prob_true, "s-", label="Calibrated RF")
    ax.plot([0, 1], [0, 1], "k--", label="Perfect Calibration")
    ax.set_title("Figure 14: Holdout Calibration Curve (H=7, Brier=0.0930)")
    ax.set_xlabel("Mean Predicted Probability")
    ax.set_ylabel("Observed Exit Frequency")
    ax.legend()
    ax.grid(alpha=0.3)
    _save(fig, "figure_14_calibration_h7.png")

    # Fig 15: Permutation Feature Importance
    imp = pd.read_csv(P_DIR / "feature_importance.csv").head(5).iloc[::-1]
    fig, ax = plt.subplots(figsize=(7, 3.8))
    ax.barh(imp["feature"], imp["importance_mean"], xerr=imp["importance_std"], color="#1f77b4")
    ax.set_title("Figure 15: Top 5 Permutation Feature Importances (H=7, PR-AUC)")
    ax.set_xlabel("Mean Decrease in PR-AUC")
    ax.grid(axis="x", alpha=0.3)
    _save(fig, "figure_15_feature_importance.png")

    # Fig 16: Dashboard Architecture
    _draw_flow("figure_16_dashboard_architecture.png", "Figure 16: SMLI Streamlit Application Architecture", [
        "Processed CSVs\n& JSONs", "Model Artifact\n(best_model_h7)", "Data Service\n(@st.cache)", "10 Streamlit\nPages", "CSV Exports\n& Decisions"
    ])
    print("Generated all 16 figures.")


if __name__ == "__main__":
    generate_all()
