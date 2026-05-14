#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Journal-specific figure wording and notation helpers."""

from __future__ import annotations

import re
from typing import Iterable, List


def journal_style(target_journal: str) -> str:
    lower = (target_journal or "").lower()
    if "advanced healthcare materials" in lower:
        return "AHM"
    if "sports medicine" in lower or "ajsm" in lower or "american journal of sports medicine" in lower:
        return "AJSM"
    return "generic"


def normalize_p_value(text: str, style: str = "AJSM") -> str:
    text = text.replace("P<", "P <").replace("P>", "P >").replace("P=", "P =")
    text = re.sub(r"P\s*([<=>])\s*0\.", r"P \1 .", text)
    text = re.sub(r"P\s*([<=>])\s*\.", r"P \1 .", text)
    text = re.sub(r"(\*{1,4})\s*P", r"\1P", text)
    return text


def normalize_magnification(text: str) -> str:
    text = re.sub(r"\*(\d+)\s*magnification", r"\1x magnification", text, flags=re.I)
    text = re.sub(r"×\s*(\d+)", r"\1x", text)
    return text


def figure_caption_title(modality: str, style: str) -> str:
    if style == "AHM":
        mapping = {
            "schematic": "Schematic overview of repair design and healing mechanism",
            "MRI": "MRI evaluation of tendon-to-bone healing",
            "histology": "Histological assessment of tendon-to-bone interface maturation",
            "immunohistochemistry": "Immunohistochemical assessment of vascular response",
            "biomechanics": "Biomechanical performance of repaired tendon-bone constructs",
        }
    else:
        mapping = {
            "schematic": "Repair construct schematic",
            "MRI": "MRI assessment after rotator cuff repair",
            "histology": "Histological assessment of tendon-to-bone healing",
            "immunohistochemistry": "CD31 immunohistochemical assessment",
            "biomechanics": "Biomechanical testing after repair",
            "surgical photograph": "Surgical repair photographs",
        }
    return mapping.get(modality, "Figure summary")


def abbreviation_note(abbreviations: Iterable[str]) -> str:
    known = {
        "HLDR": "H-loop knotless double-row repair",
        "KSBR": "knotted suture bridge repair",
        "SNQ": "signal-to-noise quotient",
        "MRI": "magnetic resonance imaging",
        "CD31": "cluster of differentiation 31",
    }
    pairs = [f"{abbr}, {known[abbr]}" for abbr in abbreviations if abbr in known]
    return "Abbreviations: " + "; ".join(pairs) + "." if pairs else ""


def statistical_note(markers: List[str]) -> str:
    if not markers:
        return ""
    normalized = [normalize_p_value(m) for m in markers]
    star_defs = []
    if any("*P" in m or m.startswith("*") for m in normalized):
        star_defs.append("*P < .05")
        if any("**P" in m for m in normalized):
            star_defs.append("**P < .01")
        if any("***P" in m for m in normalized):
            star_defs.append("***P < .001")
        if any("****P" in m for m in normalized):
            star_defs.append("****P < .0001")
    return " ".join(dict.fromkeys(star_defs or normalized)) + "."
