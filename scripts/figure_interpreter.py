#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Interpret extracted figures into evidence-linked scientific claims."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List


def _entity(evidence: Dict[str, Any], key: str, default: str) -> str:
    groups = evidence.get("groups") or {}
    if key in groups:
        return groups.get(key) or default
    return (evidence.get("core_entities") or {}).get(key, default)


def _short_group(value: str, fallback: str) -> str:
    if "HLDR" in value:
        return "HLDR"
    if "KSBR" in value:
        return "KSBR"
    return fallback


def infer_direction(fig: Dict[str, Any], p_value: str = "") -> str:
    caption = fig.get("caption", "").lower()
    metric_text = " ".join(fig.get("metrics") or []).lower()
    if re.search(r"P\s*>\s*\.?05", p_value, flags=re.I):
        return "no significant between-group difference"
    if any(k in metric_text for k in ["snq"]):
        return "lower SNQ values in the intervention group"
    if any(k in metric_text for k in ["watkins", "fibrocartilage", "cd31", "collagen"]):
        return "higher healing-related quantitative values in the intervention group"
    if any(k in metric_text for k in ["ultimate load", "load to failure", "stiffness"]):
        return "improved biomechanical performance in the intervention group"
    if fig.get("statistical_markers"):
        return "significant between-group difference"
    return "descriptive figure evidence"


def panel_citation(fig: Dict[str, Any], prefer_quant_panel: bool = True) -> str:
    fig_no = fig.get("figure_number", "Figure")
    panels = fig.get("panels") or []
    if prefer_quant_panel and "B" in panels:
        return f"{fig_no}B"
    if panels:
        return f"{fig_no}{panels[0]}"
    return fig_no


def build_figure_claims(metadata: List[Dict[str, Any]], evidence: Dict[str, Any]) -> List[Dict[str, str]]:
    intervention = _short_group(_entity(evidence, "intervention", "intervention"), "intervention group")
    comparator = _short_group(_entity(evidence, "comparator", "comparator"), "comparator group")
    claims: List[Dict[str, str]] = []
    for fig in metadata:
        metrics = fig.get("metrics") or []
        p_values = fig.get("statistical_markers") or []
        time_points = fig.get("time_points") or []
        if not metrics and fig.get("modality") in {"surgical photograph", "schematic"}:
            claims.append({
                "figure": fig.get("figure_number", ""),
                "citation": panel_citation(fig, prefer_quant_panel=False),
                "time_point": "",
                "group": f"{intervention} and {comparator}",
                "metric": fig.get("modality", "figure"),
                "direction": "illustrated the repair construct or experimental procedure",
                "p_value": "",
                "sentence_ready": "false",
            })
            continue
        if not metrics:
            continue
        metric = metrics[0]
        p_value = p_values[0] if p_values else ""
        if time_points:
            time_point = max(time_points, key=lambda x: int(re.search(r"\d+", x).group(0)))
        else:
            time_point = "postoperative assessments" if p_value else ""
        direction = infer_direction(fig, p_value)
        sentence_ready = "true" if time_point and p_value and "descriptive" not in direction else "false"
        claims.append({
            "figure": fig.get("figure_number", ""),
            "citation": panel_citation(fig),
            "time_point": time_point,
            "group": f"{intervention} vs {comparator}",
            "metric": metric,
            "direction": direction,
            "p_value": p_value,
            "sentence_ready": sentence_ready,
        })
    return claims


def generate_figure_interpretation(metadata: List[Dict[str, Any]], evidence: Dict[str, Any]) -> str:
    claims = build_figure_claims(metadata, evidence)
    lines = ["# Figure Interpretation", ""]
    if not metadata:
        return "# Figure Interpretation\n\nNo figure metadata was extracted from the uploaded corpus.\n"
    for fig in metadata:
        lines.append(f"## {fig.get('figure_number', 'Figure')}")
        lines.append(f"- Modality: {fig.get('modality', 'figure')}")
        lines.append(f"- Panels: {', '.join(fig.get('panels') or ['not detected'])}")
        lines.append(f"- Groups: {', '.join(fig.get('groups') or ['not detected'])}")
        lines.append(f"- Time points: {', '.join(fig.get('time_points') or ['not detected'])}")
        lines.append(f"- Metrics: {', '.join(fig.get('metrics') or ['not detected'])}")
        lines.append(f"- Statistical markers: {', '.join(fig.get('statistical_markers') or ['not detected'])}")
        matching = [c for c in claims if c.get("figure") == fig.get("figure_number")]
        if matching:
            lines.append("- Interpretation:")
            for claim in matching:
                lines.append(f"  - {claim['direction']} ({claim['citation']}{'; ' + claim['p_value'] if claim['p_value'] else ''}).")
        else:
            lines.append("- Interpretation: descriptive support only; no quantitative claim was generated.")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def write_figure_interpretation(metadata: List[Dict[str, Any]], evidence: Dict[str, Any], output_dir: str | Path) -> Path:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    target = out / "figure_interpretation.md"
    target.write_text(generate_figure_interpretation(metadata, evidence), encoding="utf-8")
    return target


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Interpret extracted figure metadata.")
    parser.add_argument("metadata_json")
    parser.add_argument("--evidence-json", default="")
    parser.add_argument("--out-dir", default="outputs/figures")
    args = parser.parse_args()
    metadata = json.loads(Path(args.metadata_json).read_text(encoding="utf-8"))
    evidence = json.loads(Path(args.evidence_json).read_text(encoding="utf-8")) if args.evidence_json else {}
    write_figure_interpretation(metadata, evidence, args.out_dir)
    print(Path(args.out_dir) / "figure_interpretation.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
