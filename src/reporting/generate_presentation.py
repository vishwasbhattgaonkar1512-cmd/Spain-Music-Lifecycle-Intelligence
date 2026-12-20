"""Generate the 15-slide 16:9 SMLI final presentation."""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

BG_COLOR = RGBColor(14, 17, 23)
TITLE_COLOR = RGBColor(88, 166, 255)
TEXT_COLOR = RGBColor(230, 237, 243)
MUTED_COLOR = RGBColor(139, 148, 158)


def _style_slide(slide) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = BG_COLOR


def _add_bullets(slide, title: str, bullets: list[str], image_path: str | None = None) -> None:
    _style_slide(slide)
    tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.4), Inches(12.1), Inches(0.8))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = TITLE_COLOR

    width = Inches(6.2) if image_path and Path(image_path).exists() else Inches(12.0)
    body = slide.shapes.add_textbox(Inches(0.6), Inches(1.4), width, Inches(5.5))
    btf = body.text_frame
    btf.word_wrap = True
    for i, b in enumerate(bullets):
        bp = btf.paragraphs[0] if i == 0 else btf.add_paragraph()
        bp.text = f"• {b}"
        bp.font.size = Pt(16)
        bp.font.color.rgb = TEXT_COLOR
        bp.space_after = Pt(10)

    if image_path and Path(image_path).exists():
        slide.shapes.add_picture(image_path, Inches(7.0), Inches(1.5), width=Inches(5.8))


