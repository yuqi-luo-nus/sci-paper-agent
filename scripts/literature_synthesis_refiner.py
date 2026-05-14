#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Clean and strengthen literature synthesis prose."""

from __future__ import annotations

import re


BROKEN_PATTERNS = [
    r"\bthe present study is position\b",
    r"\bContradictory evidence is\b",
    r"\bTO VERIFY\b.*",
    r"\bsystem prompt\b.*",
    r"\bliterature search instruction\b.*",
]


def refine_literature_review(text: str) -> str:
    refined = text or ""
    for pattern in BROKEN_PATTERNS:
        refined = re.sub(pattern, "", refined, flags=re.I)
    refined = refined.replace("the present study is positioned around", "the present study focuses on")
    refined = refined.replace("Contradictory evidence is also important:", "However, contradictory evidence should be considered:")
    refined = refined.replace("approaches were limited by", "approaches were limited by")
    refined = re.sub(r"\n{3,}", "\n\n", refined).strip()

    if "Previous studies demonstrated" not in refined:
        refined += (
            "\n\nPrevious studies should be summarized only when the selected records explicitly support the target disease or condition, "
            "the studied intervention, the comparator/control group, and the reported outcomes."
        )
    if "Consistent with prior findings" not in refined:
        refined += (
            "\n\nConsistent with prior findings, the manuscript should connect verified outcome domains without inventing unprovided mechanisms, "
            "sample sizes, statistical effects, or clinical conclusions."
        )
    if "However, prior approaches were limited by" not in refined:
        refined += (
            "\n\nHowever, prior approaches should be described as limited only where the selected evidence identifies model heterogeneity, "
            "incomplete quantitative reporting, uncertain mechanism, or limited generalizability."
        )
    return refined + "\n"
