"""Page 04: Song Lifecycle Explorer."""

import plotly.express as px
import streamlit as st

from app.services.data_service import load_csv
from app.theme import apply_theme

apply_theme()
st.title("Song Lifecycle Explorer")

lc = load_csv("song_date_lifecycle.csv")
spells = load_csv("song_spells.csv")

song_ids = sorted(lc["song_id"].unique())
selected_song = st.selectbox("Select Provisional Song ID", song_ids)

s_lc = lc[lc["song_id"] == selected_song].sort_values("date_standardized")
s_sp = spells[spells["song_id"] == selected_song].sort_values("spell_number")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Observed Days", f"{len(s_lc)}")
c2.metric("Best Position", f"#{int(s_lc['position'].min())}")
c3.metric("Confirmed Spells", f"{len(s_sp)}")
c4.metric("Latest Stage", str(s_lc["lifecycle_stage"].iloc[-1]))

fig = px.scatter(s_lc, x="date_standardized", y="position", color="lifecycle_stage", title=f"Lifecycle Trajectory: {selected_song}", template="plotly_dark")
fig.update_yaxes(autorange="reversed", range=[51, 0])
st.plotly_chart(fig, use_container_width=True)

st.subheader("Spell History")
st.dataframe(s_sp[["spell_number", "spell_start_date", "spell_end_date", "observed_days", "best_position", "spell_status", "confirmed_exit"]], use_container_width=True)
