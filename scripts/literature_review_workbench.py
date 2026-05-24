#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Local literature-review workbench utilities.

The module searches PubMed through NCBI E-utilities, lets the frontend combine
retrieved papers with user-supplied references, and produces a local,
evidence-bounded literature review without OpenAI API calls.
"""

from __future__ import annotations

import html
import os
import re
import time
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass
from typing import Dict, List, Tuple

import certifi
import requests

try:
    from literature_synthesis import (
        build_evidence_map,
        cite_items,
        classify_literature_item,
        literature_audit_markdown,
        rerank_literature,
        synthesize_literature_review,
    )
except ImportError:  # pragma: no cover
    build_evidence_map = None
    cite_items = None
    classify_literature_item = None
    literature_audit_markdown = None
    rerank_literature = None
    synthesize_literature_review = None


NCBI_TOOL = "sci-literature-workbench"
NCBI_EMAIL = os.environ.get("NCBI_EMAIL", "")
LAST_REQUEST_AT = 0.0


@dataclass
class LiteratureItem:
    source: str
    uid: str
    title: str
    authors: str
    journal: str
    year: str
    abstract: str
    url: str
    journal_abbrev: str = ""
    doi: str = ""
    selected: bool = False


def extract_review_keywords(corpus: str) -> Dict[str, List[str]]:
    """Extract simple domain keywords from uploaded corpus."""
    lower = corpus.lower()
    disease = []
    intervention = []
    outcome = []
    methods = []

    keyword_map = {
        "disease": [
            ("rotator cuff", ["rotator cuff", "shoulder", "supraspinatus", "肩袖", "冈上肌"]),
            ("fatty infiltration", ["fatty infiltration", "脂肪浸润"]),
            ("tendon-bone healing", ["tendon-bone", "腱骨", "tendon healing"]),
        ],
        "intervention": [
            ("rapamycin", ["rapamycin", "雷帕霉素", "rapa"]),
            ("PCL-PEG nanoparticles", ["pcl-peg", "nanoparticle", "纳米颗粒"]),
            ("local sustained release", ["sustained release", "缓释", "局部"]),
        ],
        "outcome": [
            ("adipogenesis", ["adipogenesis", "脂肪生成", "ppar", "c/ebp"]),
            ("biomechanics", ["biomechanical", "生物力学", "maximum load", "stiffness"]),
            ("MRI", ["mri", "磁共振"]),
        ],
        "methods": [
            ("animal model", ["rat", "大鼠", "animal", "动物"]),
            ("in vitro", ["in vitro", "体外", "cell", "细胞"]),
            ("histology", ["histology", "h&e", "masson", "组织学"]),
        ],
    }

    buckets = {"disease": disease, "intervention": intervention, "outcome": outcome, "methods": methods}
    for bucket, entries in keyword_map.items():
        for label, markers in entries:
            if any(marker in lower for marker in markers):
                buckets[bucket].append(label)
    return buckets


def build_pubmed_queries(corpus: str) -> List[str]:
    """Build PubMed queries from extracted corpus keywords."""
    kw = extract_review_keywords(corpus)
    disease = kw["disease"] or ["rotator cuff"]
    intervention = kw["intervention"] or ["rapamycin"]
    outcome = kw["outcome"] or ["fatty infiltration"]

    queries = [
        f'("{disease[0]}"[Title/Abstract]) AND ("{outcome[0]}"[Title/Abstract])',
        f'("{intervention[0]}"[Title/Abstract]) AND ("{outcome[0]}"[Title/Abstract])',
        f'("{disease[0]}"[Title/Abstract]) AND ("{intervention[0]}"[Title/Abstract] OR nanoparticle[Title/Abstract])',
    ]
    if len(disease) > 1:
        queries.append(f'("{disease[0]}"[Title/Abstract] OR "{disease[1]}"[Title/Abstract]) AND tendon[Title/Abstract]')
    return list(dict.fromkeys(queries))


def fetch_url(url: str, params: dict[str, str] | None = None, timeout: int = 20, retries: int = 3) -> str:
    """Fetch NCBI URLs politely with throttling and retry for 429."""
    global LAST_REQUEST_AT
    elapsed = time.time() - LAST_REQUEST_AT
    if elapsed < 0.8:
        time.sleep(0.8 - elapsed)
    for attempt in range(retries):
        try:
            response = requests.get(
                url,
                params=params,
                headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json,application/xml,text/xml,*/*"},
                timeout=timeout,
                verify=certifi.where(),
            )
            LAST_REQUEST_AT = time.time()
            response.raise_for_status()
            return response.text
        except requests.HTTPError as exc:
            response = exc.response
            status_code = response.status_code if response is not None else 0
            if status_code != 429 or attempt == retries - 1:
                raise
            retry_after = response.headers.get("Retry-After") if response is not None else ""
            wait_seconds = int(retry_after) if retry_after and retry_after.isdigit() else 3 * (attempt + 1)
            time.sleep(wait_seconds)
        except requests.Timeout:
            if attempt == retries - 1:
                raise
            time.sleep(2 * (attempt + 1))
    raise RuntimeError("NCBI request failed after retries")


def pubmed_search(query: str, retmax: int = 10) -> List[str]:
    payload = {
        "db": "pubmed",
        "term": query,
        "retmode": "xml",
        "retmax": str(retmax),
        "sort": "relevance",
        "tool": NCBI_TOOL,
    }
    if NCBI_EMAIL:
        payload["email"] = NCBI_EMAIL
    xml_text = fetch_url("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi", params=payload)
    root = ET.fromstring(xml_text)
    return [node.text for node in root.findall(".//Id") if node.text]


def pubmed_fetch_details(pmids: List[str]) -> List[LiteratureItem]:
    if not pmids:
        return []
    payload = {"db": "pubmed", "id": ",".join(pmids), "retmode": "xml", "tool": NCBI_TOOL}
    if NCBI_EMAIL:
        payload["email"] = NCBI_EMAIL
    xml_text = fetch_url("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi", params=payload)
    root = ET.fromstring(xml_text)
    items: List[LiteratureItem] = []
    for article in root.findall(".//PubmedArticle"):
        medline = article.find("MedlineCitation")
        if medline is None:
            continue
        pmid = (medline.findtext("PMID") or "").strip()
        art = medline.find("Article")
        if art is None:
            continue
        title = "".join(art.findtext("ArticleTitle") or "").strip()
        title = re.sub(r"\s+", " ", html.unescape(title))
        journal_node = art.find("Journal")
        journal = ""
        year = ""
        if journal_node is not None:
            journal = journal_node.findtext("Title") or journal_node.findtext("ISOAbbreviation") or ""
            journal_abbrev = journal_node.findtext("ISOAbbreviation") or journal
            year = (
                journal_node.findtext("JournalIssue/PubDate/Year")
                or journal_node.findtext("JournalIssue/PubDate/MedlineDate")
                or ""
            )
        else:
            journal_abbrev = ""
        author_names = []
        for author in art.findall("AuthorList/Author")[:6]:
            last = author.findtext("LastName") or ""
            fore = author.findtext("ForeName") or author.findtext("Initials") or ""
            name = " ".join([fore, last]).strip()
            if name:
                author_names.append(name)
        if len(art.findall("AuthorList/Author")) > 6:
            author_names.append("et al.")
        abstract_parts = []
        for node in art.findall("Abstract/AbstractText"):
            label = node.attrib.get("Label")
            text = "".join(node.itertext()).strip()
            if text:
                abstract_parts.append(f"{label}: {text}" if label else text)
        abstract = re.sub(r"\s+", " ", html.unescape(" ".join(abstract_parts))).strip()
        doi = ""
        for node in article.findall(".//ArticleId"):
            if node.attrib.get("IdType") == "doi" and node.text:
                doi = node.text.strip()
                break
        items.append(
            LiteratureItem(
                source="PubMed",
                uid=pmid,
                title=title or "[No title]",
                authors=", ".join(author_names) or "[Authors not shown]",
                journal=journal,
                journal_abbrev=journal_abbrev,
                year=str(year)[:4],
                abstract=abstract or "[Abstract unavailable]",
                url=f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if pmid else "",
                doi=doi,
            )
        )
    return items


def search_pubmed_queries(queries: List[str], retmax_per_query: int = 8) -> List[LiteratureItem]:
    seen = set()
    all_pmids: List[str] = []
    for query in queries:
        for pmid in pubmed_search(query, retmax=retmax_per_query):
            if pmid not in seen:
                seen.add(pmid)
                all_pmids.append(pmid)
    return pubmed_fetch_details(all_pmids)


def search_and_rerank_pubmed(corpus: str, queries: List[str], retmax_per_query: int = 8) -> Tuple[List[LiteratureItem], str]:
    items = search_pubmed_queries(queries, retmax_per_query=retmax_per_query)
    if rerank_literature is None:
        return items, "# Literature Review Audit\n\n- Relevance reranking module unavailable.\n"
    reranked, audit = rerank_literature(corpus, items)
    return reranked, literature_audit_markdown(audit)


def parse_user_reference_text(text: str, source_name: str = "User") -> LiteratureItem:
    """Create a literature item from pasted/uploaded reference text."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    title = lines[0][:240] if lines else "[User supplied reference]"
    abstract = "\n".join(lines[1:]) if len(lines) > 1 else text.strip()
    uid = re.sub(r"[^A-Za-z0-9]+", "-", title.lower()).strip("-")[:40] or "user-reference"
    return LiteratureItem(
        source=source_name,
        uid=uid,
        title=title,
        authors="[User supplied]",
        journal="[User supplied]",
        journal_abbrev="[TO VERIFY]",
        year="[TO VERIFY]",
        abstract=abstract or "[Abstract/content supplied by user]",
        url="",
        doi="",
    )


