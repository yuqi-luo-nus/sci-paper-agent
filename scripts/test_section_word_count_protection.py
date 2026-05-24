#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Protection tests for section word-count gates."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from paper_generation_quality import (  # noqa: E402
    apply_section_level_rewrite,
    count_section_words,
    validate_section_word_counts,
)
from skill_pipeline_orchestrator import (  # noqa: E402
    _compare_word_count_rewrite_protection,
    _word_count_rewrite_protection_snapshot,
)


def words(prefix: str, count: int) -> str:
    return " ".join(prefix for _ in range(count))


def refs(count: int) -> str:
    return "\n".join(
        f"{i}. Author A. Protected reference title {i}. Journal. 2020. DOI: 10.1000/protect{i}. PMID: {9000000 + i}."
        for i in range(1, count + 1)
    )


def manuscript(
    intro: int = 1100,
    methods: int = 1900,
    results: int = 1500,
    discussion: int = 1900,
    abstract: int = 320,
    conclusion: int = 180,
    ref_count: int = 45,
    result_heading: str = "Results",
    extra_results: str = "",
) -> str:
    return f"""# Test Manuscript

## Abstract
{words("abstract", abstract)}

## Introduction
{words("intro", intro)}

## Materials and Methods
{words("methods", methods)}

## {result_heading}
![Figure 1](figures/figure1.png)
{words("results", results)}
{extra_results}

## Figure Legends
**Figure 1.** {words("legend", 500)}

## Discussion
{words("discussion", discussion)}

## Conclusion
{words("conclusion", conclusion)}

## References
{refs(ref_count)}
"""


def assert_true(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def test_short_introduction_triggers_rewrite() -> None:
    text = manuscript(intro=100)
    gate = {"article_type": "original_animal_study", "profile": "full_sci_original_profile", "section_gate": validate_section_word_counts(text, article_type="original_animal_study")}
    _new_text, attempts = apply_section_level_rewrite(text, "source materials", gate, rewrite_callback=lambda *_: "")
    assert_true(any(a["section"] == "introduction" for a in attempts), "short Introduction should trigger section rewrite")


def test_short_methods_triggers_rewrite() -> None:
    text = manuscript(methods=100)
    gate = {"article_type": "original_animal_study", "profile": "full_sci_original_profile", "section_gate": validate_section_word_counts(text, article_type="original_animal_study")}
    _new_text, attempts = apply_section_level_rewrite(text, "source materials", gate, rewrite_callback=lambda *_: "")
    assert_true(any(a["section"] == "materials_and_methods" for a in attempts), "short Methods should trigger section rewrite")


def test_article_type_standards() -> None:
    narrative = validate_section_word_counts(
        manuscript(methods=700, results=1000, discussion=1500, ref_count=65, result_heading="Evidence Synthesis"),
        article_type="narrative_review",
    )
    animal = validate_section_word_counts(manuscript(methods=1700), article_type="original_animal_study")
    assert_true(narrative["section_results"]["results"]["min"] == 1200, "narrative_review should use narrative Results minimum")
    assert_true(narrative["reference_result"]["min"] == 60, "narrative_review should require at least 60 references")
    assert_true(animal["section_results"]["materials_and_methods"]["min"] == 1800, "animal study should use animal Methods minimum")


def test_word_count_exclusions() -> None:
    text = manuscript(results=1400, discussion=1800, ref_count=80, extra_results="\n**Figure 2.** " + words("caption", 300))
    counts = count_section_words(text)
    assert_true(counts["results"] < 1450, "Figure captions and image markdown must not count as Results words")
    assert_true(counts["total_body_words"] < 7500, "References and Figure Legends must not count toward body words")


def test_rewrite_protects_images_references_and_provider() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        out_dir = Path(tmp)
        figures = out_dir / "figures"
        figures.mkdir()
        (figures / "figure1.png").write_bytes(b"png")
        (figures / "figure_index.json").write_text(json.dumps({"figure_index": [{"number": 1, "markdown_path": "figures/figure1.png"}]}), encoding="utf-8")
        text = manuscript()
        before = _word_count_rewrite_protection_snapshot(text, out_dir, "real_api")
        def rewrite_callback(_prompt: str, section_key: str, _result: dict) -> str:
            if section_key == "introduction":
                return "## Introduction\n\n" + words("intro_rewrite", 1100)
            return ""

        rewritten, _attempts = apply_section_level_rewrite(
            manuscript(intro=100),
            "source materials",
            {"article_type": "original_animal_study", "profile": "full_sci_original_profile", "section_gate": validate_section_word_counts(manuscript(intro=100), article_type="original_animal_study")},
            rewrite_callback=rewrite_callback,
        )
        after = _word_count_rewrite_protection_snapshot(rewritten, out_dir, "real_api")
        assert_true(not _compare_word_count_rewrite_protection(before, after), "rewrite must preserve markdown images, figures, references, and real_api provider mode")


def main() -> int:
    tests = [
        test_short_introduction_triggers_rewrite,
        test_short_methods_triggers_rewrite,
        test_article_type_standards,
        test_word_count_exclusions,
        test_rewrite_protects_images_references_and_provider,
    ]
    for test in tests:
        test()
        print(f"PASS {test.__name__}")
    print("All section word-count protection tests passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
