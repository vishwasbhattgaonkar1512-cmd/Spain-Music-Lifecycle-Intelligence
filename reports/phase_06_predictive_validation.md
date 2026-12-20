# Phase 06 Independent Predictive Validation
- **Holdout Verification (`final_holdout_predictions.csv`, $n=4,550$):** Independently recomputed $H=7$ calibrated RandomForest metrics: **ROC-AUC = 0.9017**, **PR-AUC = 0.6580**, **Brier = 0.0930**.
- **Leakage & Embargo:** `leakage_check_passed: true`; 7-valid-day embargo enforced between Train, Val, and Holdout; `popularity` excluded.
