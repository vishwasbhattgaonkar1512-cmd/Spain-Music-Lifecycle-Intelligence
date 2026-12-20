"""Phase 04 predictive intelligence orchestrator, artifact saver, and figure generator."""

from __future__ import annotations

import json
import logging
import pickle
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.calibration import calibration_curve
from sklearn.metrics import precision_recall_curve, roc_curve

from src.features.exit_risk_features import FEATURE_COLUMNS, build_exit_risk_features
from src.models.train_exit_risk import train_and_evaluate_horizon
from src.targets.exit_target_builder import build_exit_targets
from src.validation.leakage_checker import audit_feature_leakage
from src.validation.temporal_splitter import assign_chronological_splits

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def _generate_figures(
    fig_dir: Path,
    res_h7: dict[str, Any],
    model_comp: pd.DataFrame,
) -> None:
    fig_dir.mkdir(parents=True, exist_ok=True)
    hp = res_h7["holdout_predictions"]
    y_true = hp["y_true"].to_numpy()
    y_prob = hp["y_prob_calibrated"].to_numpy()

    # 1. ROC Curve (H=7 Holdout)
    fpr, tpr, _ = roc_curve(y_true, y_prob)
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.plot(fpr, tpr, label=f"{res_h7['best_model_name']} (AUC={res_h7['test_metrics_calibrated']['roc_auc']:.3f})")
    ax.plot([0, 1], [0, 1], "k--", alpha=0.5)
    ax.set_title("Holdout ROC Curve (H=7 Valid Days)")
    ax.set_xlabel("False Positive Rate")
    ax.set_ylabel("True Positive Rate")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(fig_dir / "01_holdout_roc_h7.png", dpi=150)
    plt.close(fig)

    # 2. PR Curve (H=7 Holdout)
    prec, rec, _ = precision_recall_curve(y_true, y_prob)
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.plot(rec, prec, label=f"PR-AUC={res_h7['test_metrics_calibrated']['pr_auc']:.3f}")
    ax.axhline(y_true.mean(), color="k", linestyle="--", alpha=0.5, label=f"Prevalence={y_true.mean():.3f}")
    ax.set_title("Holdout Precision-Recall Curve (H=7 Valid Days)")
    ax.set_xlabel("Recall")
    ax.set_ylabel("Precision")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(fig_dir / "02_holdout_pr_h7.png", dpi=150)
    plt.close(fig)

    # 3. Calibration Curve (H=7 Holdout)
    prob_true, prob_pred = calibration_curve(y_true, y_prob, n_bins=8, strategy="quantile")
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.plot(prob_pred, prob_true, "s-", label="Calibrated Model")
    ax.plot([0, 1], [0, 1], "k--", alpha=0.5, label="Perfect Calibration")
    ax.set_title("Holdout Calibration Curve (H=7 Valid Days)")
    ax.set_xlabel("Mean Predicted Probability")
    ax.set_ylabel("Observed Exit Frequency")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(fig_dir / "03_calibration_h7.png", dpi=150)
    plt.close(fig)

    # 4. Feature Importance (Top 12, H=7)
    imp = res_h7["feature_importance"].head(12).iloc[::-1]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.barh(imp["feature"], imp["importance_mean"], xerr=imp["importance_std"], color="#1f77b4")
    ax.set_title(f"Top 12 Permutation Feature Importances ({res_h7['best_model_name']}, H=7)")
    ax.set_xlabel("Mean Decrease in PR-AUC")
    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    fig.savefig(fig_dir / "04_feature_importance_h7.png", dpi=150)
    plt.close(fig)


def run_phase_04(
    processed_dir: str | Path = "data/processed",
    reports_dir: str | Path = "reports",
    models_dir: str | Path = "models/phase_04",
) -> dict[str, Any]:
    p_dir = Path(processed_dir)
    r_dir = Path(reports_dir)
    m_dir = Path(models_dir)
    for d in (p_dir, r_dir, m_dir):
        d.mkdir(parents=True, exist_ok=True)

    chart_obs = pd.read_csv(p_dir / "chart_observations.csv")
    daily_churn = pd.read_csv(p_dir / "daily_churn_metrics.csv")
    lifecycle_df = pd.read_csv(p_dir / "song_date_lifecycle.csv")

    # 1. Targets & Features
    targets_df, target_summary = build_exit_targets(chart_obs, horizons=(1, 3, 7))
    features_df = build_exit_risk_features(chart_obs, daily_churn, lifecycle_df)
    leakage_audit = audit_feature_leakage(features_df)
    if not leakage_audit["leakage_check_passed"]:
        raise RuntimeError(f"Leakage check failed: {leakage_audit}")

    # 2. Chronological split with 7-day embargo
    merged = features_df.merge(targets_df, on=["song_id", "date_standardized"], how="inner")
    merged["split"], split_info = assign_chronological_splits(merged["date_standardized"], embargo_valid_days=7)

    targets_df.to_csv(p_dir / "exit_targets_by_horizon.csv", index=False)
    features_df.to_csv(p_dir / "exit_risk_feature_dataset.csv", index=False)
    merged[["song_id", "date_standardized", "split"]].to_csv(p_dir / "temporal_fold_assignments.csv", index=False)

    # 3. Train & evaluate across H=1, 3, 7
    all_val_comp: list[pd.DataFrame] = []
    horizon_summaries: dict[str, Any] = {}
    res_by_h: dict[str, Any] = {}

    for h in (1, 3, 7):
        t_col = f"exit_within_{h}_valid_day" + ("s" if h > 1 else "")
        res = train_and_evaluate_horizon(merged, FEATURE_COLUMNS, t_col)
        res_by_h[t_col] = res
        vc = res["val_comparison"].copy()
        vc["target"] = t_col
        all_val_comp.append(vc)
        horizon_summaries[t_col] = {
            "best_model": res["best_model_name"],
            "test_metrics_raw": res["test_metrics_raw"],
            "test_metrics_calibrated": res["test_metrics_calibrated"],
        }

    model_comp_df = pd.concat(all_val_comp, ignore_index=True)
    model_comp_df.to_csv(p_dir / "model_comparison.csv", index=False)

    res_h7 = res_by_h["exit_within_7_valid_days"]
    res_h7["feature_importance"].to_csv(p_dir / "feature_importance.csv", index=False)
    hp = res_h7["holdout_predictions"].copy()
    hp["risk_tier"] = pd.cut(
        hp["y_prob_calibrated"],
        bins=[-0.01, 0.15, 0.35, 1.01],
        labels=["Low Risk", "Moderate Risk", "High Risk"],
    )
    hp.to_csv(p_dir / "final_holdout_predictions.csv", index=False)

    with (m_dir / "best_model_h7.pkl").open("wb") as f:
        pickle.dump(res_h7["calibrated_model"], f)

    _generate_figures(r_dir / "figures" / "phase_04", res_h7, model_comp_df)

    summary = {
        "target_summary": target_summary,
        "leakage_audit": leakage_audit,
        "split_info": split_info,
        "horizon_summaries": horizon_summaries,
        "top_features_h7": res_h7["feature_importance"].head(5).to_dict(orient="records"),
    }
    with (r_dir / "phase_04_summary.json").open("w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    logger.info("Phase 04 pipeline completed successfully.")
    return summary


if __name__ == "__main__":
    run_phase_04()
