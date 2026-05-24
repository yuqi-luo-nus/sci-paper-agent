#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for Materials and Methods isolated rewrite and grounding."""

from __future__ import annotations

import hashlib
import json
import tempfile
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from paper_generation_quality import (  # noqa: E402
    validate_methods_source_grounding,
)
from skill_pipeline_orchestrator import (  # noqa: E402
    _compare_methods_rewrite_protection,
    _methods_rewrite_protection_snapshot,
    run_isolated_methods_rewrite,
    section_text,
)


def words(token: str, count: int) -> str:
    return " ".join(token for _ in range(count))


def references(count: int = 20) -> str:
    return "\n".join(
        f"{i}. Author A. Methods support study {i}. Journal. 2020. DOI: 10.1000/methods{i}. PMID: {7600000 + i}."
        for i in range(1, count + 1)
    )


def methods_body(count: int = 1734) -> str:
    base = "\n\n".join(
        [
            "### Study Design\nThis controlled animal study used source-supported study design, group allocation, sample handling, and protocol documentation.",
            "### Animal Model and Experimental Groups\nAnimals, model creation, intervention, comparator, and treatment protocol were described according to the source materials.",
            "### Repair Technique and Assessments\nRepair technique, MRI assessment, H&E staining, Masson staining, biomechanical testing, and outcome assessment were performed as source-supported measurement methods.",
            "### Histological and Biomechanical Measurement\nHistological assessment, imaging assessment, sample handling, ultimate load, stiffness, and measurement methods were recorded.",
            "### Statistical Analysis\nStatistical analysis compared groups and time points using the source-supported analysis plan.",
        ]
    )
    tokens = base.split()
    if len(tokens) >= count:
        return " ".join(tokens[:count])
    return base + " " + words("methoddetail", count - len(tokens))


def manuscript(methods_words: int = 1734) -> str:
    return f"""# Test Manuscript

## Abstract
{words('abstract', 320)}

## Introduction
{words('intro', 1100)}

## Materials and Methods
{methods_body(methods_words)}

## Results
![Figure 1](figures/figure1.png)
{words('results', 1400)}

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


def test_methods_1734_triggers_targeted_expansion_and_preserves_assets() -> None:
    original = manuscript(1734)
    protected_before = {
        name: digest(section_text(original, name))
        for name in ["Introduction", "Results", "Discussion", "Conclusion", "Figure Legends", "References"]
    }
    image_count_before = original.count("![")

    def fake_rewrite(prompt: str, _section_key: str, _result: dict) -> str:
        assert_true("Expand only the Materials and Methods section" in prompt, "1734-word Methods should use targeted expansion")
        expanded = methods_body(2100)
        return "## Materials and Methods\n\n" + expanded

    rewritten, attempt = run_isolated_methods_rewrite(
        original,
        article_type="original_animal_study",
        source_materials="study design animal model group allocation repair technique MRI H&E hematoxylin and eosin Masson biomechanical testing ultimate load stiffness statistical analysis",
        reference_subset=references(8),
        rewrite_callback=fake_rewrite,
    )
    methods_wc = len(section_text(rewritten, "Materials and Methods").split())
    assert_true(attempt["targeted_expansion"] is True, "Methods should record targeted expansion")
    assert_true(methods_wc >= 1800, "expanded Methods should be at least 1800 words")
    assert_true(methods_wc <= 2800, "expanded Methods should not exceed 2800 words")
    for name, before_hash in protected_before.items():
        assert_true(digest(section_text(rewritten, name)) == before_hash, f"{name} hash should not change")
    assert_true(rewritten.count("![") == image_count_before, "image markdown count should not change")
    assert_true(section_text(rewritten, "References").count("PMID") == section_text(original, "References").count("PMID"), "reference count should not change")


def test_methods_rewrite_protection_keeps_figure_index_and_validation() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        out_dir = Path(tmp)
        figures = out_dir / "figures"
        figures.mkdir()
        (figures / "figure1.png").write_bytes(b"png")
        (figures / "figure_index.json").write_text(json.dumps({"figure_index": [{"number": 1}]}), encoding="utf-8")
        (out_dir / "image_path_validation.json").write_text(json.dumps({"passed": True}), encoding="utf-8")
        (out_dir / "reference_pool.json").write_text(json.dumps({"accepted_references": []}), encoding="utf-8")
        original = manuscript(1734)
        rewritten, _attempt = run_isolated_methods_rewrite(
            original,
            article_type="original_animal_study",
            source_materials="study design animal model repair technique histology biomechanical testing statistical analysis",
            reference_subset=references(8),
            rewrite_callback=lambda *_: "## Materials and Methods\n\n" + methods_body(2100),
        )
        before = _methods_rewrite_protection_snapshot(original, out_dir, "real_api")
        after = _methods_rewrite_protection_snapshot(rewritten, out_dir, "real_api")
        assert_true(not _compare_methods_rewrite_protection(before, after), "Methods-only rewrite should preserve protected assets")


def test_unsupported_temperature_and_section_thickness_are_rewritten() -> None:
    original = manuscript(1734)

    def fake_rewrite(_prompt: str, _section_key: str, _result: dict) -> str:
        body = methods_body(1900) + " Cells were cultured at 37°C. Sections were cut at 5 μm."
        return "## Materials and Methods\n\n" + body

    rewritten, attempt = run_isolated_methods_rewrite(
        original,
        article_type="original_animal_study",
        source_materials="cell culture histological assessment study protocol without exact temperature or section thickness",
        reference_subset=references(8),
        rewrite_callback=fake_rewrite,
    )
    methods = section_text(rewritten, "Materials and Methods")
    assert_true("37°C" not in methods and "5 μm" not in methods, "unsupported 37°C and 5 μm should be removed or generalized")
    assert_true(not attempt["post_quality"]["unsupported_details"], "unsupported high-risk details should not remain after rewrite repair")


def test_supported_methods_terms_do_not_false_fail() -> None:
    grounding = validate_methods_source_grounding(
        "H&E staining, Masson staining, MRI assessment, and biomechanical testing were performed.",
        "hematoxylin and eosin staining, Masson's trichrome staining, magnetic resonance imaging, and biomechanical testing were described in the source materials.",
    )
    assert_true(grounding["passed"], "source-supported H&E/Masson/MRI/biomechanical testing should not fail")


def main() -> int:
    tests = [
        test_methods_1734_triggers_targeted_expansion_and_preserves_assets,
        test_methods_rewrite_protection_keeps_figure_index_and_validation,
        test_unsupported_temperature_and_section_thickness_are_rewritten,
        test_supported_methods_terms_do_not_false_fail,
    ]
    for test in tests:
        test()
        print(f"PASS {test.__name__}")
    print("All Methods isolated rewrite tests passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
