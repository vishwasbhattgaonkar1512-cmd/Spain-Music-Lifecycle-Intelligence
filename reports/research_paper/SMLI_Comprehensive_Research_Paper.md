# Content Maturity, Release Lifecycle & Playlist Rotation Analysis of Spain Top 50 Songs: A Longitudinal Statistical and Predictive Intelligence Framework

**Project:** Spain Music Lifecycle Intelligence (SMLI)  
**Academic Context:** Unified Mentor Internship Project  
**Repository:** https://github.com/vishwasbhattgaonkar1512-cmd/Spain-Music-Lifecycle-Intelligence  
**Live Application:** https://spain-music-lifecycle-intelligence-ecqwswrlaqlq5gptzszs7y.streamlit.app/  

---

## Abstract
This paper presents **Spain Music Lifecycle Intelligence (SMLI)**, a longitudinal statistical and predictive intelligence framework applied to 554 valid daily observations of Spain's Top 50 music chart (`2024-05-18` to `2025-11-27`, $N = 27,700$ canonical song-date records across 575 provisional song identities). Under strict observation-gap governance—quarantining a conflicting 100-row double snapshot on `2025-03-01` and treating four missing calendar dates as uncertain transitions—we quantify daily playlist rotation (mean Jaccard similarity $0.9373$, mean replacement ratio $0.0344$, mean daily entries/exits $1.72$), segment $1,243$ continuous appearance spells (median $8$ observed days), and identify $386$ confirmed re-entry events across $183$ songs. Benjamini–Hochberg FDR-corrected nonparametric tests establish significant associations between initial rank and persistence (H1: $\rho = -0.133, p_{\text{FDR}} = 0.0030$), release type and persistence (H2: $r_{rb} = 0.262, p_{\text{FDR}} = 1.04 \times 10^{-7}$), and first versus re-entry spell duration (H4: paired Wilcoxon median difference $4$ days, $p_{\text{FDR}} = 5.84 \times 10^{-8}$), while explicit status shows no significant difference (H3: $p_{\text{FDR}} = 0.2392$). Kaplan–Meier survival analysis on non-left-censored first spells ($n = 525$, $399$ events) yields a median survival of $7$ observed days (Single: $13$ days vs. Album: $6$ days; log-rank $\chi^2 = 13.33, p = 0.00026$). Finally, a leakage-audited Random Forest classifier trained on 23 point-in-time features with a 7-valid-day chronological embargo and calibrated on validation data achieves holdout ROC-AUC $= 0.9017$, PR-AUC $= 0.6580$, and Brier score $= 0.0930$ for 7-valid-day exit-risk prediction.

**Keywords:** Music Chart Analytics, Playlist Rotation, Survival Analysis, Song Lifecycle, Exit-Risk Prediction, Temporal Leakage Prevention.

---

## List of Abbreviations
- **FDR:** False Discovery Rate (Benjamini–Hochberg)
- **KM:** Kaplan–Meier
- **PR-AUC:** Area Under the Precision–Recall Curve
- **RF:** Random Forest
- **ROC-AUC:** Area Under the Receiver Operating Characteristic Curve
- **SMLI:** Spain Music Lifecycle Intelligence

---

## Chapter 1 — Introduction
Digital music streaming platforms have transformed how listeners discover and consume recorded music, making curated and chart-based playlists central to commercial visibility. However, a single-day Top 50 chart snapshot cannot reveal whether a track is newly entering, maturing, declining, or re-entering after an absence. Longitudinal chart intelligence is required to distinguish transient chart appearances from sustained persistence while respecting observation gaps and censoring.

## Chapter 2 — Problem Statement and Research Objectives
**Problem Statement:** Raw daily chart feeds frequently contain duplicate snapshots, missing collection dates, and unverified metadata provenance. Naive day-over-day differencing misclassifies missing dates as chart exits and leaks future information into historical predictions.
**Objectives:** (1) Construct a validated canonical dataset; (2) Measure daily playlist rotation; (3) Segment continuous spells and confirmed re-entries; (4) Classify point-in-time lifecycle stages; (5) Test content-maturity hypotheses; (6) Estimate Kaplan–Meier chart survival; (7) Train and calibrate chronological exit-risk models; (8) Explain predictive attributions; (9) Deploy an interactive Streamlit decision-support dashboard.

## Chapter 3 — Research Questions and Hypotheses
- **H1:** Initial observed chart position and subsequent persistence are associated ($H_0: \rho = 0$ vs. $H_1: \rho \neq 0$).
- **H2:** Observed persistence differs between `album` and `single` classifications.
- **H3:** Observed persistence differs between `is_explicit = True` and `False`.
- **H4:** First chart spells and subsequent confirmed re-entry spells differ in observed duration (paired by `song_id`).

