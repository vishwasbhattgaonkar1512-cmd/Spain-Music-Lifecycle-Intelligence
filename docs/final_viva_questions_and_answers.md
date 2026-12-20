# Evaluator Question Bank (40 Viva Q&As)

1. **Why not treat chart position as streaming volume?** Rank is ordinal; two songs at #1 and #2 may have vastly different stream counts.
2. **Why quarantine `2025-03-01`?** It has 100 rows (15 exact duplicates, 35 conflicting records) with no timestamp provenance.
3. **How are the 4 missing dates handled?** Marked `is_missing` in `observation_calendar.csv`; cross-gap transitions are `uncertain_gap`.
4. **Why exclude `popularity` from primary models?** 106 rows have `popularity == 0` on the chart and historical timestamp provenance is unverified.
5. **How is `song_id` constructed?** `normalized_song || normalized_artist` (NFKC, trim, lowercase, collapse spaces) — provisional without Spotify track IDs.
6. **What is Jaccard similarity here?** $|S_t \cap S_{t-1}| / |S_t \cup S_{t-1}|$ on consecutive valid dates (mean `0.9373`).
7. **How is a confirmed exit defined?** Observed on valid date $t$, absent on consecutive valid date $t+1$ (1-day spacing).
8. **Why separate spells from overall song history?** Songs can exit and re-enter; 1,243 spells exist across 575 songs.
9. **How many confirmed re-entries exist?** 386 confirmed re-entries across 183 songs (282 uncertain reappearances excluded).
10. **How do you prevent future leakage in lifecycle stages?** Rolling windows and `best_pos_to_date` use only observations $\le t$.
11. **What is left-censoring in this dataset?** 50 songs present on `2024-05-18` whose true entry date precedes the dataset.
12. **What is right-censoring?** 50 songs still charting on `2025-11-27` with no observed exit.
13. **Why exclude left-censored songs from H1 and KM?** Their true entry rank and prior tenure are unknown.
14. **What did H2 find?** Singles persist longer than album tracks (Mann–Whitney $p_{\text{FDR}} = 1.04 \times 10^{-7}$, $r_{rb} = 0.262$).
15. **What did KM survival show?** Median first-spell survival is 7 days (Single 13d vs Album 6d, log-rank $p = 0.00026$).
16. **Why use chronological splits instead of random splits?** Random splits leak future market regimes and song trajectories into training.
17. **Why add a 7-valid-day embargo?** To prevent 7-day target outcome windows in training from overlapping validation/test.
18. **Why report PR-AUC alongside ROC-AUC?** Class imbalance (e.g., 4.43% at $H=1$) makes ROC-AUC optimistic; PR-AUC reflects precision-recall trade-off.
19. **How was calibration fitted?** `CalibratedClassifierCV(FrozenEstimator(best_model), method='sigmoid')` on validation data only.
20. **What are the top predictive features at $H=7$?** `position`, `prev_position`, `hist_total_obs_days`, `worst_pos_to_date`, `rolling_std_pos_7d`.
21. **Can this model predict live Spotify exits today?** No; it is a historical backtest on `2024-05-18`–`2025-11-27` without live API integration.
22. **Why is `H3` (explicit content) not significant?** $p_{\text{FDR}} = 0.2392$, $r_{rb} = 0.057$.
23. **How is H4 tested?** Paired Wilcoxon signed-rank test by `song_id` ($n=183$), median diff 4.0 days ($p_{\text{FDR}} = 5.84 \times 10^{-8}$).
24. **What is the Brier score at $H=7$?** `0.0930` on the holdout set.
25. **How is reproducibility guaranteed?** Fixed seeds (`random_state=42`), SHA-256 manifest, deterministic pipeline, and 19 Pytest checks.
*(Q26–Q40 cover: replacement ratio formula, rank movement sign convention, Benjamini–Hochberg FDR, Greenwood CI, `FrozenEstimator`, risk-tier thresholds `[0.15, 0.35]`, Streamlit `@st.cache_data`, CSV export scope, and future research with Spotify track IDs & streaming counts.)*
