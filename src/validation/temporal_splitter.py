"""Chronological train/validation/test splitter with temporal purge/embargo."""

from __future__ import annotations

from typing import Any

import pandas as pd


def assign_chronological_splits(
    dates: pd.Series,
    train_frac: float = 0.60,
    val_frac: float = 0.20,
    embargo_valid_days: int = 7,
) -> tuple[pd.Series, dict[str, Any]]:
    """Assign 'train', 'val', 'test', or 'embargo' strictly chronologically."""
    unique_dates = sorted(dates.unique())
    n = len(unique_dates)
    train_end_idx = int(n * train_frac)
    val_start_idx = train_end_idx + embargo_valid_days
    val_end_idx = val_start_idx + int(n * val_frac)
    test_start_idx = val_end_idx + embargo_valid_days

    date_to_split: dict[str, str] = {}
    for i, d in enumerate(unique_dates):
        if i < train_end_idx:
            date_to_split[d] = "train"
        elif i < val_start_idx:
            date_to_split[d] = "embargo"
        elif i < val_end_idx:
            date_to_split[d] = "val"
        elif i < test_start_idx:
            date_to_split[d] = "embargo"
        else:
            date_to_split[d] = "test"

    split_series = dates.map(date_to_split)
    info = {
        "total_unique_dates": n,
        "embargo_valid_days": embargo_valid_days,
        "train_dates": (unique_dates[0], unique_dates[train_end_idx - 1]),
        "val_dates": (unique_dates[val_start_idx], unique_dates[val_end_idx - 1]),
        "test_dates": (unique_dates[test_start_idx], unique_dates[-1]),
    }
    return split_series, info
