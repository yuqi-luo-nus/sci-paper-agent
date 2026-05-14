#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Mechanism-chain reasoning for orthopaedic sports medicine manuscripts."""

from __future__ import annotations

from typing import List


def build_repair_mechanism_chain(result_sentences: List[str]) -> str:
    text = " ".join(result_sentences)
    has_snq = "SNQ" in text or "MRI" in text
    has_vascular = "CD31" in text or "vessel" in text
    has_fibro = "fibrocartilage" in text or "Watkins" in text
    has_collagen = "collagen" in text
    has_biomech = "load" in text or "stiffness" in text

    clauses = [
        "The repair construct is the starting point of the proposed chain: an H-loop knotless double-row configuration may distribute compression across the footprint without the local knot burden of a knotted suture bridge.",
        "A broader and more stable compression pattern could reduce excessive interface motion while maintaining tendon-bone contact during early healing.",
    ]
    if has_snq:
        clauses.append("The lower 8-week SNQ values are consistent with a more organized tendon-bone interface on MRI.")
    if has_vascular:
        clauses.append("The higher CD31-positive vessel count places vascular response upstream of matrix maturation, providing a plausible biological bridge between construct mechanics and tissue remodeling.")
    if has_fibro:
        clauses.append("The higher Watkins score and greater fibrocartilage formation suggest progression toward a more mature transitional interface.")
    if has_collagen:
        clauses.append("Greater collagen type I composition further supports matrix organization at the healing interface.")
    if has_biomech:
        clauses.append("The higher ultimate load to failure and stiffness then represent the functional endpoint of this chain, linking tissue-level maturation with mechanical recovery.")
    clauses.append("This mechanism remains associative because the study did not experimentally isolate compression distribution, vascular signaling, fibrocartilage formation, and collagen organization as causal mediators.")
    return " ".join(clauses)
