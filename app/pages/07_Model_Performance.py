"""Page 07: Model Performance & Calibration."""

import streamlit as st

from app.services.data_service import load_csv, load_json_report
from app.theme import apply_theme

apply_theme()
st.title("Model Performance & Calibration")

comp = load_csv("model_comparison.csv")
p4 = load_json_report("phase_04_summary.json")

st.subheader("Chronological Split & Embargo")
st.json(p4["split_info"])

st.subheader("Validation Model Comparison (All Horizons)")
st.dataframe(comp, use_container_width=True)

st.subheader("Frozen Holdout Results (Calibrated RandomForest)")
rows = []
for h, info in p4["horizon_summaries"].items():
    rows.append({"horizon": h, "model": info["best_model"], **info["test_metrics_calibrated"]})
st.dataframe(rows, use_container_width=True)
