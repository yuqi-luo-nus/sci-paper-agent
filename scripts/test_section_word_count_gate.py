#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Smoke tests for full SCI section word-count gates."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from paper_generation_quality import (  # noqa: E402
    count_section_words,
    detect_article_profile_and_type,
    detect_placeholder_phrases,
    references_are_search_plan,
    run_full_quality_gates,
    validate_methods_subsections,
    validate_results_fact_constraints,
    validate_section_word_counts,
)


def words(prefix: str, count: int) -> str:
    return " ".join(f"{prefix}word" for _ in range(count))


def references(count: int) -> str:
    return "\n".join(
        f"{i}. Author A, Author B. Medical original research study {i}. Journal. 202{i % 10}. DOI: 10.1000/test{i}. PMID: {10000000 + i}."
        for i in range(1, count + 1)
    )


def introduction_text(count: int) -> str:
    required = (
        "Current condition creates a focused clinical and experimental problem for the tested treatment and comparator [1]. "
        "Existing approaches leave a specific limitation in outcome interpretation because the relevant source-supported domains are not directly aligned [2]. "
        "Mechanistic and assessment dimensions therefore need to connect the intervention with measurable outcome domains without importing unsupported methods [3]. "
        "A specific gap remains because direct comparison of the source-supported treatment pathway and outcome measures has not been systematically evaluated in this study context [4]. "
        "The purpose of this study was to evaluate the source-supported intervention against the source-supported comparator. "
        "We hypothesized that the source-supported intervention would improve the source-supported outcomes compared with the comparator [5] [6]. "
    )
    filler_count = max(0, count - len(required.split()))
    return required + words("intro", filler_count)


def methods_text(
    default_words: int = 300,
    surgical_words: int = 500,
    biomechanical_words: int = 190,
    histology_words: int = 260,
    stats_words: int = 180,
    include_stats: bool = True,
) -> str:
    parts = [
        ("Study Design", words("design", default_words)),
        ("Study Setting and Data Sources", words("source", default_words)),
        ("Participants Samples and Materials", words("sample", default_words)),
        ("Grouping and Intervention Description", words("grouping", default_words)),
        ("Procedures and Data Collection", words("procedure", surgical_words)),
        ("Outcome Measures and Assessments", words("outcome", biomechanical_words + histology_words)),
    ]
    if include_stats:
        parts.append(("Statistical Analysis", words("stats", stats_words)))
    return "\n\n".join(f"### {title}\n{text}" for title, text in parts)


def manuscript(
    intro_words: int = 1250,
    methods_body: str | None = None,
    results_words: int = 1850,
    discussion_words: int = 2250,
    abstract_words: int = 320,
    conclusion_words: int = 180,
    ref_count: int = 45,
    extra_results: str = "",
    references_block: str | None = None,
    figure_legend_words: int = 0,
) -> str:
    methods_body = methods_body if methods_body is not None else methods_text()
    refs = references_block if references_block is not None else references(ref_count)
    return f"""# Source-Grounded Original Medical Research Study

## Structured Abstract
{words("abstract", abstract_words)}

## Introduction
{introduction_text(intro_words)}

## Materials and Methods
{methods_body}

## Results
{words("results", results_words)} {extra_results}

## Figure Legends
{words("legend", figure_legend_words)}

## Discussion
{words("discussion", discussion_words)}

## Conclusion
{words("conclusion", conclusion_words)}

## References
{refs}
"""


def assert_true(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def test_short_sections_fail() -> None:
    assert_true(not validate_section_word_counts(manuscript(intro_words=500))["passed"], "short Introduction should fail")
    assert_true(not validate_section_word_counts(manuscript(methods_body=words("method", 600)))["passed"], "short Methods should fail")
    assert_true(not validate_section_word_counts(manuscript(results_words=700))["passed"], "short Results should fail")
    assert_true(not validate_section_word_counts(manuscript(discussion_words=900))["passed"], "short Discussion should fail")


def test_references_and_placeholders_fail() -> None:
    no_refs = manuscript(ref_count=0, references_block="")
    assert_true(not validate_section_word_counts(no_refs)["passed"], "zero References should fail")
    search_plan = manuscript(references_block="Reference Search Plan\n\n[TO VERIFY] Search topic: current condition")
    gate = run_full_quality_gates(search_plan, "current condition intervention outcome")
    assert_true(not gate["passed"], "Reference Search Plan should block final gate")
    assert_true(references_are_search_plan(search_plan), "Reference Search Plan should be detected")
    placeholders = detect_placeholder_phrases(manuscript() + "\ninput-derived")
    assert_true(not placeholders["passed"], "input-derived should fail placeholder gate")


def test_section_boundaries() -> None:
    text = manuscript(results_words=1800, discussion_words=2200, figure_legend_words=900)
    counts = count_section_words(text)
    assert_true(counts["results"] < 1900, "Figure Legends must not be counted in Results")
    refs_in_discussion = manuscript(discussion_words=2200, ref_count=80)
    counts = count_section_words(refs_in_discussion)
    assert_true(counts["discussion"] < 2300, "References must not be counted in Discussion")


def test_full_profile_passes() -> None:
    gate = run_full_quality_gates(manuscript(), "current condition intervention outcome")
    assert_true(gate["passed"], "full mock manuscript should pass")


def test_methods_and_results_gates() -> None:
    missing_stats = manuscript(methods_body=methods_text(include_stats=False))
    methods_gate = validate_methods_subsections(missing_stats)
    assert_true(not methods_gate["passed"], "missing Statistical Analysis should fail Methods gate")
    fabricated = manuscript(extra_results="The primary endpoint was 12.3 ± 1.4 units in the intervention group.")
    results_gate = validate_results_fact_constraints(fabricated, "intervention comparator P < .001")
    assert_true(not results_gate["passed"], "new mean +/- SD should fail Results fact gate")


def test_article_detection() -> None:
    detected = detect_article_profile_and_type("general original medical research with intervention comparator and outcomes")
    assert_true(detected["profile"] == "full_sci_original_profile", "default profile should be full_sci_original_profile")
    assert_true(detected["article_type"] == "original_research", "generic corpus should route to original_research")
    animal = detect_article_profile_and_type("preclinical animal model with histology and experimental intervention")
    assert_true(animal["article_type"] == "original_animal_study", "animal corpus should route to original_animal_study")


def main() -> int:
    tests = [
        test_short_sections_fail,
        test_references_and_placeholders_fail,
        test_section_boundaries,
        test_full_profile_passes,
        test_methods_and_results_gates,
        test_article_detection,
    ]
    for test in tests:
        test()
        print(f"PASS {test.__name__}")
    print("All section word-count gate tests passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
