#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Extract embedded DOCX figures into normalized run-local figure files."""

from __future__ import annotations

import zipfile
from pathlib import Path
from typing import Dict, List

IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}


def _docx_media_names(docx_path: Path) -> List[str]:
    with zipfile.ZipFile(docx_path) as zf:
        return [
            name for name in zf.namelist()
            if name.startswith("word/media/") and Path(name).suffix.lower() in IMAGE_EXTENSIONS
        ]


def _write_png(zf: zipfile.ZipFile, source_name: str, target_path: Path) -> None:
    data = zf.read(source_name)
    suffix = Path(source_name).suffix.lower()
    if suffix == ".png":
        target_path.write_bytes(data)
        return
    try:
        from PIL import Image
        import io
        image = Image.open(io.BytesIO(data))
        image.save(target_path, format="PNG")
    except Exception:
        # Keep the normalized figure number even if conversion support is absent.
        target_path.with_suffix(suffix).write_bytes(data)


def extract_docx_figures(docx_path: str | Path, output_dir: str | Path, limit: int = 8) -> List[Dict[str, str]]:
    """Extract embedded DOCX images as figure1.png, figure2.png, ... by document package order."""
    docx = Path(docx_path)
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    if docx.suffix.lower() != ".docx" or not docx.exists():
        return []

    extracted: List[Dict[str, str]] = []
    try:
        names = _docx_media_names(docx)[:limit]
        with zipfile.ZipFile(docx) as zf:
            for idx, name in enumerate(names, 1):
                target = out / f"figure{idx}.png"
                _write_png(zf, name, target)
                actual = target if target.exists() else next(out.glob(f"figure{idx}.*"), target)
                extracted.append({
                    "number": str(idx),
                    "figure_number": f"Figure {idx}",
                    "source_name": name,
                    "path": str(actual),
                    "markdown_path": f"figures/{actual.name}",
                })
    except Exception:
        return extracted
    return extracted
