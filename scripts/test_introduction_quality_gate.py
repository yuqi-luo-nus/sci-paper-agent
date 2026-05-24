#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for article-type-aware Introduction quality gates."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from paper_generation_quality import (  # noqa: E402
    apply_section_level_rewrite,
    count_section_words,
    rewrite_unsupported_intro_percentages,
    validate_introduction_quality,
    validate_introduction_source_grounding,
    validate_section_word_counts,
)
from skill_pipeline_orchestrator import (  # noqa: E402
    _compare_introduction_rewrite_protection,
    _introduction_rewrite_protection_snapshot,
)


def words(token: str, count: int) -> str:
    return " ".join(token for _ in range(count))


def references(count: int = 12) -> str:
    return "\n".join(
        f"{i}. Author A. Verified introduction support study {i}. Journal. 2020. DOI: 10.1000/intro{i}. PMID: {8000000 + i}."
        for i in range(1, count + 1)
    )


def cited_intro(word_count: int = 1050, citations: int = 6, hypothesis: bool = True, review: bool = False) -> str:
    purpose = "This review aims to define the scope of evidence synthesis." if review else "The purpose of this study was to evaluate the source-supported intervention."
    hypothesis_text = "" if not hypothesis else " We hypothesized that the source-supported intervention would improve the source-supported outcomes."
    base = [
        f"The clinical problem creates a measurable burden and motivates focused investigation [1]. {words('background', 120)}",
        f"Current methods have practical limitations that leave a specific unresolved problem [2]. {words('method', 120)}",
        f"The key variables and outcome domains are derived from the source materials and frame the analysis [3]. {words('domain', 120)}",
        f"A specific gap remains because the source-supported relationship has not been directly resolved [4]. {words('gap', 120)}",
        f"{purpose}{hypothesis_text} [5]. {words('aim', 120)}",
    ]
    text = "\n\n".join(base)
    extra_markers = " ".join(f"[{i}]" for i in range(6, citations + 1))
    filler_needed = max(0, word_count - len((text + " " + extra_markers).split()))
    return text + "\n\n" + extra_markers + " " + words("context", filler_needed)


def manuscript(intro_text: str) -> str:
    return f"""# Test Manuscript

## Abstract
{words('abstract', 320)}

## Introduction
{intro_text}

## Materials and Methods
{words('methods', 1800)}

## Results
![Figure 1](figures/figure1.png)
{words('results', 1400)}

## Discussion
{words('discussion', 1800)}

## Conclusion
{words('conclusion', 180)}

## Figure Legends
Figure 1. Protected figure legend.

## References
{references(12)}
"""


