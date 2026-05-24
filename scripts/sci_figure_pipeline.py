#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""End-to-end SCI Figure Pipeline."""

from __future__ import annotations

import json
import re
import shutil
import zipfile
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

from figure_consistency_checker import generate_consistency_report, write_consistency_report
from figure_extractor import extract_figure_metadata, write_figure_metadata
from figure_interpreter import build_figure_claims, generate_figure_interpretation, write_figure_interpretation
from figure_legend_generator import generate_figure_legends, write_figure_legends
from quantitative_figure_writer import quantitative_sentences, write_quantitative_figure_results
from docx_figure_extractor import extract_docx_figures

try:
    from pdf_intake_bundle import extract_images as extract_pdf_images
except Exception:  # pragma: no cover
    extract_pdf_images = None

IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}
PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _figure_number(value: Any, fallback: int) -> int:
    text = str(value or "")
    match = re.search(r"\d+", text)
    return int(match.group(0)) if match else fallback


def _copy_image(src: Path, dst: Path) -> str:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.exists() and src.resolve() != dst.resolve():
        shutil.copy2(src, dst)
    return dst.name


def _resolve_path_candidate(value: Any, base_dir: Path) -> Optional[Path]:
    if not value:
        return None
    path = Path(str(value))
    candidates = [path]
    if not path.is_absolute():
        candidates.append(base_dir / path)
        candidates.append(PROJECT_ROOT / path)
    for candidate in candidates:
        try:
            if candidate.exists() and candidate.suffix.lower() in {".docx", ".pdf"}:
                return candidate
        except OSError:
            continue
    return None


def _count_embedded_images(path: Path) -> int:
    if not path.exists():
        return 0
    if path.suffix.lower() == ".docx":
        try:
            with zipfile.ZipFile(path) as zf:
                return len([
                    name for name in zf.namelist()
                    if name.startswith("word/media/") and Path(name).suffix.lower() in IMAGE_EXTENSIONS
                ])
        except Exception:
            return 0
    if path.suffix.lower() == ".pdf" and extract_pdf_images is not None:
        return 1
    return 0


def _corpus_number(path: Path) -> Optional[int]:
    match = re.search(r"corpus[_\-\s]*(\d+)", path.stem, flags=re.I)
    return int(match.group(1)) if match else None


def resolve_original_figure_source(
    corpus_path: Path,
    source_metadata: Optional[Dict[str, Any]] = None,
    data_dir: Path = Path("data"),
) -> Optional[Path]:
    """Resolve the original DOCX/PDF that contains embedded figure images."""
    source_metadata = source_metadata or {}
    corpus_path = Path(corpus_path)
    if corpus_path.suffix.lower() in {".docx", ".pdf"} and corpus_path.exists():
        resolve_original_figure_source.last_debug = {
            "rule": "corpus_path_is_original_source",
            "candidates": [str(corpus_path)],
            "selected": str(corpus_path),
        }
        return corpus_path

    base_dir = corpus_path.parent if corpus_path.parent != Path("") else Path.cwd()
    metadata_keys = [
        "original_docx_path",
        "original_pdf_path",
        "uploaded_source_path",
        "source_file",
        "original_file",
    ]
    checked: List[str] = []
    for key in metadata_keys:
        candidate = _resolve_path_candidate(source_metadata.get(key), base_dir)
        if source_metadata.get(key):
            checked.append(f"{key}={source_metadata.get(key)}")
        if candidate:
            resolve_original_figure_source.last_debug = {
                "rule": f"source_metadata.{key}",
                "candidates": checked,
                "selected": str(candidate),
            }
            return candidate

    data_root = data_dir if data_dir.is_absolute() else PROJECT_ROOT / data_dir
    number = _corpus_number(corpus_path)
    if number is not None:
        candidates = [
            data_root / f"#U8bed#U6599{number}.docx",
            data_root / f"语料{number}.docx",
            data_root / f"corpus_{number}.docx",
            data_root / f"corpus{number}.docx",
        ]
        for candidate in candidates:
            checked.append(str(candidate))
            if candidate.exists():
                resolve_original_figure_source.last_debug = {
                    "rule": f"corpus_filename_rule: corpus_{number}_data.txt",
                    "candidates": checked,
                    "selected": str(candidate),
                }
                return candidate

    docx_candidates = list(data_root.glob("*.docx")) if data_root.exists() else []
    scored = sorted(
        ((candidate, _count_embedded_images(candidate)) for candidate in docx_candidates),
        key=lambda item: item[1],
        reverse=True,
    )
    checked.extend(f"{path} ({count} images)" for path, count in scored)
    if scored and scored[0][1] > 0:
        resolve_original_figure_source.last_debug = {
            "rule": "fallback_most_embedded_images",
            "candidates": checked,
            "selected": str(scored[0][0]),
        }
        return scored[0][0]

    resolve_original_figure_source.last_debug = {
        "rule": "not_found",
        "candidates": checked,
        "selected": "",
    }
    return None


