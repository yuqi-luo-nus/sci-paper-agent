#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Guard Discussion sections against unsupported mechanisms and overclaiming."""

from __future__ import annotations

import re
from typing import List, Tuple


OVERCLAIM_REPLACEMENTS = {
    r"\bproves\b": "suggests",
    r"\bdemonstrates clinical superiority\b": "suggests potential preclinical advantages",
    r"\bis clinically superior to\b": "showed preclinical differences from",
    r"\bwill improve clinical outcomes\b": "may inform future clinical evaluation",
    r"\bcaused\b": "was associated with",
    r"\bconfirms\b": "supports",
}

UNSUPPORTED_MECHANISM_TERMS = [
    "molecular pathway",
    "gene expression",
    "RUNX2 activation",
    "mTOR inhibition",
]


def guard_discussion(text: str) -> Tuple[str, List[str]]:
    guarded = text
    notes: List[str] = []
    for pattern, replacement in OVERCLAIM_REPLACEMENTS.items():
        new_text = re.sub(pattern, replacement, guarded, flags=re.I)
        if new_text != guarded:
            notes.append(f"Replaced overclaiming phrase matching `{pattern}`.")
            guarded = new_text
    for term in UNSUPPORTED_MECHANISM_TERMS:
        if term.lower() in guarded.lower():
            guarded = re.sub(rf"[^.]*{re.escape(term)}[^.]*\.", "", guarded, flags=re.I)
            notes.append(f"Removed unsupported mechanism involving `{term}`.")
    return guarded, notes
