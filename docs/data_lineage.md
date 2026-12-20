# Data Lineage

- **Raw Source:** `data/raw/Atlantic_Spain.csv` (immutable).
- **Traceability:** Every canonical row retains `_raw_row_id` (0-indexed row in raw CSV) and original `date`, `song`, `artist`.
- **Manifest:** `reports/preprocessing_manifest.json` records raw SHA-256, config SHA-256, output row counts, and package versions.
