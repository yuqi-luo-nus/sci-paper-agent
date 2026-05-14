#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Consistency checks for SCI figure packages."""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List

from journal_figure_formatter import normalize_p_value


def check_figure_consistency(metadata: List[Dict[str, Any]], manuscript_text: str = "", legends_text: str = "") -> Dict[str, List[str]]:
    failures: List[str] = []
    warnings: List[str] = []
    audit: List[str] = []

    numbers = [str(fig.get("number") or "") for fig in metadata if fig.get("number")]
    duplicates = [n for n, count in Counter(numbers).items() if count > 1]
    if duplicates:
        failures.append(f"Duplicate figure numbers detected: {', '.join(duplicates)}.")

    for fig in metadata:
        fig_no = fig.get("figure_number", "")
        caption = fig.get("caption", "")
        if not caption:
            failures.append(f"{fig_no}: missing caption.")
        if manuscript_text and fig_no and fig_no not in manuscript_text:
            warnings.append(f"{fig_no}: not cited in manuscript text.")
        if legends_text and fig_no.replace("Figure ", "Figure ") not in legends_text:
            warnings.append(f"{fig_no}: no generated legend found.")
        if fig.get("modality") in {"histology", "immunohistochemistry"} and fig.get("scale_bar") == "not detected":
            audit.append(f"{fig_no}: missing scale bar information.")
        if fig.get("modality") in {"histology", "immunohistochemistry"} and not fig.get("magnification"):
            audit.append(f"{fig_no}: missing magnification information.")

    key_modalities = {"MRI", "histology", "immunohistochemistry", "biomechanics"}
    for fig in metadata:
        if fig.get("modality") in key_modalities:
            citation = fig.get("figure_number", "")
            if manuscript_text and citation and citation not in manuscript_text:
                warnings.append(f"{citation}: key figure is not cited in Results/Discussion.")

    p_values = re.findall(r"\bP\s*[<=>]\s*0?\.?\d+|\*{1,4}\s*P\s*[<=>]\s*0?\.?\d+", legends_text)
    normalized = [normalize_p_value(p) for p in p_values]
    if len(set(p_values)) != len(set(normalized)):
        audit.append("P value notation was normalized in generated legends.")
    if any("P<" in p or "P>" in p for p in p_values):
        warnings.append("Inconsistent P value spacing detected in legends.")

    abbreviations = set(re.findall(r"\b[A-Z]{2,}\b", legends_text))
    explained = set(re.findall(r"([A-Z]{2,}),\s*[A-Za-z -]+", legends_text))
    unresolved = sorted(a for a in abbreviations if a in {"HLDR", "KSBR", "SNQ", "MRI", "CD31"} and a not in explained)
    if unresolved:
        audit.append(f"Unresolved abbreviations in legends: {', '.join(unresolved)}.")

    return {"failures": failures, "warnings": warnings, "audit": audit}


def graphical_abstract_draft(metadata: List[Dict[str, Any]]) -> str:
    modalities = [fig.get("modality", "figure") for fig in metadata]
    steps = [
        "H-loop knotless double-row repair versus knotted suture bridge repair",
        "footprint compression and tendon-bone contact",
    ]
    if "MRI" in modalities:
        steps.append("MRI signal organization/SNQ reduction")
    if "immunohistochemistry" in modalities:
        steps.append("CD31-positive vascular response")
    if "histology" in modalities:
        steps.append("fibrocartilage and collagen interface maturation")
    steps.append("higher load-related biomechanical recovery")
    return "# Graphical Abstract Draft\n\n" + " -> ".join(steps) + "\n"


def generate_consistency_report(metadata: List[Dict[str, Any]], manuscript_text: str = "", legends_text: str = "") -> str:
    report = check_figure_consistency(metadata, manuscript_text, legends_text)
    status = "FAIL" if report["failures"] else "PASS"
    lines = ["# Figure Consistency Report", "", f"- Status: {status}", ""]
    for label in ["failures", "warnings", "audit"]:
        title = label.replace("_", " ").title()
        lines.append(f"## {title}")
        items = report[label]
        lines.extend(f"- {item}" for item in items) if items else lines.append("- None")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def write_consistency_report(metadata: List[Dict[str, Any]], output_dir: str | Path, manuscript_text: str = "", legends_text: str = "") -> Path:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    target = out / "figure_consistency_report.md"
    target.write_text(generate_consistency_report(metadata, manuscript_text, legends_text), encoding="utf-8")
    (out / "graphical_abstract_draft.md").write_text(graphical_abstract_draft(metadata), encoding="utf-8")
    return target


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Check SCI figure consistency.")
    parser.add_argument("metadata_json")
    parser.add_argument("--manuscript", default="")
    parser.add_argument("--legends", default="")
    parser.add_argument("--out-dir", default="outputs/figures")
    args = parser.parse_args()
    metadata = json.loads(Path(args.metadata_json).read_text(encoding="utf-8"))
    manuscript = Path(args.manuscript).read_text(encoding="utf-8") if args.manuscript else ""
    legends = Path(args.legends).read_text(encoding="utf-8") if args.legends else ""
    write_consistency_report(metadata, args.out_dir, manuscript, legends)
    print(Path(args.out_dir) / "figure_consistency_report.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
