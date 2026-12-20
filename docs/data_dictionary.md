# Canonical Data Dictionary

1. `data/processed/chart_observations.csv` (27,700 rows): One song-position observation per canonical chart date. Includes `_raw_row_id`, `date_standardized`, `date`, `position`, `song`, `artist`, `normalized_song`, `normalized_artist`, `song_id`, metadata, and quality flags.
2. `data/processed/daily_chart_metadata.csv` (554 rows): One record per valid observed chart date.
3. `data/processed/song_master.csv` (575 rows): One record per provisional `song_id`.
4. `data/processed/data_quality_flags.csv` (1,162 rows): Row-level quality flags referencing `_raw_row_id`.
5. `data/processed/observation_calendar.csv` (559 rows): Full calendar from `2024-05-18` to `2025-11-27` with gap-adjacency flags.
