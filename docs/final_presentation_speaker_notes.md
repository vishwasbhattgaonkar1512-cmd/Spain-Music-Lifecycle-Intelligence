# Final Presentation Speaker Notes (15-Slide Deck)
*Note: `python-pptx` is not installed in this environment, so `.pptx` binary generation was skipped; these speaker notes cover the full 15-slide structure.*
1. **Title & Overview:** SMLI — Spain Top 50 lifecycle intelligence (`2024-05-18` to `2025-11-27`).
2. **Industry Context:** Chart rankings vs streaming volume; why lifecycle monitoring matters.
3. **Research Objectives:** Churn, spells, re-entry, lifecycle, survival, and exit-risk prediction.
4. **Dataset & Quality Challenges:** 27,800 raw rows, `2025-03-01` double snapshot, 4 missing dates, `popularity == 0`.
5. **System Architecture:** Modular pipeline from raw CSV to 10-page Streamlit app.
6. **Data Engineering:** 27,700 canonical rows, 575 provisional `song_id`s, SHA-256 manifest.
7. **Playlist Churn:** 548 confirmed transitions, Jaccard `0.9373`, 1.72 entries/exits per day.
8. **Song Spells & Re-entry:** 1,243 spells, 386 confirmed re-entries across 183 songs.
9. **Statistical & Survival Analysis:** BH FDR tests (H1–H4) & KM median 7d (Single 13d vs Album 6d).
10. **Predictive Modelling:** 23 point-in-time features, 7-day embargo, zero leakage.
11. **Model Evaluation:** Calibrated RF holdout $H=7$: ROC-AUC `0.9017`, PR-AUC `0.6580`, Brier `0.0930`.
12. **Explainability & Risk Monitor:** Permutation importance (`position`, `prev_position`, `hist_total_obs_days`).
13. **Dashboard Demo:** Live walkthrough of `app/main.py`.
14. **Limitations & Future Scope:** No streaming volume, provisional IDs, historical backtest only.
15. **Conclusion:** Reproducible, leakage-free research & decision-support platform.
