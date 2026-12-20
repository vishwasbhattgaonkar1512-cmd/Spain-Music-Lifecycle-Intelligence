# Phase 03 Analytical Data Model & Grains

## 1. Observation-Continuity Policy
Invalid/unobserved dates (`2025-03-01` quarantined; `2025-03-14`, `2025-03-25`, `2025-07-11`, `2025-08-13` missing) are treated as observation gaps. Transitions spanning any gap are labeled `uncertain_gap` and excluded from confirmed entries/exits.

## 2. Three Primary Analytical Grains
1. **Song-level (`song_id`):** One record per provisional song identity (575 songs). Used for overall persistence, content metadata comparisons, and first-spell survival analysis.
2. **Song-spell-level (`spell_id`):** One record per continuous, confirmed playlist spell. Used for spell duration, entry/exit rank, re-entry behaviour, and first vs subsequent spell comparisons.
3. **Song-date-level (`song_id`, `date_standardized`):** One record per song per valid chart date (27,700 rows). Used for daily lifecycle classification, rank movement, and rolling trends.
