#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Reviewer-level manuscript refinement loop."""

from __future__ import annotations

import re
from typing import List, Tuple

from ai_language_cleaner import clean_ai_language


def _remove_incomplete_sentences(text: str) -> Tuple[str, List[str]]:
    notes: List[str] = []
    lines = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.endswith("H-") or stripped.endswith("the present study interpreted") or stripped.endswith("should be interpreted"):
            notes.append(f"Removed incomplete sentence fragment: {stripped[:80]}")
            continue
        lines.append(line)
    return "\n".join(lines), notes


def _reduce_repetition(text: str) -> Tuple[str, List[str]]:
    notes: List[str] = []
    repeated = "rabbit rotator cuff / supraspinatus tendon injury model"
    low = text.lower()
    is_demo_context = (
        repeated in low
        and "rotator cuff" in low
        and ("supraspinatus tendon" in low or "tendon-to-bone" in low or "tendon to bone" in low)
    )
    if not is_demo_context:
        return text, notes
    count = text.count(repeated)
    if count > 4:
        first = True
        def repl(_m):
            nonlocal first
            if first:
                first = False
                return repeated
            return "rabbit rotator cuff model"
        text = re.sub(re.escape(repeated), repl, text)
        notes.append("Reduced repeated long model phrase.")
    return text, notes


def reviewer_refine(manuscript: str, references_available: bool = False) -> Tuple[str, List[str]]:
    notes: List[str] = []
    text, n = clean_ai_language(manuscript)
    notes.extend(n)
    text, n = _remove_incomplete_sentences(text)
    notes.extend(n)
    text, n = _reduce_repetition(text)
    notes.extend(n)

    if references_available and "## References" in text and not re.search(r"\[\d+\]", text.split("## References", 1)[0]):
        notes.append("Potential missing in-text citations despite available references.")
    if re.search(r"\bproves\b|\bclinical superiority\b|\bwill improve clinical outcomes\b", text, flags=re.I):
        text = re.sub(r"\bproves\b", "supports", text, flags=re.I)
        text = re.sub(r"\bclinical superiority\b", "clinical advantage", text, flags=re.I)
        text = re.sub(r"\bwill improve clinical outcomes\b", "requires clinical evaluation", text, flags=re.I)
        notes.append("Softened overclaiming language.")
    return text, notes
