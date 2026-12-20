"""Cached data and model loading service for the SMLI Streamlit application."""

from __future__ import annotations

import json
import pickle
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st

PROCESSED_DIR = Path("data/processed")
REPORTS_DIR = Path("reports")
MODELS_DIR = Path("models/phase_04")


def has_csv(filename: str) -> bool:
    """Return True if a processed CSV exists on disk."""
    return (PROCESSED_DIR / filename).exists()


@st.cache_data(show_spinner=False)
def load_csv(filename: str) -> pd.DataFrame:
    """Load a processed CSV safely with clear error reporting."""
    path = PROCESSED_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Required dataset not found: {path}")
    return pd.read_csv(path)


@st.cache_data(show_spinner=False)
def load_json_report(filename: str) -> dict[str, Any]:
    """Load a JSON summary report."""
    path = REPORTS_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Required report not found: {path}")
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


@st.cache_resource(show_spinner=False)
def load_h7_model() -> Any:
    """Load the frozen calibrated H=7 exit-risk model."""
    path = MODELS_DIR / "best_model_h7.pkl"
    if not path.exists():
        raise FileNotFoundError(f"Model artifact not found: {path}")
    with path.open("rb") as f:
        return pickle.load(f)