resolve_original_figure_source.last_debug = {"rule": "not_run", "candidates": [], "selected": ""}


def extract_figures_from_source(source_path: str | Path, output_dir: str | Path, limit: int = 20) -> List[Dict[str, str]]:
    source = Path(source_path)
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    if source.suffix.lower() == ".docx":
        return extract_docx_figures(source, out, limit=limit)
    if source.suffix.lower() == ".pdf" and extract_pdf_images is not None:
        extracted = extract_pdf_images(source, out)
        media: List[Dict[str, str]] = []
        for idx, path in enumerate(extracted[:limit], 1):
            src = Path(path)
            target = out / f"figure{idx}{src.suffix.lower() or '.png'}"
            _copy_image(src, target)
            media.append({
                "number": str(idx),
                "figure_number": f"Figure {idx}",
                "source_name": src.name,
                "path": str(target),
                "markdown_path": f"figures/{target.name}",
            })
        return media
    return []


def _attach_source_media(metadata: List[Dict[str, Any]], media: List[Dict[str, str]]) -> None:
    for idx, item in enumerate(metadata):
        if idx >= len(media):
            break
        source = media[idx]
        item["source_media"] = {
            "index": source.get("number") or source.get("index") or str(idx + 1),
            "source_name": source.get("source_name", ""),
            "extracted_path": source.get("path", ""),
        }


def _media_from_existing_figures(out: Path) -> List[Dict[str, str]]:
    media: List[Dict[str, str]] = []
    for path in sorted(out.glob("figure*.*"), key=lambda p: _explicit_figure_number(p, 9999)):
        if path.suffix.lower() not in IMAGE_EXTENSIONS:
            continue
        number = _explicit_figure_number(path, len(media) + 1)
        media.append({
            "number": str(number),
            "figure_number": f"Figure {number}",
            "source_name": path.name,
            "path": str(path),
            "markdown_path": f"figures/{path.name}",
        })
    return media


def _write_figure_assets(out: Path, media: List[Dict[str, str]], source: Optional[Path]) -> Path:
    payload = {
        "original_figure_source": str(source) if source else "",
        "extracted_image_count": len(media),
        "assets": media,
    }
    target = out / "figure_assets.json"
    target.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return target


