"""Exit-risk model training, chronological evaluation, calibration, and importance."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.frozen import FrozenEstimator
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    balanced_accuracy_score,
    brier_score_loss,
    f1_score,
    log_loss,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier


def evaluate_binary_predictions(
    y_true: np.ndarray,
    y_prob: np.ndarray,
    threshold: float = 0.5,
) -> dict[str, float]:
    """Compute comprehensive binary classification and probability metrics."""
    y_pred = (y_prob >= threshold).astype(int)
    return {
        "prevalence": float(np.mean(y_true)),
        "roc_auc": float(roc_auc_score(y_true, y_prob)),
        "pr_auc": float(average_precision_score(y_true, y_prob)),
        "brier_score": float(brier_score_loss(y_true, y_prob)),
        "log_loss": float(log_loss(y_true, np.clip(y_prob, 1e-6, 1 - 1e-6))),
        "balanced_accuracy": float(balanced_accuracy_score(y_true, y_pred)),
        "precision": float(precision_score(y_true, y_pred, zero_division=0)),
        "recall": float(recall_score(y_true, y_pred, zero_division=0)),
        "f1": float(f1_score(y_true, y_pred, zero_division=0)),
    }


def get_candidate_models(random_state: int = 42) -> dict[str, Any]:
    """Return baseline and candidate sklearn models."""
    return {
        "DummyPrevalence": DummyClassifier(strategy="prior"),
        "LogisticRegression": make_pipeline(
            StandardScaler(), LogisticRegression(max_iter=1000, random_state=random_state)
        ),
        "DecisionTree": DecisionTreeClassifier(max_depth=5, min_samples_leaf=50, random_state=random_state),
        "RandomForest": RandomForestClassifier(
            n_estimators=150, max_depth=8, min_samples_leaf=20, random_state=random_state, n_jobs=-1
        ),
        "HistGradientBoosting": HistGradientBoostingClassifier(
            max_iter=150, max_depth=5, learning_rate=0.05, random_state=random_state
        ),
    }


def train_and_evaluate_horizon(
    df: pd.DataFrame,
    feature_cols: list[str],
    target_col: str,
    random_state: int = 42,
) -> dict[str, Any]:
    """Train all candidate models on 'train', select best on 'val', calibrate, and evaluate on 'test'."""
    sub = df.dropna(subset=[target_col]).copy()
    train_df = sub[sub["split"] == "train"]
    val_df = sub[sub["split"] == "val"]
    test_df = sub[sub["split"] == "test"]

    X_train, y_train = train_df[feature_cols].to_numpy(), train_df[target_col].to_numpy(dtype=int)
    X_val, y_val = val_df[feature_cols].to_numpy(), val_df[target_col].to_numpy(dtype=int)
    X_test, y_test = test_df[feature_cols].to_numpy(), test_df[target_col].to_numpy(dtype=int)

    models = get_candidate_models(random_state=random_state)
    val_results: list[dict[str, Any]] = []
    fitted_models: dict[str, Any] = {}

    # Rank-only baseline
    rank_prob_val = np.clip(val_df["position"].to_numpy() / 50.0, 0.01, 0.99)
    val_results.append({"model": "RankBaseline", "split": "val", **evaluate_binary_predictions(y_val, rank_prob_val)})

    for name, model in models.items():
        model.fit(X_train, y_train)
        fitted_models[name] = model
        prob_val = model.predict_proba(X_val)[:, 1]
        val_results.append({"model": name, "split": "val", **evaluate_binary_predictions(y_val, prob_val)})

    val_df_res = pd.DataFrame(val_results).sort_values("pr_auc", ascending=False).reset_index(drop=True)
    best_name = str(val_df_res.loc[val_df_res["model"] != "RankBaseline", "model"].iloc[0])
    best_model = fitted_models[best_name]

    # Calibrate best model using val (prefit on train, calibrated on val) without touching test
    cal_model = CalibratedClassifierCV(FrozenEstimator(best_model), method="sigmoid")
    cal_model.fit(X_val, y_val)

    prob_test_raw = best_model.predict_proba(X_test)[:, 1]
    prob_test_cal = cal_model.predict_proba(X_test)[:, 1]

    test_metrics_raw = evaluate_binary_predictions(y_test, prob_test_raw)
    test_metrics_cal = evaluate_binary_predictions(y_test, prob_test_cal)

    # Permutation importance on validation set
    perm = permutation_importance(best_model, X_val, y_val, n_repeats=5, random_state=random_state, scoring="average_precision")
    imp_df = pd.DataFrame(
        {
            "feature": feature_cols,
            "importance_mean": perm.importances_mean,
            "importance_std": perm.importances_std,
        }
    ).sort_values("importance_mean", ascending=False).reset_index(drop=True)

    holdout_preds = test_df[["song_id", "date_standardized", "position"]].copy()
    holdout_preds["y_true"] = y_test
    holdout_preds["y_prob_raw"] = prob_test_raw
    holdout_preds["y_prob_calibrated"] = prob_test_cal

    return {
        "target": target_col,
        "best_model_name": best_name,
        "val_comparison": val_df_res,
        "test_metrics_raw": test_metrics_raw,
        "test_metrics_calibrated": test_metrics_cal,
        "feature_importance": imp_df,
        "holdout_predictions": holdout_preds,
        "best_model": best_model,
        "calibrated_model": cal_model,
    }
