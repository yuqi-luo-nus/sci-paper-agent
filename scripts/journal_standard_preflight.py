#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Journal-standard preflight and compliance checks for SCI drafts."""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List

try:
    from literature_review_workbench import LiteratureItem, pubmed_fetch_details, search_pubmed_queries
except Exception:  # pragma: no cover
    LiteratureItem = None
    pubmed_fetch_details = None
    search_pubmed_queries = None


@dataclass
class Criterion:
    category: str
    item: str
    status: str
    detail: str


def target_journal_profile(target_journal: str) -> Dict[str, str | List[str]]:
    if "Advanced Healthcare Materials" in target_journal:
        return {
            "journal": "Advanced Healthcare Materials",
            "publisher": "Wiley-VCH",
            "scope": "High-impact materials, devices, nanomedicine, tissue engineering, regenerative medicine, and technologies for improving human health.",
            "article_types": ["Research Article", "Review", "Progress Report", "Comment", "Perspective"],
            "language": "English",
            "journal_abbrev_nlm": "Adv Healthc Mater",
            "journal_abbrev_iso": "Adv. Healthc. Mater.",
            "reference_style": "Numbered references; in-text bracket numbers must match final reference list order. Final metadata must be verified before submission.",
            "figure_table_rule": "Figures/tables must have sequential numbering, complete legends, abbreviations, statistical notes, scale bars for images, group definitions, and source data traceability.",
            "ethics_rule": "Animal/human studies require ethics approval, welfare details, ARRIVE/CONSORT/STROBE as applicable, and transparent reporting.",
            "source_links": [
                "https://www.wiley-vch.de/en/shop/journals/192",
                "https://www.ncbi.nlm.nih.gov/nlmcatalog/101581613",
            ],
        }
    return {
        "journal": target_journal or "[Target journal not specified]",
        "publisher": "[TO VERIFY]",
        "scope": "[TO VERIFY]",
        "article_types": ["Research Article", "Review"],
        "language": "English",
        "journal_abbrev_nlm": "[TO VERIFY]",
        "journal_abbrev_iso": "[TO VERIFY]",
        "reference_style": "Use target-journal verified reference style; do not fabricate references.",
        "figure_table_rule": "Sequential numbering, legends, abbreviations, statistical notes, and source data traceability required.",
        "ethics_rule": "Ethics approval and reporting guideline compliance required where applicable.",
        "source_links": [],
    }


def build_generation_constraints(target_journal: str) -> str:
    profile = target_journal_profile(target_journal)
    return f"""
# Generation Constraints for {profile['journal']}

## 1. Manuscript Structure

- Draft must follow IMRaD: Title, Abstract, Introduction, Methods, Results, Discussion, References, Missing Items.
- Methods must include reproducible experimental details, animal/cell model, groups, interventions, outcomes, and statistics.
- Results must report only observed findings from corpus or selected references. Do not interpret results in the Results section.
- Discussion must distinguish confirmed findings, interpretation, limitations, and future work.

## 2. Language

- Manuscript language must be formal scientific English.
- Avoid marketing claims, unsupported causal claims, and vague statements such as "significantly improved" without data.
- Use consistent terminology from the input materials: target disease or condition, studied intervention, comparator/control group, primary and secondary outcomes, and verified mechanism. Do not import demo-specific terminology unless it appears in the current source materials.

## 3. Figures, Tables, and Images

- Every figure/table must have a sequential number and complete legend.
- Legends must define group names, stains/assays, markers, scale bars, statistical notation, and abbreviations.
- Any figure-dependent claim must map to a figure/table/source-data item.
- Missing numerical values must be marked as [Missing: exact value/table/figure data].

## 4. Citations and References

- In-text citations must use numbered bracket style, e.g., [1] and [2,3].
- Each in-text citation number must map exactly to a verified reference in the final list.
- Do not cite papers that were not selected by the user, uploaded by the user, or explicitly present in the corpus.
- Reference list should use the target journal's numbered style. For {profile['journal']}, verify abbreviation as NLM `{profile['journal_abbrev_nlm']}` / ISO `{profile['journal_abbrev_iso']}`.
- Missing volume, pages, DOI, PMID, or journal abbreviation must be marked [TO VERIFY].

## 5. Ethics and Compliance

- Animal studies require approval number, approving committee, species/strain/sex/age/weight, anesthesia/analgesia, euthanasia, randomization, blinding, sample-size basis, and welfare monitoring.
- Human studies require IRB approval, consent, privacy protection, and reporting guideline compliance.
- If missing, mark explicitly and do not imply compliance.
    """.strip()