## Chapter 4 — Dataset Description and Data Understanding
The raw dataset (`Atlantic_Spain.csv`, $27,800$ rows $\times 10$ columns: `date`, `position`, `song`, `artist`, `popularity`, `duration_ms`, `album_type`, `total_tracks`, `is_explicit`, `album_cover_url`) spans `2024-05-18` to `2025-11-27` ($559$ calendar days, $555$ observed dates, $4$ missing dates). Baseline profiling identified $545$ raw titles ($538$ normalized), $306$ raw artists ($301$ normalized), $583$ raw pairs ($575$ provisional `song_id`s), $15$ exact duplicates, and $106$ `popularity == 0` rows. Because `popularity` lacks verified historical timestamp provenance, it is excluded from primary predictive modelling.

## Chapter 5 — Data Quality Assessment and Engineering
On `2025-03-01`, $100$ rows appeared ($15$ exact duplicates, $15$ identical position records, $35$ conflicting position records, $49$ shared songs, $1$ unique to each snapshot). All $100$ rows were quarantined, yielding **$27,700$ canonical observations**, **$554$ valid chart dates**, **$575$ provisional `song_id`s**, **$4$ missing dates** (`2025-03-14`, `2025-03-25`, `2025-07-11`, `2025-08-13`), and **$1,162$ data-quality flags**.

![Methodology](figures/figure_01_methodology.png)
![Temporal Coverage](figures/figure_02_temporal_coverage.png)

## Chapter 6 — Playlist Rotation and Chart Stability Analysis
For consecutive valid dates $t-1$ and $t$ ($n = 548$ confirmed transitions; $5$ uncertain-gap transitions excluded):
$$J(A_t, A_{t-1}) = \frac{|A_t \cap A_{t-1}|}{|A_t \cup A_{t-1}|}, \quad \text{ReplacementRatio}_t = \frac{|A_t \setminus A_{t-1}|}{|A_t|}, \quad \text{RankMovement}_{i,t} = \text{pos}_{i,t-1} - \text{pos}_{i,t}$$
Results: Mean Jaccard similarity $= 0.9373$; mean replacement ratio $= 0.0344$; mean daily entries/exits $= 1.72$; mean rank movement $= -0.232$ (median $= 0$).

![Jaccard](figures/figure_03_playlist_stability.png)
![Rotation](figures/figure_04_daily_rotation.png)
![Replacement](figures/figure_05_replacement_ratio.png)

## Chapter 7 — Song Lifecycle and Maturity Analysis
Point-in-time classification (using only observations $\le t$, window $= 7$, slope threshold $= 0.5$, peak tolerance $= 2$, min history $= 3$) yields: `Mature` ($9,705$), `Decline` ($8,193$), `Growth` ($4,214$), `Peak` ($3,901$), `Re-entered` ($668$), `New Entry` ($525$), `Unclassified` ($494$).

![Lifecycle](figures/figure_06_lifecycle_distribution.png)
![Lifecycle Time](figures/figure_07_lifecycle_over_time.png)

## Chapter 8 — Chart Survival and Re-entry Analysis
We identify $1,243$ spells ($780$ completed confirmed, $50$ left-censored, $50$ right-censored, $370$ uncertain-boundary; median $8$ observed days) and $386$ confirmed re-entry events across $183$ songs ($282$ uncertain reappearances excluded; median gap $3$ days; median first spell $5$ days vs. re-entry spell $4$ days).

![Spells](figures/figure_08_spell_duration.png)
![Reentry](figures/figure_09_reentry_gaps.png)

## Chapter 9 — Statistical Hypothesis Testing (Benjamini–Hochberg FDR)
- **H1:** Spearman $\rho = -0.133, p_{\text{FDR}} = 0.0030$ (significant; better/lower rank number associates with longer persistence).
- **H2:** Mann–Whitney $U = 30,495.5, r_{rb} = 0.262, p_{\text{FDR}} = 1.04 \times 10^{-7}$ (significant; singles persist longer than album tracks).
- **H3:** Mann–Whitney $U = 38,304.5, r_{rb} = 0.057, p_{\text{FDR}} = 0.2392$ (not significant).
- **H4:** Paired Wilcoxon ($n = 183$), statistic $= 3,417.0, p_{\text{FDR}} = 5.84 \times 10^{-8}$, median diff $= 4.0$ days (first spells longer than re-entry spells).

## Chapter 10 — Kaplan–Meier Survival Analysis
Excluding left-censored songs ($n = 525$, $399$ events, $126$ censored), the Kaplan–Meier estimator $\hat{S}(t) = \prod_{t_i \le t}(1 - d_i / n_i)$ yields an overall median survival of **$7$ days** (Album: $n = 271$, median $6$d, $217$ events; Single: $n = 254$, median $13$d, $182$ events; log-rank $\chi^2 = 13.33, p = 0.00026$).

![KM](figures/figure_10_kaplan_meier.png)

