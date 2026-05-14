#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Suppress generic AI-like manuscript language."""

from __future__ import annotations

import re
from typing import List, Tuple


REPLACEMENTS = {
    "evidence-aligned": "measured",
    "may inform future translational studies": "provides a basis for further translational evaluation",
    "suggests potential": "suggests",
    "repair-related outcomes": "study-related outcomes",
    "structural maturation": "structural changes",
    "Taken together,": "Collectively,",
    "important modifiable factor": "modifiable factor",
    "available evidence": "findings",
}


def clean_ai_language(text: str) -> Tuple[str, List[str]]:
    cleaned = text
    notes: List[str] = []
    for old, new in REPLACEMENTS.items():
        if old.lower() in cleaned.lower():
            cleaned = re.sub(re.escape(old), new, cleaned, flags=re.I)
            notes.append(f"Replaced `{old}`.")
    cleaned = re.sub(r"\bThis (?:study|paper) (?:aims to|seeks to)\b", "This study", cleaned, flags=re.I)
    cleaned = re.sub(r"[ \t]{2,}", " ", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned, notes
