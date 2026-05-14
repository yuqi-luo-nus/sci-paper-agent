#!/usr/bin/env python3
"""Build a multimodal intake bundle for medical manuscript PDFs.

Outputs:
- text/full.txt from pdftotext
- pages/page-XXX.png rendered page images from pdftoppm
- embedded-images/* extracted by pdfimages
- pdfinfo.txt
- image-list.txt from pdfimages -list
- manifest.json with counts and completeness classification
- report.md with agent-facing reading guidance

Requires Poppler CLI tools: pdfinfo, pdftotext, pdfimages, pdftoppm.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any

try:
    from PIL import Image, ImageDraw, ImageFont
except Exception:  # pragma: no cover
    Image = None
    ImageDraw = None
    ImageFont = None


@dataclass
class EmbeddedImage:
    page: int
    num: int
    type: str
    width: int
    height: int
    color: str
    bpc: int
    enc: str
    x_ppi: int | None
    y_ppi: int | None
    raw: str


def run(cmd: list[str], *, cwd: Path | None = None, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=cwd, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=check)


def require_tools(tools: list[str]) -> None:
    missing = [t for t in tools if shutil.which(t) is None]
    if missing:
        raise SystemExit(f"Missing required Poppler tools: {', '.join(missing)}")


def safe_name(path: Path) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", path.stem).strip("_") or "pdf"


def parse_pdfinfo(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in text.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip()
    return out


def parse_pdfimages_list(text: str) -> list[EmbeddedImage]:
    images: list[EmbeddedImage] = []
    for line in text.splitlines():
        line = line.rstrip()
        if not line or line.startswith("page") or line.startswith("-"):
            continue
        parts = line.split()
        # Typical poppler columns:
        # page num type width height color comp bpc enc interp object ID x-ppi y-ppi size ratio
        if len(parts) < 14:
            continue
        try:
            page = int(parts[0])
            num = int(parts[1])
            typ = parts[2]
            width = int(parts[3])
            height = int(parts[4])
            color = parts[5]
            bpc = int(parts[7])
            enc = parts[8]
            # x/y ppi normally at positions -4/-3 before size/ratio, but keep defensive.
            x_ppi = int(parts[-4]) if parts[-4].lstrip("-").isdigit() else None
            y_ppi = int(parts[-3]) if parts[-3].lstrip("-").isdigit() else None
            images.append(EmbeddedImage(page, num, typ, width, height, color, bpc, enc, x_ppi, y_ppi, line))
        except Exception:
            continue
    return images


def render_pages(pdf: Path, pages_dir: Path, dpi: int) -> list[Path]:
    pages_dir.mkdir(parents=True, exist_ok=True)
    prefix = pages_dir / "page"
    run(["pdftoppm", "-r", str(dpi), "-png", str(pdf), str(prefix)])
    return sorted(pages_dir.glob("page-*.png"))


def extract_images(pdf: Path, images_dir: Path) -> list[Path]:
    images_dir.mkdir(parents=True, exist_ok=True)
    prefix = images_dir / "img"
    # -all preserves source formats when possible; fall back to -png if unavailable.
    result = run(["pdfimages", "-all", str(pdf), str(prefix)], check=False)
    if result.returncode != 0:
        run(["pdfimages", "-png", str(pdf), str(prefix)], check=False)
    return sorted([p for p in images_dir.iterdir() if p.is_file()])


def make_contact_sheet(page_paths: list[Path], out_path: Path, max_width: int = 1800) -> str | None:
    if Image is None or not page_paths:
        return None
    thumbs = []
    for p in page_paths:
        im = Image.open(p).convert("RGB")
        im.thumbnail((360, 520))
        thumbs.append((p, im.copy()))
        im.close()
    cols = max(1, min(4, max_width // 420))
    label_h = 34
    pad = 16
    cell_w = max(im.width for _, im in thumbs) + pad * 2
    cell_h = max(im.height for _, im in thumbs) + label_h + pad * 2
    rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (cell_w * cols, cell_h * rows), "white")
    draw = ImageDraw.Draw(sheet)
    for idx, (p, im) in enumerate(thumbs):
        r, c = divmod(idx, cols)
        x = c * cell_w + pad + (cell_w - 2 * pad - im.width) // 2
        y = r * cell_h + pad
        sheet.paste(im, (x, y))
        draw.text((c * cell_w + pad, r * cell_h + pad + im.height + 6), p.stem, fill=(0, 0, 0))
    sheet.save(out_path)
    return str(out_path)


def classify_source(pages: int, text_chars: int, embedded_count: int, rendered_count: int) -> tuple[str, list[str]]:
    flags: list[str] = []
    if text_chars < max(500, pages * 200):
        flags.append("text layer is sparse or possibly scanned/image-heavy")
    if embedded_count > 0:
        flags.append(f"contains {embedded_count} embedded images; text-only extraction is incomplete")
    if rendered_count < pages:
        flags.append("not all pages rendered successfully")
    if not flags and text_chars > 0:
        return "text-complete-no-detected-embedded-images", flags
    if text_chars > 0 and embedded_count > 0:
        return "mixed-text-and-visual-source", flags
    if text_chars > 0:
        return "partial-text-source", flags
    return "visual-or-scanned-source", flags


def write_report(out: Path, pdf: Path, info: dict[str, str], text_chars: int, embedded: list[EmbeddedImage], extracted_files: list[Path], page_files: list[Path], source_class: str, flags: list[str], dpi: int) -> None:
    pages = info.get("Pages", "unknown")
    report = f"""# PDF Intake Bundle Report

