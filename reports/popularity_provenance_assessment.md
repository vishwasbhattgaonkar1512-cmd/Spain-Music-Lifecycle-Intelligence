# Popularity Provenance Assessment

- **Finding:** 106 rows (0.38%) have `popularity == 0` while charting in Spain's Top 50.
- **Assessment:** Historical timestamp provenance of `popularity` is unverified. Marked **unsuitable** for primary historical predictive modeling (`popularity_suitable_for_historical_model: false` in `config/data_quality.yaml`).
- **Audit Table:** `data/interim/popularity_zero_audit.csv`.
