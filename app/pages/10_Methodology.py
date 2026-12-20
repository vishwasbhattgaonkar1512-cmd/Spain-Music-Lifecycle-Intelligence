"""Page 10: Research Methodology."""

import streamlit as st

from app.theme import apply_theme

apply_theme()
st.title("Research Methodology")

with st.expander("1. Observation-Continuity & Gap Policy", expanded=True):
    st.write("Missing or quarantined dates are never bridged or treated as confirmed exits. Transitions across gaps are labeled `uncertain_gap`.")
with st.expander("2. Song Spells & Re-entry"):
    st.write("Songs are segmented into continuous spells. Re-entries are counted only after a confirmed exit on a valid observation date.")
with st.expander("3. Point-in-Time Lifecycle & Leakage Prevention"):
    st.write("All lifecycle stages and exit-risk features use only information available on or before the prediction date `t`.")
with st.expander("4. Chronological Validation & Calibration"):
    st.write("Expanding/chronological train-val-test splits with a 7-valid-day embargo; probabilities calibrated on validation set only.")
