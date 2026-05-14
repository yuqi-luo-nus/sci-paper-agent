#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Protocol-style Methods expansion without inventing missing details."""

from __future__ import annotations

import re
from typing import Any, Dict, List, Tuple


REQUIRED_DETAILS = {
    "rabbit number": [r"\bn\s*=\s*\d+", r"\b\d+\s+rabbits?\b"],
    "rabbit strain": [r"New Zealand White", r"Japanese white", r"skeletally mature", r"adult rabbits?"],
    "randomization method": [r"randomi[sz]"],
    "anesthesia": [r"anesth", r"ketamine", r"isoflurane", r"pentobarbital"],
    "suture material": [r"No\.\s*\d+\s+[A-Za-z-]*suture", r"FiberWire", r"Ethibond", r"Prolene", r"PDS", r"Vicryl"],
    "loading speed": [r"\d+(?:\.\d+)?\s*(?:mm/min|mm per min|N/s)"],
    "MRI parameters": [r"tesla", r"\bT1\b", r"\bT2\b", r"TR/", r"TE/"],
    "microscope magnification": [r"[*x×]\s*\d+\s*magnification", r"\b\d+\s*[x×]\b"],
    "statistical software": [r"SPSS", r"GraphPad", r"Prism", r"R software", r"SAS"],
    "statistical tests": [r"t-test", r"ANOVA", r"Mann-Whitney", r"Kruskal-Wallis", r"post hoc"],
}


def _find_any(corpus: str, patterns: List[str]) -> str:
    for pattern in patterns:
        m = re.search(pattern, corpus, flags=re.I)
        if m:
            start = max(0, m.start() - 90)
            end = min(len(corpus), m.end() + 120)
            return " ".join(corpus[start:end].split())
    return ""


def protocol_detail_audit(corpus: str) -> Tuple[Dict[str, str], List[str]]:
    found: Dict[str, str] = {}
    missing: List[str] = []
    for label, patterns in REQUIRED_DETAILS.items():
        value = _find_any(corpus, patterns)
        if value:
            found[label] = value
        else:
            missing.append(label)
    mags = []
    for a, b in re.findall(r"[*x×]\s*(\d+)\s*magnification|\b(\d+)\s*[x×]\b", corpus, flags=re.I):
        num = a or b
        if num:
            mags.append(f"{num}x")
    if mags:
        found["microscope magnification"] = "Microscope magnifications included " + ", ".join(dict.fromkeys(mags)) + "."
        if "microscope magnification" in missing:
            missing.remove("microscope magnification")
    return found, missing


def build_protocol_methods(evidence: Dict[str, Any], corpus: str) -> Tuple[str, List[str]]:
    entities = evidence.get("core_entities") or {}
    groups = evidence.get("groups") or {}
    intervention = groups.get("intervention") or entities.get("intervention") or "the studied intervention"
    comparator = groups.get("comparator") or entities.get("comparator") or "the comparator or control group"
    model = evidence.get("model") or entities.get("population_model") or "the provided study population/model"
    outcomes = ", ".join(evidence.get("outcomes") or ["the primary and secondary outcomes reported in the input materials"])
    timepoints = ", ".join(evidence.get("time_points") or ["the reported assessment time points"])
    found, missing = protocol_detail_audit(corpus)

    magnification = found.get("microscope magnification", "Histological magnifications were taken from the figure captions when stated.")
    suture_detail = found.get("suture material", "")
    mri_detail = found.get("MRI parameters", "")
    loading_detail = found.get("loading speed", "")
    software_detail = found.get("statistical software", "")
    stats_test_detail = found.get("statistical tests", "")
    anesthesia_detail = found.get("anesthesia", "")
    randomization_detail = found.get("randomization method", "")
    strain_detail = found.get("rabbit strain", "")
    population_detail = found.get("rabbit number", "[TO BE CONFIRMED: sample size, allocation unit, and population/model details].")

    methods = f"""## Materials and Methods

### Study Design
This was an input-derived medical study evaluating {outcomes} in {model}. The study compared {intervention} with {comparator} at {timepoints}.

### Study Population or Model
{population_detail} {strain_detail or "[TO BE CONFIRMED: disease/condition definition, population/model characteristics, sex/age/weight or eligibility criteria, setting, housing if applicable, and ethics approval number]."}

### Experimental Groups and Randomization
Animals or shoulders were assigned to {intervention} or {comparator}. {randomization_detail or "[TO VERIFY: randomization sequence, allocation concealment, and blinding procedures]."}

### Anesthesia and Perioperative Care
{anesthesia_detail or "[TO VERIFY: anesthetic regimen, analgesia, antibiotic use, and humane endpoints]."}

### Surgical Procedure
The input-specified procedure, exposure, intervention, or treatment protocol was applied according to the assigned group. {suture_detail or "[TO BE CONFIRMED: procedural workflow, dose/device/material details, timing, route, postoperative or follow-up protocol, and safety monitoring]."}

### Postoperative Time Points
Postoperative assessments were performed at {timepoints}. These time points were used to assess temporal changes in the repair interface.

### MRI Assessment
Imaging or modality-specific assessment was described according to the input materials. {mri_detail or "[TO BE CONFIRMED: imaging modality, equipment, sequence/acquisition parameters, region of interest definition, and assessor blinding]."}

### Biomechanical Testing
Mechanical, functional, laboratory, or clinical testing evaluated the reported outcome domains where applicable. {loading_detail or "[TO BE CONFIRMED: specimen/sample preparation, measurement protocol, device/system, endpoint definition, and testing conditions]."}

### Histological Staining
Histological, molecular, imaging, laboratory, or clinical assessment methods should be listed only when reported. {magnification} [TO BE CONFIRMED: sample processing, assay/staining/scoring protocol, section or acquisition details, and scoring rubric].

### Immunohistochemistry
Immunohistochemical, biomarker, or mechanism-related assessment should be included only if explicitly provided. [TO BE CONFIRMED: marker identity, reagent source/dilution, detection system, quantification method, and assessor blinding].

### Outcome Measures
The principal outcome domains were {outcomes}. Outcomes were interpreted across imaging, histological, immunohistochemical, collagen-related, and biomechanical domains.

### Statistical Analysis
Between-group comparisons were interpreted using the reported P values and figure- or table-linked quantitative analyses. {stats_test_detail or "[TO VERIFY: statistical tests, post hoc correction, normality testing, and handling of repeated measures]."} {software_detail or "[TO VERIFY: statistical software and version]."}
"""
    return methods, missing
