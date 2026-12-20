"""Page 01: Executive Overview."""

import plotly.express as px
import streamlit as st

from app.services.data_service import load_csv, load_json_report
from app.theme import apply_theme

apply_theme()
st.title("Executive Overview")

songs = load_csv("song_master.csv")
monthly = load_csv("monthly_churn_metrics.csv")
lc_sum = load_csv("song_lifecycle_summary.csv")
p3 = load_json_report("phase_03_summary.json")
manifest = load_json_report("preprocessing_manifest.json")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Unique Songs (Provisional)", f"{len(songs):,}")
c2.metric("Unique Artists (Normalized)", f"{songs['normalized_artist'].nunique():,}")
c3.metric("Avg Daily Turnover", f"{p3['churn']['mean_replacement_ratio']*100:.2f}%")
c4.metric("Avg Jaccard Similarity", f"{p3['churn']['mean_jaccard_similarity']:.4f}")

c5, c6, c7, c8 = st.columns(4)
c5.metric("Valid Chart Dates", f"{p3['churn']['total_valid_dates']:,}")
c6.metric("Canonical Observations", f"{manifest['output_row_counts']['chart_observations']:,}")
c7.metric("Median Spell Duration", f"{p3['spells']['median_observed_days']:.1f} d")
c8.metric("Confirmed Re-entries", f"{p3['reentry']['confirmed_reentry_events']:,}")

col_l, col_r = st.columns(2)
with col_l:
    fig = px.bar(monthly, x="month", y="total_entries", title="Monthly Confirmed Chart Entries", template="plotly_dark")
    st.plotly_chart(fig, use_container_width=True)
with col_r:
    fig2 = px.bar(lc_sum, x="share_pct", y="lifecycle_stage", orientation="h", title="Lifecycle Stage Distribution (%)", template="plotly_dark")
    st.plotly_chart(fig2, use_container_width=True)

st.subheader("Top 10 Most Persistent Songs (Observed Chart Days)")
st.dataframe(songs.sort_values("observed_chart_days", ascending=False).head(10)[["normalized_song", "normalized_artist", "observed_chart_days", "album_type", "is_explicit"]], use_container_width=True)