## Source
- PDF: `{pdf}`
- Pages: {pages}
- Source class: **{source_class}**
- Render DPI: {dpi}
- Text characters extracted: {text_chars}
- Embedded images detected: {len(embedded)}
- Embedded image files extracted: {len(extracted_files)}
- Page render files: {len(page_files)}

## Completeness flags
"""
    if flags:
        report += "".join(f"- {f}\n" for f in flags)
    else:
        report += "- No obvious PDF-source completeness flags detected by CLI inventory.\n"

    report += """
## How the SCI manuscript agent should read this bundle
1. Read `text/full.txt` for text-layer screening only.
2. Inspect `pages/page-XXX.png` for full-page visual context, figures, tables, labels, and captions.
3. Use `image-list.txt` and `embedded-images/` to identify image-heavy evidence.
4. Do not run figure-result consistency audit from text alone.
5. If Results depend on figures/tables/statistics, require original figures/tables/statistical outputs or inspect the rendered pages/images.

## Readiness implication
"""
    if embedded:
        report += "- Because embedded images are present, text-only extraction must be treated as incomplete.\n"
        report += "- Unless visual/statistical evidence is inspected, cap readiness at Level 2 and mark figure-dependent claims as `[需图像核验]`.\n"
    else:
        report += "- No embedded images were detected, but tables/supplements may still require separate verification.\n"

    report += "\n## Key files\n"
    report += "- `pdfinfo.txt`\n- `text/full.txt`\n- `image-list.txt`\n- `pages/`\n- `embedded-images/`\n- `contact-sheet.png` when generated\n- `manifest.json`\n"

    out.joinpath("report.md").write_text(report, encoding="utf-8")


def build_bundle(pdf: Path, out_dir: Path, dpi: int) -> dict[str, Any]:
    require_tools(["pdfinfo", "pdftotext", "pdfimages", "pdftoppm"])
    pdf = pdf.resolve()
    if not pdf.exists():
        raise SystemExit(f"PDF not found: {pdf}")
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "text").mkdir(exist_ok=True)

    pdfinfo_cp = run(["pdfinfo", str(pdf)], check=False)
    pdfinfo_text = pdfinfo_cp.stdout + ("\n[stderr]\n" + pdfinfo_cp.stderr if pdfinfo_cp.stderr else "")
    (out_dir / "pdfinfo.txt").write_text(pdfinfo_text, encoding="utf-8")
    info = parse_pdfinfo(pdfinfo_text)
    pages = int(info.get("Pages", "0") or 0)

    text_path = out_dir / "text" / "full.txt"
    text_cp = run(["pdftotext", "-layout", "-enc", "UTF-8", str(pdf), str(text_path)], check=False)
    if text_cp.returncode != 0:
        (out_dir / "text" / "pdftotext-error.txt").write_text(text_cp.stderr, encoding="utf-8")
        text_path.write_text("", encoding="utf-8")
    full_text = text_path.read_text(encoding="utf-8", errors="replace")

    img_list_cp = run(["pdfimages", "-list", str(pdf)], check=False)
    image_list_text = img_list_cp.stdout + ("\n[stderr]\n" + img_list_cp.stderr if img_list_cp.stderr else "")
    (out_dir / "image-list.txt").write_text(image_list_text, encoding="utf-8")
    embedded = parse_pdfimages_list(image_list_text)

    page_files = render_pages(pdf, out_dir / "pages", dpi)
    extracted_files = extract_images(pdf, out_dir / "embedded-images")
    contact = make_contact_sheet(page_files, out_dir / "contact-sheet.png")

    source_class, flags = classify_source(pages, len(full_text), len(embedded), len(page_files))

    manifest: dict[str, Any] = {
        "pdf": str(pdf),
        "out_dir": str(out_dir.resolve()),
        "pages": pages,
        "text_chars": len(full_text),
        "embedded_images_detected": len(embedded),
        "embedded_images": [asdict(x) for x in embedded],
        "embedded_image_files_extracted": [str(p.relative_to(out_dir)) for p in extracted_files],
        "rendered_pages": [str(p.relative_to(out_dir)) for p in page_files],
        "contact_sheet": str(Path(contact).relative_to(out_dir)) if contact else None,
        "source_class": source_class,
        "completeness_flags": flags,
        "readiness_warning": "text-only extraction incomplete; inspect visual evidence" if embedded else "no embedded images detected by pdfimages; still verify tables/supplements",
        "tooling": {"pdfinfo": True, "pdftotext": True, "pdfimages": True, "pdftoppm": True, "ocr": False},
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    write_report(out_dir, pdf, info, len(full_text), embedded, extracted_files, page_files, source_class, flags, dpi)
    return manifest


def main() -> int:
    ap = argparse.ArgumentParser(description="Build a multimodal PDF intake bundle for SCI manuscript work.")
    ap.add_argument("pdf", type=Path)
    ap.add_argument("--out", type=Path, help="Output directory. Defaults to ./pdf-intake/<pdf-stem>")
    ap.add_argument("--dpi", type=int, default=180, help="Page render DPI; use 150-220 for review, 300 for detail.")
    args = ap.parse_args()
    out = args.out or Path("pdf-intake") / safe_name(args.pdf)
    manifest = build_bundle(args.pdf, out, args.dpi)
    print(json.dumps({
        "out_dir": manifest["out_dir"],
        "pages": manifest["pages"],
        "text_chars": manifest["text_chars"],
        "embedded_images_detected": manifest["embedded_images_detected"],
        "source_class": manifest["source_class"],
        "report": str(Path(manifest["out_dir"]) / "report.md"),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