def parse_link_reference(link: str) -> LiteratureItem:
    """Create a reference item from a URL. PubMed links get PMID extraction."""
    link = link.strip()
    pmid_match = re.search(r"pubmed\.ncbi\.nlm\.nih\.gov/(\d+)", link)
    if pmid_match:
        details = pubmed_fetch_details([pmid_match.group(1)])
        if details:
            return details[0]
    return LiteratureItem(
        source="User link",
        uid=re.sub(r"[^A-Za-z0-9]+", "-", link.lower()).strip("-")[:50] or "user-link",
        title=f"User-supplied link: {link}",
        authors="[TO VERIFY]",
        journal="[TO VERIFY]",
        journal_abbrev="[TO VERIFY]",
        year="[TO VERIFY]",
        abstract="[Abstract not fetched. Paste abstract/full text if this paper should be used in the review.]",
        url=link,
        doi="",
    )


def literature_items_to_dicts(items: List[LiteratureItem]) -> List[Dict[str, str]]:
    return [asdict(item) for item in items]


def literature_items_from_dicts(items: List[Dict[str, str]]) -> List[LiteratureItem]:
    allowed = set(LiteratureItem.__dataclass_fields__.keys())
    normalized = []
    for item in items:
        values = {k: item.get(k, "") for k in allowed}
        values["selected"] = bool(item.get("selected", False))
        normalized.append(LiteratureItem(**values))
    return normalized


