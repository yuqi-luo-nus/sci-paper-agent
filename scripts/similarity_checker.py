#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SCI manuscript originality and similarity-risk self-check.

The checker combines local lexical/internal repetition signals with optional
PubMed retrieval and paragraph-to-literature similarity scoring. It is a risk
screen only; it is not an iThenticate, Turnitin, or Crossref Similarity Check
replacement and must not be used to determine academic misconduct.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from pathlib import Path
import hashlib
import html
import json
import math
import re
import time
import traceback
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from typing import Any, Iterable

import certifi
import requests

try:
    from docx import Document
except ImportError:  # pragma: no cover - optional at runtime
    Document = None

try:
    from sentence_transformers import SentenceTransformer
except ImportError:  # pragma: no cover - optional at runtime
    SentenceTransformer = None


DEFAULT_OUTPUT_DIR = Path("output")
PUBMED_CACHE_DIR = Path(".cache") / "pubmed"
PUBMED_CACHE_TTL_SECONDS = 24 * 60 * 60
PUBMED_USER_AGENT = "SCI-Similarity-Checker/1.0"
PUBMED_ESEARCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
PUBMED_EFETCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
PUBMED_DEBUG_LOG = DEFAULT_OUTPUT_DIR / "pubmed_debug_log.txt"
PUBMED_HEADERS_JSON = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "application/json",
}
PUBMED_HEADERS_XML = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "application/xml,text/xml,*/*",
}
DISCLAIMER = (
    "This report is a local originality and similarity risk screen. It does "
    "not prove plagiarism or academic misconduct. Formal checks should still "
    "be performed with iThenticate, Turnitin, or Crossref Similarity Check "
    "when required."
)

EXCLUDED_HEADINGS = {
    "references",
    "reference",
    "bibliography",
    "figure legends",
    "figure legend",
    "figures",
    "figure",
    "table legends",
    "table legend",
    "tables",
    "table",
    "supplementary materials",
    "supplementary material",
    "supplementary",
}

ROUTINE_METHOD_PATTERNS = [
    r"\baccording to the manufacturer'?s instructions\b",
    r"\bperformed as previously described\b",
    r"\broom temperature\b",
    r"\bphosphate-buffered saline\b",
    r"\bstatistical analyses were performed\b",
    r"\bdata are presented as mean\b",
    r"\bp\s*<\s*0\.05 was considered statistically significant\b",
]

COMMON_ACADEMIC_PHRASES = [
    "remains a major cause",
    "plays an important role",
    "further studies are needed",
    "controlled laboratory study",
    "biomechanical outcomes",
    "animal model",
    "tendon-to-bone healing depends on",
    "statistically significant",
    "as previously described",
    "according to the manufacturer's instructions",
    "the aim of this study",
    "to the best of our knowledge",
    "further investigation is warranted",
    "remains unclear",
    "plays a critical role",
]

AI_STYLE_PHRASES = [
    "remains unclear",
    "plays a critical role",
    "plays an important role",
    "further investigation is warranted",
    "further studies are needed",
    "therefore",
    "highlighting the importance",
    "these findings suggest",
    "to address this gap",
]

STOPWORDS = {
    "about", "above", "after", "again", "against", "all", "also", "among", "and", "are", "because",
    "been", "before", "being", "between", "both", "but", "can", "could", "did", "does", "doing",
    "down", "during", "each", "few", "for", "from", "further", "had", "has", "have", "having",
    "here", "how", "into", "its", "itself", "may", "more", "most", "not", "our", "over", "same",
    "should", "such", "than", "that", "the", "their", "then", "there", "these", "this", "those",
    "through", "under", "until", "using", "very", "was", "were", "what", "when", "where", "which",
    "while", "who", "will", "with", "within", "without", "would", "study", "studies", "result",
    "results", "method", "methods", "conclusion", "conclusions", "background", "objective",
}

DOMAIN_STOPWORDS = {
    "patients", "group", "groups", "significant", "significantly", "analysis", "data", "clinical",
    "model", "models", "effect", "effects", "increase", "increased", "decrease", "decreased",
}

MEDICAL_QUERY_TERMS = {
    "rotator", "cuff", "repair", "tendon", "bone", "tendon-to-bone", "healing", "fibrocartilage",
    "biomechanical", "biology", "biological", "histology", "histological", "immunohistochemistry",
    "collagen", "matrix", "interface", "enthesis", "suture", "anchor", "supraspinatus",
    "infraspinatus", "shoulder", "rabbit", "rat", "rats", "mouse", "mice", "animal", "model",
    "canine", "porcine", "sheep", "tear", "defect", "transplantation", "regeneration",
    "inflammation", "macrophage", "angiogenesis", "vascular", "cartilage", "mineralization",
    "osteogenesis", "tenogenesis", "stem", "cells", "scaffold", "hydrogel", "nanoparticle",
    "growth", "factor", "platelet", "plasma", "mechanical", "load", "stiffness", "failure",
    "strength", "ultimate", "load-to-failure", "MRI", "fatty", "infiltration", "atrophy",
}

QUERY_BIGRAMS = {
    ("rotator", "cuff"): "rotator cuff",
    ("cuff", "repair"): "cuff repair",
    ("tendon", "bone"): "tendon bone",
    ("tendon-to-bone", "healing"): "tendon-to-bone healing",
    ("rat", "model"): "rat model",
    ("animal", "model"): "animal model",
    ("biomechanical", "testing"): "biomechanical testing",
    ("failure", "load"): "failure load",
    ("fatty", "infiltration"): "fatty infiltration",
}


@dataclass
class LiteratureMatch:
    title: str
    journal: str
    year: str
    pmid: str
    doi: str = "Not available"
    abstract: str = ""
    similarity_score: int = 0
    matched_concepts: list[str] = field(default_factory=list)
    evidence_explanation: str = ""


@dataclass
class ParagraphRisk:
    index: int
    section: str
    text: str
    final_score: int
    level: str
    internal_repetition_score: int
    external_similarity_score: int
    sentence_order_score: int
    ai_style_risk_score: int
    local_only_estimate: bool
    reasons: list[str] = field(default_factory=list)
    ai_style_explanation: str = ""
    matched_concepts: list[str] = field(default_factory=list)
    similarity_evidence_explanation: str = ""
    suggested_revision_direction: str = ""
    most_similar_literature: list[LiteratureMatch] = field(default_factory=list)
    matched_sources: list[str] = field(default_factory=list)
    report_percent: str = ""


class PubMedStageError(RuntimeError):
    def __init__(
        self,
        failure_stage: str,
        exc: Exception,
        url: str = "",
        params: dict[str, Any] | None = None,
        status_code: int | str = "",
        raw_response_preview: str = "",
    ) -> None:
        super().__init__(str(exc))
        self.failure_stage = failure_stage
        self.exception_type = type(exc).__name__
        self.exception_message = str(exc)
        self.url = url
        self.params = params or {}
        self.status_code = status_code
        self.raw_response_preview = raw_response_preview
        self.traceback = "".join(traceback.format_exception(type(exc), exc, exc.__traceback__))

    def to_dict(self) -> dict[str, Any]:
        return {
            "failure_stage": self.failure_stage,
            "exception_type": self.exception_type,
            "exception_message": self.exception_message,
            "traceback": self.traceback,
            "url": self.url,
            "params": self.params,
            "status_code": self.status_code,
            "raw_response_preview": self.raw_response_preview,
        }


def read_text_file(path: str | Path) -> str:
    file_path = Path(path)
    suffix = file_path.suffix.lower()
    if suffix == ".docx":
        if Document is None:
            raise RuntimeError("python-docx is required to read .docx files.")
        doc = Document(file_path)
        parts = [p.text for p in doc.paragraphs if p.text.strip()]
        for table in doc.tables:
            for row in table.rows:
                cells = [cell.text.strip().replace("\n", " ") for cell in row.cells]
                if any(cells):
                    parts.append("\t".join(cells))
        return "\n\n".join(parts)
    raw = file_path.read_bytes()
    for encoding in ("utf-8-sig", "utf-8", "gb18030", "latin-1"):
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="ignore")


def normalize_heading(line: str) -> str:
    cleaned = re.sub(r"^[#\s\d.:-]+", "", line.strip()).strip()
    cleaned = re.sub(r"\s+", " ", cleaned).lower()
    return cleaned


def is_heading(line: str) -> bool:
    stripped = line.strip()
    if not stripped:
        return False
    if stripped.startswith("#"):
        return True
    pattern = r"^(references|bibliography|figure legends?|table legends?|supplementary|methods?|results?|discussion|introduction|abstract)\b"
    return bool(len(stripped) <= 90 and re.match(pattern, stripped, re.I))