def _write_figure_debug_report(
    run_dir: Path,
    corpus_path: Path,
    source: Optional[Path],
    source_debug: Dict[str, Any],
    media: List[Dict[str, str]],
    metadata: List[Dict[str, Any]],
    figure_index: Dict[str, Any],
    full_paper_contains_images: Optional[bool] = None,
) -> Path:
    figure_items = figure_index.get("figure_index", []) if isinstance(figure_index, dict) else []
    lines = [
        "# Figure Debug Report",
        "",
        f"- corpus_path: {corpus_path}",
        f"- detected corpus type: {corpus_path.suffix.lower() or '[none]'}",
        f"- original_figure_source: {source if source else 'Original figure source not found.'}",
        f"- source matching rule used: {source_debug.get('rule', '')}",
        f"- embedded images found: {_count_embedded_images(source) if source else 0}",
        f"- extracted images count: {len(media)}",
        f"- copied images count: {len([p for p in (run_dir / 'figures').glob('figure*.*') if p.suffix.lower() in IMAGE_EXTENSIONS])}",
        f"- figure_index.json path: {run_dir / 'figures' / 'figure_index.json'}",
        f"- whether full_paper_en.md contains image markdown: {full_paper_contains_images if full_paper_contains_images is not None else 'not checked yet'}",
        "",
        "## Source Candidates",
    ]
    lines.extend(f"- {item}" for item in source_debug.get("candidates", []))
    lines.extend(["", "## Output Figure Paths"])
    if media:
        lines.extend(f"- {item.get('path', '')}" for item in media)
    else:
        lines.append("- none")
    lines.extend(["", "## Figure Captions Detected"])
    if metadata:
        lines.extend(f"- {item.get('figure_number', '')}: {item.get('caption', '')[:160]}" for item in metadata)
    else:
        lines.append("- none")
    lines.extend(["", "## Missing Figure Images"])
    missing = figure_index.get("missing_figures", []) if isinstance(figure_index, dict) else []
    if missing:
        lines.extend(f"- {item}" for item in missing)
    else:
        lines.append("- none")
    target = run_dir / "figure_debug_report.md"
    target.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")
    return target


def _explicit_figure_number(path: Path, fallback: int) -> int:
    match = re.search(r"(?:figure|fig)[_\-\s]*(\d+)|\b(\d+)\b", path.stem, flags=re.I)
    if not match:
        return fallback
    return int(match.group(1) or match.group(2))


def _caption_from_legends(legends: str) -> Dict[int, str]:
    captions: Dict[int, str] = {}
    pattern = re.compile(
        r"(?:^|\n)\s*(?:\*\*)?Figure\s+(\d+)\.?(?:\*\*)?\s*(.*?)(?=\n\s*(?:\*\*)?Figure\s+\d+\.?(?:\*\*)?\s|\Z)",
        flags=re.I | re.S,
    )
    for match in pattern.finditer("\n" + (legends or "").strip() + "\n"):
        num = int(match.group(1))
        caption = " ".join(match.group(2).split())
        if caption:
            captions[num] = clean_caption_text(caption)
    return captions


def clean_caption_text(caption: str) -> str:
    text = str(caption or "")
    text = re.sub(r"^#+\s*", "", text)
    text = re.sub(r"\*\*", "", text)
    text = re.sub(r"^Figure\s*\d+\.?\s*", "", text, flags=re.I)
    text = re.sub(r"\s*##\s*.*$", "", text)
    text = re.sub(r"\s*\bAbbreviations?\s*:.*$", "", text, flags=re.I)
    text = re.sub(r"\bTarget journal\b.*", "", text, flags=re.I)
    text = re.sub(r"\[?TO VERIFY[^\]\n]*\]?", "", text, flags=re.I)
    text = re.sub(r"\b(?:prompt|template|instruction|generation note|uploaded corpus|source corpus)\b.*", "", text, flags=re.I)
    text = " ".join(text.split())
    return text.strip(" -:;.")


def _scan_figure_dirs(out: Path) -> List[Path]:
    candidates = [out, out / "publication_ready_figures"]
    if out.parent.name.lower().startswith("run_") and out.parent.parent.exists():
        candidates.append(out.parent.parent / "figures")
    elif out.parent.exists():
        candidates.append(out.parent / "figures")
    found: List[Path] = []
    for folder in candidates:
        if folder.exists():
            found.extend(p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS)
    unique: Dict[str, Path] = {}
    for path in found:
        unique[str(path.resolve()).lower()] = path
    return list(unique.values())