def assess_corpus_preflight(corpus: str, target_journal: str) -> List[Criterion]:
    criteria: List[Criterion] = []
    lower = corpus.lower()
    checks = [
        ("IMRaD readiness", "Research question/objective", any(k in corpus for k in ["核心问题", "目的", "目标", "objective", "aim"]), "Corpus should state the scientific question."),
        ("IMRaD readiness", "Methods", any(k in corpus for k in ["方法", "实验", "制备", "表征", "Methods", "model"]), "Corpus should include experimental methods."),
        ("IMRaD readiness", "Results data", bool(re.search(r"\d+\.?\d*\s*±\s*\d+|\d+%|p\s*[<=>]", corpus, re.I)), "Corpus should include numeric outcomes and statistics."),
        ("Figures/Tables", "Figure/table descriptions", any(k in lower for k in ["figure", "table", "图", "表"]), "Figures/tables should be described and traceable."),
        ("Ethics", "Ethics approval", any(k in lower for k in ["ethics", "iacuc", "伦理", "审批"]), "Animal/human ethics approval is required."),
        ("Citations/References", "Verified references", any(k in lower for k in ["pmid", "doi", "参考文献", "references"]), "Selected/verified references are required for citations."),
    ]
    for category, item, ok, detail in checks:
        criteria.append(Criterion(category, item, "PASS" if ok else "MISSING", detail))
    return criteria


def assess_draft_compliance(draft: str, target_journal: str) -> List[Criterion]:
    criteria: List[Criterion] = []
    sections = ["Abstract", "Introduction", "Methods", "Results", "Discussion", "References"]
    for section in sections:
        ok = bool(re.search(rf"(^|\n)##?\s+{re.escape(section)}\b", draft, re.I))
        criteria.append(Criterion("IMRaD structure", section, "PASS" if ok else "MISSING", f"Draft should include {section}."))

    citation_numbers = [int(x) for x in re.findall(r"\[(\d+)\]", draft)]
    ref_numbers = [int(x) for x in re.findall(r"(?m)^\[(\d+)\]\s+", draft)]
    citation_ok = bool(citation_numbers) and set(citation_numbers).issubset(set(ref_numbers))
    criteria.append(
        Criterion(
            "Citations/References",
            "In-text citation numbers match reference list",
            "PASS" if citation_ok else "MISSING",
            "All in-text [n] citations must correspond to numbered references.",
        )
    )
    ref_metadata_ok = not re.search(r"\[TO VERIFY\]|\[Missing|\[缺失", draft)
    criteria.append(
        Criterion(
            "Citations/References",
            "Reference metadata complete",
            "PASS" if ref_metadata_ok else "NEEDS_VERIFICATION",
            "Volume, pages, DOI/PMID, and journal abbreviations should be verified.",
        )
    )
    figure_mentions = re.findall(r"\bFigure\s+\d+|\bTable\s+\d+", draft, re.I)
    criteria.append(
        Criterion(
            "Figures/Tables",
            "Figure/table callouts",
            "PASS" if figure_mentions else "MISSING",
            "Draft should call out figures/tables that support data claims.",
        )
    )
    language_flags = re.findall(r"\bvery\b|\bobviously\b|\bclearly proves\b|\bgroundbreaking\b", draft, re.I)
    criteria.append(
        Criterion(
            "Language",
            "Scientific tone",
            "PASS" if not language_flags else "REVISE",
            "Avoid promotional or over-claiming language.",
        )
    )
    return criteria


