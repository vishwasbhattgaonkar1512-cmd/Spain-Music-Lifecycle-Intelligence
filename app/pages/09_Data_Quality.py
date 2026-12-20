"""Page 09: Data Quality & Governance."""

import streamlit as st

from app.services.data_service import load_csv, load_json_report
from app.theme import apply_theme

apply_theme()
st.title("Data Quality & Governance")

manifest = load_json_report("preprocessing_manifest.json")
flags = load_csv("data_quality_flags.csv")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Raw Rows", f"{manifest['raw_dataset']['row_count']:,}")
c2.metric("Canonical Rows", f"{manifest['output_row_counts']['chart_observations']:,}")
c3.metric("Quarantined Rows", f"{manifest['output_row_counts']['quarantined_rows']:,}")
c4.metric("Quality Flags", f"{len(flags):,}")

st.markdown("""
### Disclosed Data Limitations
- **2025-03-01 Double Snapshot:** Quarantined (100 rows: 15 exact duplicates, 35 conflicting records).
- **4 Missing Calendar Dates:** `2025-03-14`, `2025-03-25`, `2025-07-11`, `2025-08-13` (treated as `uncertain_gap`).
- **Popularity Provenance:** 106 `popularity == 0` rows; historical provenance unverified, excluded from primary predictive models.
- **Provisional Song Identities:** 575 `song_id`s derived from normalized `song || artist` (no authoritative Spotify track ID).
""")

st.dataframe(flags["issue_code"].value_counts().rename_axis("issue_code").reset_index(name="count"), use_container_width=True)