def author_to_wiley(name: str) -> str:
    """Convert a simple 'Fore Last' author string to 'F. Last' style."""
    name = name.strip()
    if not name or name in {"et al.", "[User supplied]", "[Authors not shown]", "[TO VERIFY]"}:
        return name
    parts = name.split()
    if len(parts) == 1:
        return parts[0]
    last = parts[-1]
    initials = " ".join(f"{p[0]}." for p in parts[:-1] if p and p[0].isalpha())
    return f"{initials} {last}".strip()


def format_reference_wiley(item: LiteratureItem, index: int) -> str:
    """Format a selected item in a Wiley/Advanced-family numbered style."""
    authors = item.authors
    if authors and authors not in {"[User supplied]", "[Authors not shown]", "[TO VERIFY]"}:
        author_list = [a.strip() for a in authors.replace(" et al.", ", et al.").split(",") if a.strip()]
        formatted_authors = ", ".join(author_to_wiley(a) for a in author_list)
    else:
        formatted_authors = "[Authors TO VERIFY]"
    journal = item.journal_abbrev or item.journal or "[Journal TO VERIFY]"
    year = item.year or "[Year TO VERIFY]"
    doi = f" DOI: {item.doi}." if item.doi else ""
    pmid = f" PMID: {item.uid}." if item.source == "PubMed" and item.uid else ""
    return f"[{index}] {formatted_authors}, {item.title}, {journal} {year}, [Volume TO VERIFY], [Pages TO VERIFY].{doi}{pmid}"


