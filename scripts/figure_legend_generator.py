#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate journal-style figure legends from extracted metadata."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List

from journal_figure_formatter import (
    abbreviation_note,
    figure_caption_title,
    journal_style,
    normalize_magnification,
    normalize_p_value,
    statistical_note,
)


def _clean_caption(caption: str, number: int) -> str:
    text = caption or ""
    text = re.sub(r"^#+\s*", "", text)
    text = re.sub(r"\*\*", "", text)
    text = re.sub(r"^Figure\s*\d+\.?\s*", "", text, flags=re.I)
    text = re.sub(r"\s*##\s*.*$", "", text)
    text = re.sub(r"\s*\bAbbreviations?\s*:.*$", "", text, flags=re.I)
    text = re.sub(r"\bTarget journal\b.*", "", text, flags=re.I)
    text = re.sub(r"\[?TO VERIFY[^\]\n]*\]?", "", text, flags=re.I)
    text = re.sub(r"\b(?:prompt|template|instruction|uploaded corpus|source corpus)\b.*", "", text, flags=re.I)
    text = normalize_magnification(text)
    text = normalize_p_value(text)
    text = " ".join(text.split())
    return text.strip(" -:;.")


def _panel_sentence(fig: Dict[str, Any]) -> str:
    panels = fig.get("panels") or []
    caption = fig.get("caption", "")
    if panels:
        chunks = re.split(r"\(([A-Z])\)", caption)
        panel_map = {}
        for idx in range(1, len(chunks), 2):
            panel = chunks[idx]
            desc = chunks[idx + 1] if idx + 1 < len(chunks) else ""
            panel_map[panel] = " ".join(desc.split()).strip()
        parts = [f"({panel}) {panel_map.get(panel, '')}".strip() for panel in panels]
        return " ".join(parts)
    return ""


def generate_figure_legends(metadata: List[Dict[str, Any]], target_journal: str = "") -> str:
    style = journal_style(target_journal)
    if not metadata:
        return ""
    lines = []
    for fig in metadata:
        number = fig.get("number") or fig.get("figure_number", "Figure").split()[-1]
        title = figure_caption_title(fig.get("modality", "figure"), style)
        caption = _clean_caption(fig.get("caption", ""), int(number))
        panels = _panel_sentence(fig)
        markers = fig.get("statistical_markers") or []
        stats = statistical_note(markers)
        mags = fig.get("magnification") or []
        scale_bar = fig.get("scale_bar", "not detected")
        abbrs = []
        for group in fig.get("groups") or []:
            if group in {"HLDR", "KSBR"}:
                abbrs.append(group)
        if "MRI" in fig.get("modality", ""):
            abbrs.extend(["MRI", "SNQ"])
        if "CD31" in caption:
            abbrs.append("CD31")
        notes = []
        if "mean" not in caption.lower() and markers:
            notes.append("Data are presented as mean +/- SD.")
        if mags:
            notes.append(f"Magnification: {', '.join(mags)}.")
        if scale_bar == "not detected" and fig.get("modality") in {"histology", "immunohistochemistry"}:
            notes.append("Scale bars were not detected in the source caption.")
        if stats:
            notes.append(stats)
        abbr_note = abbreviation_note(dict.fromkeys(abbrs))
        if abbr_note:
            notes.append(abbr_note)
        body = normalize_p_value(normalize_magnification(panels or caption))
        if style == "AHM" and fig.get("modality") == "schematic":
            body = f"{body} The schematic emphasizes construct design and the proposed repair-interface mechanism."
        legend = f"{title}. {body} {' '.join(notes)}"
        legend = re.sub(r"\s+", " ", legend).strip()
        legend = re.sub(r"\[?TO VERIFY[^\]\n]*\]?", "", legend, flags=re.I).strip()
        lines.append(f"Figure {number}. {legend}".strip())
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def write_figure_legends(metadata: List[Dict[str, Any]], output_dir: str | Path, target_journal: str = "") -> Path:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    target = out / "figure_legends.md"
    target.write_text(generate_figure_legends(metadata, target_journal), encoding="utf-8")
    return target


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Generate journal-ready figure legends.")
    parser.add_argument("metadata_json")
    parser.add_argument("--journal", default="American Journal of Sports Medicine")
    parser.add_argument("--out-dir", default="outputs/figures")
    args = parser.parse_args()
    metadata = json.loads(Path(args.metadata_json).read_text(encoding="utf-8"))
    write_figure_legends(metadata, args.out_dir, args.journal)
    print(Path(args.out_dir) / "figure_legends.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
