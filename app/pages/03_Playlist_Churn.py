"""Page 03: Playlist Churn Intelligence."""

import plotly.express as px
import streamlit as st

from app.services.data_service import load_csv
from app.theme import apply_theme

apply_theme()
st.title("Playlist Churn Intelligence")
st.caption("Uncertain transitions across the 5 observation gaps (including quarantined 2025-03-01) are excluded from confirmed entries/exits.")

daily = load_csv("daily_churn_metrics.csv")
monthly = load_csv("monthly_churn_metrics.csv")
conf = daily[daily["transition_status"] == "confirmed_continuous"]

fig1 = px.line(conf, x="date", y="jaccard_similarity", title="Daily Jaccard Similarity (Confirmed Transitions)", template="plotly_dark")
st.plotly_chart(fig1, use_container_width=True)

fig2 = px.bar(monthly, x="month", y=["total_entries", "total_exits"], barmode="group", title="Monthly Confirmed Entries vs Exits", template="plotly_dark")
st.plotly_chart(fig2, use_container_width=True)

st.download_button(
    "Export Daily Churn Metrics (CSV)",
    data=daily.to_csv(index=False).encode("utf-8"),
    file_name="smli_daily_churn_metrics.csv",
    mime="text/csv",
)
