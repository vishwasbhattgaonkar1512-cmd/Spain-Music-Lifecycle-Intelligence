"""Statistical hypothesis testing (H1-H4) with effect sizes and BH FDR correction."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests


def _rank_biserial_from_u(u_stat: float, n1: int, n2: int) -> float:
    """Compute rank-biserial correlation effect size from Mann-Whitney U."""
    return float(1.0 - (2.0 * u_stat) / (n1 * n2))


def run_hypothesis_tests(
    content_df: pd.DataFrame,
    reentry_df: pd.DataFrame,
) -> pd.DataFrame:
    """Execute H1-H4 with appropriate non-parametric tests, effect sizes, and BH correction."""
    results: list[dict[str, Any]] = []

    # Exclude left-censored songs for H1 (true entry rank unknown)
    non_lc = content_df[~content_df["left_censored"].fillna(False)].copy()

    # H1: Initial observed rank vs observed persistence (Spearman)
    rho, p_h1 = stats.spearmanr(non_lc["first_position"], non_lc["observed_chart_days"])
    results.append(
        {
            "hypothesis_id": "H1",
            "description": "Initial observed rank vs observed persistence (non-left-censored)",
            "unit_of_analysis": "song_id",
            "test_name": "Spearman rank correlation",
            "n_total": int(len(non_lc)),
            "statistic": float(rho),
            "p_value": float(p_h1),
            "effect_size_name": "spearman_rho",
            "effect_size": float(rho),
        }
    )

    # H2: Album vs Single observed persistence (Mann-Whitney U)
    alb = content_df.loc[content_df["album_type"] == "album", "observed_chart_days"]
    sng = content_df.loc[content_df["album_type"] == "single", "observed_chart_days"]
    u_h2, p_h2 = stats.mannwhitneyu(alb, sng, alternative="two-sided")
    results.append(
        {
            "hypothesis_id": "H2",
            "description": "Album vs Single observed chart days",
            "unit_of_analysis": "song_id",
            "test_name": "Mann-Whitney U",
            "n_total": int(len(alb) + len(sng)),
            "statistic": float(u_h2),
            "p_value": float(p_h2),
            "effect_size_name": "rank_biserial_r",
            "effect_size": _rank_biserial_from_u(u_h2, len(alb), len(sng)),
        }
    )

    # H3: Explicit vs Non-explicit observed persistence (Mann-Whitney U)
    exp_t = content_df.loc[content_df["is_explicit"] == True, "observed_chart_days"]
    exp_f = content_df.loc[content_df["is_explicit"] == False, "observed_chart_days"]
    u_h3, p_h3 = stats.mannwhitneyu(exp_t, exp_f, alternative="two-sided")
    results.append(
        {
            "hypothesis_id": "H3",
            "description": "Explicit vs Non-explicit observed chart days",
            "unit_of_analysis": "song_id",
            "test_name": "Mann-Whitney U",
            "n_total": int(len(exp_t) + len(exp_f)),
            "statistic": float(u_h3),
            "p_value": float(p_h3),
            "effect_size_name": "rank_biserial_r",
            "effect_size": _rank_biserial_from_u(u_h3, len(exp_t), len(exp_f)),
        }
    )

    # H4: First spell vs subsequent confirmed re-entry spell duration (Wilcoxon signed-rank, paired by song)
    if not reentry_df.empty:
        conf = reentry_df[reentry_df["reentry_type"] == "confirmed_reentry"]
        first_re = conf.sort_values("reentry_spell_number").groupby("song_id").first()
        if len(first_re) >= 5:
            stat_h4, p_h4 = stats.wilcoxon(
                first_re["prev_spell_days"], first_re["reentry_spell_days"], zero_method="wilcox"
            )
            diff = first_re["prev_spell_days"] - first_re["reentry_spell_days"]
            results.append(
                {
                    "hypothesis_id": "H4",
                    "description": "First spell vs first confirmed re-entry spell duration (paired by song)",
                    "unit_of_analysis": "song_id (paired)",
                    "test_name": "Wilcoxon signed-rank",
                    "n_total": int(len(first_re)),
                    "statistic": float(stat_h4),
                    "p_value": float(p_h4),
                    "effect_size_name": "median_diff_days",
                    "effect_size": float(np.median(diff)),
                }
            )

    res_df = pd.DataFrame(results)
    if not res_df.empty:
        _, p_adj, _, _ = multipletests(res_df["p_value"], method="fdr_bh")
        res_df["p_value_bh_fdr"] = p_adj
        res_df["significant_fdr_05"] = res_df["p_value_bh_fdr"] < 0.05
    return res_df
