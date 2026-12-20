# March 1, 2025 Double Snapshot Investigation

- **Target Date:** `2025-03-01`
- **Total Rows:** 100 (two 50-position snapshots)
- **Exact Duplicate Rows:** 15
- **Position Comparison:** 15 identical position records, 35 conflicting position records.
- **Song Overlap:** 49 songs in both snapshots; 1 song only in Snapshot A; 1 song only in Snapshot B.
- **Decision (`config/data_quality.yaml`):** `treatment: "quarantine"`. Without external timestamp provenance, neither snapshot can be justified as canonical. Both are preserved in `data/interim/march_01_snapshot_audit.csv` for sensitivity analysis.
