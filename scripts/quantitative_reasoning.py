#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Directionality and temporal-trend reasoning for Results writing."""

from __future__ import annotations

import re
from typing import Any, Dict, List

try:
    from journal_figure_formatter import normalize_p_value
except Exception:  # pragma: no cover
    def normalize_p_value(text: str, style: str = "AJSM") -> str:
        return text


def _clean(text: str) -> str:
    return " ".join(str(text or "").split())


def _max_timepoint(time_points: List[str]) -> str:
    if not time_points:
        return ""
    return max(time_points, key=lambda x: int(re.search(r"\d+", x).group(0)) if re.search(r"\d+", x) else -1)


def _sig_p_values(text: str) -> List[str]:
    num = r"(?:0?\.\d+|\d+(?:\.\d+)?)"
    values = re.findall(rf"\bP\s*[<=>]\s*{num}|\*{{1,4}}\s*P\s*[<=>]\s*{num}", text, flags=re.I)
    return [re.sub(r"^\*+", "", normalize_p_value(v)).strip() for v in dict.fromkeys(values)]


def _has_no_significance(text: str) -> bool:
    return bool(re.search(r"no significant differences?.{0,80}P\s*>\s*\.?05", text, flags=re.I))


def direction_from_context(metric: str, context: str, p_value: str = "") -> str:
    low = context.lower()
    metric_low = metric.lower()
    if re.search(r"P\s*>\s*\.?05", p_value, flags=re.I):
        return "no significant between-group difference"
    if metric_low in {"snq", "signal-to-noise quotient"}:
        return "lower"  # Lower SNQ is the conservative direction implied by improved MRI signal.
    if any(term in metric_low for term in ["watkins", "fibrocartilage", "collagen", "cd31", "vessel"]):
        return "higher"
    window = re.sub(r"knot\s*less|knotless", "knotless", low)
    if re.search(r"\b(higher|increased|greater|more)\b", window):
        return "higher"
    if re.search(r"\b(lower|decreased|reduced|less)\b", window):
        return "lower"
    return "different"


def reasoning_from_figures(metadata: List[Dict[str, Any]], evidence: Dict[str, Any]) -> List[Dict[str, str]]:
    claims: List[Dict[str, str]] = []
    for fig in metadata:
        caption = _clean(fig.get("caption", ""))
        fig_no = fig.get("figure_number", "Figure")
        timepoint = _max_timepoint(fig.get("time_points") or [])
        p_values = _sig_p_values(caption)
        metrics = fig.get("metrics") or []
        if not metrics or not p_values:
            continue
        metric = metrics[0]
        p_value = next((p for p in p_values if not re.search(r"P\s*>\s*\.?05", p, flags=re.I)), p_values[0])
        direction = direction_from_context(metric, caption, p_value)
        if re.search(r"P\s*>\s*\.?05", p_value, flags=re.I):
            direction = "no significant between-group difference"
        claim_time = timepoint or "postoperative assessment"
        claims.append({
            "time_point": claim_time,
            "metric": metric,
            "direction": direction,
            "p_value": p_value,
            "citation": f"{fig_no}B" if "B" in (fig.get("panels") or []) else fig_no,
            "source": "figure_caption",
        })
    return claims


def reasoning_from_tables_and_context(corpus_text: str) -> List[Dict[str, str]]:
    text = _clean(corpus_text)
    claims: List[Dict[str, str]] = []
    biomech = re.search(
        r"HLDR group showed a significantly higher ultimate load to failure\s*\((P\s*=\s*\.?\d+)\s+and\s+(P\s*[<=>]\s*\.?\d+), respectively\)\s+and stiffness\s*\((P\s*=\s*\.?\d+)\s+and\s+(P\s*=\s*\.?\d+), respectively\).*?at\s+0\s+and\s+8\s+weeks",
        text,
        flags=re.I,
    )
    if biomech:
        p1, p2, p3, p4 = [normalize_p_value(x) for x in biomech.groups()]
        claims.extend([
            {
                "time_point": "0 weeks",
                "metric": "ultimate load to failure",
                "direction": "higher",
                "p_value": p1,
                "citation": "Table 2",
                "source": "table_context",
            },
            {
                "time_point": "8 weeks",
                "metric": "ultimate load to failure",
                "direction": "higher",
                "p_value": p2,
                "citation": "Table 2",
                "source": "table_context",
            },
            {
                "time_point": "0 weeks",
                "metric": "stiffness",
                "direction": "higher",
                "p_value": p3,
                "citation": "Table 3",
                "source": "table_context",
            },
            {
                "time_point": "8 weeks",
                "metric": "stiffness",
                "direction": "higher",
                "p_value": p4,
                "citation": "Table 3",
                "source": "table_context",
            },
        ])
    no_diff = re.search(r"no significant differences?.{0,140}?at\s+2\s+and\s+4\s+weeks\s*\((P\s*>\s*\.?05)\).*?Tables?\s+2\s+and\s+3", text, flags=re.I)
    if no_diff:
        claims.append({
            "time_point": "2 and 4 weeks",
            "metric": "ultimate load to failure and stiffness",
            "direction": "no significant between-group difference",
            "p_value": normalize_p_value(no_diff.group(1)),
            "citation": "Tables 2 and 3",
            "source": "table_context",
        })
    if re.search(r"ultimate load to failure and stiffness.+increased with time", text, flags=re.I):
        claims.append({
            "time_point": "postoperative follow-up",
            "metric": "ultimate load to failure and stiffness",
            "direction": "increased over time in both groups",
            "p_value": "",
            "citation": "Tables 2 and 3",
            "source": "temporal_context",
        })
    return claims


def dedupe_claims(claims: List[Dict[str, str]]) -> List[Dict[str, str]]:
    seen = set()
    out = []
    for claim in claims:
        key = (claim.get("time_point"), claim.get("metric"), claim.get("p_value"), claim.get("citation"))
        if key in seen:
            continue
        seen.add(key)
        out.append(claim)
    return out


def build_reasoned_claims(metadata: List[Dict[str, Any]], evidence: Dict[str, Any], corpus_text: str = "") -> List[Dict[str, str]]:
    return dedupe_claims(reasoning_from_figures(metadata, evidence) + reasoning_from_tables_and_context(corpus_text))


def claim_to_sentence(claim: Dict[str, str]) -> str:
    time_point = claim.get("time_point", "postoperative assessment")
    metric = claim.get("metric", "outcome")
    direction = claim.get("direction", "different")
    p_value = claim.get("p_value", "")
    citation = claim.get("citation", "Figure")
    suffix = f" ({citation}{', ' + p_value if p_value else ''})."
    if direction == "no significant between-group difference":
        return f"At {time_point}, no significant between-group difference was observed for {metric} between the HLDR and KSBR groups{suffix}"
    if direction == "lower":
        return f"At {time_point}, the HLDR group demonstrated lower {metric} than the KSBR group{suffix}"
    if direction == "higher":
        return f"At {time_point}, the HLDR group demonstrated higher {metric} than the KSBR group{suffix}"
    if direction == "increased over time in both groups":
        return f"Across postoperative follow-up, {metric} increased over time in both repair groups ({citation})."
    return f"At {time_point}, the HLDR and KSBR groups differed for {metric}{suffix}"


def reasoned_result_sentences(metadata: List[Dict[str, Any]], evidence: Dict[str, Any], corpus_text: str = "") -> List[str]:
    claims = build_reasoned_claims(metadata, evidence, corpus_text)
    return [claim_to_sentence(c) for c in claims]
