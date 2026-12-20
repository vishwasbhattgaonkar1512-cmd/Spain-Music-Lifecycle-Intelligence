"""Enterprise dark-navy theme configuration for SMLI."""

from __future__ import annotations

import streamlit as st

CUSTOM_CSS = """
<style>
    .stApp {
        background-color: #0e1117;
        color: #e6edf3;
    }
    [data-testid="stMetricValue"] {
        font-size: 1.6rem;
        font-weight: 600;
        color: #58a6ff;
    }
    .smli-banner {
        padding: 0.75rem 1rem;
        border-left: 4px solid #58a6ff;
        background-color: #161b22;
        border-radius: 4px;
        margin-bottom: 1rem;
    }
</style>
"""


def apply_theme() -> None:
    """Apply consistent enterprise styling."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
