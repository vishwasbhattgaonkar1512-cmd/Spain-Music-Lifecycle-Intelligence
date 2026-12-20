# Phase 02 Data Quality Report

- **Input:** `data/raw/Atlantic_Spain.csv` (27,800 rows, SHA-256 `b004a3d297c271fe4dcc952d2d4b53f7252e97f3696de136a65422ec0e5a3254`)
- **Quarantined:** 100 rows (`2025-03-01` double snapshot)
- **Canonical Output:** 27,700 rows across 554 valid dates, 575 provisional `song_id`s
- **Quality Flags:** 1,162 total flags (`100` double-snapshot quarantine, `106` popularity zero, `956` single-multitrack, `0` duration outliers)
