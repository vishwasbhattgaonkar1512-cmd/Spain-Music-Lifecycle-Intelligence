"""Regression tests for Phase 07 presentation generation."""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation

from src.reporting.generate_presentation import build_presentation


def test_presentation_generates_15_slides(tmp_path: Path) -> None:
    out = build_presentation(tmp_path / "test_pres.pptx")
    assert out.exists()
    prs = Presentation(out)
    assert len(prs.slides) == 15