## Chapter 11 — Song Behaviour Archetypes
Rule-based archetypes: `Re-entry Trajectory` ($219$ songs, median $65$d), `Short-Lived Appearance` ($206$ songs, median $2$d), `Moderate Run` ($64$ songs, median $13$d), `Left-Censored Cohort` ($50$ songs, median $83.5$d), `Sustained Mid-Run` ($27$ songs, median $41$d).

![Archetypes](figures/figure_11_archetypes.png)

## Chapter 12 — Predictive Exit-Risk Modelling
Targets: confirmed exit within $H \in \{1, 3, 7\}$ valid days. Using $23$ point-in-time features, chronological splits (Train: `2024-05-18`–`2025-04-17`; Validation: `2025-04-25`–`2025-08-14`; Holdout: `2025-08-22`–`2025-11-27`) with a 7-valid-day embargo, Random Forest was selected by validation PR-AUC and calibrated via `CalibratedClassifierCV(FrozenEstimator(best_model), method='sigmoid')` on validation data.

## Chapter 13 — Predictive Model Evaluation
Holdout results:
- **$H=1$** (prevalence $0.0443$): ROC-AUC $= 0.9038$, PR-AUC $= 0.3716$, Brier $= 0.0346$, F1 $= 0.2374$.
- **$H=3$** (prevalence $0.1025$): ROC-AUC $= 0.8884$, PR-AUC $= 0.4683$, Brier $= 0.0710$, F1 $= 0.3928$.
- **$H=7$** (prevalence $0.1780$): ROC-AUC $= 0.9017$, PR-AUC $= 0.6580$, Brier $= 0.0930$, F1 $= 0.5580$.

![Comp](figures/figure_12_predictive_comparison.png)
![PR](figures/figure_13_pr_curve_h7.png)
![Cal](figures/figure_14_calibration_h7.png)

## Chapter 14 — Model Explainability
Top 5 $H=7$ permutation importances (PR-AUC): `position` ($0.0890 \pm 0.0061$), `prev_position` ($0.0142 \pm 0.0074$), `hist_total_obs_days` ($0.0126 \pm 0.0016$), `worst_pos_to_date` ($0.0123 \pm 0.0033$), `rolling_std_pos_7d` ($0.0107 \pm 0.0015$).

![Imp](figures/figure_15_feature_importance.png)

## Chapter 15 — SMLI Application Architecture and Dashboard
A 10-page Streamlit application (`app/main.py`) deployed at https://spain-music-lifecycle-intelligence-ecqwswrlaqlq5gptzszs7y.streamlit.app/. Because `chart_observations.csv` is excluded from the public repository, `Historical Analytics` gracefully displays `song_master.csv` summaries with a licensing notice.

![Arch](figures/figure_16_dashboard_architecture.png)

## Chapter 16–19 — Discussion, Limitations, Future Research & Conclusion
SMLI demonstrates that gap-aware governance, nonparametric survival/hypothesis testing, and leakage-free chronological modelling can extract defensible lifecycle intelligence from ordinal chart data. Key limitations include single-country scope, provisional `song_id`s, unverified `popularity` provenance, absence of streaming/revenue data, and left/right censoring. Future work includes Spotify track ID enrichment and multi-market validation.

## References (IEEE Style)
[1] E. L. Kaplan and P. Meier, "Nonparametric estimation from incomplete observations," *J. Amer. Statist. Assoc.*, vol. 53, no. 282, pp. 457–481, 1958.  
[2] N. Mantel, "Evaluation of survival data and two new rank order statistics arising in its consideration," *Cancer Chemother. Rep.*, vol. 50, no. 3, pp. 163–170, 1966.  
[3] C. Spearman, "The proof and measurement of association between two things," *Amer. J. Psychol.*, vol. 15, no. 1, pp. 72–101, 1904.  
[4] H. B. Mann and D. R. Whitney, "On a test of whether one of two random variables is stochastically larger than the other," *Ann. Math. Statist.*, vol. 18, no. 1, pp. 50–60, 1947.  
[5] F. Wilcoxon, "Individual comparisons by ranking methods," *Biometrics Bull.*, vol. 1, no. 6, pp. 80–83, 1945.  
[6] Y. Benjamini and Y. Hochberg, "Controlling the false discovery rate: A practical and powerful approach to multiple testing," *J. Roy. Statist. Soc. Ser. B*, vol. 57, no. 1, pp. 289–300, 1995.  
[7] L. Breiman, "Random forests," *Mach. Learn.*, vol. 45, no. 1, pp. 5–32, 2001.  
[8] J. Platt, "Probabilistic outputs for support vector machines and comparisons to regularized likelihood methods," in *Advances in Large Margin Classifiers*, MIT Press, 1999, pp. 61–74.  
[9] G. W. Brier, "Verification of forecasts expressed in terms of probability," *Mon. Weather Rev.*, vol. 78, no. 1, pp. 1–3, 1950.  
[10] J. Davis and M. Goadrich, "The relationship between Precision-Recall and ROC curves," in *Proc. 23rd Int. Conf. Mach. Learn. (ICML)*, 2006, pp. 233–240.
