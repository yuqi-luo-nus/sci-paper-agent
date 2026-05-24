#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Smoke tests for resolving original figure sources from text corpora."""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from sci_figure_pipeline import (
    extract_figures_from_source,
    resolve_original_figure_source,
    run_figure_pipeline,
)


def assert_true(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def main() -> int:
    out_dir = ROOT / "outputs" / "test_resolve_original_figure_source"
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    expected = {
        "corpus_1_data.txt": "#U8bed#U65991.docx",
        "corpus_2_data.txt": "#U8bed#U65992.docx",
        "corpus_3_data.txt": "#U8bed#U65993.docx",
    }
    for corpus_name, docx_name in expected.items():
        corpus_path = ROOT / corpus_name
        source = resolve_original_figure_source(corpus_path, data_dir=ROOT / "data")
        assert_true(source is not None, f"{corpus_name} should resolve to an original DOCX source")
        assert_true(source.name == docx_name, f"unexpected source for {corpus_name}: {source}")
        extracted = extract_figures_from_source(source, out_dir / corpus_name.replace(".txt", "") / "figures")
        assert_true(len(extracted) > 0, f"embedded DOCX images should be extracted for {corpus_name}")

    corpus_path = ROOT / "corpus_3_data.txt"
    source = resolve_original_figure_source(corpus_path, data_dir=ROOT / "data")
    extracted = extract_figures_from_source(source, out_dir / "figures")
    assert_true(len(extracted) > 0, "embedded DOCX images should be extracted")
    assert_true(any((out_dir / "figures").glob("figure1.*")), "figure1 image should exist in figures/")

    corpus_text = corpus_path.read_text(encoding="utf-8", errors="ignore")
    package = run_figure_pipeline(
        corpus_path=corpus_path,
        corpus_text=corpus_text,
        evidence={},
        output_dir=out_dir / "figures",
        source_metadata={"corpus_path": str(corpus_path)},
    )
    figure_index = package["figure_index"]
    first = figure_index["figure_index"][0]
    assert_true(first["markdown_path"] == "figures/figure1.png", "Figure 1 markdown path should be run-relative")
    assert_true(first["status"] == "present", "Figure 1 should be present")

    manuscript = "## Figure Legends\n\nFigure 1. Caption text\n"
    from sci_figure_pipeline import embed_figures_in_manuscript

    fixed = embed_figures_in_manuscript(manuscript, figure_index)
    assert_true("![Figure 1](figures/figure1.png)" in fixed, "manuscript should receive Figure 1 markdown")
    assert_true("Figure 1. Caption text" in fixed, "existing caption text should be preserved")

    source_metadata = json.loads((out_dir / "source_metadata.json").read_text(encoding="utf-8"))
    assert_true(source_metadata["extracted_image_count"] > 0, "source_metadata should record extracted images")
    assert_true((out_dir / "figure_debug_report.md").exists(), "figure_debug_report.md should be written")
    print("PASS test_resolve_original_figure_source")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
