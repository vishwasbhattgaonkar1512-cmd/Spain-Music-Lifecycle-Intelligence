# Song Identity Audit

- **Raw Unique Songs:** 545 → **Normalized:** 538
- **Raw Unique Artists:** 306 → **Normalized:** 301
- **Provisional `song_id`s (`normalized_song||normalized_artist`):** 575
- **Variants Needing Review:** 8
- **Method:** NFKC normalization, whitespace trim/collapse, lowercase. No automatic fuzzy merging.
- **Mapping:** `data/interim/song_identity_mapping.csv`.
