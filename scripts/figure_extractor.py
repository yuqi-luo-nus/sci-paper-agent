#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Extract figure metadata from corpus files and manuscript text.

The extractor is deliberately evidence-bound. It reads captions and embedded
media when available, then infers panels, modality, time points, groups,
metrics, and statistical markers from the caption text. It does not pretend to
perform image-level diagnosis without source data.
"""

from __future__ import annotations

import json
import re
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    from docx import Document
except Exception:  # pragma: no cover
    Document = None

try:
    from docx_figure_extractor import extract_docx_figures
except Exception:  # pragma: no cover
    extract_docx_figures = None


PANEL_RE = re.compile(r"\(([A-Z])\)")
FIGURE_RE = re.compile(r"(?:^|\n)\s*(Figure|Fig\.?|图)\s*(\d+)\.?\s*(.{0,1200}?)(?=\n\s*(?:Figure|Fig\.?|图)\s*\d+\.|\Z)", re.I | re.S)


def _clean(text: str) -> str:
    return " ".join(str(text or "").split())


def _read_docx_text(path: Path) -> str:
    if Document is None:
        return ""
    try:
        doc = Document(path)
    except Exception:
        return ""
    blocks = [p.text for p in doc.paragraphs if p.text.strip()]
    for table in doc.tables:
        for row in table.rows:
            cells = [_clean(cell.text) for cell in row.cells if _clean(cell.text)]
            if cells:
                blocks.append(" | ".join(cells))
    return "\n".join(blocks)


def _embedded_docx_media(path: Path, output_dir: Optional[Path] = None) -> List[Dict[str, str]]:
    media: List[Dict[str, str]] = []
    if path.suffix.lower() != ".docx":
        return media
    if output_dir and extract_docx_figures is not None:
        extracted = extract_docx_figures(path, output_dir)
        return [
            {
                "index": item["number"],
                "source_name": item["source_name"],
                "extracted_path": item["path"],
            }
            for item in extracted
        ]
    try:
        with zipfile.ZipFile(path) as zf:
            names = [n for n in zf.namelist() if n.startswith("word/media/")]
            for idx, name in enumerate(names, 1):
                suffix = Path(name).suffix.lower() or ".bin"
                target = ""
                if output_dir:
                    media_dir = output_dir / "publication_ready_figures"
                    media_dir.mkdir(parents=True, exist_ok=True)
                    target_path = media_dir / f"source_figure_{idx:02d}{suffix}"
                    if not target_path.exists():
                        target_path.write_bytes(zf.read(name))
                    target = str(target_path)
                media.append({"index": str(idx), "source_name": name, "extracted_path": target})
    except Exception:
        return media
    return media


def _extract_captions(text: str) -> List[Dict[str, Any]]:
    captions: List[Dict[str, Any]] = []
    for match in FIGURE_RE.finditer("\n" + text + "\n"):
        number = match.group(2)
        caption = _clean(match.group(3))
        if not caption:
            continue
        captions.append({"figure_number": f"Figure {number}", "number": int(number), "caption": caption})
    if captions:
        return captions

    # Fallback for one-caption-per-line sources.
    for line in text.splitlines():
        m = re.match(r"\s*(Figure|Fig\.?|图)\s*(\d+)\.?\s*(.+)", line, flags=re.I)
        if m:
            captions.append({"figure_number": f"Figure {m.group(2)}", "number": int(m.group(2)), "caption": _clean(m.group(3))})
    return captions


def infer_modality(caption: str) -> str:
    lower = caption.lower()
    rules = [
        ("MRI", ["magnetic resonance", "mri", "snq"]),
        ("histology", ["hematoxylin", "eosin", "safranin", "fast green", "masson", "picrosirius", "staining"]),
        ("immunohistochemistry", ["cd31", "immunohistochemical", "ihc"]),
        ("biomechanics", ["ultimate load", "load to failure", "stiffness", "biomechanical"]),
        ("surgical photograph", ["surgical", "photograph", "repair photographs"]),
        ("schematic", ["illustration", "schematic", "diagram"]),
    ]
    for label, keys in rules:
        if any(k in lower for k in keys):
            return label
    return "figure"


def infer_metrics(caption: str) -> List[str]:
    metrics = []
    mapping = {
        "SNQ": ["snq", "signal-to-noise"],
        "modified Watkins tendon maturity score": ["watkins"],
        "fibrocartilage formation": ["fibrocartilage", "safranin", "fast green", "meta chromasia", "metachromasia"],
        "CD31-positive vessel count": ["cd31"],
        "collagen type I composition": ["collagen type 1", "collagen type i", "picrosirius"],
        "ultimate load": ["ultimate load"],
        "load to failure": ["load to failure"],
        "stiffness": ["stiffness"],
    }
    lower = caption.lower()
    for metric, keys in mapping.items():
        if any(k in lower for k in keys):
            metrics.append(metric)
    return metrics


def infer_groups(caption: str) -> List[str]:
    groups = []
    for token in ["HLDR", "KSBR", "H-loop knotless double-row repair", "knotted suture bridge repair"]:
        if token.lower() in caption.lower():
            groups.append(token)
    return list(dict.fromkeys(groups))


def infer_time_points(caption: str) -> List[str]:
    values = re.findall(r"\b(0|2|4|8|12|16)\s*(?:weeks?|w)\b", caption, flags=re.I)
    for series in re.findall(r"((?:0|2|4|8|12|16)(?:\s*,\s*(?:and\s*)?(?:0|2|4|8|12|16))*\s*(?:,\s*and\s*(?:0|2|4|8|12|16)|\s*and\s*(?:0|2|4|8|12|16))?)\s*weeks?", caption, flags=re.I):
        values.extend(re.findall(r"\b(0|2|4|8|12|16)\b", series))
    ordered = sorted({int(v) for v in values})
    return [f"{v} weeks" for v in ordered]


def infer_p_values(caption: str) -> List[str]:
    num = r"(?:0?\.\d+|\d+(?:\.\d+)?)"
    exact = re.findall(rf"\bP\s*[<=>]\s*{num}", caption, flags=re.I)
    stars = re.findall(rf"\*{{1,4}}\s*P\s*[<=>]\s*{num}", caption, flags=re.I)
    merged = exact + stars
    normalized = []
    for item in merged:
        value = _clean(item).replace("P<", "P <").replace("P>", "P >").replace("P=", "P =")
        value = re.sub(r"P\s*([<=>])\s*", r"P \1 ", value)
        value = re.sub(r"P ([<=>]) 0\.", r"P \1 .", value)
        normalized.append(value)
    return list(dict.fromkeys(normalized))


def infer_magnification(caption: str) -> List[str]:
    vals = re.findall(r"[*x×]\s*(\d+)\s*magnification|\b(\d+)\s*[x×]\b", caption, flags=re.I)
    out = []
    for a, b in vals:
        num = a or b
        if num:
            out.append(f"{num}x")
    return list(dict.fromkeys(out))


def enrich_caption(item: Dict[str, Any], media: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
    caption = item.get("caption", "")
    panels = PANEL_RE.findall(caption)
    return {
        **item,
        "panels": list(dict.fromkeys(panels)),
        "modality": infer_modality(caption),
        "time_points": infer_time_points(caption),
        "groups": infer_groups(caption),
        "metrics": infer_metrics(caption),
        "statistical_markers": infer_p_values(caption),
        "magnification": infer_magnification(caption),
        "scale_bar": "present" if re.search(r"scale\s*bar", caption, flags=re.I) else "not detected",
        "source_media": media or {},
    }


def extract_figure_metadata(corpus_path: str | Path, corpus_text: str = "", output_dir: str | Path | None = None) -> List[Dict[str, Any]]:
    path = Path(corpus_path)
    out_path = Path(output_dir) if output_dir else None
    text = corpus_text
    if not text and path.exists() and path.suffix.lower() == ".docx":
        text = _read_docx_text(path)
    elif not text and path.exists() and path.suffix.lower() in {".txt", ".md", ".csv"}:
        text = path.read_text(encoding="utf-8", errors="ignore")

    captions = _extract_captions(text)
    media = _embedded_docx_media(path, out_path)
    metadata: List[Dict[str, Any]] = []
    for idx, item in enumerate(captions, 0):
        media_item = media[idx] if idx < len(media) else {}
        metadata.append(enrich_caption(item, media_item))

    if not metadata and path.exists() and path.suffix.lower() in {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp"}:
        metadata.append(enrich_caption({
            "figure_number": "Figure 1",
            "number": 1,
            "caption": path.stem,
        }, {"index": "1", "source_name": path.name, "extracted_path": str(path)}))

    return metadata


def write_figure_metadata(metadata: List[Dict[str, Any]], output_dir: str | Path) -> Path:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    target = out / "figure_metadata.json"
    target.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    return target


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Extract SCI figure metadata.")
    parser.add_argument("corpus")
    parser.add_argument("--out-dir", default="outputs/figures")
    args = parser.parse_args()
    metadata = extract_figure_metadata(args.corpus, output_dir=args.out_dir)
    write_figure_metadata(metadata, args.out_dir)
    print(Path(args.out_dir) / "figure_metadata.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
