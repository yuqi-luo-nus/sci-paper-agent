#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Demo/specialized relevance scoring for rotator cuff/tendon-to-bone literature.

This reranker is intentionally topic-gated and must not be used as a default
keyword bias for general medical manuscript generation.
"""

from __future__ import annotations

import re
from typing import Dict, List, Tuple


POSITIVE_WEIGHTS = {
    "rotator cuff": 8,
    "supraspinatus": 7,
    "tendon-to-bone": 7,
    "tendon bone": 7,
    "suture bridge": 6,
    "double-row": 5,
    "knotless": 4,
    "fibrocartilage": 5,
    "rabbit": 4,
    "shoulder": 4,
    "biomechanical": 3,
    "cd31": 2,
    "collagen": 2,
    "mri": 2,
}

NEGATIVE_WEIGHTS = {
    "ovary": -10,
    "ovarian": -10,
    "oocyte": -10,
    "follicle": -9,
    "gamete": -9,
    "runx2": -5,
    "cardiac": -5,
    "aorta": -5,
    "vascular smooth muscle": -5,
}


ROTATOR_TENDON_TOPIC_TERMS = [
    "rotator cuff",
    "supraspinatus",
    "tendon-to-bone",
    "tendon to bone",
    "tendon bone",
    "tendon",
    "shoulder",
    "肩袖",
    "冈上肌",
    "腱骨",
    "肌腱",
]


def is_rotator_tendon_topic(text: str) -> bool:
    low = (text or "").lower()
    return any(term in low for term in ROTATOR_TENDON_TOPIC_TERMS)


def score_reference_text(text: str) -> Tuple[int, List[str], List[str]]:
    low = (text or "").lower()
    if not is_rotator_tendon_topic(low):
        return 0, [], []
    score = 0
    positives: List[str] = []
    negatives: List[str] = []
    for term, weight in POSITIVE_WEIGHTS.items():
        if term in low:
            score += weight
            positives.append(term)
    for term, weight in NEGATIVE_WEIGHTS.items():
        if term in low:
            score += weight
            negatives.append(term)
    if negatives and not any(term in low for term in ["rotator cuff", "supraspinatus", "shoulder", "tendon-to-bone"]):
        score -= 6
    return score, positives, negatives


def score_literature_item(item: object) -> Tuple[int, List[str], List[str]]:
    text = " ".join([
        getattr(item, "title", ""),
        getattr(item, "abstract", ""),
        getattr(item, "journal", ""),
        str(getattr(item, "evidence", "")),
        str(getattr(item, "metadata", "")),
    ])
    return score_reference_text(text)
