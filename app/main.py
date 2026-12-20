"""Main entry point for the Spain Music Lifecycle Intelligence (SMLI) platform."""

from __future__ import annotations

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from app.services.data_service import load_csv, load_json_report
from app.theme import apply_theme

st.set_page_config(
    page_title="Spain Music Lifecycle Intelligence (SMLI)",
    page_icon="🎵",
    layout="wide",
    initial_sidebar_state="expanded",
)
apply_theme()

st.title("Spain Music Lifecycle Intelligence (SMLI)")
st.markdown(
    '<div class="smli-banner"><strong>Atlantic Recording Corporation — Spain Top 50 Market Intelligence</strong><br>'
    "Historical observation period: 2024-05-18 to 2025-11-27. Chart positions represent observed rankings, not streaming volume or revenue.</div>",
    unsafe_allow_html=True,
)

try:
    songs = load_csv("song_master.csv")
    p3 = load_json_report("phase_03_summary.json")
    manifest = load_json_report("preprocessing_manifest.json")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Canonical Observations", f"{manifest['output_row_counts']['chart_observations']:,}")
    c2.metric("Valid Chart Dates", f"{p3['churn']['total_valid_dates']:,}")
    c3.metric("Provisional Song IDs", f"{len(songs):,}")
    c4.metric("Confirmed Re-entries", f"{p3['reentry']['confirmed_reentry_events']:,}")

    st.info("Use the sidebar navigation to explore all 10 analytical, predictive, and governance modules.")
except FileNotFoundError as exc:
    st.error(f"Missing required artifact: {exc}")