def assert_true(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def test_original_animal_short_intro_fails() -> None:
    gate = validate_introduction_quality(manuscript(words("short", 300)), "source", article_type="original_animal_study")
    assert_true(not gate["passed"], "original_animal_study Introduction under 1000 words should fail")
    assert_true(gate["required_min"] == 1000 and gate["target"] == 1200 and gate["required_max"] == 1500, "animal Introduction range should be 1000-1200-1500")


def test_narrative_review_short_intro_fails() -> None:
    gate = validate_introduction_quality(manuscript(words("short", 700)), "source", article_type="narrative_review")
    assert_true(not gate["passed"], "narrative_review Introduction under 1000 words should fail")


def test_imaging_ai_uses_900_1500_standard() -> None:
    section_gate = validate_section_word_counts(manuscript(cited_intro(920, citations=5)), article_type="imaging_ai_study")
    intro = section_gate["section_results"]["introduction"]
    assert_true(intro["min"] == 900 and intro["target"] == 1100 and intro["max"] == 1500, "imaging_ai_study should use 900-1100-1500 Introduction range")


def test_review_does_not_require_experimental_hypothesis() -> None:
    gate = validate_introduction_quality(
        manuscript(cited_intro(1050, citations=8, hypothesis=False, review=True)),
        "source",
        article_type="narrative_review",
    )
    assert_true(gate["requires_hypothesis"] is False, "narrative_review should not require experimental hypothesis")
    assert_true(not any("hypothesis" in reason.lower() for reason in gate["blocking_reasons"]), "narrative_review should not fail for missing hypothesis")


def test_original_research_requires_purpose_and_hypothesis() -> None:
    no_hypothesis = cited_intro(1050, citations=6, hypothesis=False, review=False)
    gate = validate_introduction_quality(manuscript(no_hypothesis), "source", article_type="general_original_research")
    assert_true(not gate["passed"], "original research should fail without hypothesis")
    assert_true(any("hypothesis" in reason.lower() for reason in gate["blocking_reasons"]), "hypothesis failure should be reported")


def test_citation_markers_insufficient_fail() -> None:
    gate = validate_introduction_quality(manuscript(cited_intro(1050, citations=2)), "source", article_type="original_animal_study")
    assert_true(not gate["passed"], "insufficient Introduction citation markers should fail")
    assert_true(any("citation support insufficient" in reason.lower() for reason in gate["blocking_reasons"]), "citation failure should be reported")


def test_introduction_rewrite_preserves_references_images_and_sections() -> None:
    original = manuscript(words("short", 300))
    original_counts = count_section_words(original)
    gate = {
        "article_type": "original_animal_study",
        "profile": "full_sci_original_profile",
        "section_gate": validate_section_word_counts(original, article_type="original_animal_study"),
        "introduction_gate": validate_introduction_quality(original, "source", article_type="original_animal_study"),
    }

    rewritten, attempts = apply_section_level_rewrite(
        original,
        "source",
        gate,
        rewrite_callback=lambda _prompt, _section, _result: "## Introduction\n\n" + cited_intro(1050, citations=6),
    )
    assert_true(any(a["section"] == "introduction" for a in attempts), "Introduction rewrite should be attempted")
    assert_true(count_section_words(rewritten)["references_count"] == original_counts["references_count"], "Introduction rewrite must not change references count")
    assert_true(rewritten.count("![") == original.count("!["), "Introduction rewrite must not change image markdown count")
    for heading in ["## Materials and Methods", "## Results", "## Discussion", "## Conclusion", "## Figure Legends"]:
        before = original.split(heading, 1)[1].split("\n## ", 1)[0]
        after = rewritten.split(heading, 1)[1].split("\n## ", 1)[0]
        assert_true(before == after, f"Introduction rewrite must not change {heading}")


def test_abbreviations_supported_from_source_materials() -> None:
    intro = "HLDR and KSBR are compared as repair techniques in the study gap and purpose."
    grounding = validate_introduction_source_grounding(
        intro,
        "The source describes H-loop knotless double-row repair and knotted suture bridge repair.",
        references(8),
    )
    assert_true(grounding["passed"], "HLDR/KSBR should be supported through abbreviation mapping")
    assert_true("HLDR" in grounding["abbreviation_map"], "HLDR abbreviation support should be reported")


def test_safranin_o_supported_from_figure_captions() -> None:
    intro = "Safranin O staining was relevant to histological evaluation of the repair interface."
    grounding = validate_introduction_source_grounding(
        intro,
        "The source describes repair histology.",
        references(8),
        figure_captions="Figure 3. Safranin O/fast green staining of the repair interface.",
    )
    assert_true(grounding["passed"], "Safranin O should be supported by figure captions")


def test_unsupported_background_percentages_are_qualitative_not_blocking() -> None:
    intro = "Rotator cuff retears may occur at 20% to 40%, leaving a specific gap in repair durability."
    grounding = validate_introduction_source_grounding(intro, "rotator cuff repair durability", references(8))
    rewritten = rewrite_unsupported_intro_percentages(intro, grounding["percentage_rewrite_warnings"])
    assert_true(grounding["passed"], "unsupported background percentages should not directly fail source grounding")
    assert_true("20%" not in rewritten and "40%" not in rewritten, "unsupported percentages should be converted to qualitative phrasing")


def test_introduction_rewrite_protection_snapshot_keeps_figure_index() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        out_dir = Path(tmp)
        figures = out_dir / "figures"
        figures.mkdir()
        (figures / "figure1.png").write_bytes(b"png")
        (figures / "figure_index.json").write_text(json.dumps({"figure_index": [{"number": 1}]}), encoding="utf-8")
        (out_dir / "image_path_validation.json").write_text(json.dumps({"passed": True}), encoding="utf-8")
        (out_dir / "reference_pool.json").write_text(json.dumps({"accepted_references": []}), encoding="utf-8")
        before = _introduction_rewrite_protection_snapshot(manuscript(words("short", 300)), out_dir, "real_api")
        after = _introduction_rewrite_protection_snapshot(manuscript(cited_intro(1050, citations=6)), out_dir, "real_api")
        assert_true(not _compare_introduction_rewrite_protection(before, after), "Introduction-only rewrite should preserve figure_index and protected assets")


def main() -> int:
    tests = [
        test_original_animal_short_intro_fails,
        test_narrative_review_short_intro_fails,
        test_imaging_ai_uses_900_1500_standard,
        test_review_does_not_require_experimental_hypothesis,
        test_original_research_requires_purpose_and_hypothesis,
        test_citation_markers_insufficient_fail,
        test_introduction_rewrite_preserves_references_images_and_sections,
        test_abbreviations_supported_from_source_materials,
        test_safranin_o_supported_from_figure_captions,
        test_unsupported_background_percentages_are_qualitative_not_blocking,
        test_introduction_rewrite_protection_snapshot_keeps_figure_index,
    ]
    for test in tests:
        test()
        print(f"PASS {test.__name__}")
    print("All Introduction quality gate tests passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
