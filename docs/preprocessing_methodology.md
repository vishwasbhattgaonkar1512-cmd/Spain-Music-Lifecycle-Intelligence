# Preprocessing Methodology

1. Load raw CSV with strict schema validation (`src/data/loader.py`).
2. Parse `DD-MM-YYYY` dates and build gap-aware `observation_calendar.csv` (`src/validation/date_validator.py`).
3. Audit and quarantine `2025-03-01` double snapshot per `config/data_quality.yaml` (`src/validation/snapshot_audit.py`).
4. Resolve provisional `song_id` via NFKC/case/whitespace normalization (`src/preprocessing/identity_resolution.py`).
5. Validate chart integrity Rules A–E (`src/validation/chart_validator.py`) and metadata (`src/validation/metadata_validator.py`).
6. Export 5 canonical datasets and `preprocessing_manifest.json` (`python -m src.preprocessing.pipeline`).
