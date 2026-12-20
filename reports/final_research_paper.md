# Spain Music Lifecycle Intelligence: A Data-Driven Framework for Playlist Rotation Analysis, Song Lifecycle Modelling and Predictive Chart-Exit Risk Assessment

**Abstract** — This study presents Spain Music Lifecycle Intelligence (SMLI), an end-to-end analytical and predictive framework applied to 554 valid daily observations of Spain's Top 50 music chart (`2024-05-18` to `2025-11-27`, $N = 27,700$ canonical song-date records, 575 provisional song identities). Incorporating strict observation-gap governance (quarantining a conflicting 100-row double snapshot on `2025-03-01` and treating 4 missing calendar dates as uncertain transitions), we quantify playlist churn (mean Jaccard similarity $0.9373$, mean daily turnover $3.44\%$), segment 1,243 continuous song spells, and identify 386 confirmed re-entries across 183 songs. Kaplan–Meier survival analysis on non-left-censored first spells ($n = 525$) yields a median persistence of 7 observed days (Single: 13 days vs. Album: 6 days; log-rank $\chi^2 = 13.33, p = 0.00026$). Finally, a point-in-time, leakage-audited Random Forest classifier calibrated on validation data achieves holdout ROC-AUC $= 0.9017$, PR-AUC $= 0.6580$, and Brier score $= 0.0930$ for 7-valid-day exit-risk prediction. All findings are strictly framed as observational ranking dynamics rather than streaming volume or causal effects.

**Keywords:** Music Chart Analytics, Playlist Churn, Survival Analysis, Song Lifecycle, Exit-Risk Prediction, Temporal Leakage Prevention.

## 1. Introduction & Problem Statement
Music charts are dynamic ranking systems where songs enter, mature, decline, exit, and occasionally re-enter. Treating chart presence as a proxy for streaming volume or bridging missing collection dates distorts persistence and churn metrics. SMLI addresses this by enforcing gap-aware temporal rules, point-in-time feature engineering, and chronological validation.

## 2. Dataset & Data-Quality Governance
- **Source:** `Atlantic_Spain.csv` (27,800 raw rows, 10 columns, `2024-05-18` to `2025-11-27`).
- **Anomalies:** `2025-03-01` (100 rows: 15 exact duplicates, 35 conflicting records) quarantined; 4 missing dates (`2025-03-14`, `2025-03-25`, `2025-07-11`, `2025-08-13`) flagged `uncertain_gap`; 106 `popularity == 0` rows excluded from primary modeling due to unverified historical provenance.
- **Identity:** Provisional `song_id = normalized_song || normalized_artist` (575 unique IDs).

## 3. Methodology & Findings
### 3.1 Playlist Churn
Across 548 confirmed continuous transitions, mean daily entries and exits are $1.72$ songs/day, mean Jaccard similarity is $0.9373$, and mean replacement ratio is $0.0344$.

### 3.2 Song Spells, Re-entry & Lifecycle
We construct 1,243 spells (780 completed confirmed, 50 left-censored, 50 right-censored, 370 uncertain-boundary). Confirmed re-entries total 386 events across 183 songs (median gap 3.0 days). Point-in-time lifecycle classification (zero future leakage) assigns 27,700 song-dates across `Mature` (9,705), `Decline` (8,193), `Growth` (4,214), `Peak` (3,901), `Re-entered` (668), `New Entry` (525), and `Unclassified` (494).

### 3.3 Hypothesis Testing (Benjamini–Hochberg FDR) & Survival Analysis
- **H1 (Initial rank vs persistence, $n=525$):** Spearman $\rho = -0.133, p_{\text{FDR}} = 0.0030$.
- **H2 (Album vs Single, $n=575$):** Mann–Whitney $U = 30,495.5, r_{rb} = 0.262, p_{\text{FDR}} = 1.04 \times 10^{-7}$.
- **H3 (Explicit vs Non-explicit, $n=575$):** $p_{\text{FDR}} = 0.2392$ (not significant).
- **H4 (First vs Re-entry spell, paired $n=183$):** Wilcoxon signed-rank, median diff $4.0$ days, $p_{\text{FDR}} = 5.84 \times 10^{-8}$.
- **Kaplan–Meier ($n=525$, 399 events):** Median survival 7 days (Single 13d vs Album 6d, log-rank $p = 0.00026$).

### 3.4 Predictive Exit-Risk Modelling
Using 23 point-in-time features and a 7-valid-day embargo between Train (`2024-05-18`–`2025-04-17`), Validation (`2025-04-25`–`2025-08-14`), and Holdout (`2025-08-22`–`2025-11-27`), calibrated Random Forest achieves:
- $H=1$: ROC-AUC `0.9038`, PR-AUC `0.3716`, Brier `0.0346` (prevalence `0.0443`).
- $H=3$: ROC-AUC `0.8884`, PR-AUC `0.4683`, Brier `0.0710` (prevalence `0.1025`).
- $H=7$: ROC-AUC `0.9017`, PR-AUC `0.6580`, Brier `0.0930` (prevalence `0.1780`).

## 4. Limitations & Conclusion
Chart rankings do not measure streaming volume or revenue; `song_id` is provisional without Spotify track IDs; and predictive evaluation reflects historical backtesting rather than live deployment. Within these boundaries, SMLI provides a reproducible, leakage-free framework for music chart lifecycle intelligence.
