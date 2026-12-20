# Final System Architecture

```
Raw Dataset (data/raw/Atlantic_Spain.csv, 27,800 rows)
  -> Data Engineering (src/data/loader.py, src/validation/*, src/preprocessing/pipeline.py)
  -> Canonical Datasets (data/processed/chart_observations.csv, 27,700 rows, 554 valid dates, 575 song_ids)
  -> Analytical Intelligence (src/churn/, src/lifecycle/, src/statistics/, src/survival/)
  -> Predictive Intelligence (src/targets/, src/features/, src/validation/temporal_splitter.py, src/models/train_exit_risk.py)
  -> Model Artifacts (models/phase_04/best_model_h7.pkl)
  -> Streamlit Dashboard (app/main.py + 10 pages in app/pages/)
```

Diagram: [system_architecture.png](file:///E:/Spain-Music-Lifecycle-Intelligence/reports/figures/phase_06/system_architecture.png).