def criteria_to_markdown(criteria: List[Criterion]) -> str:
    rows = ["| Category | Item | Status | Detail |", "|---|---|---|---|"]
    for c in criteria:
        rows.append(f"| {c.category} | {c.item} | {c.status} | {c.detail} |")
    return "\n".join(rows)


def preflight_report(corpus: str, target_journal: str) -> str:
    profile = target_journal_profile(target_journal)
    criteria = assess_corpus_preflight(corpus, target_journal)
    constraints = build_generation_constraints(target_journal)
    return f"""
# Journal Standard Preflight Report

## Target Journal

- Journal: {profile['journal']}
- Publisher: {profile['publisher']}
- Scope: {profile['scope']}
- Language: {profile['language']}
- NLM abbreviation: {profile['journal_abbrev_nlm']}
- ISO abbreviation: {profile['journal_abbrev_iso']}
- Source links: {", ".join(profile['source_links']) if profile['source_links'] else "[TO VERIFY]"}

## Corpus Readiness

{criteria_to_markdown(criteria)}

## Generation Constraints

{constraints}
    """.strip()


def exemplar_queries(corpus: str, target_journal: str) -> List[str]:
    return [
        '"Advanced Healthcare Materials"[Journal] AND "rotator cuff"[Title/Abstract]',
        '"fatty infiltration"[Title/Abstract] AND "rotator cuff"[Title/Abstract]',
        '"nanoparticles"[Title/Abstract] AND "tendon healing"[Title/Abstract]',
        '"rapamycin"[Title/Abstract] AND "adipogenesis"[Title/Abstract]',
    ]


def fetch_exemplar_pack(corpus: str, target_journal: str, max_per_query: int = 4) -> List[dict]:
    if search_pubmed_queries is None:
        return []
    items = search_pubmed_queries(exemplar_queries(corpus, target_journal), retmax_per_query=max_per_query)
    output = []
    for item in items[:15]:
        output.append(asdict(item))
    return output


def write_preflight_bundle(corpus: str, target_journal: str, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    report = preflight_report(corpus, target_journal)
    (out_dir / "journal_preflight_report.md").write_text(report, encoding="utf-8")
    (out_dir / "generation_constraints.md").write_text(build_generation_constraints(target_journal), encoding="utf-8")
    exemplar_error = ""
    try:
        exemplars = fetch_exemplar_pack(corpus, target_journal, max_per_query=3)
    except Exception as exc:
        exemplars = []
        exemplar_error = str(exc)
    (out_dir / "exemplar_papers.json").write_text(json.dumps(exemplars, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = ["# Exemplar Papers Metadata", "", "Only metadata/abstracts/links are saved. Download full text only where legally open-access or institutionally licensed.", ""]
    if exemplar_error:
        lines.append(f"PubMed exemplar retrieval failed: `{exemplar_error}`")
        lines.append("")
        lines.append("Retry later from the frontend or add exemplar papers manually via the literature-review workbench.")
        lines.append("")
    for idx, item in enumerate(exemplars, 1):
        lines.append(f"## {idx}. {item.get('title', '[No title]')}")
        lines.append(f"- Journal: {item.get('journal', '')}")
        lines.append(f"- Year: {item.get('year', '')}")
        lines.append(f"- PMID/UID: {item.get('uid', '')}")
        lines.append(f"- DOI: {item.get('doi', '') or '[TO VERIFY]'}")
        lines.append(f"- URL: {item.get('url', '')}")
        lines.append(f"- Abstract: {item.get('abstract', '')[:1200]}")
        lines.append("")
    (out_dir / "exemplar_papers.md").write_text("\n".join(lines), encoding="utf-8")