def generate_reference_list(items: List[LiteratureItem]) -> str:
    if not items:
        return "[Missing: no selected references]"
    return "\n".join(format_reference_wiley(item, idx) for idx, item in enumerate(items, 1))


def generate_evidence_matrix(items: List[LiteratureItem]) -> str:
    rows = [
        "| # | Source | PMID | DOI | Year | Title | Supported Themes | Method/Data | Inferred Finding | Limitation | Link |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for idx, item in enumerate(items, 1):
        abstract = item.abstract if item.abstract != "[Abstract unavailable]" else ""
        method = infer_method(abstract)
        finding = infer_finding(abstract)
        themes = classify_item_themes(item)
        limitation = "[TO VERIFY from full text]"
        link = f"[Link]({item.url})" if item.url else ""
        rows.append(
            "| {idx} | {source} | {pmid} | {doi} | {year} | {title} | {themes} | {method} | {finding} | {limitation} | {link} |".format(
                idx=idx,
                source=escape_md(item.source),
                pmid=escape_md(item.uid if item.source == "PubMed" else "[TO VERIFY]"),
                doi=escape_md(item.doi or "[TO VERIFY]"),
                year=escape_md(item.year),
                title=escape_md(item.title),
                themes=escape_md(", ".join(themes)),
                method=escape_md(method),
                finding=escape_md(finding),
                limitation=escape_md(limitation),
                link=link,
            )
        )
    return "\n".join(rows)


def escape_md(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "")).replace("|", "\\|").strip()


def classify_item_themes(item: LiteratureItem) -> List[str]:
    if classify_literature_item is not None:
        return classify_literature_item(item)
    text = " ".join([item.title, item.abstract, item.journal]).lower()
    theme_terms = {
        "mechanical": ["double-row", "double row", "suture bridge", "knotless", "fixation", "biomechanical"],
        "tendon-to-bone healing": ["tendon-to-bone", "tendon bone", "fibrocartilage", "collagen", "angiogenesis"],
        "inflammation/immunomodulation": ["inflammation", "macrophage", "polarization", "immunomodulation"],
        "rapamycin/mTOR/fatty infiltration": ["rapamycin", "mtor", "fatty infiltration", "adipogenesis"],
        "nanoparticle/scaffold/sustained release": ["nanoparticle", "scaffold", "sustained release", "controlled release", "delivery"],
    }
    matched = [theme for theme, terms in theme_terms.items() if any(keyword_hit(text, term) for term in terms)]
    return matched or ["repair"]


def keyword_hit(text: str, keyword: str) -> bool:
    keyword = keyword.lower()
    if " " in keyword or "-" in keyword or "/" in keyword:
        return keyword in text
    return re.search(rf"\b{re.escape(keyword)}\b", text) is not None


def infer_method(abstract: str) -> str:
    lower = abstract.lower()
    if "random" in lower or "trial" in lower:
        return "Clinical trial / randomized study"
    if "rat" in lower or "rabbit" in lower or "mouse" in lower or "animal" in lower:
        return "Animal model"
    if "cell" in lower or "in vitro" in lower:
        return "In vitro study"
    if "review" in lower or "meta-analysis" in lower:
        return "Review / meta-analysis"
    return "[TO VERIFY]"


