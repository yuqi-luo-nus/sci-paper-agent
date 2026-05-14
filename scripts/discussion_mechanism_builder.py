#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build cautious mechanism-chain discussion paragraphs."""

from __future__ import annotations

from typing import Any, Dict, List

try:
    from mechanism_chain_builder import build_repair_mechanism_chain
except Exception:  # pragma: no cover
    build_repair_mechanism_chain = None


def build_mechanism_chain(figure_sentences: List[str], evidence: Dict[str, Any], literature_review: str = "") -> str:
    """Create a non-overclaiming MRI -> vascularity -> fibrocartilage -> biomechanics chain."""
    has_mri = any("SNQ" in s or "MRI" in s for s in figure_sentences)
    has_vascular = any("CD31" in s or "vessel" in s or "vascular" in s for s in figure_sentences)
    has_fibro = any("fibrocartilage" in s or "Watkins" in s or "collagen" in s for s in figure_sentences)
    has_biomech = any("load" in s or "stiffness" in s for s in figure_sentences)

    parts = []
    if has_mri:
        parts.append(
            "The lower MRI signal-to-noise quotient at 8 weeks suggests a more organized repair interface on imaging, "
            "which provides an early noninvasive marker of interface maturation rather than direct proof of tissue strength."
        )
    if has_vascular:
        parts.append(
            "The CD31 finding adds a vascular component to this pattern, indicating that the repaired interface may have "
            "supported a more active vascular response during the healing phase."
        )
    if has_fibro:
        parts.append(
            "The histological findings extend the imaging observation by showing greater tendon-maturity scores, fibrocartilage formation, "
            "and collagen-related organization, which are biologically plausible intermediate steps in tendon-to-bone integration."
        )
    if has_biomech:
        parts.append(
            "The biomechanical results provide the functional end of the chain: higher load-related properties and stiffness indicate "
            "that structural maturation was accompanied by improved mechanical behavior of the repaired construct."
        )
    if not parts:
        return (
            "The available findings support a cautious mechanism-oriented interpretation, but the extracted evidence is insufficient "
            "to build a complete imaging-to-biomechanics chain."
        )
    if build_repair_mechanism_chain is not None:
        return build_repair_mechanism_chain(figure_sentences)

    bridge = (
        "Taken together, these findings support a sequential interpretation in which repair-construct design is associated with "
        "improved imaging appearance, vascular response, fibrocartilage and collagen maturation, and finally biomechanical performance. "
        "This chain is interpreted as associative rather than causal, because this study does not establish a direct "
        "mediation model among these endpoints."
    )
    return " ".join(parts + [bridge])