def build_presentation(output_path: str | Path = "reports/final_project_presentation.pptx") -> Path:
    """Create and save the 15-slide 16:9 presentation."""
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # Slide 1: Title
    s1 = prs.slides.add_slide(blank)
    _style_slide(s1)
    tbox = s1.shapes.add_textbox(Inches(0.8), Inches(2.2), Inches(11.7), Inches(3.0))
    ttf = tbox.text_frame
    ttf.word_wrap = True
    p1 = ttf.paragraphs[0]
    p1.text = "Spain Music Lifecycle Intelligence (SMLI)"
    p1.font.size = Pt(40)
    p1.font.bold = True
    p1.font.color.rgb = TITLE_COLOR
    p2 = ttf.add_paragraph()
    p2.text = "A Data-Driven Framework for Playlist Rotation Analysis, Song Lifecycle Modelling and Predictive Chart-Exit Risk Assessment"
    p2.font.size = Pt(20)
    p2.font.color.rgb = TEXT_COLOR
    p2.space_before = Pt(16)
    p3 = ttf.add_paragraph()
    p3.text = "Atlantic Recording Corporation — Spain Top 50 Market Intelligence (2024-05-18 to 2025-11-27)"
    p3.font.size = Pt(14)
    p3.font.color.rgb = MUTED_COLOR
    p3.space_before = Pt(24)

    slides_spec = [
        ("2. Business Problem & Motivation", [
            "Music charts are dynamic ranking systems where songs enter, mature, decline, and re-enter.",
            "Chart positions are ordinal rankings, not direct measurements of streaming volume or revenue.",
            "Monitoring rotation, lifecycle maturity, and short-term exit risk supports A&R and promo prioritization.",
            "Requires strict temporal governance so missing dates are not misclassified as exits.",
        ], None),
        ("3. Project Objectives & Research Questions", [
            "Playlist Churn: Quantify daily/monthly turnover, Jaccard similarity, and rank movement.",
            "Song Spells & Re-entry: Separate continuous spells from confirmed exits and re-entries.",
            "Lifecycle Classification: Point-in-time song-date stages without future leakage.",
            "Statistical & Survival Analysis: Hypothesis tests (H1-H4) and Kaplan-Meier persistence.",
            "Predictive Exit-Risk: Chronological H1/H3/H7 exit-risk probability estimation.",
        ], None),
        ("4. Dataset Overview", [
            "Source: data/raw/Atlantic_Spain.csv (27,800 raw rows x 10 columns).",
            "Canonical Observations: 27,700 rows across 554 valid dates (2024-05-18 to 2025-11-27).",
            "Provisional Song Identities: 575 normalized song_ids.",
            "Data-Quality Disclosure: March 1, 2025 (100 rows) quarantined due to conflicting snapshots.",
            "4 missing calendar dates: 2025-03-14, 2025-03-25, 2025-07-11, 2025-08-13.",
        ], None),
        ("5. Data Engineering & Quality Governance", [
            "Immutable raw CSV with SHA-256 lineage manifest (preprocessing_manifest.json).",
            "2025-03-01 double snapshot (15 exact dups, 35 conflicting) quarantined per config.",
            "NFKC, case, and whitespace normalization for provisional song_id (8 variants flagged).",
            "106 popularity == 0 rows flagged and excluded from primary predictive modeling.",
        ], None),
        ("6. System Architecture", [
            "Modular Python pipeline: src/data -> src/validation -> src/preprocessing -> Phase 03/04.",
            "5 canonical processed datasets + 12 analytical outputs.",
            "Frozen calibrated RandomForest artifact (models/phase_04/best_model_h7.pkl).",
            "10-page interactive Streamlit decision-support application (app/main.py).",
        ], "reports/figures/phase_06/system_architecture.png"),
        ("7. Playlist Rotation Intelligence", [
            "548 confirmed continuous daily transitions (5 uncertain_gap transitions excluded).",
            "Mean Jaccard Similarity: 0.9373 (high day-to-day stability).",
            "Mean Daily Entries / Exits: 1.72 songs/day.",
            "Mean Replacement Ratio: 3.44% daily turnover.",
        ], "reports/figures/phase_03/01_daily_jaccard_similarity.png"),
        ("8. Song Lifecycle & Re-entry Intelligence", [
            "1,243 total spells across 575 songs (median observed duration: 8.0 days).",
            "386 confirmed re-entry events across 183 songs (median gap: 3.0 days).",
            "Left-censored (50) and right-censored (50) spells explicitly tracked.",
            "Point-in-time stages: Mature (9,705), Decline (8,193), Growth (4,214), Peak (3,901).",
        ], "reports/figures/phase_03/03_spell_duration_distribution.png"),
        ("9. Statistical & Survival Analysis", [
            "H1 (Initial rank vs persistence, n=525): Spearman rho = -0.133, p_FDR = 0.0030.",
            "H2 (Album vs Single, n=575): Mann-Whitney r_rb = 0.262, p_FDR = 1.04e-7.",
            "H3 (Explicit vs Non-explicit, n=575): p_FDR = 0.2392 (not significant).",
            "H4 (First vs Re-entry spell, paired n=183): Wilcoxon median diff 4.0d, p_FDR = 5.84e-8.",
            "Kaplan-Meier (n=525): Median 7d (Single 13d vs Album 6d, log-rank p = 0.00026).",
        ], "reports/figures/phase_03/05_kaplan_meier_survival.png"),
        ("10. Predictive Modelling Framework", [
            "Targets: Confirmed exit within H=1, H=3, H=7 valid observation days.",
            "23 point-in-time features (rank, persistence, market churn, metadata, lifecycle).",
            "Popularity excluded due to unverified historical provenance.",
            "Chronological Train/Val/Holdout splits with 7-valid-day embargo; zero leakage.",
        ], None),
        ("11. Predictive Model Performance (H7 Holdout)", [
            "Selected Model: RandomForest calibrated on validation set (FrozenEstimator).",
            "H=7 Holdout (n=4,550, prevalence 17.80%): ROC-AUC = 0.9017, PR-AUC = 0.6580, Brier = 0.0930.",
            "H=3 Holdout (prevalence 10.25%): ROC-AUC = 0.8884, PR-AUC = 0.4683, Brier = 0.0710.",
            "H=1 Holdout (prevalence 4.43%): ROC-AUC = 0.9038, PR-AUC = 0.3716, Brier = 0.0346.",
        ], "reports/figures/phase_04/01_holdout_roc_h7.png"),
        ("12. Model Explainability (H7 Permutation)", [
            "1. position: 0.0890 (+/- 0.0061)",
            "2. prev_position: 0.0142 (+/- 0.0074)",
            "3. hist_total_obs_days: 0.0126 (+/- 0.0016)",
            "4. worst_pos_to_date: 0.0123 (+/- 0.0033)",
            "5. rolling_std_pos_7d: 0.0107 (+/- 0.0015)",
            "Note: Predictive associations only, not causal drivers.",
        ], "reports/figures/phase_04/04_feature_importance_h7.png"),
        ("13. Streamlit Decision-Support Dashboard", [
            "10-page enterprise dark-navy application (app/main.py):",
            "01 Executive Overview | 02 Historical Analytics | 03 Playlist Churn",
            "04 Song Lifecycle | 05 Re-entry Intelligence | 06 Exit-Risk Monitor",
            "07 Model Performance | 08 Model Explainability | 09 Data Quality | 10 Methodology",
            "Note: Illustration via system architecture (live browser screenshots not captured).",
        ], "reports/figures/phase_06/system_architecture.png"),
        ("14. Limitations & Future Scope", [
            "Provisional song_id without authoritative Spotify track IDs.",
            "Unverified historical popularity provenance; 2025-03-01 quarantined.",
            "No streaming volume, listener counts, or live Spotify API integration.",
            "Historical backtesting is not a live operational guarantee.",
            "Future: Track ID enrichment, external market validation, live API pipeline.",
        ], None),
        ("15. Conclusion", [
            "Delivered a reproducible, leakage-free music lifecycle intelligence platform.",
            "19/19 automated Pytest checks passing; all modules compile cleanly.",
            "Full academic paper, reproduction guide, and 10-page Streamlit app.",
            "Thank You — Questions & Discussion",
        ], None),
    ]

    for title, bullets, img in slides_spec:
        _add_bullets(prs.slides.add_slide(blank), title, bullets, img)

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(out)
    return out


if __name__ == "__main__":
    p = build_presentation()
    print(f"Saved {p}")