def infer_finding(abstract: str) -> str:
    if not abstract or abstract == "[Abstract unavailable]":
        return "[Abstract unavailable; verify manually]"
    sentences = re.split(r"(?<=[.!?])\s+", abstract)
    priority = [s for s in sentences if re.search(r"conclusion|result|significant|improv|reduc|inhibit|increase", s, re.I)]
    chosen = (priority or sentences)[-1] if (priority or sentences) else abstract
    return chosen[:260] + ("..." if len(chosen) > 260 else "")


def generate_literature_review(corpus: str, selected_items: List[LiteratureItem], language: str = "en") -> str:
    """Generate a local literature review from selected literature items."""
    if synthesize_literature_review is not None:
        review, _audit = synthesize_literature_review(corpus, selected_items, language=language)
        return review
    # Legacy fallback below.
    matrix = generate_evidence_matrix(selected_items)
    references = generate_reference_list(selected_items)
    if language == "zh":
        paper_lines = "\n".join(
            f"- [{idx}] {item.title} ({item.year}). {infer_finding(item.abstract)}"
            for idx, item in enumerate(selected_items, 1)
        )
        return f"""
# 文献综述草案

## 引文格式约束

本综述仅引用用户已选择的文献。文内引用按所选文献顺序使用编号格式，如 [1]、[2,3]；文末参考文献列表按 Wiley/Advanced 系列常用编号样式输出。缺少卷、页码、期刊缩写或 DOI 的信息以 `[TO VERIFY]` 标注，正式投稿前必须核验。

## 检索与纳入文献

本综述基于用户选择的 {len(selected_items)} 篇文献生成。系统仅使用所选文献的题名、摘要、链接和用户上传内容进行归纳；未访问全文的项目均需在正式投稿前核验。

## 研究背景

上传语料聚焦肩袖撕裂后脂肪浸润、雷帕霉素抗脂肪生成作用以及 PCL-PEG 纳米颗粒局部缓释递送。所选文献应共同支持三个问题：脂肪浸润为何影响肩袖修复预后，mTOR/雷帕霉素通路为何具有干预价值，以及纳米递送为何可能降低毒性并增强局部疗效 [1]。

## 现有证据概述

{paper_lines if paper_lines else "[缺失：尚未选择文献]"}

## 与本研究的关系

这些文献可用于支撑本研究引言中的疾病背景、机制依据和材料递送合理性。若文献涉及动物模型、脂肪生成标志物或局部给药系统，可优先放入 Introduction 的研究空白段和 Discussion 的机制解释段。

## 仍需核验

- 所选文献是否真正支持肩袖脂肪浸润与预后关系。
- 雷帕霉素/mTOR 对脂肪生成的作用是否来自同类细胞或相关动物模型。
- 纳米递送系统是否与 PCL-PEG、局部缓释或肌腱修复场景可比。
- 正式参考文献格式、DOI、PMID、页码和期刊缩写。

## 证据矩阵

{matrix}

## 参考文献

{references}
        """.strip()

    paper_lines = "\n".join(
        f"- [{idx}] {item.title} ({item.year}). {infer_finding(item.abstract)}"
        for idx, item in enumerate(selected_items, 1)
    )
    return f"""
# Literature Review Draft

## Citation Formatting Constraint

This review cites only user-selected references. In-text citations use sequential numbered brackets, e.g., [1] and [2,3]. The reference list is formatted in a Wiley/Advanced-family numbered style. Missing volume, pages, DOI, or journal-abbreviation metadata are marked as `[TO VERIFY]` and must be checked before submission.

## Search and Included Literature

This review was generated from {len(selected_items)} user-selected literature items. The system used only titles, abstracts, links, and user-supplied text. Items without full-text access should be verified before manuscript submission.

## Background

The uploaded corpus focuses on fatty infiltration after rotator cuff tear, the anti-adipogenic effect of rapamycin, and local sustained delivery using PCL-PEG nanoparticles. The selected literature should support three linked questions: why fatty infiltration worsens rotator cuff repair outcomes, why the mTOR/rapamycin pathway is biologically relevant, and why nanoparticle delivery may reduce toxicity while improving local efficacy [1].

## Evidence Summary

{paper_lines if paper_lines else "[Missing: no literature selected]"}

## Relevance to the Manuscript

The selected papers can support the disease-background, mechanistic-rationale, and drug-delivery sections of the manuscript. Studies addressing animal models, adipogenic markers, or local delivery systems should be prioritized in the Introduction gap paragraph and the Discussion mechanism paragraph.

## Verification Needed

- Whether the selected papers directly support the link between fatty infiltration and rotator cuff repair prognosis.
- Whether rapamycin/mTOR evidence comes from comparable cells, tissues, or animal models.
- Whether nanoparticle delivery evidence is comparable to PCL-PEG, local sustained release, or tendon repair.
- Final reference metadata, DOI, PMID, page range, and journal abbreviations.

## Evidence Matrix

{matrix}

## References

{references}
    """.strip()


