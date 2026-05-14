#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Manuscript quality scoring for SCI Agent."""

from __future__ import annotations

import re
from typing import Dict, Tuple


def _section(text: str, heading: str) -> str:
    aliases = {
        "Methods": ["Methods", "Materials and Methods"],
        "Materials and Methods": ["Materials and Methods", "Methods"],
        "Abstract": ["Abstract", "Structured Abstract"],
    }.get(heading, [heading])
    pattern = r"^##\s+(?:" + "|".join(re.escape(item) for item in aliases) + r")\s*$"
    m = re.search(pattern, text, flags=re.M)
    if not m:
        return ""
    start = m.end()
    nxt = re.search(r"^##\s+", text[start:], flags=re.M)
    end = start + nxt.start() if nxt else len(text)
    return text[start:end].strip()


def _score_results_density(results: str) -> int:
    sentences = re.findall(r"[^.]+\(.*?(?:Figure|Table).*?P\s*[<=>].*?\)\.", results, flags=re.I)
    direction_words = re.findall(r"\b(higher|lower|increased|decreased|improved|no significant|greater|reduced)\b", results, flags=re.I)
    figure_narrative = re.findall(r"\bFigure\s+\d+[^.]+\.", results, flags=re.I)
    biology_terms = re.findall(r"\b(tendon|collagen|macrophage|inflammation|proliferation|remodeling|scaffold|tenocyte|vascular|matrix)\b", results, flags=re.I)
    return min(100, len(sentences) * 15 + len(direction_words) * 5 + len(figure_narrative) * 14 + len(biology_terms) * 3)


def _score_literature_grounding(text: str) -> int:
    refs = len(re.findall(r"\[\d+(?:-\d+)?\]", text))
    comparison_phrases = len(re.findall(r"Previous studies|Consistent with prior|However, prior|Comparison With Previous Studies", text, flags=re.I))
    return min(100, refs * 15 + comparison_phrases * 20)


def _score_mechanism(text: str) -> int:
    chain_terms = ["MRI", "SNQ", "CD31", "vascular", "fibrocartilage", "collagen", "biomechanical", "load", "stiffness"]
    hits = sum(1 for term in chain_terms if term.lower() in text.lower())
    caution = 15 if re.search(r"associated|suggest|may|preclinical|rather than causal", text, flags=re.I) else 0
    return min(100, hits * 8 + caution)


def _score_reproducibility(methods: str) -> int:
    required = [
        "Study Design", "Animal Model", "Surgical Procedure", "MRI Assessment",
        "Biomechanical Testing", "Histological Staining", "Immunohistochemistry", "Statistical Analysis",
    ]
    hits = sum(1 for item in required if item.lower() in methods.lower())
    missing_penalty = len(re.findall(r"not extractable|not reported|not available", methods, flags=re.I)) * 4
    return max(0, min(100, hits * 10 - missing_penalty))


def _score_ai_language(text: str) -> int:
    bad = len(re.findall(r"evidence-aligned|available evidence|current corpus|should be|requires|not extractable", text, flags=re.I))
    generic = len(re.findall(r"Taken together|important|may influence|broad concept", text, flags=re.I))
    return max(0, 100 - bad * 10 - generic * 3)


def manuscript_quality_scores(full_en: str, full_zh: str = "", references_available: bool = False) -> Dict[str, int]:
    results = _section(full_en, "Results")
    methods = _section(full_en, "Methods")
    discussion = _section(full_en, "Discussion")
    scores = {
        "Results density": _score_results_density(results),
        "Literature grounding": _score_literature_grounding(full_en) if references_available else _score_literature_grounding(full_en) // 2,
        "Mechanism reasoning": _score_mechanism(discussion),
        "Reproducibility": _score_reproducibility(methods),
        "AI language score": _score_ai_language(full_en),
    }
    scores["Overall manuscript quality"] = round(sum(scores.values()) / len(scores))
    return scores


def quality_scoring_markdown(full_en: str, full_zh: str = "", references_available: bool = False) -> str:
    scores = manuscript_quality_scores(full_en, full_zh, references_available)
    lines = ["## Manuscript Quality Scoring", ""]
    for key, value in scores.items():
        lines.append(f"- {key}: {value}/100")
    lines.extend([
        "",
        "## Quality Interpretation",
        "- Results density rewards direction, time point, metric, P value, and figure/table citation.",
        "- Literature grounding rewards real citation use and study-to-study comparison language.",
        "- Mechanism reasoning rewards an evidence-bounded MRI/vascularity/fibrocartilage/biomechanics chain.",
        "- Reproducibility rewards protocol details and penalizes missing details that must remain in audit.",
        "- AI language score penalizes meta language and generic manuscript phrasing.",
    ])
    return "\n".join(lines) + "\n"
