"""Page 06: Predictive Exit-Risk Monitor (Historical Point-in-Time)."""

import streamlit as st

from app.services.data_service import load_csv
from app.theme import apply_theme

apply_theme()
st.title("Predictive Exit-Risk Monitor (Historical)")
st.warning("Historical backtest exploration only. Not a live Spotify API feed or real-time operational forecast.")

preds = load_csv("final_holdout_predictions.csv")
dates = sorted(preds["date_standardized"].unique(), reverse=True)
selected_date = st.selectbox("Select Holdout Prediction Date (H=7 Valid Days)", dates)

day_df = preds[preds["date_standardized"] == selected_date].sort_values("y_prob_calibrated", ascending=False)

c1, c2, c3 = st.columns(3)
c1.metric("Charting Songs Evaluated", f"{len(day_df)}")
c2.metric("High Risk (>=0.35)", f"{(day_df['risk_tier'] == 'High Risk').sum()}")
c3.metric("Observed 7d Exits", f"{int(day_df['y_true'].sum())}")

st.dataframe(
    day_df[["song_id", "position", "y_prob_calibrated", "risk_tier", "y_true"]].rename(
        columns={"y_prob_calibrated": "exit_prob_7d", "y_true": "actual_exit_7d"}
    ),
    use_container_width=True,
)

st.download_button(
    "Export Holdout Predictions (CSV)",
    data=preds.to_csv(index=False).encode("utf-8"),
    file_name="smli_holdout_predictions_h7.csv",
    mime="text/csv",
)
