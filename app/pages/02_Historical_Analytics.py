"""Page 02: Historical Analytics."""

import plotly.express as px
import streamlit as st

from app.services.data_service import load_csv
from app.theme import apply_theme

apply_theme()
st.title("Historical Analytics")

obs = load_csv("chart_observations.csv")
songs = load_csv("song_master.csv")

artist_list = sorted(obs["normalized_artist"].unique())
selected_artist = st.selectbox("Filter by Artist (Normalized)", ["All"] + artist_list)

filtered = obs if selected_artist == "All" else obs[obs["normalized_artist"] == selected_artist]
song_options = sorted(filtered["song_id"].unique())
selected_songs = st.multiselect("Select Songs to Compare", song_options, default=song_options[:3])

if selected_songs:
    sub = filtered[filtered["song_id"].isin(selected_songs)].sort_values("date_standardized")
    fig = px.line(sub, x="date_standardized", y="position", color="song_id", title="Chart Position Trajectory (1 = Top)", template="plotly_dark")
    fig.update_yaxes(autorange="reversed", range=[51, 0])
    st.plotly_chart(fig, use_container_width=True)

st.download_button(
    "Export Filtered Observations (CSV)",
    data=filtered.to_csv(index=False).encode("utf-8"),
    file_name="smli_filtered_chart_observations.csv",
    mime="text/csv",
)
