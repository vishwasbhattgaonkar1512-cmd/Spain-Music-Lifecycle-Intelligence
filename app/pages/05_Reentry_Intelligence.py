"""Page 05: Re-entry Intelligence."""

import plotly.express as px
import streamlit as st

from app.services.data_service import load_csv, load_json_report
from app.theme import apply_theme

apply_theme()
st.title("Re-entry Intelligence")

reentry = load_csv("song_reentry_metrics.csv")
p3 = load_json_report("phase_03_summary.json")

c1, c2, c3 = st.columns(3)
c1.metric("Confirmed Re-entry Events", f"{p3['reentry']['confirmed_reentry_events']:,}")
c2.metric("Songs with Confirmed Re-entry", f"{p3['reentry']['songs_with_confirmed_reentry']:,}")
c3.metric("Median Confirmed Gap", f"{p3['reentry']['median_gap_days_confirmed']:.1f} d")

conf = reentry[reentry["reentry_type"] == "confirmed_reentry"]
fig = px.histogram(conf, x="gap_days", nbins=30, title="Confirmed Re-entry Gap Duration (Days)", template="plotly_dark")
st.plotly_chart(fig, use_container_width=True)

st.dataframe(conf.sort_values("gap_days", ascending=False).head(25), use_container_width=True)
