"""Forensic investigation and configurable handling of the March 1, 2025 double snapshot."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd


@dataclass(frozen=True)
class SnapshotAuditResult:
    """Outputs of the double-snapshot forensic audit."""

    target_date: str
    total_rows: int
    exact_duplicate_rows: int
    snapshot_a: pd.DataFrame
    snapshot_b: pd.DataFrame
    comparison: pd.DataFrame
    summary: dict[str, Any]


def audit_double_snapshot(
    df: pd.DataFrame,
    target_date: str = "2025-03-01",
    date_parsed_col: str = "date_parsed",
) -> SnapshotAuditResult:
    """Extract and compare the two 50-position snapshots on target_date."""
    mask = df[date_parsed_col].dt.strftime("%Y-%m-%d") == target_date
    sub = df.loc[mask].copy().sort_values("_raw_row_id").reset_index(drop=True)

    data_cols = [c for c in sub.columns if c not in {"_raw_row_id", date_parsed_col}]
    exact_dups = int(sub.duplicated(subset=data_cols).sum())

    half = len(sub) // 2
    snap_a = sub.iloc[:half].copy().reset_index(drop=True)
    snap_b = sub.iloc[half:].copy().reset_index(drop=True)

    comp = snap_a[["position", "song", "artist", "popularity"]].merge(
        snap_b[["position", "song", "artist", "popularity"]],
        on="position",
        how="outer",
        suffixes=("_snap_a", "_snap_b"),
    )
    comp["same_song"] = comp["song_snap_a"] == comp["song_snap_b"]
    comp["same_artist"] = comp["artist_snap_a"] == comp["artist_snap_b"]
    comp["same_popularity"] = comp["popularity_snap_a"] == comp["popularity_snap_b"]
    comp["is_identical_position_record"] = (
        comp["same_song"] & comp["same_artist"] & comp["same_popularity"]
    )

    songs_a = set(zip(snap_a["song"], snap_a["artist"]))
    songs_b = set(zip(snap_b["song"], snap_b["artist"]))

    summary = {
        "target_date": target_date,
        "total_rows": int(len(sub)),
        "exact_duplicate_rows": exact_dups,
        "identical_position_records": int(comp["is_identical_position_record"].sum()),
        "conflicting_position_records": int((~comp["is_identical_position_record"]).sum()),
        "songs_in_both_snapshots": int(len(songs_a & songs_b)),
        "songs_only_in_snapshot_a": int(len(songs_a - songs_b)),
        "songs_only_in_snapshot_b": int(len(songs_b - songs_a)),
        "materially_different": int((~comp["is_identical_position_record"]).sum()) > 0,
    }

    return SnapshotAuditResult(
        target_date=target_date,
        total_rows=int(len(sub)),
        exact_duplicate_rows=exact_dups,
        snapshot_a=snap_a,
        snapshot_b=snap_b,
        comparison=comp,
        summary=summary,
    )


def apply_snapshot_policy(
    df: pd.DataFrame,
    target_date: str = "2025-03-01",
    treatment: str = "quarantine",
    date_parsed_col: str = "date_parsed",
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Apply configured snapshot treatment ('quarantine', 'keep_first', 'keep_last')."""
    mask = df[date_parsed_col].dt.strftime("%Y-%m-%d") == target_date
    target_df = df.loc[mask].sort_values("_raw_row_id")
    other_df = df.loc[~mask]

    if treatment == "quarantine":
        return other_df.copy(), target_df.copy()
    if treatment == "keep_first":
        half = len(target_df) // 2
        kept = target_df.iloc[:half]
        rejected = target_df.iloc[half:]
        return pd.concat([other_df, kept], ignore_index=True), rejected.copy()
    if treatment == "keep_last":
        half = len(target_df) // 2
        kept = target_df.iloc[half:]
        rejected = target_df.iloc[:half]
        return pd.concat([other_df, kept], ignore_index=True), rejected.copy()
    raise ValueError(f"Unsupported snapshot treatment: {treatment!r}")
