"""Page 08: Model Explainability."""

import plotly.express as px
import streamlit as st

from app.services.data_service import load_csv
from app.theme import apply_theme

apply_theme()
st.title("Model Explainability")
st.info("Permutation importance measures predictive attribution on the validation set, not causal effect.")

imp = load_csv("feature_importance.csv")
fig = px.bar(
    imp.head(15).iloc[::-1],
    x="importance_mean",
    y="feature",
    orientation="h",
    error_x="importance_std",
    title="Top 15 Permutation Feature Importances (H=7, PR-AUC)",
    template="plotly_dark",
)
st.plotly_chart(fig, use_container_width=True)
st.dataframe(imp, use_container_width=True)