def generate_literature_audit(corpus: str, selected_items: List[LiteratureItem]) -> str:
    if synthesize_literature_review is None or literature_audit_markdown is None:
        return "# Literature Review Audit\n\n- Literature synthesis audit module unavailable.\n"
    _review, audit = synthesize_literature_review(corpus, selected_items, language="en")
    return literature_audit_markdown(audit)


def generate_evidence_based_fallback_review(corpus: str, selected_items: List[LiteratureItem], language: str = "en") -> str:
    """Fallback review that remains bounded to selected PubMed evidence."""
    if not selected_items:
        return "# Literature Review\n\n[Missing: no literature selected]\n"
    theme_order = [
        ("repair", "A. Rotator cuff repair and tendon-to-bone healing"),
        ("mechanical", "B. Mechanical repair strategies and construct-related limitations"),
        ("mechanism", "C. Biological mechanisms: inflammation, macrophage polarization, fibrocartilage, collagen remodeling, angiogenesis"),
        ("rapamycin", "D. mTOR, rapamycin, and fatty infiltration"),
        ("delivery", "E. Biomaterial and drug-delivery strategies"),
    ]
    theme_items: Dict[str, List[Tuple[int, LiteratureItem]]] = {key: [] for key, _heading in theme_order}
    for idx, item in enumerate(selected_items, 1):
        themes = classify_item_themes(item)
        normalized = set()
        for theme in themes:
            if theme in theme_items:
                normalized.add(theme)
            if "tendon" in theme or theme == "repair":
                normalized.add("repair")
            if "inflammation" in theme:
                normalized.add("mechanism")
            if "rapamycin" in theme:
                normalized.add("rapamycin")
            if "nanoparticle" in theme:
                normalized.add("delivery")
        for theme in normalized or {"repair"}:
            theme_items[theme].append((idx, item))

    def cite(local_items: List[Tuple[int, LiteratureItem]]) -> str:
        if cite_items is not None:
            return cite_items(local_items)
        indices = sorted({idx for idx, _item in local_items})
        return "[" + ",".join(str(idx) for idx in indices) + "]" if indices else "[TO VERIFY]"

    def paragraph(theme: str, local_items: List[Tuple[int, LiteratureItem]]) -> str:
        if not local_items:
            return "[TO VERIFY: no selected PubMed item was classified into this theme.]"
        finding_clauses = " ".join(f"{infer_finding(item.abstract)} [{idx}]" for idx, item in local_items[:3])
        lead = {
            "repair": "Rotator cuff repair should be interpreted through both fixation and tendon-bone interface healing.",
            "mechanical": "Construct design is relevant when fixation, double-row repair, suture-bridge repair, knotless repair, load transfer, or stiffness is directly described.",
            "mechanism": "Biological maturation involves interface-level processes such as inflammatory regulation, fibrocartilage formation, collagen remodeling, angiogenesis, or matrix organization when these endpoints are present in the selected abstracts.",
            "rapamycin": "Rapamycin or mTOR-related evidence should be used only where the selected abstracts explicitly connect it with tendon-bone healing, fatty infiltration, or adipogenic regulation.",
            "delivery": "Drug-delivery or biomaterial strategies are relevant where nanoparticles, scaffolds, exosomes, hydrogels, sustained release, or local delivery are directly described.",
        }[theme]
        return f"{lead} {finding_clauses} {cite(local_items)}."

    review = ["# Literature Review", ""]
    if language == "zh":
        review.extend(["> Note: fallback synthesis is kept in English to avoid the existing local encoding issue; all claims remain tied to selected literature.", ""])
    review.extend(["## Selected PubMed Evidence", ""])
    for idx, item in enumerate(selected_items, 1):
        pmid = item.uid if item.source == "PubMed" and item.uid else "[TO VERIFY]"
        review.append(
            f"- [{idx}] {item.authors or '[Authors TO VERIFY]'}. {item.title} "
            f"{item.journal or '[Journal TO VERIFY]'}, {item.year or '[Year TO VERIFY]'}. "
            f"PMID: {pmid}. DOI: {item.doi or '[TO VERIFY]'}. Inferred finding: {infer_finding(item.abstract)}"
        )
    review.append("")
    review.extend(["## Literature Review Synthesis", ""])
    for theme, _heading in theme_order:
        text = paragraph(theme, theme_items[theme])
        if not text.startswith("[TO VERIFY"):
            review.extend([text, ""])
    represented = [heading for theme, heading in theme_order if theme_items[theme]]
    missing = [heading for theme, heading in theme_order if not theme_items[theme]]
    gap_sentence = "The present study rationale should be framed around the themes supported by the selected records: " + "; ".join(represented) + "."
    if missing:
        gap_sentence += " The following themes require additional selected PubMed support or full-text verification: " + "; ".join(missing) + "."
    review.extend(["## F. Remaining gaps and rationale for the present study", "", gap_sentence, ""])
    review.extend(["## Evidence Matrix", "", generate_evidence_matrix(selected_items), "", "## References", "", generate_reference_list(selected_items)])
    return "\n".join(review).strip()