def strip_html_markup(text: str) -> str:
    text = re.sub(r"<(script|style).*?</\1>", " ", text, flags=re.I | re.S)
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.I)
    text = re.sub(r"</p\s*>", "\n\n", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    return html.unescape(text)


def iter_included_paragraphs(text: str, config: dict[str, Any] | None = None) -> list[tuple[str, str]]:
    config = config or {}
    excluded_headings = {normalize_heading(h) for h in config.get("excluded_headings", EXCLUDED_HEADINGS)}
    routine_patterns = [re.compile(p, re.I) for p in config.get("routine_method_patterns", ROUTINE_METHOD_PATTERNS)]
    current_section = "Front matter"
    excluded_section = False
    chunks: list[tuple[str, str]] = []
    buffer: list[str] = []

    def flush() -> None:
        nonlocal buffer
        paragraph = " ".join(part.strip() for part in buffer if part.strip()).strip()
        buffer = []
        if not paragraph or excluded_section:
            return
        if current_section.lower().startswith("methods") and any(pattern.search(paragraph) for pattern in routine_patterns):
            return
        if len(paragraph) < int(config.get("min_paragraph_chars", 80)):
            return
        if re.match(r"^(table|figure|fig\.|supplementary)\s+\d+", paragraph, re.I):
            return
        chunks.append((current_section, paragraph))

    text = strip_html_markup(text)
    for line in text.splitlines():
        if is_heading(line):
            flush()
            heading = normalize_heading(line)
            current_section = heading.title() if heading else current_section
            excluded_section = heading in excluded_headings
            continue
        if not line.strip():
            flush()
            continue
        buffer.append(line)
    flush()
    return chunks


def tokenize(text: str) -> list[str]:
    return re.findall(r"[A-Za-z][A-Za-z\-]{2,}|\d+(?:\.\d+)?", text.lower())


def keyword_tokens(text: str) -> list[str]:
    tokens = [
        t.strip("-").lower()
        for t in tokenize(text)
        if len(t) > 3 and t not in STOPWORDS and t not in DOMAIN_STOPWORDS
    ]
    return tokens


def extract_keywords(text: str, limit: int = 8) -> list[str]:
    counts = Counter(keyword_tokens(text))
    for phrase in COMMON_ACADEMIC_PHRASES:
        if phrase in text.lower():
            for token in tokenize(phrase):
                counts[token] = max(0, counts[token] - 2)
    return [token for token, _ in counts.most_common(limit)]


def extract_pubmed_query_keywords(text: str, limit: int = 12) -> list[str]:
    """Build a concise PubMed query from medical/procedure/model concepts."""
    lower = text.lower()
    raw_tokens = [t.strip("-").lower() for t in tokenize(text)]
    counts = Counter(
        token for token in raw_tokens
        if len(token) > 3
        and token not in STOPWORDS
        and token not in DOMAIN_STOPWORDS
        and token not in {"therefore", "however", "moreover", "suggest", "suggests", "study", "depends", "after"}
    )
    for phrase in COMMON_ACADEMIC_PHRASES:
        if phrase in lower:
            for token in tokenize(phrase):
                counts.pop(token, None)

    selected: list[str] = []
    phrase_components: set[str] = set()
    token_pairs = list(zip(raw_tokens, raw_tokens[1:]))
    if ("rotator", "cuff") in token_pairs and ("cuff", "repair") in token_pairs:
        selected.append("rotator cuff repair")
        phrase_components.update({"rotator", "cuff", "repair"})
    for pair, phrase in QUERY_BIGRAMS.items():
        if any(token in phrase_components for token in pair):
            continue
        if pair in token_pairs and phrase not in selected:
            selected.append(phrase)
            phrase_components.update(pair)

    domain_hits = [token for token, _ in counts.most_common(40) if token in MEDICAL_QUERY_TERMS]
    for token in domain_hits:
        if token in phrase_components:
            continue
        if token not in selected:
            selected.append(token)
        if len(selected) >= limit:
            return selected[:limit]

    for token, _ in counts.most_common(40):
        if token in phrase_components:
            continue
        if token not in selected:
            selected.append(token)
        if len(selected) >= limit:
            break
    return selected[:limit]


def build_pubmed_queries(paragraph: str, limit: int = 12) -> list[str]:
    keywords = extract_pubmed_query_keywords(paragraph, limit=limit)
    if not keywords:
        return []
    queries = [" ".join(keywords[:limit])]
    if len(keywords) > 6:
        queries.append(" ".join(keywords[:6]))
    if len(keywords) > 4:
        queries.append(" ".join(keywords[:4]))
    fallback_terms = [term for term in ["rotator cuff", "repair", "tendon healing", "tendon-to-bone healing", "rat model"] if term in " ".join(keywords)]
    if fallback_terms:
        queries.append(" ".join(fallback_terms[:4]))
    # Preserve order while removing duplicates and overlong accidental sentence-like queries.
    cleaned: list[str] = []
    for query in queries:
        query = re.sub(r"\s+", " ", query).strip()
        if not query:
            continue
        query_terms = query.split()
        if len(query_terms) > 18:
            query = " ".join(query_terms[:18])
        if query not in cleaned:
            cleaned.append(query)
    return cleaned


def ngrams(tokens: list[str], n: int = 5) -> set[tuple[str, ...]]:
    if len(tokens) < n:
        return set()
    return {tuple(tokens[i : i + n]) for i in range(len(tokens) - n + 1)}


def overlap_ratio(a: set[tuple[str, ...]], b: set[tuple[str, ...]]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / max(1, min(len(a), len(b)))


def common_phrase_hits(text: str) -> list[str]:
    lower = text.lower()
    return [phrase for phrase in COMMON_ACADEMIC_PHRASES if phrase in lower]


def parse_similarity_report(report_text: str | None) -> list[dict[str, str]]:
    if not report_text:
        return []
    text = strip_html_markup(report_text)
    entries: list[dict[str, str]] = []
    source_pattern = re.compile(r"(?P<percent>\d{1,3}(?:\.\d+)?)\s*%\s*(?P<context>.{0,220})", flags=re.S)
    for match in source_pattern.finditer(text):
        percent = match.group("percent")
        context = re.sub(r"\s+", " ", match.group("context")).strip(" -:;|")
        url_match = re.search(r"https?://[^\s)>\"]+", context)
        doi_match = re.search(r"\b10\.\d{4,9}/[-._;()/:A-Z0-9]+\b", context, re.I)
        source = url_match.group(0) if url_match else doi_match.group(0) if doi_match else context[:160]
        entries.append({"percent": f"{percent}%", "source": source or "Unspecified source", "context": context})
    return entries[:50]


def match_report_entries(paragraph: str, entries: Iterable[dict[str, str]]) -> tuple[list[str], str]:
    paragraph_l = paragraph.lower()
    paragraph_tokens = set(tokenize(paragraph))
    sources: list[str] = []
    highest = ""
    for entry in entries:
        context = entry.get("context", "").lower()
        context_tokens = set(tokenize(context))
        token_overlap = len(paragraph_tokens & context_tokens) / max(1, min(len(paragraph_tokens), len(context_tokens)))
        if context and (
            context[:80] in paragraph_l
            or SequenceMatcher(None, paragraph_l[:500], context[:500]).ratio() > 0.38
            or token_overlap >= 0.35
        ):
            sources.append(entry.get("source", "Unspecified source"))
            highest = entry.get("percent", highest)
    return sources[:5], highest


def cache_key(prefix: str, value: str) -> Path:
    PUBMED_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(value.encode("utf-8")).hexdigest()[:24]
    return PUBMED_CACHE_DIR / f"{prefix}_{digest}.json"


def clean_pubmed_failure_cache() -> None:
    """Remove stale failure-only cache artifacts before PubMed retrieval."""
    candidates = [
        PUBMED_CACHE_DIR,
        Path(".cache") / "failure",
        PUBMED_CACHE_DIR / "failure",
        PUBMED_CACHE_DIR / "pubmed_failed.json",
        Path("pubmed_failed.json"),
        Path("pubmed_debug_log_old.txt"),
        DEFAULT_OUTPUT_DIR / "pubmed_debug_log_old.txt",
    ]
    for path in candidates:
        try:
            if path.is_dir():
                for child in path.rglob("*"):
                    if child.is_file():
                        child.unlink()
                for child in sorted(path.rglob("*"), reverse=True):
                    if child.is_dir():
                        child.rmdir()
                path.rmdir()
            elif path.exists():
                path.unlink()
        except Exception:
            pass


def reset_pubmed_debug_log() -> None:
    try:
        PUBMED_DEBUG_LOG.parent.mkdir(parents=True, exist_ok=True)
        PUBMED_DEBUG_LOG.write_text("", encoding="utf-8")
    except Exception:
        pass


def append_pubmed_debug(stage: str, event: str, payload: dict[str, Any] | None = None, exc: Exception | None = None) -> None:
    payload = payload or {}
    try:
        PUBMED_DEBUG_LOG.parent.mkdir(parents=True, exist_ok=True)
        lines = [
            f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] stage={stage} event={event}",
            json.dumps(payload, ensure_ascii=False, indent=2, default=str),
        ]
        if exc is not None:
            lines.append("traceback:")
            lines.append("".join(traceback.format_exception(type(exc), exc, exc.__traceback__)))
        PUBMED_DEBUG_LOG.write_text(
            (PUBMED_DEBUG_LOG.read_text(encoding="utf-8") if PUBMED_DEBUG_LOG.exists() else "")
            + "\n".join(lines)
            + "\n\n",
            encoding="utf-8",
        )
    except Exception:
        pass


def write_project_pubmed_test_log(result: dict[str, Any]) -> None:
    lines = [
        "[Project PubMed Retrieval Test]",
        f"query={result.get('final_query', '')}",
        f"url={result.get('url', result.get('request_url', ''))}",
        f"params={json.dumps(result.get('params', {}), ensure_ascii=False, default=str)}",
        f"status_code={result.get('status_code', '')}",
        f"raw_response_preview={result.get('raw_response_preview', '')}",
        f"parsed_pmids={json.dumps(result.get('parsed_pmids', result.get('parsed_idlist', [])), ensure_ascii=False)}",
        f"failure_stage={result.get('failure_stage', '')}",
        f"exception_type={result.get('exception_type', '')}",
        f"exception_message={result.get('exception_message', '')}",
        "traceback=",
        str(result.get("traceback", "")),
    ]
    try:
        PUBMED_DEBUG_LOG.parent.mkdir(parents=True, exist_ok=True)
        PUBMED_DEBUG_LOG.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    except Exception:
        pass


def read_cache(path: Path) -> Any | None:
    if not path.exists():
        return None
    if time.time() - path.stat().st_mtime > PUBMED_CACHE_TTL_SECONDS:
        return None
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
        return payload if payload.get("success") is True else None
    except Exception:
        return None


def write_cache(path: Path, payload: Any) -> None:
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(payload, dict) and payload.get("success") is True:
            path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception:
        pass


def pubmed_get_json(
    endpoint: str,
    params: dict[str, str],
    debug_logs: list[dict[str, Any]],
    query: str,
    timeout: int = 30,
) -> dict[str, Any]:
    last_error: Exception | None = None
    last_url = endpoint
    last_status: int | str = ""
    last_preview = ""
    for attempt in range(1, 4):
        try:
            print("[PubMed] Query:", query)
            response = requests.get(
                endpoint,
                params=params,
                headers=PUBMED_HEADERS_JSON,
                timeout=timeout,
                verify=certifi.where(),
            )
            last_url = response.url
            last_status = response.status_code
            print("[PubMed] URL:", response.url)
            print("[PubMed] Response status:", response.status_code)
            body = response.text
            last_preview = body[:1000]
            response.raise_for_status()
            try:
                payload = response.json()
            except Exception as exc:
                debug_logs.append({
                    "stage": "esearch_json_parse",
                    "query": query,
                    "url": response.url,
                    "params": params,
                    "status": response.status_code,
                    "attempt": attempt,
                    "raw_response_preview": last_preview,
                    "failure_stage": "esearch_json_parse",
                    "exception_type": type(exc).__name__,
                    "exception_message": str(exc),
                    "traceback": "".join(traceback.format_exception(type(exc), exc, exc.__traceback__)),
                })
                append_pubmed_debug("esearch_json_parse", "error", {"query": query, "url": response.url, "params": params, "status_code": response.status_code, "raw_response_preview": last_preview}, exc)
                raise PubMedStageError("esearch_json_parse", exc, response.url, params, response.status_code, last_preview) from exc
            debug_logs.append({
                "stage": "retrieval",
                "query": query,
                "url": response.url,
                "params": params,
                "status": response.status_code,
                "attempt": attempt,
                "raw_response_preview": last_preview,
                "error": "",
            })
            append_pubmed_debug("retrieval", "success", {"query": query, "url": response.url, "params": params, "status_code": response.status_code, "raw_response_preview": last_preview})
            return payload
        except Exception as exc:
            if isinstance(exc, PubMedStageError):
                raise
            last_error = exc
            print("[PubMed] ERROR:", str(exc))
            traceback.print_exc()
            debug_logs.append({
                "stage": "retrieval_failed",
                "query": query,
                "url": last_url,
                "params": params,
                "status": last_status or "ERROR",
                "attempt": attempt,
                "raw_response_preview": last_preview,
                "failure_stage": "esearch_request",
                "exception_type": type(exc).__name__,
                "exception_message": str(exc),
                "traceback": "".join(traceback.format_exception(type(exc), exc, exc.__traceback__)),
                "error": str(exc),
            })
            append_pubmed_debug("esearch_request", "error", {"query": query, "url": last_url, "params": params, "status_code": last_status, "raw_response_preview": last_preview, "attempt": attempt}, exc)
            if attempt < 3:
                time.sleep(attempt)
    raise PubMedStageError("esearch_request", last_error or RuntimeError("Unknown PubMed request error"), last_url, params, last_status, last_preview)


def pubmed_get_xml(
    endpoint: str,
    params: dict[str, str],
    debug_logs: list[dict[str, Any]],
    query: str,
    timeout: int = 30,
) -> ET.Element:
    last_error: Exception | None = None
    last_url = endpoint
    last_status: int | str = ""
    last_preview = ""
    for attempt in range(1, 4):
        try:
            print("[PubMed] Query:", query)
            response = requests.get(
                endpoint,
                params=params,
                headers=PUBMED_HEADERS_XML,
                timeout=timeout,
                verify=certifi.where(),
            )
            last_url = response.url
            last_status = response.status_code
            print("[PubMed] URL:", response.url)
            print("[PubMed] Response status:", response.status_code)
            body = response.text
            last_preview = body[:1000]
            response.raise_for_status()
            debug_logs.append({
                "stage": "efetch",
                "query": query,
                "url": response.url,
                "params": params,
                "status": response.status_code,
                "attempt": attempt,
                "raw_response_preview": last_preview,
                "error": "",
            })
            append_pubmed_debug("efetch", "success", {"query": query, "url": response.url, "params": params, "status_code": response.status_code, "raw_response_preview": last_preview})
            try:
                return ET.fromstring(body)
            except Exception as exc:
                append_pubmed_debug("efetch_xml_parse", "error", {"query": query, "url": response.url, "params": params, "status_code": response.status_code, "raw_response_preview": last_preview}, exc)
                raise PubMedStageError("efetch_xml_parse", exc, response.url, params, response.status_code, last_preview) from exc
        except Exception as exc:
            if isinstance(exc, PubMedStageError):
                raise
            last_error = exc
            print("[PubMed] ERROR:", str(exc))
            traceback.print_exc()
            debug_logs.append({
                "stage": "efetch_failed",
                "query": query,
                "url": last_url,
                "params": params,
                "status": last_status or "ERROR",
                "attempt": attempt,
                "raw_response_preview": last_preview,
                "failure_stage": "efetch_request",
                "exception_type": type(exc).__name__,
                "exception_message": str(exc),
                "traceback": "".join(traceback.format_exception(type(exc), exc, exc.__traceback__)),
                "error": str(exc),
            })
            append_pubmed_debug("efetch_request", "error", {"query": query, "url": last_url, "params": params, "status_code": last_status, "raw_response_preview": last_preview, "attempt": attempt}, exc)
            if attempt < 3:
                time.sleep(attempt)
    raise PubMedStageError("efetch_request", last_error or RuntimeError("Unknown PubMed efetch error"), last_url, params, last_status, last_preview)


def search_pubmed_ids(query: str, retmax: int = 10, debug_logs: list[dict[str, Any]] | None = None) -> list[str]:
    debug_logs = debug_logs if debug_logs is not None else []
    clean_pubmed_failure_cache()
    query = re.sub(r"\s+", " ", query).strip()
    cached = read_cache(cache_key("esearch", f"{query}|{retmax}"))
    if cached is not None:
        pmids = cached.get("pmids", [])
        print("[PubMed] Query:", query)
        print("[PubMed] URL:", cached.get("url", "cache"))
        print("[PubMed] Response status:", "CACHE")
        print("[PubMed] PMID count:", len(pmids))
        debug_logs.append({"query": query, "url": cached.get("url", "cache"), "status": "CACHE", "pmid_count": len(pmids), "attempt": 0, "error": ""})
        return pmids
    params = {
        "db": "pubmed",
        "term": query,
        "retmode": "json",
        "retmax": str(retmax),
    }
    payload = pubmed_get_json(PUBMED_ESEARCH_URL, params, debug_logs, query)
    try:
        pmids = payload.get("esearchresult", {}).get("idlist", [])
    except Exception as exc:
        append_pubmed_debug("parsing_failed", "esearch_parse_error", {"query": query, "payload": str(payload)[:1000]}, exc)
        raise RuntimeError(f"parsing_failed: {exc}") from exc
    print("[PubMed] PMID count:", len(pmids))
    if debug_logs:
        debug_logs[-1]["pmid_count"] = len(pmids)
        url = debug_logs[-1].get("url", PUBMED_ESEARCH_URL)
    else:
        url = PUBMED_ESEARCH_URL
    append_pubmed_debug("parsing", "parsed_pmids", {"query": query, "parsed_pmids": pmids})
    write_cache(cache_key("esearch", f"{query}|{retmax}"), {"success": True, "query": query, "url": url, "pmids": pmids})
    return pmids


def test_project_pubmed_retrieval() -> dict[str, Any]:
    """Run only the project PubMed ESearch retrieval path, without similarity scoring."""
    clean_pubmed_failure_cache()
    debug_logs: list[dict[str, Any]] = []
    query = "rotator cuff repair tendon healing"
    params = {
        "db": "pubmed",
        "term": query,
        "retmode": "json",
        "retmax": 10,
    }
    reset_pubmed_debug_log()
    try:
        payload = pubmed_get_json(PUBMED_ESEARCH_URL, params, debug_logs, query)
        pmids = payload.get("esearchresult", {}).get("idlist", [])
        last_log = debug_logs[-1] if debug_logs else {}
        result = {
            "success": True,
            "final_query": query,
            "url": last_log.get("url", PUBMED_ESEARCH_URL),
            "request_url": last_log.get("url", PUBMED_ESEARCH_URL),
            "params": params,
            "status_code": last_log.get("status"),
            "raw_response_preview": last_log.get("raw_response_preview", "")[:500],
            "parsed_pmids": pmids,
            "parsed_idlist": pmids,
            "pmid_count": len(pmids),
            "failure_stage": "",
            "exception_type": "",
            "exception_message": "",
            "traceback": "",
        }
    except PubMedStageError as exc:
        result = {
            "success": False,
            "final_query": query,
            "url": exc.url or PUBMED_ESEARCH_URL,
            "request_url": exc.url or PUBMED_ESEARCH_URL,
            "params": params,
            "status_code": exc.status_code,
            "raw_response_preview": exc.raw_response_preview[:500],
            "parsed_pmids": [],
            "parsed_idlist": [],
            "pmid_count": 0,
            **exc.to_dict(),
        }
    except Exception as exc:
        tb = "".join(traceback.format_exception(type(exc), exc, exc.__traceback__))
        result = {
            "success": False,
            "final_query": query,
            "url": PUBMED_ESEARCH_URL,
            "request_url": PUBMED_ESEARCH_URL,
            "params": params,
            "status_code": "",
            "raw_response_preview": "",
            "parsed_pmids": [],
            "parsed_idlist": [],
            "pmid_count": 0,
            "failure_stage": "project_pubmed_test",
            "exception_type": type(exc).__name__,
            "exception_message": str(exc),
            "traceback": tb,
        }
    write_project_pubmed_test_log(result)
    print("final query:", result["final_query"])
    print("status_code:", result["status_code"])
    print("response_text preview:", result["raw_response_preview"])
    print("parsed pmids:", result["parsed_pmids"])
    print("pmid count:", result["pmid_count"])
    if not result["success"]:
        print("failure_stage:", result["failure_stage"])
        print("exception_type:", result["exception_type"])
        print("exception_message:", result["exception_message"])
    return result


def test_pubmed_retrieval() -> dict[str, Any]:
    return test_project_pubmed_retrieval()


def fetch_pubmed_records(pmids: list[str], debug_logs: list[dict[str, Any]] | None = None) -> list[LiteratureMatch]:
    debug_logs = debug_logs if debug_logs is not None else []
    if not pmids:
        return []
    cache_path = cache_key("efetch", ",".join(pmids))
    cached = read_cache(cache_path)
    if cached is not None:
        return [LiteratureMatch(**item) for item in cached.get("records", [])]
    params = {"db": "pubmed", "id": ",".join(pmids), "retmode": "xml"}
    root = pubmed_get_xml(PUBMED_EFETCH_URL, params, debug_logs, f"efetch {len(pmids)} PMIDs")
    records: list[LiteratureMatch] = []
    try:
        for article in root.findall(".//PubmedArticle"):
            pmid = "".join(article.findtext(".//PMID") or "").strip()
            title = "".join(article.findtext(".//ArticleTitle") or "").strip()
            journal = "".join(article.findtext(".//Journal/Title") or article.findtext(".//ISOAbbreviation") or "").strip()
            year = (
                article.findtext(".//JournalIssue/PubDate/Year")
                or article.findtext(".//ArticleDate/Year")
                or article.findtext(".//MedlineDate")
                or "Not available"
            )
            abstract_parts = []
            for abstract_text in article.findall(".//Abstract/AbstractText"):
                label = abstract_text.attrib.get("Label", "")
                text = "".join(abstract_text.itertext()).strip()
                if text:
                    abstract_parts.append(f"{label}: {text}" if label else text)
            doi = "Not available"
            for article_id in article.findall(".//ArticleId"):
                if article_id.attrib.get("IdType", "").lower() == "doi" and article_id.text:
                    doi = article_id.text.strip()
                    break
            if pmid and (title or abstract_parts):
                records.append(LiteratureMatch(
                    title=re.sub(r"\s+", " ", title),
                    journal=re.sub(r"\s+", " ", journal) or "Not available",
                    year=str(year).strip(),
                    pmid=pmid,
                    doi=doi,
                    abstract=re.sub(r"\s+", " ", " ".join(abstract_parts)),
                ))
    except Exception as exc:
        append_pubmed_debug("parsing_failed", "efetch_parse_error", {"pmids": pmids}, exc)
        raise RuntimeError(f"parsing_failed: {exc}") from exc
    append_pubmed_debug("abstract", "parsed_records", {"pmids": pmids, "record_count": len(records), "records": [{"pmid": r.pmid, "has_abstract": bool(r.abstract)} for r in records]})
    write_cache(cache_path, {"success": True, "pmids": pmids, "records": [asdict(record) for record in records]})
    return records


def retrieve_pubmed_candidates(paragraph: str, retmax: int = 10) -> tuple[list[LiteratureMatch], dict[str, Any]]:
    queries = build_pubmed_queries(paragraph, limit=12)
    for fallback_query in ["rotator cuff repair tendon healing", "rotator cuff repair", "tendon-to-bone healing"]:
        if fallback_query not in queries:
            queries.append(fallback_query)
    debug: dict[str, Any] = {
        "queries": queries,
        "records": [],
        "pmid_count": 0,
        "abstract_count": 0,
        "status": "Failed",
        "esearch_status": "Skipped",
        "efetch_status": "Skipped",
        "stage": "",
        "retrieval_succeeded": False,
        "downstream_failed": False,
        "empty_result": False,
        "failure_stage": "",
        "exception_type": "",
        "exception_message": "",
        "traceback": "",
        "fallback_reason": "",
        "error": "",
    }
    request_logs: list[dict[str, Any]] = []
    if not queries:
        debug["stage"] = "retrieval_failed"
        debug["failure_stage"] = "query_build"
        debug["fallback_reason"] = "retrieval_failed: no searchable medical keywords extracted."
        append_pubmed_debug("retrieval_failed", "no_searchable_keywords", {"paragraph_preview": paragraph[:300]})
        return [], debug
    all_pmids: list[str] = []
    try:
        for query in queries:
            pmids: list[str] = []
            query_error = ""
            try:
                pmids = search_pubmed_ids(query, retmax=retmax, debug_logs=request_logs)
            except PubMedStageError as exc:
                query_error = exc.exception_message
                debug.update(exc.to_dict())
                print("[PubMed] ERROR:", query_error)
                traceback.print_exc()
            except Exception as exc:
                query_error = str(exc)
                debug["failure_stage"] = "esearch_request"
                debug["exception_type"] = type(exc).__name__
                debug["exception_message"] = str(exc)
                debug["traceback"] = "".join(traceback.format_exception(type(exc), exc, exc.__traceback__))
                print("[PubMed] ERROR:", query_error)
                traceback.print_exc()
            if query_error:
                debug["stage"] = "retrieval_failed"
                debug["esearch_status"] = "Failed"
                debug["fallback_reason"] = f"retrieval_failed: {query_error}"
                debug["error"] = query_error
                continue
            all_pmids = list(dict.fromkeys(all_pmids + pmids))
            if pmids:
                debug["retrieval_succeeded"] = True
                debug["esearch_status"] = "Success"
                debug["successful_query"] = query
                debug["stage"] = ""
                debug["fallback_reason"] = ""
                debug["error"] = ""
                debug["failure_stage"] = ""
                debug["exception_type"] = ""
                debug["exception_message"] = ""
                debug["traceback"] = ""
            elif debug["esearch_status"] != "Success":
                debug["esearch_status"] = "Empty"
            if len(all_pmids) >= 5:
                break
            time.sleep(0.12)
        debug["pmid_count"] = len(all_pmids)
        if not all_pmids:
            if not debug.get("fallback_reason"):
                debug["stage"] = "empty_result"
                debug["empty_result"] = True
                debug["esearch_status"] = "Empty"
                debug["fallback_reason"] = "empty_result: ESearch status_code=200 and JSON parsed, but all fallback queries returned idlist=[]."
            debug["request_logs"] = request_logs
            return [], debug
        try:
            records = fetch_pubmed_records(all_pmids[:retmax], debug_logs=request_logs)
        except PubMedStageError as exc:
            debug.update(exc.to_dict())
            debug["stage"] = "efetch_failed"
            debug["efetch_status"] = "Failed"
            debug["downstream_failed"] = True
            debug["error"] = exc.exception_message
            debug["fallback_reason"] = f"efetch_failed: {exc.exception_message}"
            debug["request_logs"] = request_logs
            append_pubmed_debug("efetch_failed", "downstream_after_esearch", {"pmids": all_pmids[:retmax], **exc.to_dict()}, exc)
            return [], debug
        except RuntimeError as exc:
            msg = str(exc)
            if msg.startswith("parsing_failed"):
                debug["stage"] = "parsing_failed"
                debug["failure_stage"] = "efetch_parse"
                debug["fallback_reason"] = msg
            else:
                debug["stage"] = "efetch_failed"
                debug["failure_stage"] = "efetch_request"
                debug["fallback_reason"] = f"efetch_failed: {msg}"
            debug["efetch_status"] = "Failed"
            debug["exception_type"] = type(exc).__name__
            debug["exception_message"] = msg
            debug["traceback"] = "".join(traceback.format_exception(type(exc), exc, exc.__traceback__))
            debug["downstream_failed"] = True
            debug["error"] = msg
            debug["request_logs"] = request_logs
            append_pubmed_debug(debug["stage"], "downstream_after_retrieval", {"pmids": all_pmids[:retmax], "error": msg}, exc)
            return [], debug
        debug["records"] = [{"pmid": r.pmid, "title": r.title, "has_abstract": bool(r.abstract)} for r in records]
        debug["abstract_count"] = sum(1 for r in records if r.abstract)
        debug["request_logs"] = request_logs
        debug["efetch_status"] = "Success"
        if not records:
            debug["stage"] = "abstract_failed"
            debug["failure_stage"] = "abstract_parse"
            debug["downstream_failed"] = True
            debug["fallback_reason"] = "abstract_failed: EFetch returned no parseable title or abstract records."
            append_pubmed_debug("abstract_failed", "no_parseable_records", {"pmids": all_pmids[:retmax]})
            return [], debug
        has_abstract = any(record.abstract for record in records)
        debug["status"] = "Success" if has_abstract else "Partial"
        debug["stage"] = "retrieval_success"
        if not has_abstract:
            debug["stage"] = "abstract_failed"
            debug["failure_stage"] = "abstract_missing"
            debug["fallback_reason"] = "abstract_failed: PubMed records were retrieved, but abstracts were missing; title-only similarity will be used."
            append_pubmed_debug("abstract_failed", "missing_abstracts", {"pmids": all_pmids[:retmax]})
        return records, debug
    except Exception as exc:
        print("[PubMed] ERROR:", str(exc))
        traceback.print_exc()
        debug["error"] = str(exc)
        debug["stage"] = "retrieval_failed"
        debug["esearch_status"] = "Failed"
        debug["failure_stage"] = "esearch_request"
        debug["exception_type"] = type(exc).__name__
        debug["exception_message"] = str(exc)
        debug["traceback"] = "".join(traceback.format_exception(type(exc), exc, exc.__traceback__))
        debug["fallback_reason"] = f"retrieval_failed: {exc}"
        debug["request_logs"] = request_logs
        append_pubmed_debug("retrieval_failed", "unexpected_error", {"queries": queries}, exc)
        return [], debug


class SimilarityEncoder:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2", enable_embeddings: bool = True) -> None:
        self.model_name = model_name
        self.model = None
        self.mode = "local-token-cosine"
        self.error = ""
        if not enable_embeddings:
            self.error = "embedding model loading disabled; using local token cosine."
        elif SentenceTransformer is not None:
            try:
                self.model = SentenceTransformer(model_name)
                self.mode = f"sentence-transformers:{model_name}"
            except Exception as exc:
                self.error = f"sentence-transformers unavailable ({exc}); using local token cosine."
        else:
            self.error = "sentence-transformers is not installed; using local token cosine."

    def pair_scores(self, paragraph: str, candidate_texts: list[str]) -> list[float]:
        if not candidate_texts:
            return []
        if self.model is not None:
            vectors = self.model.encode([paragraph] + candidate_texts, normalize_embeddings=True)
            base = vectors[0]
            return [float(base @ vector) for vector in vectors[1:]]
        return [token_cosine(paragraph, candidate) for candidate in candidate_texts]


def token_cosine(a: str, b: str) -> float:
    a_counts = Counter(keyword_tokens(a))
    b_counts = Counter(keyword_tokens(b))
    if not a_counts or not b_counts:
        return 0.0
    keys = set(a_counts) | set(b_counts)
    numerator = sum(a_counts[k] * b_counts[k] for k in keys)
    a_norm = math.sqrt(sum(v * v for v in a_counts.values()))
    b_norm = math.sqrt(sum(v * v for v in b_counts.values()))
    return numerator / max(1e-9, a_norm * b_norm)


def lexical_similarity_score(paragraph: str, match: LiteratureMatch) -> float:
    """Transparent lexical fallback for PubMed title/abstract comparison."""
    title = match.title or ""
    abstract = match.abstract or ""
    combined = f"{title}. {abstract}".strip()
    cosine_score = token_cosine(paragraph, combined)
    p_terms = set(keyword_tokens(paragraph))
    c_terms = set(keyword_tokens(combined))
    jaccard = len(p_terms & c_terms) / max(1, len(p_terms | c_terms))
    title_cosine = token_cosine(paragraph, title)
    abstract_cosine = token_cosine(paragraph, abstract)
    return max(cosine_score, 0.45 * title_cosine + 0.45 * abstract_cosine + 0.10 * jaccard)


def matched_concepts(paragraph: str, literature_text: str, limit: int = 12) -> list[str]:
    p_keywords = set(extract_keywords(paragraph, limit=20))
    l_keywords = set(extract_keywords(literature_text, limit=30))
    return sorted(p_keywords & l_keywords)[:limit]


def score_internal_risk(
    idx: int,
    text: str,
    fingerprints: list[set[tuple[str, ...]]],
    report_entries: list[dict[str, str]],
) -> tuple[int, list[str], list[str], str]:
    tokens = tokenize(text)
    score = 0
    reasons: list[str] = []
    phrase_hits = common_phrase_hits(text)
    if phrase_hits:
        score += min(12, 3 * len(phrase_hits))
        reasons.append("common academic phrasing detected but down-weighted: " + "; ".join(phrase_hits[:4]))

    max_internal_overlap = 0.0
    for other_idx, other_fp in enumerate(fingerprints):
        if other_idx == idx:
            continue
        max_internal_overlap = max(max_internal_overlap, overlap_ratio(fingerprints[idx], other_fp))
    if max_internal_overlap >= 0.35:
        score += 45
        reasons.append(f"high internal repeated wording ({max_internal_overlap:.0%} 5-gram overlap)")
    elif max_internal_overlap >= 0.18:
        score += 25
        reasons.append(f"moderate internal repeated wording ({max_internal_overlap:.0%} 5-gram overlap)")

    if len(tokens) > 180:
        score += 15
        reasons.append("long paragraph may preserve source sentence order")
    if re.search(r"\[[0-9,\-\s]+\]|\([A-Za-z][A-Za-z]+ et al\.,? \d{4}\)", text) and len(tokens) > 100:
        score += 10
        reasons.append("citation-dense long paragraph should be checked for close paraphrase")

    sources, percent = match_report_entries(text, report_entries)
    if sources:
        score += 35
        reasons.append("uploaded similarity report appears to match this paragraph")
    return min(100, score), reasons, sources, percent


def sentence_order_risk(paragraph: str, top_match: LiteratureMatch | None) -> tuple[int, str]:
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", paragraph) if len(s.strip()) > 20]
    if not top_match or not top_match.abstract:
        base = min(35, max(0, len(sentences) - 5) * 6)
        return base, "Estimated from paragraph length because external sentence-order comparison was unavailable."
    para_text = " ".join(sentences[:6]).lower()
    lit_text = (top_match.title + " " + top_match.abstract).lower()[:1200]
    ratio = SequenceMatcher(None, para_text[:900], lit_text).ratio()
    concept_bonus = min(0.2, len(top_match.matched_concepts) * 0.02)
    score = int(max(0, min(100, (ratio + concept_bonus) * 100)))
    return score, f"Sentence-order proxy combines sequence similarity ({ratio:.2f}) and ordered concept continuity."


def ai_style_risk(text: str) -> tuple[int, str]:
    lower = text.lower()
    phrase_hits = [phrase for phrase in AI_STYLE_PHRASES if phrase in lower]
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
    lengths = [len(tokenize(sentence)) for sentence in sentences]
    score = min(45, len(phrase_hits) * 12)
    explanations: list[str] = []
    if phrase_hits:
        explanations.append("generic/template phrases: " + "; ".join(phrase_hits[:5]))
    if len(lengths) >= 4:
        mean = sum(lengths) / len(lengths)
        variance = sum((length - mean) ** 2 for length in lengths) / len(lengths)
        if mean >= 18 and variance <= 18:
            score += 25
            explanations.append("sentence lengths are unusually even across the paragraph")
    template_patterns = [
        r"\b(background|however|therefore|purpose|aim)\b.*\b(gap|unclear|unknown)\b.*\b(important|critical|warranted)\b",
        r"\bto address this gap\b.*\bwe\b.*\btherefore\b",
    ]
    if any(re.search(pattern, lower, flags=re.S) for pattern in template_patterns):
        score += 30
        explanations.append("logic flow resembles a Background-Gap-Importance-Purpose template")
    return min(100, score), "; ".join(explanations) if explanations else "No strong AI-style writing signal detected."


def classify_level(score: int) -> str:
    if score >= 70:
        return "High"
    if score >= 40:
        return "Moderate"
    return "Low"


def revision_direction(risk: ParagraphRisk) -> str:
    if risk.local_only_estimate:
        return (
            "Review the paragraph against the cited literature manually because external literature similarity was not completed. "
            "Reduce internal repetition, shorten overlong sentence chains, and replace generic academic phrasing with "
            "study-specific mechanisms, measurements, and conclusions."
        )
    return (
        "Rebuild the paragraph around the manuscript's own data and citations rather than the source article's wording. "
        "Change sentence order, separate shared background concepts from novel findings, keep numeric results unchanged, "
        "and replace generic claims with precise study-specific interpretation."
    )


def score_paragraphs(
    paragraphs: list[tuple[str, str]],
    report_entries: list[dict[str, str]] | None = None,
    enable_pubmed: bool = True,
    enable_embeddings: bool = True,
    enable_ai_risk: bool = True,
    pubmed_retmax: int = 10,
    embedding_model: str = "all-MiniLM-L6-v2",
) -> tuple[list[ParagraphRisk], dict[str, Any]]:
    report_entries = report_entries or []
    fingerprints = [ngrams(tokenize(text), 5) for _, text in paragraphs]
    encoder = SimilarityEncoder(embedding_model, enable_embeddings=enable_embeddings)
    pubmed_failures: list[str] = []
    pubmed_successes = 0
    pubmed_partials = 0
    pubmed_retrieval_downstream_failures = 0
    pubmed_attempted_paragraphs = 0
    retrieval_logs: list[dict[str, Any]] = []
    embedding_status = "Success" if encoder.model is not None else ("Skipped" if not enable_embeddings else "Failed")
    embedding_errors: list[str] = [encoder.error] if encoder.error else []
    risks: list[ParagraphRisk] = []

    for idx, (section, text) in enumerate(paragraphs):
        internal_score, reasons, sources, percent = score_internal_risk(idx, text, fingerprints, report_entries)
        if enable_ai_risk:
            ai_score, ai_explanation = ai_style_risk(text)
        else:
            ai_score, ai_explanation = 0, "AI-style writing risk detection disabled for this run."
        candidates: list[LiteratureMatch] = []
        external_available = False
        retrieval_debug: dict[str, Any] = {}

        if enable_pubmed:
            pubmed_attempted_paragraphs += 1
            candidates, retrieval_debug = retrieve_pubmed_candidates(text, retmax=pubmed_retmax)
            retrieval_debug["paragraph_index"] = idx + 1
            retrieval_debug["section"] = section
            retrieval_logs.append(retrieval_debug)
            print(
                "[PubMedParagraph]",
                f"paragraph_index={idx + 1}",
                f"query={retrieval_debug.get('successful_query') or (retrieval_debug.get('queries') or [''])[0]}",
                f"esearch_status={retrieval_debug.get('esearch_status')}",
                f"pmid_count={retrieval_debug.get('pmid_count', 0)}",
                f"efetch_status={retrieval_debug.get('efetch_status')}",
                f"abstract_count={retrieval_debug.get('abstract_count', 0)}",
                f"failure_stage={retrieval_debug.get('failure_stage', '')}",
                f"exception_message={retrieval_debug.get('exception_message', '')}",
            )
            if retrieval_debug.get("fallback_reason"):
                pubmed_failures.append(f"Paragraph {idx + 1}: {retrieval_debug['fallback_reason']}")
            if retrieval_debug.get("downstream_failed") and retrieval_debug.get("retrieval_succeeded"):
                pubmed_retrieval_downstream_failures += 1
            if candidates:
                external_available = True
                if retrieval_debug.get("status") == "Success":
                    pubmed_successes += 1
                else:
                    pubmed_partials += 1
                candidate_texts = [f"{item.title}. {item.abstract}" for item in candidates]
                try:
                    append_pubmed_debug("embedding", "start", {"paragraph_index": idx + 1, "candidate_count": len(candidate_texts), "mode": encoder.mode})
                    if encoder.model is None:
                        scores = [lexical_similarity_score(text, candidate) for candidate in candidates]
                        append_pubmed_debug("embedding", "skipped_lexical_fallback", {"paragraph_index": idx + 1, "scores": scores[:10]})
                    else:
                        scores = encoder.pair_scores(text, candidate_texts)
                    append_pubmed_debug("embedding", "success", {"paragraph_index": idx + 1, "scores": scores[:10]})
                except Exception as exc:
                    embedding_status = "Failed"
                    retrieval_debug["stage"] = "embedding_failed"
                    retrieval_debug["downstream_failed"] = True
                    embedding_errors.append(str(exc))
                    print("[SimilarityCheck] Embedding ERROR:", str(exc))
                    traceback.print_exc()
                    append_pubmed_debug("embedding_failed", "error", {"paragraph_index": idx + 1, "candidate_count": len(candidate_texts)}, exc)
                    scores = [lexical_similarity_score(text, candidate) for candidate in candidates]
                try:
                    append_pubmed_debug("similarity_scoring", "start", {"paragraph_index": idx + 1, "candidate_count": len(candidates)})
                    for candidate, score in zip(candidates, scores):
                        candidate.similarity_score = int(max(0, min(100, round(score * 100))))
                        candidate.matched_concepts = matched_concepts(text, f"{candidate.title} {candidate.abstract}")
                        candidate.evidence_explanation = explain_match(text, candidate)
                    candidates.sort(key=lambda item: item.similarity_score, reverse=True)
                    append_pubmed_debug("similarity_scoring", "success", {"paragraph_index": idx + 1, "top_score": candidates[0].similarity_score if candidates else 0})
                except Exception as exc:
                    retrieval_debug["stage"] = "similarity_scoring_failed"
                    retrieval_debug["downstream_failed"] = True
                    pubmed_retrieval_downstream_failures += 1
                    pubmed_failures.append(f"Paragraph {idx + 1}: similarity_scoring_failed: {exc}")
                    append_pubmed_debug("similarity_scoring_failed", "error", {"paragraph_index": idx + 1}, exc)
                    candidates = []

        top_matches = candidates[:3]
        external_score = top_matches[0].similarity_score if top_matches else 0
        order_score, order_explanation = sentence_order_risk(text, top_matches[0] if top_matches else None)
        phrase_hits = common_phrase_hits(text)
        if phrase_hits and external_score < 55 and order_score < 45:
            internal_score = max(0, internal_score - min(10, len(phrase_hits) * 3))
            ai_score = max(0, ai_score - min(8, len(phrase_hits) * 2))
            reasons.append("common academic phrase filter lowered risk because external/order signals were not high")

        local_only = not external_available
        if local_only:
            final_score = int(round(0.45 * internal_score + 0.30 * order_score + 0.25 * ai_score))
        else:
            final_score = int(round(0.25 * internal_score + 0.50 * external_score + 0.15 * order_score + 0.10 * ai_score))

        all_concepts = sorted({concept for match in top_matches for concept in match.matched_concepts})
        evidence = build_similarity_evidence(top_matches, order_explanation, local_only)
        risk = ParagraphRisk(
            index=idx + 1,
            section=section,
            text=text,
            final_score=max(0, min(100, final_score)),
            level=classify_level(max(0, min(100, final_score))),
            internal_repetition_score=internal_score,
            external_similarity_score=external_score,
            sentence_order_score=order_score,
            ai_style_risk_score=ai_score,
            local_only_estimate=local_only,
            reasons=reasons or ["no obvious local lexical/internal risk signal"],
            ai_style_explanation=ai_explanation,
            matched_concepts=all_concepts,
            similarity_evidence_explanation=evidence,
            suggested_revision_direction="",
            most_similar_literature=top_matches,
            matched_sources=sources,
            report_percent=percent,
        )
        risk.suggested_revision_direction = revision_direction(risk)
        risks.append(risk)

    if not enable_pubmed:
        pubmed_status = "Disabled"
        pubmed_esearch_status = "Skipped"
        pubmed_efetch_status = "Skipped"
        external_similarity_mode = "Local-only"
    elif pubmed_successes + pubmed_partials:
        successful_pubmed_paragraphs = pubmed_successes + pubmed_partials
        pubmed_status = "Success" if successful_pubmed_paragraphs == pubmed_attempted_paragraphs else "Partial"
        esearch_values = [item.get("esearch_status") for item in retrieval_logs if item.get("esearch_status") and item.get("esearch_status") != "Skipped"]
        efetch_values = [item.get("efetch_status") for item in retrieval_logs if item.get("efetch_status") and item.get("efetch_status") != "Skipped"]
        pubmed_esearch_status = "Partial" if any(v in {"Failed", "Empty"} for v in esearch_values) else "Success"
        pubmed_efetch_status = "Partial" if any(v == "Failed" for v in efetch_values) else "Success"
        external_similarity_mode = "PubMed online semantic" if embedding_status == "Success" else "PubMed online lexical fallback"
    elif pubmed_retrieval_downstream_failures:
        pubmed_status = "RetrievalSucceededDownstreamFailed"
        pubmed_esearch_status = "Success"
        pubmed_efetch_status = "Failed" if any(item.get("efetch_status") == "Failed" for item in retrieval_logs) else "Skipped"
        external_similarity_mode = "Local-only"
    else:
        pubmed_status = "Failed"
        pubmed_esearch_status = "Empty" if any(item.get("empty_result") for item in retrieval_logs) else "Failed"
        pubmed_efetch_status = "Skipped"
        external_similarity_mode = "Local-only"
    metadata = {
        "pubmed_status": pubmed_status,
        "pubmed_esearch_status": pubmed_esearch_status,
        "pubmed_efetch_status": pubmed_efetch_status,
        "embedding_status": embedding_status,
        "external_similarity_mode": external_similarity_mode,
        "report_mode": external_similarity_mode,
        "embedding_mode": encoder.mode,
        "embedding_note": encoder.error,
        "embedding_errors": embedding_errors[:10],
        "pubmed_successful_paragraphs": pubmed_successes,
        "pubmed_partial_paragraphs": pubmed_partials,
        "pubmed_attempted_paragraphs": pubmed_attempted_paragraphs,
        "pubmed_downstream_failed_paragraphs": pubmed_retrieval_downstream_failures,
        "pubmed_failures": pubmed_failures[:20],
        "retrieval_logs": retrieval_logs[:50],
        "pubmed_debug_log_path": str(PUBMED_DEBUG_LOG),
        "similarity_mode": external_similarity_mode,
        "use_local_library": False,
        "online_pubmed_enabled": enable_pubmed,
    }
    return risks, metadata


def explain_match(paragraph: str, match: LiteratureMatch) -> str:
    concepts = match.matched_concepts[:8]
    concept_text = ", ".join(concepts) if concepts else "limited explicit keyword overlap"
    if match.similarity_score >= 70:
        strength = "high semantic proximity"
    elif match.similarity_score >= 45:
        strength = "moderate semantic proximity"
    else:
        strength = "low semantic proximity"
    return (
        f"{strength} to the PubMed title/abstract based on shared concepts ({concept_text}). "
        "This is a source-tracing signal, not proof of copied text."
    )


def build_similarity_evidence(matches: list[LiteratureMatch], order_explanation: str, local_only: bool) -> str:
    if local_only:
        return "External literature similarity was not completed; evidence is limited to lexical/internal and AI-style signals."
    if not matches:
        return "PubMed retrieval was available, but no comparable title/abstract evidence was retained."
    top = matches[0]
    return (
        f"Top PubMed match scored {top.similarity_score}/100. "
        f"Overlapping concepts: {', '.join(top.matched_concepts[:10]) or 'limited explicit overlap'}. "
        f"{order_explanation}"
    )


def section_summary(risks: list[ParagraphRisk]) -> list[dict[str, Any]]:
    grouped: dict[str, list[ParagraphRisk]] = defaultdict(list)
    for risk in risks:
        grouped[risk.section].append(risk)
    rows = []
    for section, items in grouped.items():
        rows.append({
            "section": section,
            "paragraphs": len(items),
            "average_final_score": round(sum(item.final_score for item in items) / len(items), 1),
            "high_risk": sum(1 for item in items if item.level == "High"),
            "moderate_risk": sum(1 for item in items if item.level == "Moderate"),
        })
    return rows


def format_literature_md(matches: list[LiteratureMatch]) -> list[str]:
    if not matches:
        return ["- No PubMed title/abstract match available."]
    lines: list[str] = []
    for i, match in enumerate(matches, 1):
        lines.append(
            f"{i}. {match.title or 'Untitled'} | {match.journal or 'Not available'} | "
            f"{match.year or 'Not available'} | PMID: {match.pmid} | DOI: {match.doi or 'Not available'} | "
            f"Similarity: {match.similarity_score}/100"
        )
    return lines


def format_risk_block(risk: ParagraphRisk) -> list[str]:
    excerpt = risk.text if len(risk.text) <= 1200 else risk.text[:1200].rstrip() + " ..."
    lines = [
        f"### Paragraph {risk.index} | {risk.section}",
        "",
        f"- Final risk score: {risk.final_score}/100",
        f"- Risk level: {risk.level}",
        f"- Internal repetition score: {risk.internal_repetition_score}/100",
        f"- External literature similarity score: {risk.external_similarity_score}/100",
        f"- Sentence order score: {risk.sentence_order_score}/100",
        f"- AI-style writing risk score: {risk.ai_style_risk_score}/100",
        f"- Local-only estimate: {'Yes' if risk.local_only_estimate else 'No'}",
        "",
        "**Original paragraph**",
        "",
        f"> {excerpt}",
        "",
        "**Most similar literature Top 3**",
        "",
    ]
    lines.extend(format_literature_md(risk.most_similar_literature))
    lines.extend([
        "",
        f"**Matched concepts / overlapping concepts:** {', '.join(risk.matched_concepts) if risk.matched_concepts else 'None retained'}",
        "",
        f"**Similarity evidence explanation:** {risk.similarity_evidence_explanation}",
        "",
        f"**AI-style risk explanation:** {risk.ai_style_explanation}",
        "",
        "**Local/internal reasons:**",
    ])
    lines.extend(f"- {reason}" for reason in risk.reasons)
    if risk.matched_sources:
        lines.append(f"- Uploaded report percent: {risk.report_percent or 'not specified'}")
        lines.extend(f"- Matched uploaded-report source: {source}" for source in risk.matched_sources)
    lines.extend(["", f"**Suggested revision direction:** {risk.suggested_revision_direction}", ""])
    return lines


def build_markdown_report(
    risks: list[ParagraphRisk],
    report_entries: list[dict[str, str]],
    source_name: str,
    metadata: dict[str, Any],
) -> str:
    high = [risk for risk in risks if risk.level == "High"]
    moderate = [risk for risk in risks if risk.level == "Moderate"]
    low = [risk for risk in risks if risk.level == "Low"]
    rows = section_summary(risks)
    lines = [
        "# SCI Originality & Similarity Check Report",
        "",
        "Disclaimer:",
        DISCLAIMER,
        "",
        "## Summary",
        "",
        f"- Manuscript source: `{source_name}`",
        f"- Checked paragraphs: {len(risks)}",
        f"- High-risk paragraphs: {len(high)}",
        f"- Moderate-risk paragraphs: {len(moderate)}",
        f"- PubMed status: {metadata.get('pubmed_status', 'Failed')}",
        f"- PubMed ESearch: {metadata.get('pubmed_esearch_status', 'Skipped')}",
        f"- PubMed EFetch: {metadata.get('pubmed_efetch_status', 'Skipped')}",
        f"- Embedding status: {metadata.get('embedding_status', 'Failed')}",
        f"- External similarity mode: {metadata.get('external_similarity_mode', 'Local-only estimate')}",
        f"- Report mode: {metadata.get('report_mode', 'Local-only estimate')}",
        f"- Embedding mode: {metadata.get('embedding_mode', 'local-token-cosine')}",
        f"- Uploaded similarity-report entries parsed: {len(report_entries)}",
        "",
        "## Section-level Risk Summary",
        "",
        "| Section | Paragraphs | Average risk | High | Moderate |",
        "|---|---:|---:|---:|---:|",
    ]
    for row in rows:
        lines.append(
            f"| {row['section']} | {row['paragraphs']} | {row['average_final_score']} | "
            f"{row['high_risk']} | {row['moderate_risk']} |"
        )
    lines.extend(["", "## High-risk Paragraphs", ""])
    if not high:
        lines.append("- No high-risk paragraph was detected.")
    for risk in high:
        lines.extend(format_risk_block(risk))
    lines.extend(["", "## Moderate-risk Paragraphs", ""])
    if not moderate:
        lines.append("- No moderate-risk paragraph was detected.")
    for risk in moderate:
        lines.extend(format_risk_block(risk))
    lines.extend(["", "## Low-risk Summary", "", f"- Low-risk paragraphs: {len(low)}"])
    if metadata.get("retrieval_logs"):
        lines.extend(["", "## PubMed Retrieval Debug Summary", ""])
        for item in metadata["retrieval_logs"][:10]:
            queries = "; ".join(item.get("queries", [])[:3])
            lines.append(
                f"- Paragraph {item.get('paragraph_index')} ({item.get('section')}): "
                f"status={item.get('status')}, PMID count={item.get('pmid_count', 0)}, "
                f"queries={queries or 'none'}, fallback={item.get('fallback_reason') or 'none'}"
            )
    if metadata.get("pubmed_failures"):
        lines.extend(["", "## PubMed Retrieval Notes", ""])
        for failure in metadata["pubmed_failures"]:
            lines.append(f"- {failure}")
    lines.extend([
        "",
        "## Method",
        "",
        "- Manuscript text is split by section and paragraph; References, Tables, Figure legends, and Supplementary material are excluded.",
        "- Local lexical/internal risk includes n-gram overlap, long paragraph signals, repeated wording, and optional uploaded similarity-report traces.",
        "- External literature similarity uses PubMed / NCBI E-utilities to retrieve real title/abstract records with PMID and DOI when available.",
        "- Paragraphs and PubMed title+abstract candidates are compared with sentence-transformers when available; otherwise a transparent local token-cosine fallback is used.",
        "- AI-style writing risk detects generic academic phrasing, unusually even sentence lengths, and template-like Background-Gap-Importance-Purpose logic.",
        "- Common academic phrase filtering lowers risk for normal medical consensus expressions unless high external similarity and ordered concept continuity are also present.",
        "- Final score = 0.25 * internal repetition + 0.50 * external literature similarity + 0.15 * sentence order + 0.10 * AI-style risk. If external processing cannot be completed, the score is marked as a local-only estimate.",
    ])
    return "\n".join(lines).strip() + "\n"


def build_suggestions(risks: list[ParagraphRisk]) -> str:
    target = [risk for risk in risks if risk.level in {"High", "Moderate"}]
    lines = [
        "# Similarity Revision Suggestions",
        "",
        f"> {DISCLAIMER}",
        "",
        "These are revision suggestions only. The original manuscript is not overwritten.",
        "",
    ]
    if not target:
        lines.append("No high- or moderate-risk paragraphs were detected.")
        return "\n".join(lines).strip() + "\n"
    for risk in target:
        excerpt = risk.text if len(risk.text) <= 700 else risk.text[:700].rstrip() + " ..."
        lines.extend([
            f"## Paragraph {risk.index} | {risk.section} | {risk.level} Risk",
            "",
            f"- Final score: {risk.final_score}/100",
            f"- Local-only estimate: {'Yes' if risk.local_only_estimate else 'No'}",
            "",
            "**Original paragraph retained:**",
            "",
            f"> {excerpt}",
            "",
            "**Revision direction:**",
            "",
            f"- {risk.suggested_revision_direction}",
            "",
        ])
    return "\n".join(lines).strip() + "\n"


def write_docx_report(markdown_text: str, output_file: Path) -> None:
    if Document is None:
        return
    doc = Document()
    for line in markdown_text.splitlines():
        if line.startswith("# "):
            doc.add_heading(line[2:].strip(), level=1)
        elif line.startswith("## "):
            doc.add_heading(line[3:].strip(), level=2)
        elif line.startswith("### "):
            doc.add_heading(line[4:].strip(), level=3)
        elif line.startswith("> "):
            doc.add_paragraph(line[2:].strip(), style="Intense Quote")
        elif line.startswith("- "):
            doc.add_paragraph(line[2:].strip(), style="List Bullet")
        elif re.match(r"^\d+\. ", line):
            doc.add_paragraph(re.sub(r"^\d+\. ", "", line).strip(), style="List Number")
        elif line.strip().startswith("|"):
            doc.add_paragraph(line.strip())
        elif line.strip():
            doc.add_paragraph(line.strip())
        else:
            doc.add_paragraph("")
    doc.save(output_file)


def risk_to_dict(risk: ParagraphRisk) -> dict[str, Any]:
    data = asdict(risk)
    data["score"] = risk.final_score
    return data


def run_similarity_check(
    manuscript_path: str | Path | None = None,
    output_dir: str | Path | None = None,
    enable_pubmed: bool = True,
    enable_embeddings: bool = True,
    enable_ai_risk: bool = True,
    local_only_fallback: bool = True,
    **kwargs: Any,
) -> dict[str, Any]:
    if "pubmed" in kwargs:
        enable_pubmed = kwargs["pubmed"]
    if "use_pubmed" in kwargs:
        enable_pubmed = kwargs["use_pubmed"]
    if "pubmed_enabled" in kwargs:
        enable_pubmed = kwargs["pubmed_enabled"]
    if "external_similarity" in kwargs:
        enable_pubmed = kwargs["external_similarity"]

    manuscript_text = kwargs.get("manuscript_text")
    report_text = kwargs.get("report_text")
    config = kwargs.get("config")
    pubmed_retmax = int(kwargs.get("pubmed_retmax", 10))
    embedding_model = kwargs.get("embedding_model", "all-MiniLM-L6-v2")
    output_dir = output_dir or kwargs.get("output_path") or DEFAULT_OUTPUT_DIR

    print("[SimilarityCheck] Starting...")
    print(f"[SimilarityCheck] enable_pubmed={enable_pubmed}")
    print(f"[SimilarityCheck] enable_embeddings={enable_embeddings}")
    print(f"[SimilarityCheck] enable_ai_risk={enable_ai_risk}")
    print(f"enable_pubmed = {enable_pubmed}")
    print(f"similarity_mode = {'PubMed online' if enable_pubmed else 'Local-only'}")
    print("use_local_library = False")
    print(f"online_pubmed_enabled = {enable_pubmed}")
    print(f"manuscript_path = {manuscript_path}")
    print(f"output_dir = {output_dir}")
    reset_pubmed_debug_log()
    clean_pubmed_failure_cache()
    append_pubmed_debug("configuration", "start", {
        "enable_pubmed": enable_pubmed,
        "similarity_mode": "PubMed online" if enable_pubmed else "Local-only",
        "use_local_library": False,
        "online_pubmed_enabled": enable_pubmed,
        "manuscript_path": str(manuscript_path or ""),
        "output_dir": str(output_dir),
    })

    if manuscript_text is None:
        if manuscript_path is None:
            raise ValueError("Either manuscript_text or manuscript_path is required.")
        manuscript_text = read_text_file(manuscript_path)
    source_name = str(manuscript_path or "session manuscript")
    report_entries = parse_similarity_report(report_text)
    paragraphs = iter_included_paragraphs(manuscript_text, config=config)
    risks, metadata = score_paragraphs(
        paragraphs,
        report_entries,
        enable_pubmed=enable_pubmed,
        enable_embeddings=enable_embeddings,
        enable_ai_risk=enable_ai_risk,
        pubmed_retmax=pubmed_retmax,
        embedding_model=embedding_model,
    )
    if not enable_pubmed:
        metadata["pubmed_status"] = "Disabled"
        metadata["pubmed_note"] = "PubMed disabled by configuration."
        metadata["report_mode"] = "Local-only"
        metadata["external_similarity_mode"] = "Local-only"
    elif metadata.get("pubmed_status") == "Failed" and local_only_fallback:
        print("PubMed retrieval failed, switched to local-only mode.")
        metadata["pubmed_status"] = metadata.get("pubmed_status") or "Failed"
        metadata["report_mode"] = "Local-only"
        metadata["external_similarity_mode"] = "Local-only"
    elif enable_pubmed and metadata.get("pubmed_status") == "RetrievalSucceededDownstreamFailed":
        print("PubMed retrieval succeeded, but downstream similarity processing failed.")
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    report_md = build_markdown_report(risks, report_entries, source_name, metadata)
    suggestions_md = build_suggestions(risks)
    report_file = output_path / "plagiarism_check_report.md"
    legacy_report_file = output_path / "similarity_check_report.md"
    suggestions_file = output_path / "similarity_rewrite_suggestions.md"
    json_file = output_path / "plagiarism_check_report.json"
    docx_file = output_path / "plagiarism_check_report.docx"

    risk_dicts = [risk_to_dict(risk) for risk in risks]
    summary = {
        "manuscript_source": source_name,
        "paragraphs_checked": len(risks),
        "high_risk": sum(1 for risk in risks if risk.level == "High"),
        "moderate_risk": sum(1 for risk in risks if risk.level == "Moderate"),
        "low_risk": sum(1 for risk in risks if risk.level == "Low"),
        "pubmed_status": metadata.get("pubmed_status", "Failed"),
        "external_pubmed_search": metadata.get("pubmed_status", "Failed"),
        "pubmed_esearch_status": metadata.get("pubmed_esearch_status", "Skipped"),
        "pubmed_efetch_status": metadata.get("pubmed_efetch_status", "Skipped"),
        "embedding_status": metadata.get("embedding_status", "Failed"),
        "external_similarity_mode": metadata.get("external_similarity_mode", "Local-only estimate"),
        "report_mode": metadata.get("report_mode", "Local-only estimate"),
        "uploaded_report_entries": len(report_entries),
        "embedding_mode": metadata.get("embedding_mode"),
    }
    json_payload = {
        "disclaimer": DISCLAIMER,
        "summary": summary,
        "section_summary": section_summary(risks),
        "metadata": metadata,
        "risks": risk_dicts,
    }

    report_file.write_text(report_md, encoding="utf-8")
    legacy_report_file.write_text(report_md, encoding="utf-8")
    suggestions_file.write_text(suggestions_md, encoding="utf-8")
    json_file.write_text(json.dumps(json_payload, ensure_ascii=False, indent=2), encoding="utf-8")
    write_docx_report(report_md, docx_file)

    return {
        "report_path": str(report_file),
        "legacy_report_path": str(legacy_report_file),
        "docx_report_path": str(docx_file) if docx_file.exists() else "",
        "json_report_path": str(json_file),
        "suggestions_path": str(suggestions_file),
        "report_markdown": report_md,
        "suggestions_markdown": suggestions_md,
        "report_json": json_payload,
        "risks": risk_dicts,
        "section_summary": section_summary(risks),
        "metadata": metadata,
        "summary": summary,
    }


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Run SCI originality and similarity-risk self-check.")
    parser.add_argument("manuscript", nargs="?", help="Path to manuscript .md/.txt/.docx/.html")
    parser.add_argument("--report", help="Optional exported iThenticate/Turnitin/Crossref report text/html/docx", default="")
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT_DIR))
    parser.add_argument("--local-only", action="store_true", help="Disable PubMed retrieval and run local-only estimate.")
    parser.add_argument("--pubmed-retmax", type=int, default=10, help="PubMed candidates per paragraph.")
    parser.add_argument("--embedding-model", default="all-MiniLM-L6-v2")
    parser.add_argument("--test-pubmed-retrieval", action="store_true", help="Run only the project PubMed ESearch retrieval test.")
    args = parser.parse_args()
    if args.test_pubmed_retrieval:
        print(json.dumps(test_project_pubmed_retrieval(), ensure_ascii=False, indent=2))
        return
    if not args.manuscript:
        parser.error("manuscript is required unless --test-pubmed-retrieval is used")
    report_text = read_text_file(args.report) if args.report else None
    result = run_similarity_check(
        manuscript_path=args.manuscript,
        report_text=report_text,
        output_dir=args.output_dir,
        enable_pubmed=not args.local_only,
        pubmed_retmax=args.pubmed_retmax,
        embedding_model=args.embedding_model,
    )
    print(json.dumps(result["summary"], ensure_ascii=False, indent=2))
    print(result["report_path"])
    print(result["docx_report_path"])
    print(result["json_report_path"])


if __name__ == "__main__":
    main()