def build_figure_index(
    metadata: List[Dict[str, Any]],
    legends: str,
    output_dir: str | Path,
    corpus_text: str = "",
    figure_files: Optional[Iterable[str | Path]] = None,
) -> Dict[str, Any]:
    """Create the run-scoped figure index and normalized figure filenames."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    explicit_files = [Path(p) for p in (figure_files or []) if Path(p).suffix.lower() in IMAGE_EXTENSIONS]
    explicit_files.extend(_scan_figure_dirs(out))
    allowed_numbers = {
        int(n)
        for n in re.findall(r"\b(?:Figure|Fig\.?)\s*(\d+)\b", corpus_text or "", flags=re.I)
    }
    allowed_numbers.update(_figure_number(m.get("number") or m.get("figure_number"), i) for i, m in enumerate(metadata, 1))
    allowed_numbers = {n for n in allowed_numbers if n > 0}

    filename_mapping: Dict[str, str] = {}
    source_mapping: Dict[str, str] = {}

    for idx, path in enumerate(explicit_files, 1):
        if not path.exists():
            continue
        number = _explicit_figure_number(path, idx)
        if allowed_numbers and number not in allowed_numbers:
            continue
        target_name = f"figure{number}{path.suffix.lower()}"
        filename_mapping[str(number)] = _copy_image(path, out / target_name)
        source_mapping[str(number)] = str(path)

    for idx, item in enumerate(metadata, 1):
        number = _figure_number(item.get("number") or item.get("figure_number"), idx)
        if allowed_numbers and number not in allowed_numbers:
            continue
        key = str(number)
        if key in filename_mapping:
            continue
        source = (item.get("source_media") or {}).get("extracted_path")
        if not source:
            continue
        src = Path(source)
        if src.exists() and src.suffix.lower() in IMAGE_EXTENSIONS:
            target_name = f"figure{number}{src.suffix.lower()}"
            filename_mapping[key] = _copy_image(src, out / target_name)
            source_mapping[key] = str(src)

    caption_mapping = _caption_from_legends(legends)
    for idx, item in enumerate(metadata, 1):
        number = _figure_number(item.get("number") or item.get("figure_number"), idx)
        caption = str(item.get("caption") or "").strip()
        if caption and number not in caption_mapping:
            caption_mapping[number] = clean_caption_text(caption)

    referenced_numbers = {
        int(n)
        for n in re.findall(r"\b(?:Figure|Fig\.?)\s*(\d+)\b", corpus_text or "", flags=re.I)
    }
    referenced_numbers.update(caption_mapping)
    if not referenced_numbers:
        referenced_numbers.update(int(k) for k in filename_mapping)
    if not referenced_numbers and metadata:
        referenced_numbers.update(_figure_number(m.get("number") or m.get("figure_number"), i) for i, m in enumerate(metadata, 1))

    figure_index = []
    for number in sorted(referenced_numbers):
        key = str(number)
        figure_index.append({
            "figure_number": f"Figure {number}",
            "number": number,
            "filename": filename_mapping.get(key, ""),
            "markdown_path": f"figures/{filename_mapping[key]}" if key in filename_mapping else "",
            "caption": caption_mapping.get(number, ""),
            "source_path": source_mapping.get(key, ""),
            "status": "present" if key in filename_mapping else "missing",
        })

    index = {
        "figure_index": figure_index,
        "figure_filename_mapping": {
            f"Figure {k}": v
            for k, v in sorted(filename_mapping.items(), key=lambda kv: int(kv[0]))
            if int(k) in set(referenced_numbers)
        },
        "caption_mapping": {f"Figure {k}": v for k, v in sorted(caption_mapping.items())},
        "missing_figures": [item["figure_number"] for item in figure_index if item["status"] == "missing"],
        "figures_dir": str(out),
    }
    (out / "figure_index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")
    return index


def figure_blocks_markdown(figure_index: Dict[str, Any]) -> str:
    blocks = []
    for item in figure_index.get("figure_index", []):
        if item.get("status") != "present" or not item.get("markdown_path"):
            continue
        label = item.get("figure_number", "Figure")
        caption = clean_caption_text(item.get("caption") or "")
        if caption:
            blocks.append(f"![{label}]({item['markdown_path']})\n\n{label}. {caption}")
        else:
            blocks.append(f"![{label}]({item['markdown_path']})")
    return "\n\n".join(blocks).strip()


def markdown_image_numbers(manuscript: str) -> set[int]:
    numbers: set[int] = set()
    for _alt, _num, path in re.findall(r"!\[([^\]]*?)(?:Figure|图)?\s*(\d+)?[^\]]*\]\((figures/[^)]+)\)", manuscript or "", flags=re.I):
        path_match = re.search(r"figure\s*(\d+)", path, flags=re.I)
        if path_match:
            numbers.add(int(path_match.group(1)))
    for match in re.finditer(r"!\[(?:Figure|图)\s*(\d+)[^\]]*\]\((figures/[^)]+)\)", manuscript or "", flags=re.I):
        numbers.add(int(match.group(1)))
    return numbers


def image_path_validation(manuscript: str, figure_index: Dict[str, Any], base_dir: str | Path) -> Dict[str, Any]:
    """Validate markdown image tags and run-local figure files before rendering."""
    base = Path(base_dir)
    debug: List[str] = []
    markdown_tags = re.findall(r"!\[[^\]]+\]\((figures/[^)]+)\)", manuscript or "", flags=re.I)
    tag_paths = {path for path in markdown_tags}
    if markdown_tags:
        debug.append(f"image detected: {len(markdown_tags)} markdown image tag(s)")
    else:
        debug.append("image detected: 0 markdown image tags")

    items = figure_index.get("figure_index", []) if isinstance(figure_index, dict) else []
    expected_present = [item for item in items if item.get("status") == "present" and item.get("markdown_path")]
    missing_files = []
    missing_markdown = []
    mapped = []
    rendered = []
    for item in expected_present:
        path = item["markdown_path"]
        number = item.get("number")
        full_path = base / path
        if full_path.exists() and full_path.suffix.lower() in IMAGE_EXTENSIONS:
            mapped.append(number)
            debug.append(f"image mapped: Figure {number} -> {path}")
        else:
            missing_files.append(f"Figure {number}")
            debug.append(f"image mapped: Figure {number} missing file at {path}")
        if path in tag_paths:
            rendered.append(number)
            debug.append(f"image rendered: Figure {number} markdown tag retained")
        else:
            missing_markdown.append(f"Figure {number}")
            debug.append(f"image rendered: Figure {number} markdown tag missing")

    validation = {
        "markdown_image_count": len(markdown_tags),
        "expected_present_count": len(expected_present),
        "mapped_figures": mapped,
        "rendered_figures": rendered,
        "missing_files": missing_files,
        "missing_markdown": missing_markdown,
        "passed": not missing_files and not missing_markdown,
        "debug_log": debug,
    }
    return validation


def render_fix_pipeline(manuscript: str, figure_index: Dict[str, Any], base_dir: str | Path) -> tuple[str, Dict[str, Any]]:
    """Reinsert markdown image tags when files exist but sanitizer/cleaner removed them."""
    before = image_path_validation(manuscript, figure_index, base_dir)
    if not before.get("missing_markdown"):
        return manuscript, before
    fixed = embed_figures_in_manuscript(manuscript, figure_index)
    after = image_path_validation(fixed, figure_index, base_dir)
    after["debug_log"] = before.get("debug_log", []) + ["render_fix pipeline: reinserted figure markdown block"] + after.get("debug_log", [])
    return fixed, after


def embed_figures_in_manuscript(manuscript: str, figure_index: Dict[str, Any]) -> str:
    figure_block = figure_blocks_markdown(figure_index)
    if not figure_block:
        return manuscript
    section = f"## Figure Legends\n\n{figure_block}"
    pattern = r"^##\s+Figure Legends\s*$"
    match = re.search(pattern, manuscript, flags=re.I | re.M)
    if not match:
        return manuscript.rstrip() + "\n\n" + section + "\n"
    body_start = match.end()
    next_heading = re.search(r"^##\s+", manuscript[body_start:], flags=re.M)
    body_end = body_start + next_heading.start() if next_heading else len(manuscript)
    existing_body = manuscript[body_start:body_end].strip()
    if existing_body and "![" not in existing_body:
        section = section.rstrip() + "\n\n" + existing_body
    return manuscript[:match.start()].rstrip() + "\n\n" + section + "\n\n" + manuscript[body_end:].lstrip()


def markdown_image_numbers(manuscript: str) -> set[int]:
    numbers: set[int] = set()
    for match in re.finditer(r"!\[([^\]]*)\]\((figures/[^)]+)\)", manuscript or "", flags=re.I):
        alt, path = match.group(1), match.group(2)
        alt_match = re.search(r"(?:Figure|Fig\.?|图)\s*(\d+)", alt, flags=re.I)
        path_match = re.search(r"figure[_\-\s]*(\d+)", path, flags=re.I)
        if alt_match:
            numbers.add(int(alt_match.group(1)))
        elif path_match:
            numbers.add(int(path_match.group(1)))
    return numbers


def image_path_validation(manuscript: str, figure_index: Dict[str, Any], base_dir: str | Path) -> Dict[str, Any]:
    """Validate markdown image tags and run-local figure files before rendering."""
    base = Path(base_dir)
    debug: List[str] = []
    markdown_tags = re.findall(r"!\[[^\]]+\]\((figures/[^)]+)\)", manuscript or "", flags=re.I)
    tag_paths = {path for path in markdown_tags}
    debug.append(f"image detected: {len(markdown_tags)} markdown image tag(s)")

    items = figure_index.get("figure_index", []) if isinstance(figure_index, dict) else []
    expected_items = [item for item in items if item.get("number") or item.get("figure_number")]
    missing_files: List[str] = []
    missing_markdown: List[str] = []
    caption_without_image: List[str] = []
    broken_paths: List[str] = []
    mapped: List[int] = []
    rendered: List[int] = []
    table_rows: List[Dict[str, Any]] = []

    for item in expected_items:
        path = str(item.get("markdown_path") or "")
        number = item.get("number") or _figure_number(item.get("figure_number"), len(table_rows) + 1)
        caption_exists = bool(str(item.get("caption", "")).strip()) or bool(re.search(rf"\bFigure\s+{number}\b", manuscript or "", flags=re.I))
        full_path = base / path if path else base / "_missing_figure_path_"
        exists = bool(path and full_path.exists() and full_path.suffix.lower() in IMAGE_EXTENSIONS)
        markdown_exists = bool(path and path in tag_paths)
        status = "PASS" if exists and markdown_exists and caption_exists else "FAIL"
        if exists:
            mapped.append(int(number))
            debug.append(f"image mapped: Figure {number} -> {path}")
        else:
            missing_files.append(f"Figure {number}")
            debug.append(f"image mapped: Figure {number} missing file at {path or '[no markdown_path]'}")
        if markdown_exists:
            rendered.append(int(number))
            debug.append(f"image rendered: Figure {number} markdown tag retained")
        else:
            missing_markdown.append(f"Figure {number}")
            debug.append(f"image rendered: Figure {number} markdown tag missing")
        if caption_exists and not markdown_exists:
            caption_without_image.append(f"Figure {number}")
        if path and not exists:
            broken_paths.append(path)
        table_rows.append({
            "figure": f"Figure {number}",
            "image_path": path,
            "exists": exists,
            "caption_exists": caption_exists,
            "status": status,
        })

    for path in sorted(tag_paths):
        if not (base / path).exists():
            broken_paths.append(path)

    return {
        "markdown_image_count": len(markdown_tags),
        "expected_present_count": len([item for item in expected_items if item.get("status") == "present"]),
        "figures_expected": len(expected_items),
        "images_found": len(mapped),
        "mapped_figures": mapped,
        "rendered_figures": rendered,
        "missing_files": sorted(set(missing_files)),
        "missing_markdown": sorted(set(missing_markdown)),
        "missing_images": sorted(set(missing_files + missing_markdown + caption_without_image)),
        "caption_without_image": sorted(set(caption_without_image)),
        "broken_paths": sorted(set(broken_paths)),
        "table_rows": table_rows,
        "passed": not missing_files and not missing_markdown and not broken_paths,
        "debug_log": debug,
    }


def deduplicate_figure_legends_preserve_images(manuscript: str) -> str:
    """Remove duplicate caption lines without removing markdown image blocks."""
    seen: set[str] = set()
    output: List[str] = []
    for line in (manuscript or "").splitlines():
        if re.match(r"^\s*!\[[^\]]*\]\(figures/[^)]+\)\s*$", line, flags=re.I):
            output.append(line)
            continue
        caption_match = re.match(r"^\s*(?:\*\*)?(Figure\s+(\d+)\..*?)(?:\*\*)?\s*$", line, flags=re.I)
        if caption_match:
            key = re.sub(r"\s+", " ", caption_match.group(1).lower()).strip()
            if key in seen:
                continue
            seen.add(key)
        output.append(line)
    return "\n".join(output).strip() + "\n"


def run_figure_pipeline(
    corpus_path: str | Path,
    corpus_text: str,
    evidence: Dict[str, Any],
    output_dir: str | Path,
    target_journal: str = "American Journal of Sports Medicine",
    manuscript_text: str = "",
    figure_files: Optional[Iterable[str | Path]] = None,
    source_metadata: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "publication_ready_figures").mkdir(parents=True, exist_ok=True)
    run_dir = out.parent

    metadata = extract_figure_metadata(corpus_path, corpus_text, out)
    source = resolve_original_figure_source(Path(corpus_path), source_metadata, PROJECT_ROOT / "data")
    source_debug = dict(getattr(resolve_original_figure_source, "last_debug", {}))
    extracted_media: List[Dict[str, str]] = []
    if source and Path(corpus_path).resolve() != source.resolve():
        extracted_media = extract_figures_from_source(source, out)
        _attach_source_media(metadata, extracted_media)
    elif source:
        extracted_media = _media_from_existing_figures(out)
    for item in metadata:
        item["caption"] = clean_caption_text(item.get("caption", ""))
    write_figure_metadata(metadata, out)
    _write_figure_assets(out, extracted_media, source)

    interpretation = generate_figure_interpretation(metadata, evidence)
    write_figure_interpretation(metadata, evidence, out)

    legends = generate_figure_legends(metadata, target_journal)
    write_figure_legends(metadata, out, target_journal)
    figure_index = build_figure_index(metadata, legends, out, corpus_text, figure_files)
    figure_index["original_figure_source"] = str(source) if source else ""
    figure_index["source_matching_rule"] = source_debug.get("rule", "")
    figure_index["extracted_image_count"] = len(extracted_media)
    figure_index["docx_extracted_count"] = len(list(out.glob("figure*.png")))
    figure_index["docx_extraction_used"] = figure_index["docx_extracted_count"] > 0
    (out / "figure_index.json").write_text(json.dumps(figure_index, ensure_ascii=False, indent=2), encoding="utf-8")
    source_payload = {
        "corpus_path": str(corpus_path),
        "original_figure_source": str(source) if source else "",
        "source_matching_rule": source_debug.get("rule", ""),
        "image_context_read": bool((source_metadata or {}).get("image_context_read")),
        "uploaded_figure_count": int((source_metadata or {}).get("uploaded_figure_count") or len(list(figure_files or []))),
        "extracted_image_count": len(extracted_media),
    }
    (run_dir / "source_metadata.json").write_text(json.dumps(source_payload, ensure_ascii=False, indent=2), encoding="utf-8")

    result_sentences, result_audit = quantitative_sentences(metadata, evidence, corpus_text)
    write_quantitative_figure_results(metadata, evidence, out, corpus_text)

    consistency = generate_consistency_report(metadata, manuscript_text, legends)
    write_consistency_report(metadata, out, manuscript_text, legends)

    claims = build_figure_claims(metadata, evidence)
    summary = {
        "figure_count": len(metadata),
        "quantitative_sentence_count": len(result_sentences),
        "metadata_path": str(out / "figure_metadata.json"),
        "interpretation_path": str(out / "figure_interpretation.md"),
        "legends_path": str(out / "figure_legends.md"),
        "consistency_report_path": str(out / "figure_consistency_report.md"),
        "figure_index_path": str(out / "figure_index.json"),
    }
    (out / "figure_pipeline_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    _write_figure_debug_report(run_dir, Path(corpus_path), source, source_debug, extracted_media, metadata, figure_index)

    return {
        "metadata": metadata,
        "claims": claims,
        "interpretation": interpretation,
        "legends": legends,
        "result_sentences": result_sentences,
        "result_audit": result_audit,
        "consistency_report": consistency,
        "summary": summary,
        "figure_index": figure_index,
        "source_metadata": source_payload,
    }


def figure_audit_addendum(figure_package: Dict[str, Any]) -> str:
    lines = ["## Figure Module Audit", ""]
    metadata = figure_package.get("metadata") or []
    figure_index = figure_package.get("figure_index") or {}
    if not metadata:
        if figure_index.get("figure_index"):
            lines.append(f"- Uploaded figure files indexed: {len(figure_index.get('figure_index', []))}")
            missing = figure_index.get("missing_figures") or []
            lines.append(f"- Missing figure files: {', '.join(missing) if missing else 'None detected'}")
            return "\n".join(lines) + "\n"
        lines.append("- No figures were extracted from the uploaded corpus.")
        return "\n".join(lines) + "\n"
    missing_scale = [f.get("figure_number", "Figure") for f in metadata if f.get("scale_bar") == "not detected" and f.get("modality") in {"histology", "immunohistochemistry"}]
    missing_legends = [f.get("figure_number", "Figure") for f in metadata if not f.get("caption")]
    inconsistent_p = "P value notation was normalized" in figure_package.get("consistency_report", "")
    unresolved_abbr = []
    for line in figure_package.get("consistency_report", "").splitlines():
        if "Unresolved abbreviations" in line:
            unresolved_abbr.append(line.lstrip("- "))
    lines.append(f"- Extracted figures: {len(metadata)}")
    lines.append(f"- Results-ready quantitative figure sentences: {len(figure_package.get('result_sentences') or [])}")
    lines.append(f"- Missing scale bars: {', '.join(missing_scale) if missing_scale else 'None detected'}")
    lines.append(f"- Missing legends: {', '.join(missing_legends) if missing_legends else 'None detected'}")
    missing_files = figure_index.get("missing_figures") or []
    lines.append(f"- Missing figure files: {', '.join(missing_files) if missing_files else 'None detected'}")
    lines.append(f"- Inconsistent P value style: {'normalized by formatter' if inconsistent_p else 'None detected'}")
    lines.append(f"- Unresolved abbreviations: {'; '.join(unresolved_abbr) if unresolved_abbr else 'None detected'}")
    if figure_package.get("result_audit"):
        lines.append("- Quantitative claims not written into manuscript:")
        lines.extend(f"  - {item}" for item in figure_package["result_audit"])
    return "\n".join(lines) + "\n"


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Run SCI Figure Pipeline.")
    parser.add_argument("--corpus", required=True)
    parser.add_argument("--evidence-json", required=True)
    parser.add_argument("--out-dir", default="outputs/figures")
    parser.add_argument("--journal", default="American Journal of Sports Medicine")
    args = parser.parse_args()
    path = Path(args.corpus)
    corpus_text = path.read_text(encoding="utf-8", errors="ignore") if path.suffix.lower() in {".txt", ".md"} else ""
    evidence = json.loads(Path(args.evidence_json).read_text(encoding="utf-8"))
    package = run_figure_pipeline(path, corpus_text, evidence, args.out_dir, args.journal)
    print(package["summary"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
