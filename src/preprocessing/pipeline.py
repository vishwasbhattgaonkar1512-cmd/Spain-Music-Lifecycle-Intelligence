"""Reproducible Phase 02 preprocessing pipeline for SMLI."""

from __future__ import annotations

import json
import logging
import platform
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd
import yaml

from src.data.loader import compute_file_sha256, get_dataset_metadata, load_raw_dataset
from src.preprocessing.identity_resolution import resolve_song_identities
from src.validation.chart_validator import validate_chart_integrity
from src.validation.date_validator import parse_and_validate_dates
from src.validation.metadata_validator import validate_metadata
from src.validation.snapshot_audit import apply_snapshot_policy, audit_double_snapshot

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def load_config(config_path: str | Path = "config/data_quality.yaml") -> dict[str, Any]:
    """Load YAML configuration."""
    with Path(config_path).open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def build_daily_chart_metadata(
    canonical_df: pd.DataFrame,
    calendar_df: pd.DataFrame,
    snapshot_target_date: str,
    snapshot_treatment: str,
) -> pd.DataFrame:
    """Build Dataset B: daily_chart_metadata.csv."""
    d_str = canonical_df["date_parsed"].dt.strftime("%Y-%m-%d")
    daily = (
        canonical_df.assign(_date_str=d_str)
        .groupby("_date_str", as_index=False)
        .agg(
            observed_row_count=("position", "size"),
            unique_song_count=("song_id", "nunique"),
            min_pos=("position", "min"),
            max_pos=("position", "max"),
        )
        .rename(columns={"_date_str": "date"})
    )
    daily["position_completeness"] = (
        (daily["observed_row_count"] == 50) & (daily["min_pos"] == 1) & (daily["max_pos"] == 50)
    )
    daily = daily.drop(columns=["min_pos", "max_pos"])
    daily = daily.merge(
        calendar_df[["date", "is_observation_gap_adjacent", "status_reason"]],
        on="date",
        how="left",
    )
    daily["snapshot_status"] = daily["date"].map(
        lambda d: snapshot_treatment if d == snapshot_target_date else "canonical"
    )
    daily["data_quality_status"] = daily["position_completeness"].map(
        {True: "valid", False: "needs_review"}
    )
    return daily.sort_values("date").reset_index(drop=True)


def build_song_master(canonical_df: pd.DataFrame) -> pd.DataFrame:
    """Build Dataset C: song_master.csv."""
    work = canonical_df.assign(date_iso=canonical_df["date_parsed"].dt.strftime("%Y-%m-%d"))
    master = (
        work.groupby(["song_id", "normalized_song", "normalized_artist"], as_index=False)
        .agg(
            first_observed_date=("date_iso", "min"),
            last_observed_date=("date_iso", "max"),
            observed_chart_days=("date_iso", "nunique"),
            raw_title_variants=("song", "nunique"),
            raw_artist_variants=("artist", "nunique"),
            duration_ms=("duration_ms", "first"),
            album_type=("album_type", "first"),
            total_tracks=("total_tracks", "first"),
            is_explicit=("is_explicit", "first"),
        )
        .sort_values(["first_observed_date", "song_id"])
        .reset_index(drop=True)
    )
    return master


def build_data_quality_flags(
    flagged_df: pd.DataFrame,
    quarantined_df: pd.DataFrame,
    snapshot_target_date: str,
) -> pd.DataFrame:
    """Build Dataset D: data_quality_flags.csv."""
    rows: list[dict[str, Any]] = []

    for raw_id in quarantined_df["_raw_row_id"].tolist():
        rows.append(
            {
                "issue_code": "DOUBLE_SNAPSHOT_QUARANTINE",
                "severity": "Critical",
                "raw_row_id": int(raw_id),
                "description": f"Quarantined row from {snapshot_target_date} double snapshot.",
                "treatment": "excluded_from_primary_canonical",
                "resolution_status": "unresolved",
            }
        )

    flag_specs = [
        ("flag_popularity_zero", "POPULARITY_ZERO", "Medium", "popularity == 0 on chart", "flagged_unsuitable_for_model"),
        ("flag_duration_outlier", "DURATION_OUTLIER", "Low", "duration_ms outside [60s, 600s]", "flagged_preserved"),
        ("flag_single_multitrack", "SINGLE_MULTITRACK", "Low", "album_type=='single' with total_tracks>1", "flagged_preserved"),
    ]
    for col, code, sev, desc, treat in flag_specs:
        for raw_id in flagged_df.loc[flagged_df[col], "_raw_row_id"].tolist():
            rows.append(
                {
                    "issue_code": code,
                    "severity": sev,
                    "raw_row_id": int(raw_id),
                    "description": desc,
                    "treatment": treat,
                    "resolution_status": "flagged",
                }
            )

    return pd.DataFrame(
        rows,
        columns=["issue_code", "severity", "raw_row_id", "description", "treatment", "resolution_status"],
    )


