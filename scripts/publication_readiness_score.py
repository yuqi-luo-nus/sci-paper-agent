#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Publication readiness scoring for SCI manuscript drafts."""

from __future__ import annotations

import re
from typing import Dict

from quality_gate import manuscript_quality_scores


ARRIVE_TERMS = [
    "Study Design", "Animal Model", "Surgical Procedure", "MRI Assessment",
    "Biomechanical Testing", "Histological Staining", "Immunohistochemistry", "Statistical Analysis",
]


def publication_scores(full_en: str, full_zh: str = "", references_available: bool = False) -> Dict[str, int | str]:
    base = manuscript_quality_scores(full_en, full_zh, references_available)
    methods = re.search(r"^## (?:Materials and Methods|Methods)\s*(.*?)(?=^##\s+)", full_en, flags=re.M | re.S)
    methods_text = methods.group(1) if methods else ""
    arrive = round(sum(1 for term in ARRIVE_TERMS if term.lower() in methods_text.lower()) / len(ARRIVE_TERMS) * 100)
    literature = base.get("Literature grounding", 0)
    quantitative = base.get("Results density", 0)
    ai = base.get("AI language score", 0)
    ajsm = round((quantitative * 0.25) + (arrive * 0.25) + (literature * 0.2) + (base.get("Mechanism reasoning", 0) * 0.2) + (ai * 0.1))
    sci = round((ajsm + base.get("Overall manuscript quality", 0)) / 2)
    label = "Near Submission-Level Draft" if sci > 80 else "Structured SCI Draft"
    return {
        "SCI Draft Score": sci,
        "AJSM Readiness Score": ajsm,
        "ARRIVE Compliance": arrive,
        "Literature Grounding Score": literature,
        "Quantitative Density Score": quantitative,
        "AI Language Score": ai,
        "Readiness Label": label,
    }


def publication_readiness_markdown(full_en: str, full_zh: str = "", references_available: bool = False) -> str:
    scores = publication_scores(full_en, full_zh, references_available)
    lines = ["## Publication Readiness Score", ""]
    for key, value in scores.items():
        suffix = "/100" if isinstance(value, int) else ""
        lines.append(f"- {key}: {value}{suffix}")
    lines.append("")
    lines.append("- Near Submission-Level Draft requires SCI Draft Score > 80.")
    return "\n".join(lines) + "\n"
