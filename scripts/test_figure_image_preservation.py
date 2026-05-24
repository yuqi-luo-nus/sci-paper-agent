#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Smoke tests for figure markdown preservation and image-path gating."""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from paper_generation_quality import validate_figure_images  # noqa: E402
from sci_figure_pipeline import (  # noqa: E402
    deduplicate_figure_legends_preserve_images,
    embed_figures_in_manuscript,
    image_path_validation,
)


def assert_true(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def figure_index(count: int = 2) -> dict:
    return {
        "figure_index": [
            {
                "figure_number": f"Figure {idx}",
                "number": idx,
                "filename": f"figure{idx}.png",
                "markdown_path": f"figures/figure{idx}.png",
                "caption": f"Caption {idx}",
                "status": "present",
            }
            for idx in range(1, count + 1)
        ]
    }


def make_run_dir() -> Path:
    root = Path(tempfile.mkdtemp(prefix="figure_gate_"))
    figures = root / "figures"
    figures.mkdir(parents=True, exist_ok=True)
    for idx in (1, 2):
        (figures / f"figure{idx}.png").write_bytes(b"\x89PNG\r\n\x1a\n")
    (figures / "figure_index.json").write_text(json.dumps(figure_index(), indent=2), encoding="utf-8")
    return root


def test_embed_and_dedup_preserve_images() -> None:
    root = make_run_dir()
    manuscript = "## Figure Legends\n\nFigure 1. Caption 1\nFigure 1. Caption 1\nFigure 2. Caption 2\n\n## References\n1. Ref. DOI: 10.1000/x. PMID: 1.\n"
    embedded = embed_figures_in_manuscript(manuscript, figure_index())
    cleaned = deduplicate_figure_legends_preserve_images(embedded)
    assert_true(cleaned.count("![Figure 1](figures/figure1.png)") == 1, "Figure 1 image markdown should be retained once")
    assert_true(cleaned.count("![Figure 2](figures/figure2.png)") == 1, "Figure 2 image markdown should be retained once")
    assert_true(cleaned.count("Figure 1. Caption 1") == 1, "duplicate caption should be removed")
    gate = image_path_validation(cleaned, figure_index(), root)
    assert_true(gate["passed"], "valid embedded images should pass image_path_validation")


def test_broken_path_fails_gate() -> None:
    root = make_run_dir()
    (root / "figures" / "figure2.png").unlink()
    manuscript = "## Figure Legends\n\n![Figure 1](figures/figure1.png)\n\nFigure 1. Caption 1\n\n![Figure 2](figures/figure2.png)\n\nFigure 2. Caption 2\n"
    gate = validate_figure_images(manuscript, root)
    assert_true(not gate["passed"], "broken image path should fail Figure Image Gate")
    assert_true("figures/figure2.png" in gate["broken_paths"], "broken path should be reported")


def test_caption_without_image_fails_gate() -> None:
    root = make_run_dir()
    manuscript = "## Figure Legends\n\nFigure 1. Caption 1\n\n## References\n1. Ref. DOI: 10.1000/x. PMID: 1.\n"
    gate = validate_figure_images(manuscript, root)
    assert_true(not gate["passed"], "caption without image markdown should fail")
    assert_true("Figure 1" in gate["missing_images"], "missing figure number should be reported")


def test_references_and_body_untouched() -> None:
    manuscript = (
        "## Introduction\nIntro sentence.\n\n"
        "## Figure Legends\n\n![Figure 1](figures/figure1.png)\n\nFigure 1. Caption 1\nFigure 1. Caption 1\n\n"
        "## References\n1. Author A. Real paper. Journal. 2024. DOI: 10.1000/ref. PMID: 123.\n"
    )
    cleaned = deduplicate_figure_legends_preserve_images(manuscript)
    assert_true("## Introduction\nIntro sentence." in cleaned, "Introduction should not be changed")
    assert_true("PMID: 123" in cleaned, "References should not be changed")


def main() -> int:
    tests = [
        test_embed_and_dedup_preserve_images,
        test_broken_path_fails_gate,
        test_caption_without_image_fails_gate,
        test_references_and_body_untouched,
    ]
    for test in tests:
        test()
        print(f"PASS {test.__name__}")
    print("All figure image preservation tests passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
