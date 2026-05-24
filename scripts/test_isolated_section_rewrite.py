#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for true section-isolated rewrite orchestration."""

from __future__ import annotations

import hashlib
import json
import tempfile
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from llm_providers import deepseek_status_lines  # noqa: E402
from skill_pipeline_orchestrator import (  # noqa: E402
    _compare_introduction_rewrite_protection,
    _introduction_rewrite_protection_snapshot,
    build_reference_subset_for_section,
    run_isolated_section_rewrite,
    section_text,
)


def words(token: str, count: int) -> str:
    return " ".join(token for _ in range(count))


def references(count: int = 20) -> str:
    return "\n".join(
        f"{i}. Author A. Tendon repair biomechanical study {i}. Journal. 2020. DOI: 10.1000/isolated{i}. PMID: {7000000 + i}."
        for i in range(1, count + 1)
    )


def manuscript() -> str:
    return f"""# Test Manuscript

## Structured Abstract
{words('abstract', 320)}

## Introduction
Short introduction with a specific gap, purpose, and hypothesis [1].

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
{references(20)}
"""


def digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def assert_true(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def test_isolated_intro_rewrite_preserves_protected_sections() -> None:
    original = manuscript()
    protected_before = {
        name: digest(section_text(original, name))
        for name in ["Materials and Methods", "Results", "Discussion", "Conclusion", "Figure Legends", "References"]
    }
    image_count_before = original.count("![")

    def fake_rewrite(_prompt: str, _section_key: str, _result: dict) -> str:
        intro = "\n\n".join(
            [
                f"Paragraph one establishes the disease and model background with source-grounded framing [1]. {words('intro', 210)}",
                f"Paragraph two explains the current technical approach and remaining limitation [2]. {words('intro', 210)}",
                f"Paragraph three narrows the mechanism and outcome domains without inventing unsupported facts [3]. {words('intro', 210)}",
                f"Paragraph four states the specific gap that remains unresolved [4]. {words('intro', 210)}",
                f"Paragraph five states the purpose and hypothesis for the current study [5] [6]. {words('intro', 210)}",
            ]
        )
        return "## Introduction\n\n" + intro + "\n\n## Methods\n\nTHIS SHOULD BE IGNORED"

    rewritten, attempt = run_isolated_section_rewrite(
        original,
        section_name="introduction",
        article_type="original_animal_study",
        source_materials="tendon repair biomechanical model intervention comparator outcome",
        reference_subset=references(12),
        rewrite_callback=fake_rewrite,
    )

    assert_true(attempt["isolated"] is True, "rewrite attempt should be marked isolated")
    for name, before_hash in protected_before.items():
        assert_true(digest(section_text(rewritten, name)) == before_hash, f"{name} hash should not change")
    assert_true(rewritten.count("![") == image_count_before, "figure markdown count should not change")
    assert_true(len(section_text(rewritten, "Introduction").split()) > len(section_text(original, "Introduction").split()), "Introduction word count should increase")
    assert_true(section_text(rewritten, "Introduction").count("[") >= 6, "Introduction citation markers should increase")
    assert_true("THIS SHOULD BE IGNORED" not in rewritten, "non-Introduction returned content should be discarded")


def test_short_intro_rewrite_triggers_targeted_expansion() -> None:
    original = manuscript()
    calls = {"count": 0}

    def fake_rewrite(prompt: str, _section_key: str, _result: dict) -> str:
        calls["count"] += 1
        if "Expand only the Introduction section" in prompt:
            intro = "\n\n".join(
                [
                    f"Background repair challenge remains clinically relevant and source-grounded [1]. {words('expanded', 230)}",
                    f"Current comparator rationale is described without new data or device parameters [2]. {words('expanded', 230)}",
                    f"Outcome domains remain anchored to healing and function from the source [3]. {words('expanded', 230)}",
                    f"A specific gap remains because the repair comparison has not been directly resolved [4]. {words('expanded', 230)}",
                    f"The purpose of this study was to evaluate the source-supported intervention, and we hypothesized that it would improve source-supported outcomes [5] [6]. {words('expanded', 120)}",
                ]
            )
            return "## Introduction\n\n" + intro
        intro = "\n\n".join(
            [
                f"Background repair challenge remains clinically relevant and source-grounded [1]. {words('shortintro', 180)}",
                f"Current comparator rationale is described without new data or device parameters [2]. {words('shortintro', 180)}",
                f"Outcome domains remain anchored to healing and function from the source [3]. {words('shortintro', 180)}",
                f"A specific gap remains because the repair comparison has not been directly resolved [4]. {words('shortintro', 180)}",
                f"The purpose of this study was to evaluate the source-supported intervention, and we hypothesized that it would improve source-supported outcomes [5] [6]. {words('shortintro', 150)}",
            ]
        )
        intro_tokens = intro.split()
        if len(intro_tokens) > 926:
            intro = " ".join(intro_tokens[:926])
        else:
            intro = intro + " " + words("shortintro", 926 - len(intro_tokens))
        assert_true(len(intro.split()) == 926, "test fixture should simulate 926-word rewrite")
        return "## Introduction\n\n" + intro

    rewritten, attempt = run_isolated_section_rewrite(
        original,
        section_name="introduction",
        article_type="original_animal_study",
        source_materials="repair challenge comparator healing function gap purpose hypothesis",
        reference_subset=references(12),
        rewrite_callback=fake_rewrite,
    )

    assert_true(calls["count"] == 2, "926-word rewrite should trigger one targeted expansion retry")
    assert_true(attempt.get("expansion_retry") is True, "attempt should record targeted expansion retry")
    assert_true(len(section_text(rewritten, "Introduction").split()) >= 1000, "expanded Introduction should reach at least 1000 words")


def test_introduction_rewrite_snapshot_detects_no_asset_change() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        out_dir = Path(tmp)
        figures = out_dir / "figures"
        figures.mkdir()
        (figures / "figure1.png").write_bytes(b"png")
        (figures / "figure_index.json").write_text(json.dumps({"figure_index": [{"number": 1}]}), encoding="utf-8")
        (out_dir / "image_path_validation.json").write_text(json.dumps({"passed": True}), encoding="utf-8")
        (out_dir / "reference_pool.json").write_text(json.dumps({"accepted_references": []}), encoding="utf-8")
        original = manuscript()
        rewritten, _attempt = run_isolated_section_rewrite(
            original,
            section_name="introduction",
            article_type="original_animal_study",
            source_materials="tendon repair biomechanical model intervention comparator outcome",
            reference_subset=references(12),
            rewrite_callback=lambda *_: "## Introduction\n\n" + words("intro", 1050) + " [1] [2] [3] [4] [5] [6]",
        )
        before = _introduction_rewrite_protection_snapshot(original, out_dir, "real_api")
        after = _introduction_rewrite_protection_snapshot(rewritten, out_dir, "real_api")
        assert_true(not _compare_introduction_rewrite_protection(before, after), "protected assets should remain unchanged")


def test_reference_subset_and_deepseek_mode() -> None:
    subset = build_reference_subset_for_section("tendon repair stiffness load", "biomechanical tendon healing", references(20), limit=12)
    assert_true(8 <= len([line for line in subset.splitlines() if line.strip()]) <= 15, "reference subset should include 8-15 entries")
    status = "\n".join(deepseek_status_lines("real_api"))
    assert_true("Execution mode: real_api" in status, "DeepSeek provider should remain real_api")


def main() -> int:
    tests = [
        test_isolated_intro_rewrite_preserves_protected_sections,
        test_short_intro_rewrite_triggers_targeted_expansion,
        test_introduction_rewrite_snapshot_detects_no_asset_change,
        test_reference_subset_and_deepseek_mode,
    ]
    for test in tests:
        test()
        print(f"PASS {test.__name__}")
    print("All isolated section rewrite tests passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