# Final override: keep the public review body theme-based and free of system
# prompts even if the synthesis module cannot be imported.
def generate_literature_review(corpus: str, selected_items: List[LiteratureItem], language: str = "en") -> str:
    if synthesize_literature_review is not None:
        review, _audit = synthesize_literature_review(corpus, selected_items, language=language)
        return review
    return generate_evidence_based_fallback_review(corpus, selected_items, language=language)
    if language == "zh":
        return """# 文献综述

## A. 疾病背景

既往研究提示，肩袖修复结局受固定方式、腱骨界面成熟和局部生物学环境共同影响。

## B. 现有策略

现有策略包括修复结构优化、生物调控、材料递送以及影像学、组织学和生物力学评价。

## C. 当前局限

不同研究在模型、时间点和结局指标上存在差异，组织学改善也未必总能转化为长期力学优势。

## D. 本研究意义

本研究通过将修复方式与腱骨愈合结局相连接，补充了修复结构和功能恢复之间的证据缺口。

## Contradictory Evidence

现有证据并非完全单向支持某一干预策略，因此引言和讨论应保持克制。""".strip()
    return """# Literature Review

## A. Disease Background

Fallback disabled: active generation now uses selected_items and item-level citations.

## B. Existing Approaches

Fallback disabled: active generation now groups selected_items by evidence themes.

## C. Current Limitations

Prior approaches were limited by heterogeneous models, inconsistent time points, and incomplete linkage between tissue organization and durable mechanical recovery.

## D. Why This Study Matters

Fallback disabled: active generation now derives rationale from selected_items.

## Contradictory Evidence

Fallback disabled: unsupported claims are now marked [TO VERIFY].""".strip()
