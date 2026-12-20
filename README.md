# Content Maturity, Release Lifecycle & Playlist Rotation Analysis of Spain Top 50 Songs
## SMLI — Spain Music Lifecycle Intelligence

**Business Context:** Atlantic Recording Corporation — Spain Top 50 Market Intelligence

---

## 1. Project Overview
Spain Music Lifecycle Intelligence (SMLI) is a reproducible, research-grade analytics and predictive intelligence system that transforms historical Spain Top 50 chart observations (`2024-05-18` to `2025-11-27`) into playlist churn, song-spell, lifecycle, survival, and short-term exit-risk intelligence.

## 2. Business Problem & Objectives
- **Problem:** Music charts are ordinal ranking systems; naive day-over-day diffing across missing collection dates or duplicate snapshots distorts turnover, persistence, and exit risk.
- **Objectives:** Quantify playlist rotation (Jaccard similarity, replacement ratio), segment continuous song spells and confirmed re-entries, classify point-in-time lifecycle stages, test content-maturity hypotheses, and estimate calibrated short-term chart-exit risk.

## 3. Dataset Description
- **Raw Source:** `data/raw/Atlantic_Spain.csv` (27,800 rows × 10 columns, `2024-05-18` to `2025-11-27`).
- **Canonical Output:** `data/processed/chart_observations.csv` (27,700 rows, 554 valid dates, 575 provisional `song_id`s).
- **Data Governance:** `2025-03-01` (100 rows, conflicting double snapshot) quarantined; 4 missing calendar dates (`2025-03-14`, `2025-03-25`, `2025-07-11`, `2025-08-13`) flagged as `uncertain_gap`; 106 `popularity == 0` rows excluded from primary predictive models.

## 4. System Architecture
`Raw CSV` → `Data Engineering (src/data, src/validation, src/preprocessing)` → `Canonical Datasets (data/processed/)` → `Analytical Intelligence (src/churn, src/lifecycle, src/statistics, src/survival)` → `Predictive Modelling (src/targets, src/features, src/models)` → `10-Page Streamlit App (app/main.py)`

## 5. Analytical & Predictive Methodology
- **Playlist Churn:** 548 confirmed continuous transitions; mean Jaccard similarity `0.9373`; mean daily turnover `3.44%` (1.72 entries/exits per day).
- **Spells & Re-entry:** 1,243 spells (median 8.0 days); 386 confirmed re-entries across 183 songs.
- **Statistical & Survival Analysis:** Benjamini–Hochberg FDR-corrected tests (H1–H4) and Kaplan–Meier first-spell survival ($n=525$, median 7 days; Single 13d vs Album 6d, log-rank $p = 0.00026$).
- **Predictive Modelling:** 23 point-in-time features, chronological Train/Val/Holdout splits with a 7-valid-day embargo, calibrated Random Forest ($H=7$ holdout: ROC-AUC `0.9017`, PR-AUC `0.6580`, Brier `0.0930`).

## 6. Dashboard Features (10 Pages)
1. Executive Overview | 2. Historical Analytics | 3. Playlist Churn | 4. Song Lifecycle | 5. Re-entry Intelligence | 6. Exit-Risk Monitor | 7. Model Performance | 8. Model Explainability | 9. Data Quality | 10. Methodology

## 7. Technology Stack
Python 3.11, Pandas, NumPy, SciPy, Statsmodels, Scikit-learn, Matplotlib, Plotly, Streamlit, Pytest, PyYAML, python-pptx, python-docx, ReportLab.

## 8. Repository Structure
`app/` | `src/` | `config/` | `data/` | `models/` | `reports/` | `docs/` | `tests/`

## 9. Installation & Local Execution
```bash
python -m venv .venv
pip install -r requirements.txt
python -m streamlit run app/main.py --server.address 127.0.0.1 --server.port 8501
```

## 10. Reproducibility & Testing
```bash
python -m src.preprocessing.pipeline
python -m src.reporting.phase_03_reporting
python -m src.reporting.phase_04_reporting
python -m pytest -v
python -m compileall -q src app tests
```

## 11. Research Limitations & Credits
- Chart positions are ordinal rankings, not streaming volume or revenue.
- `song_id` is provisional without authoritative Spotify track IDs.
- Historical backtesting is not a live operational forecast.
- **Deliverables:** [Research Paper (MD)](reports/final_research_paper.md) | [PDF](reports/final_research_paper.pdf) | [Presentation (PPTX)](reports/final_project_presentation.pptx) | [Reproduction Guide](docs/final_reproduction_guide.md).
