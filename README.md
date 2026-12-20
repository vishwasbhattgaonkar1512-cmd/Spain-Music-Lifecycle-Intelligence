# Spain Music Lifecycle Intelligence (SMLI)

**A longitudinal music-chart analytics and predictive intelligence framework for understanding playlist rotation, song lifecycle, chart survival, re-entry behaviour, and exit risk in Spain's Top 50.**

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B)
![Machine Learning](https://img.shields.io/badge/Machine%20Learning-Scikit--Learn-F7931E)
![Data Science](https://img.shields.io/badge/Data%20Science-Statistical%20%26%20Survival-2E8B57)
![Research Project](https://img.shields.io/badge/Research-Unified%20Mentor%20Internship-6f42c1)

---

## Project Resource Links

| Resource | Link / Status |
|---|---|
| **1. Live Streamlit Application** | https://spain-music-lifecycle-intelligence-ecqwswrlaqlq5gptzszs7y.streamlit.app/ |
| **2. GitHub Repository** | https://github.com/vishwasbhattgaonkar1512-cmd/Spain-Music-Lifecycle-Intelligence |
| **3. Comprehensive Research Paper (PDF)** | [SMLI_Comprehensive_Research_Paper.pdf](reports/research_paper/SMLI_Comprehensive_Research_Paper.pdf) |
| **4. Research Paper (DOCX / Markdown)** | [DOCX](reports/research_paper/SMLI_Comprehensive_Research_Paper.docx) \| [Markdown](reports/research_paper/SMLI_Comprehensive_Research_Paper.md) |
| **5. References, Figure Index & Reproducibility** | [IEEE References](reports/research_paper/SMLI_Research_Paper_References.md) \| [Figure Index](reports/research_paper/SMLI_Figure_Index.md) \| [Reproducibility Guide](reports/research_paper/SMLI_Research_Reproducibility_Guide.md) |
| **6. Project Explanation & Live Demonstration** | [Watch Project Video](https://drive.google.com/file/d/1Xy4huDTe3I3EuqrDxHtvlIu02RgG4AFc/view?usp=sharing) — Complete project overview, technical approach, and dashboard walkthrough. |
| **7. Internship Experience & Feedback** | [Watch Internship Video](https://drive.google.com/file/d/1RyIqdxeRTKEHmgmnhTg5yOkTCf-5W8sr/view?usp=sharing) — Internship journey, project experience, learning outcomes, and feedback. |

*Note: Ensure both Google Drive videos are accessible to reviewers with the link-sharing permission set to **Anyone with the link — Viewer**.*

---

## Table of Contents
1. [Executive Project Overview](#1-executive-project-overview)
2. [Problem Statement & Research Objectives](#2-problem-statement--research-objectives)
3. [Dataset Description & Data Engineering](#3-dataset-description--data-engineering)
4. [Core Analytical & Predictive Modules](#4-core-analytical--predictive-modules)
5. [Visual Results & Figures](#5-visual-results--figures)
6. [Dashboard Documentation (10 Pages)](#6-dashboard-documentation-10-pages)
7. [System Architecture & Technology Stack](#7-system-architecture--technology-stack)
8. [Project Structure](#8-project-structure)
9. [Installation & Local Execution](#9-installation--local-execution)
10. [Testing & Quality Assurance](#10-testing--quality-assurance)
11. [Research Limitations, Future Scope & Attribution](#11-research-limitations-future-scope--attribution)

---

## 1. Executive Project Overview
**Content Maturity, Release Lifecycle & Playlist Rotation Analysis of Spain Top 50 Songs (SMLI)** is a longitudinal research and decision-support system built in the context of Atlantic Recording Corporation's Spain market intelligence (Unified Mentor Internship Project). Unlike single-day chart snapshots, SMLI models how songs enter, mature, decline, exit, and re-enter Spain's Top 50 chart over time while enforcing strict observation-gap governance and zero temporal leakage.

## 2. Problem Statement & Research Objectives
- **Problem Statement:** Daily chart feeds contain duplicate snapshots, missing collection dates, and unverified metadata provenance. Naive day-over-day differencing misclassifies missing dates as chart exits and leaks future outcomes into historical predictions.
- **Objectives:**
  1. Construct a validated, gap-aware canonical chart-observation dataset.
  2. Measure daily playlist rotation, Jaccard similarity, and replacement intensity.
  3. Segment continuous appearance spells and confirmed re-entries.
  4. Classify point-in-time song-date lifecycle stages without future leakage.
  5. Test statistical hypotheses (H1–H4) with multiple-testing correction.
  6. Estimate Kaplan–Meier chart survival and log-rank group differences.
  7. Train, calibrate, and explain chronological exit-risk models ($H \in \{1, 3, 7\}$ valid days).
  8. Deliver an interactive 10-page Streamlit decision-support application.

## 3. Dataset Description & Data Engineering
- **Raw Schema (10 columns):** `date`, `position`, `song`, `artist`, `popularity`, `duration_ms`, `album_type`, `total_tracks`, `is_explicit`, `album_cover_url`.
- **Baseline Profile:** 27,800 raw rows (`2024-05-18` to `2025-11-27`, 559 calendar days, 555 observed dates, 4 missing dates); 545 raw titles (538 normalized); 306 raw artists (301 normalized); 583 raw pairs (575 provisional `song_id`s); 15 exact duplicates; 106 `popularity == 0` rows.
- **March 1, 2025 Anomaly:** `2025-03-01` contained 100 rows (two conflicting 50-position snapshots: 15 exact duplicates, 35 conflicting positions, 49 shared songs, 1 unique to each). All 100 rows were quarantined rather than arbitrarily selecting one snapshot.
- **Canonical Output:** **27,700 canonical observations**, **554 valid chart dates**, **575 provisional `song_id`s**, **4 missing dates** (`2025-03-14`, `2025-03-25`, `2025-07-11`, `2025-08-13`), and **1,162 data-quality flags**.
- **Popularity Exclusion:** `popularity` lacks verified historical timestamp provenance and is excluded from primary predictive modelling.

## 4. Core Analytical & Predictive Modules

### 4.1 Playlist Rotation Intelligence
- **548 confirmed continuous transitions** (5 uncertain-gap transitions excluded).
- **Mean Jaccard Similarity:** `0.9373` | **Mean Replacement Ratio:** `0.0344` (3.44%) | **Mean Daily Entries/Exits:** `1.72` | **Mean Rank Movement:** `-0.232` (median `0`).

### 4.2 Song Lifecycle & Content Maturity (Song-Date Level)
| Lifecycle Stage | Song-Date Observations |
|---|---:|
| Mature | 9,705 |
| Decline | 8,193 |
| Growth | 4,214 |
| Peak | 3,901 |
| Re-entered | 668 |
| New Entry | 525 |
| Unclassified | 494 |

### 4.3 Re-entry Intelligence
- **1,243 appearance spells** (780 completed-confirmed, 50 right-censored, 50 left-censored, 370 uncertain-boundary; median `8` observed days).
- **386 confirmed re-entry events** across **183 songs** (282 uncertain reappearances excluded; median gap `3` days; median first spell `5` days vs. re-entry spell `4` days).

### 4.4 Statistical Hypothesis Testing (Benjamini–Hochberg FDR)
| Hypothesis | Method | Adjusted p-value | Effect Size | Result |
|---|---|---:|---:|---|
| **H1:** Initial rank vs persistence | Spearman correlation | `0.0030` | $\rho = -0.133$ | Significant |
| **H2:** Album vs Single persistence | Mann–Whitney U | `1.04e-7` | $r_{rb} = 0.262$ | Significant |
| **H3:** Explicit vs Non-explicit | Mann–Whitney U | `0.2392` | $r_{rb} = 0.057$ | Not significant |
| **H4:** First vs Re-entry spell | Paired Wilcoxon ($n=183$) | `5.84e-8` | Median diff `4`d | Significant |

### 4.5 Kaplan–Meier Survival Analysis
- Non-left-censored first spells ($n = 525$, $399$ events, $126$ censored): **Overall median survival = 7 days** (Single: `13` days vs. Album: `6` days; log-rank $\chi^2 = 13.33, p = 0.00026$).

### 4.6 Song Behaviour Archetypes
| Archetype | Songs | Median Duration |
|---|---:|---:|
| Re-entry Trajectory | 219 | 65 days |
| Short-Lived Appearance | 206 | 2 days |
| Moderate Run | 64 | 13 days |
| Left-Censored Cohort | 50 | 83.5 days |
| Sustained Mid-Run | 27 | 41 days |

### 4.7–4.9 Predictive Exit-Risk Modelling, Performance & Explainability
- **Setup:** 23 point-in-time features, chronological Train (`2024-05-18`–`2025-04-17`), Validation (`2025-04-25`–`2025-08-14`), and Holdout (`2025-08-22`–`2025-11-27`) splits with a **7-valid-day embargo**. Random Forest selected via validation PR-AUC and calibrated via sigmoid `CalibratedClassifierCV(FrozenEstimator(...))` on validation data.
- **Holdout Results:**

| Horizon | Prevalence | ROC-AUC | PR-AUC | Brier | F1 |
|---|---:|---:|---:|---:|---:|
| 1 valid day | 0.0443 | 0.9038 | 0.3716 | 0.0346 | 0.2374 |
| 3 valid days | 0.1025 | 0.8884 | 0.4683 | 0.0710 | 0.3928 |
| 7 valid days | 0.1780 | 0.9017 | 0.6580 | 0.0930 | 0.5580 |

- **Top 5 H7 Permutation Importances:** `position` (`0.0890 ± 0.0061`), `prev_position` (`0.0142 ± 0.0074`), `hist_total_obs_days` (`0.0126 ± 0.0016`), `worst_pos_to_date` (`0.0123 ± 0.0033`), `rolling_std_pos_7d` (`0.0107 ± 0.0015`).

## 5. Visual Results & Figures
*(Selected 300 DPI figures from [SMLI_Figure_Index.md](reports/research_paper/SMLI_Figure_Index.md))*

### Research Methodology Workflow
![Methodology](reports/research_paper/figures/figure_01_methodology.png)

### Playlist Stability Over Time (Jaccard Similarity)
![Jaccard](reports/research_paper/figures/figure_03_playlist_stability.png)

### Kaplan–Meier First-Spell Survival Curves
![Kaplan-Meier](reports/research_paper/figures/figure_10_kaplan_meier.png)

### Holdout Calibration & Feature Importance (H=7)
![Calibration](reports/research_paper/figures/figure_14_calibration_h7.png)
![Feature Importance](reports/research_paper/figures/figure_15_feature_importance.png)

## 6. Dashboard Documentation (10 Pages)
Live App: https://spain-music-lifecycle-intelligence-ecqwswrlaqlq5gptzszs7y.streamlit.app/
1. **Executive Overview:** Top-level KPIs, monthly entries, lifecycle distribution, top persistent songs.
2. **Historical Analytics:** Artist/song trajectory comparison (displays `song_master.csv` notice in public deployment where `chart_observations.csv` is excluded).
3. **Playlist Churn:** Daily Jaccard similarity, monthly entries/exits, CSV export.
4. **Song Lifecycle:** Point-in-time song trajectory & spell history.
5. **Re-entry Intelligence:** Confirmed re-entry gap distribution & metrics.
6. **Exit-Risk Monitor:** Historical holdout H7 exit-risk predictions & risk tiers.
7. **Model Performance:** Chronological split info, validation comparison, frozen holdout metrics.
8. **Model Explainability:** Permutation feature importance chart & table.
9. **Data Quality:** Raw vs canonical counts, `2025-03-01` quarantine, missing dates, `popularity` provenance.
10. **Methodology:** Expandable research methodology documentation.

## 7. System Architecture & Technology Stack
```mermaid
flowchart LR
  A[Raw CSV] --> B[Data Engineering & Quarantine]
  B --> C[Canonical Datasets]
  C --> D[Churn, Lifecycle & Survival]
  C --> E[23 Point-in-Time Features]
  E --> F[Calibrated Random Forest]
  D --> G[10-Page Streamlit App]
  F --> G
```
- **Stack:** Python 3.11, Pandas, NumPy, SciPy, Statsmodels, Scikit-learn, Matplotlib, Plotly, Streamlit, PyYAML, Pytest, python-pptx, python-docx, ReportLab.

## 8. Project Structure
- `app/` — `main.py`, `theme.py`, `services/data_service.py`, `pages/` (10 pages)
- `src/` — `data/`, `validation/`, `preprocessing/`, `churn/`, `lifecycle/`, `statistics/`, `survival/`, `targets/`, `features/`, `models/`, `reporting/`
- `config/` — `data_quality.yaml`
- `data/` — `interim/`, `processed/` (raw/row-level CSVs excluded from public repo)
- `models/phase_04/` — `best_model_h7.pkl`
- `reports/` — Phase 02–10 audits, `research_paper/` (MD, DOCX, PDF, 16 figures)
- `docs/` — Architecture, demo script, viva Q&A, reproduction guide
- `tests/` — `test_phase_02.py`, `test_phase_03.py`, `test_phase_04.py`, `test_phase_05.py`, `test_phase_07.py`

## 9. Installation & Local Execution (Windows PowerShell)
```powershell
git clone https://github.com/vishwasbhattgaonkar1512-cmd/Spain-Music-Lifecycle-Intelligence.git
cd Spain-Music-Lifecycle-Intelligence
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m streamlit run app/main.py
```
Local URL: `http://localhost:8501`

## 10. Testing & Quality Assurance
- `python -m pytest -v`: **21 passed, 0 failed** (Phases 02–07).
- `python -m compileall -q src app tests`: **Passed (exit code 0)**.

## 11. Research Limitations, Future Scope & Attribution
- **Limitations:** Single-country study (Spain Top 50); provisional `song_id`s without Spotify track IDs; no verified release dates, streaming counts, or listener counts; unverified `popularity` provenance; `2025-03-01` quarantined; 4 missing dates; left/right censoring; observational associations only (non-causal); `Atlantic_Spain.csv` and `chart_observations.csv` excluded from public repo due to unverified redistribution permissions.
- **Future Scope:** Verified track IDs, release-date integration, multi-country comparison, streaming/audience metrics, prospective evaluation.
- **Authorship & License:** Unified Mentor Internship Project (`vishwasbhattgaonkar1512-cmd`). No open-source license has been specified.
