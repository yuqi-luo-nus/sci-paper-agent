#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate Results-ready quantitative figure sentences."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Tuple

from figure_interpreter import build_figure_claims
from journal_figure_formatter import normalize_p_value
try:
    from quantitative_reasoning_engine import generate_quantitative_results
except Exception:  # pragma: no cover
    generate_quantitative_results = None


def _direction_phrase(direction: str, metric: str) -> str:
    lower = direction.lower()
    if "no significant" in lower:
        return f"no significant between-group difference was observed for {metric}"
    if "lower snq" in lower:
        return "the HLDR group demonstrated significantly lower SNQ values than the KSBR group"
    if "higher healing" in lower:
        return f"the HLDR group demonstrated significantly higher {metric} than the KSBR group"
    if "improved biomechanical" in lower:
        return f"the HLDR group demonstrated improved {metric} compared with the KSBR group"
    return f"the HLDR group demonstrated a significant between-group difference in {metric} compared with the KSBR group"


def quantitative_sentences(metadata: List[Dict[str, Any]], evidence: Dict[str, Any], corpus_text: str = "") -> Tuple[List[str], List[str]]:
    if generate_quantitative_results is not None:
        sentences, audit = generate_quantitative_results(metadata, evidence, corpus_text)
        if sentences:
            return sentences, audit
    sentences: List[str] = []
    audit: List[str] = []
    for claim in build_figure_claims(metadata, evidence):
        if claim.get("sentence_ready") != "true":
            audit.append(
                f"{claim.get('figure', 'Figure')}: quantitative sentence not generated because time point, P value, metric, or direction was incomplete."
            )
            continue
        phrase = _direction_phrase(claim["direction"], claim["metric"])
        citation = claim["citation"]
        p_value = normalize_p_value(claim["p_value"])
        time_point = claim["time_point"]
        if "no significant" in claim["direction"].lower():
            sentences.append(f"At {time_point}, {phrase} between the HLDR and KSBR groups ({citation}, {p_value}).")
        else:
            sentences.append(f"At {time_point}, {phrase} ({citation}, {p_value}).")
    return sentences, audit


def generate_quantitative_figure_results(metadata: List[Dict[str, Any]], evidence: Dict[str, Any], corpus_text: str = "") -> str:
    sentences, audit = quantitative_sentences(metadata, evidence, corpus_text)
    lines = ["# Quantitative Figure Results", ""]
    if sentences:
        lines.extend(f"- {s}" for s in sentences)
    else:
        lines.append("- No Results-ready quantitative figure sentence could be generated from the extracted figure package.")
    if audit:
        lines.extend(["", "## Not Written Into Manuscript"])
        lines.extend(f"- {item}" for item in audit)
    return "\n".join(lines) + "\n"


def write_quantitative_figure_results(metadata: List[Dict[str, Any]], evidence: Dict[str, Any], output_dir: str | Path, corpus_text: str = "") -> Path:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    target = out / "quantitative_figure_results.md"
    target.write_text(generate_quantitative_figure_results(metadata, evidence, corpus_text), encoding="utf-8")
    return target


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Write Results-ready figure sentences.")
    parser.add_argument("metadata_json")
    parser.add_argument("--evidence-json", default="")
    parser.add_argument("--out-dir", default="outputs/figures")
    args = parser.parse_args()
    metadata = json.loads(Path(args.metadata_json).read_text(encoding="utf-8"))
    evidence = json.loads(Path(args.evidence_json).read_text(encoding="utf-8")) if args.evidence_json else {}
    write_quantitative_figure_results(metadata, evidence, args.out_dir)
    print(Path(args.out_dir) / "quantitative_figure_results.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
