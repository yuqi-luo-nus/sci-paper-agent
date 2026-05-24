#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for Results isolated rewrite, expansion, and grounding."""

from __future__ import annotations

import hashlib
import json
import tempfile
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from llm_providers import deepseek_status_lines  # noqa: E402
from paper_generation_quality import validate_results_source_grounding  # noqa: E402
from skill_pipeline_orchestrator import (  # noqa: E402
    _compare_results_rewrite_protection,
    _results_rewrite_protection_snapshot,
    run_isolated_results_rewrite,
    section_text,
)


def words(token: str, count: int) -> str:
    return " ".join(token for _ in range(count))


def references(count: int = 20) -> str:
    return "\n".join(
        f"{i}. Author A. Results support study {i}. Journal. 2020. DOI: 10.1000/results{i}. PMID: {7700000 + i}."
        for i in range(1, count + 1)
    )


def supported_source() -> str:
    return (
        "Figure captions and source materials describe HLDR, KSBR, MRI, SNQ, H&E, "
        "hematoxylin and eosin, Masson's trichrome, Masson, Safranin O/fast green, "
        "biomechanical testing, load to failure, stiffness, collagen type I, and "
        "fatty infiltration grading. Tables describe qualitative group trends and "
        "source-supported comparisons without new numerical values."
    )


def results_body(count: int = 900) -> str:
    base = "\n\n".join(
        [
            "### Imaging Findings\nMRI and SNQ observations followed the source-supported figure captions.",
            "### Histological Findings\nH&E, Masson, Safranin O, collagen type I, and fatty infiltration grading observations were described qualitatively.",
            "### Biomechanical Findings\nBiomechanical testing, load to failure, and stiffness trends were reported only as source-supported comparisons.",
            "### Group Comparisons\nHLDR and KSBR groups were compared using the outcomes already present in the source materials.",
        ]
    )
    tokens = base.split()
    if len(tokens) >= count:
        return " ".join(tokens[:count])
    return base + " " + words("observation", count - len(tokens))


def manuscript(results_words: int = 900) -> str:
    return f"""# Test Manuscript

## Abstract
{words('abstract', 320)}

## Introduction
{words('intro', 1100)}

## Materials and Methods
{words('method', 2100)}

## Results
![Figure 1](figures/figure1.png)
{results_body(results_words)}

## Discussion
{words('discussion', 1900)}

## Conclusion
{words('conclusion', 180)}

## Figure Legends
Figure 1. Protected figure legend.

## References
{references(45)}
"""


def digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def assert_true(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def test_results_under_1400_triggers_isolated_rewrite_and_preserves_assets() -> None:
    original = manuscript(900)
    protected_before = {
        name: digest(section_text(original, name))
        for name in ["Introduction", "Materials and Methods", "Discussion", "Conclusion", "Figure Legends", "References"]
    }
    image_count_before = original.count("![")

    def fake_rewrite(prompt: str, _section_key: str, _result: dict) -> str:
        assert_true("Rewrite and expand only the Results section" in prompt, "short Results should use targeted expansion")
        return "## Results\n\n![Figure 1](figures/figure1.png)\n" + results_body(1700)

    rewritten, attempt = run_isolated_results_rewrite(
        original,
        article_type="original_animal_study",
        source_materials=supported_source(),
        reference_subset=references(8),
        rewrite_callback=fake_rewrite,
    )
    results_wc = len(section_text(rewritten, "Results").split())
    assert_true(attempt["targeted_expansion"] is True, "Results should record targeted expansion")
    assert_true(results_wc >= 1400, "expanded Results should be at least 1400 words")
    assert_true(results_wc <= 2400, "expanded Results should not exceed 2400 words")
    for name, before_hash in protected_before.items():
        assert_true(digest(section_text(rewritten, name)) == before_hash, f"{name} hash should not change")
    assert_true(rewritten.count("![") == image_count_before, "image markdown count should not change")
    assert_true(section_text(rewritten, "References").count("PMID") == section_text(original, "References").count("PMID"), "reference count should not change")


def test_results_rewrite_protection_keeps_figure_index_and_validation() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        out_dir = Path(tmp)
        figures = out_dir / "figures"
        figures.mkdir()
        (figures / "figure1.png").write_bytes(b"png")
        (figures / "figure_index.json").write_text(json.dumps({"figure_index": [{"number": 1}]}), encoding="utf-8")
        (out_dir / "image_path_validation.json").write_text(json.dumps({"passed": True}), encoding="utf-8")
        (out_dir / "reference_pool.json").write_text(json.dumps({"accepted_references": []}), encoding="utf-8")
        original = manuscript(900)
        rewritten, _attempt = run_isolated_results_rewrite(
            original,
            article_type="original_animal_study",
            source_materials=supported_source(),
            reference_subset=references(8),
            rewrite_callback=lambda *_: "## Results\n\n![Figure 1](figures/figure1.png)\n" + results_body(1700),
        )
        before = _results_rewrite_protection_snapshot(original, out_dir, "real_api")
        after = _results_rewrite_protection_snapshot(rewritten, out_dir, "real_api")
        assert_true(not _compare_results_rewrite_protection(before, after), "Results-only rewrite should preserve protected assets")


def test_unsupported_numerical_values_and_placeholders_are_removed() -> None:
    original = manuscript(900)

    def fake_rewrite(_prompt: str, _section_key: str, _result: dict) -> str:
        body = (
            results_body(1500)
            + " Placeholder text should disappear. Load to failure was 123.4 +/- 5.6, P = 0.031, n = 12."
        )
        return "## Results\n\n" + body

    rewritten, attempt = run_isolated_results_rewrite(
        original,
        article_type="original_animal_study",
        source_materials=supported_source(),
        reference_subset=references(8),
        rewrite_callback=fake_rewrite,
    )
    results = section_text(rewritten, "Results")
    assert_true("placeholder" not in results.lower(), "placeholder phrases should be removed")
    assert_true("123.4 +/- 5.6" not in results and "P = 0.031" not in results and "n = 12" not in results, "unsupported numerical values should be removed or generalized")
    assert_true(not attempt["post_quality"]["unsupported_numerical_claims"], "unsupported numerical claims should not remain after rewrite repair")


def test_supported_results_terms_do_not_false_fail() -> None:
    grounding = validate_results_source_grounding(
        "HLDR and KSBR groups had MRI SNQ, H&E, Masson, Safranin O, biomechanical testing, collagen type I, and fatty infiltration grading observations.",
        supported_source(),
    )
    assert_true(grounding["passed"], "source-supported Results terms should not fail")


def test_deepseek_status_remains_real_api() -> None:
    status = "\n".join(deepseek_status_lines("real_api"))
    assert_true("Execution mode: real_api" in status, "DeepSeek execution mode should remain real_api")


def main() -> int:
    tests = [
        test_results_under_1400_triggers_isolated_rewrite_and_preserves_assets,
        test_results_rewrite_protection_keeps_figure_index_and_validation,
        test_unsupported_numerical_values_and_placeholders_are_removed,
        test_supported_results_terms_do_not_false_fail,
        test_deepseek_status_remains_real_api,
    ]
    for test in tests:
        test()
        print(f"PASS {test.__name__}")
    print("All Results isolated rewrite tests passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