def run_pipeline(config_path: str | Path = "config/data_quality.yaml") -> dict[str, Any]:
    """Execute the full Phase 02 pipeline and return execution summary."""
    cfg = load_config(config_path)
    raw_path = Path(cfg["paths"]["raw_csv"])
    interim_dir = Path(cfg["paths"]["interim_dir"])
    processed_dir = Path(cfg["paths"]["processed_dir"])
    reports_dir = Path(cfg["paths"]["reports_dir"])
    for d in (interim_dir, processed_dir, reports_dir):
        d.mkdir(parents=True, exist_ok=True)

    # 1-2. Load & schema check
    raw_df = load_raw_dataset(raw_path, required_columns=cfg["schema"]["required_columns"])
    raw_meta = get_dataset_metadata(raw_path, raw_df)

    # 3. Date validation
    snap_date = cfg["snapshot_policy"]["target_date"]
    snap_treatment = cfg["snapshot_policy"]["treatment"]
    quarantined_dates = {snap_date} if snap_treatment == "quarantine" else set()

    date_res = parse_and_validate_dates(
        raw_df,
        date_format=cfg["schema"]["date_format"],
        expected_daily_rows=cfg["schema"]["expected_daily_rows"],
        quarantined_dates=quarantined_dates,
    )

    # 4. March 1 snapshot audit & policy
    snap_audit = audit_double_snapshot(date_res.df, target_date=snap_date)
    canonical_df, quarantined_df = apply_snapshot_policy(
        date_res.df, target_date=snap_date, treatment=snap_treatment
    )

    # 5. Identity resolution
    canonical_df, identity_mapping, identity_summary = resolve_song_identities(canonical_df)

    # 6. Chart integrity validation
    chart_audit_df, chart_summary = validate_chart_integrity(
        canonical_df,
        expected_daily_rows=cfg["schema"]["expected_daily_rows"],
        pos_min=cfg["schema"]["valid_position_min"],
        pos_max=cfg["schema"]["valid_position_max"],
    )

    # 7. Metadata validation
    canonical_df, pop_zero_audit, meta_summary = validate_metadata(
        canonical_df,
        valid_album_types=tuple(cfg["metadata_policy"]["valid_album_types"]),
        duration_min_warn=cfg["metadata_policy"]["duration_ms_min_warn"],
        duration_max_warn=cfg["metadata_policy"]["duration_ms_max_warn"],
    )

    # 8. Build canonical datasets
    canonical_df["date_iso"] = canonical_df["date_parsed"].dt.strftime("%Y-%m-%d")
    chart_obs_cols = [
        "_raw_row_id", "date_iso", "date", "position", "song", "artist",
        "normalized_song", "normalized_artist", "song_id",
        "popularity", "duration_ms", "album_type", "total_tracks", "is_explicit", "album_cover_url",
        "flag_popularity_zero", "flag_duration_outlier", "flag_single_multitrack",
    ]
    chart_observations = (
        canonical_df[chart_obs_cols]
        .rename(columns={"date_iso": "date_standardized"})
        .sort_values(["date_standardized", "position"])
        .reset_index(drop=True)
    )
    daily_metadata = build_daily_chart_metadata(
        canonical_df, date_res.observation_calendar, snap_date, snap_treatment
    )
    song_master = build_song_master(canonical_df)
    quality_flags = build_data_quality_flags(canonical_df, quarantined_df, snap_date)
    obs_calendar = date_res.observation_calendar

    # 9. Export interim & processed datasets
    date_res.date_audit.to_csv(interim_dir / "date_audit.csv", index=False)
    snap_audit.comparison.to_csv(interim_dir / "march_01_snapshot_audit.csv", index=False)
    identity_mapping.to_csv(interim_dir / "song_identity_mapping.csv", index=False)
    chart_audit_df.to_csv(interim_dir / "chart_integrity_audit.csv", index=False)
    pop_zero_audit.to_csv(interim_dir / "popularity_zero_audit.csv", index=False)

    chart_observations.to_csv(processed_dir / "chart_observations.csv", index=False)
    daily_metadata.to_csv(processed_dir / "daily_chart_metadata.csv", index=False)
    song_master.to_csv(processed_dir / "song_master.csv", index=False)
    quality_flags.to_csv(processed_dir / "data_quality_flags.csv", index=False)
    obs_calendar.to_csv(processed_dir / "observation_calendar.csv", index=False)

    # 10. Manifest
    manifest = {
        "execution_timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "transformation_version": cfg["transformation_version"],
        "config_sha256": compute_file_sha256(config_path),
        "raw_dataset": raw_meta,
        "output_row_counts": {
            "chart_observations": int(len(chart_observations)),
            "quarantined_rows": int(len(quarantined_df)),
            "daily_chart_metadata": int(len(daily_metadata)),
            "song_master": int(len(song_master)),
            "data_quality_flags": int(len(quality_flags)),
            "observation_calendar": int(len(obs_calendar)),
        },
        "summaries": {
            "date_validation": date_res.summary,
            "march_01_snapshot": snap_audit.summary,
            "identity_resolution": identity_summary,
            "chart_integrity": chart_summary,
            "metadata_validation": meta_summary,
        },
        "environment": {
            "python_version": platform.python_version(),
            "pandas_version": pd.__version__,
        },
        "status": "success",
    }
    with (reports_dir / "preprocessing_manifest.json").open("w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    logger.info("Pipeline completed: %d canonical rows, %d quarantined rows.", len(chart_observations), len(quarantined_df))
    return manifest


if __name__ == "__main__":
    run_pipeline()
