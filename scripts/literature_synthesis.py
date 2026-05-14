#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Theme-based literature synthesis for SCI Agent."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Dict, Iterable, List, Tuple

try:
    from relevance_reranker import score_literature_item
except Exception:  # pragma: no cover
    score_literature_item = None

try:
    from literature_synthesis_refiner import refine_literature_review
except Exception:  # pragma: no cover
    refine_literature_review = None


@dataclass
class LiteratureSynthesisAudit:
    relevance_scores: Dict[str, int]
    citation_coverage: str
    unsupported_claims: List[str]
    off_topic_references: List[str]


EVIDENCE_THEMES: Dict[str, Dict[str, object]] = {
    "repair": {
        "heading": "A. Target disease or condition and study context",
        "keywords": [
            "disease", "condition", "patient", "population", "model", "injury",
            "repair", "healing", "treatment", "therapy", "clinical", "preclinical",
        ],
    },
    "mechanical": {
        "heading": "B. Studied intervention and comparator/control strategy",
        "keywords": [
            "intervention", "comparator", "control", "treatment", "device",
            "drug", "surgery", "procedure", "strategy", "dose", "protocol",
        ],
    },
    "mechanism": {
        "heading": "C. Biological or clinical mechanism described in the evidence",
        "keywords": [
            "mechanism", "pathway", "biomarker", "inflammation", "immune",
            "cell", "molecular", "histology", "pathophysiology", "remodeling",
            "metabolism", "vascular", "matrix",
        ],
    },
    "rapamycin": {
        "heading": "D. Primary and secondary outcomes",
        "keywords": [
            "outcome", "endpoint", "efficacy", "safety", "function",
            "imaging", "histology", "biomechanical", "survival", "score",
            "significant", "improved", "reduced",
        ],
    },
    "delivery": {
        "heading": "E. Technology, delivery, implementation, or translational considerations",
        "keywords": [
            "delivery", "nanoparticle", "scaffold", "hydrogel", "biomaterial",
            "implementation", "translation", "manufacturing", "feasibility",
            "sustained release", "controlled release", "device", "platform",
        ],
    },
}


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def _field(item: object, name: str) -> str:
    return _norm(str(getattr(item, name, "") or ""))


def _item_text(item: object) -> str:
    return " ".join([
        _field(item, "title"),
        _field(item, "abstract"),
        _field(item, "journal"),
    ]).lower()


def _is_abstract_missing(item: object) -> bool:
    abstract = _field(item, "abstract").lower()
    return not abstract or "abstract unavailable" in abstract or "abstract not fetched" in abstract


def infer_method_from_item(item: object) -> str:
    text = _item_text(item)
    if "meta-analysis" in text or "systematic review" in text:
        return "Systematic review / meta-analysis"
    if "random" in text or "trial" in text:
        return "Clinical trial / randomized study"
    if any(term in text for term in ["rabbit", "rat", "mouse", "mice", "animal", "preclinical"]):
        return "Preclinical animal study"
    if any(term in text for term in ["cell", "in vitro", "fibroblast", "tenocyte", "myoblast"]):
        return "In vitro study"
    if "review" in text:
        return "Narrative review"
    return "[TO VERIFY]"


def infer_finding_from_item(item: object) -> str:
    abstract = _field(item, "abstract")
    if _is_abstract_missing(item):
        return "[TO VERIFY: abstract unavailable or insufficient]"
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", abstract) if s.strip()]
    priority = [
        s for s in sentences
        if re.search(r"conclusion|result|significant|improv|reduc|inhibit|increase|enhanc|promot|suggest|demonstrat", s, re.I)
    ]
    chosen = (priority or sentences)[-1] if (priority or sentences) else abstract
    return chosen[:320] + ("..." if len(chosen) > 320 else "")


def classify_literature_item(item: object) -> List[str]:
    text = _item_text(item)
    matched: List[str] = []
    for theme, config in EVIDENCE_THEMES.items():
        keywords = config["keywords"]
        if any(_keyword_hit(text, str(keyword)) for keyword in keywords):
            matched.append(theme)
    return matched or ["repair"]


def _keyword_hit(text: str, keyword: str) -> bool:
    keyword = keyword.lower()
    if " " in keyword or "-" in keyword or "/" in keyword:
        return keyword in text
    return re.search(rf"\b{re.escape(keyword)}\b", text) is not None


def _has_any(text: str, keywords: Iterable[str]) -> bool:
    return any(_keyword_hit(text, keyword) for keyword in keywords)


def _is_core_review_item(item: object) -> bool:
    text = _item_text(item)
    title = _field(item, "title").lower()
    if any(term in title for term in ["normal anatomy only", "healthy volunteer biomechanics only"]):
        return False
    direct_terms = sorted({str(keyword) for config in EVIDENCE_THEMES.values() for keyword in config["keywords"]})
    general_only_terms = [
        "normal anatomy", "healthy volunteer", "technical note only",
    ]
    has_direct_support = _has_any(text, direct_terms)
    is_general_only = _has_any(text, general_only_terms) and not has_direct_support
    return has_direct_support and not is_general_only


def build_evidence_map(items: List[object]) -> Dict[str, List[Tuple[int, object]]]:
    evidence_map: Dict[str, List[Tuple[int, object]]] = {theme: [] for theme in EVIDENCE_THEMES}
    for idx, item in enumerate(items, 1):
        if not _is_core_review_item(item):
            continue
        for theme in classify_literature_item(item):
            if theme in evidence_map:
                evidence_map[theme].append((idx, item))
    return evidence_map


def cite_items(category_items: Iterable[Tuple[int, object]]) -> str:
    indices = sorted({idx for idx, _item in category_items})
    return "[" + ",".join(str(idx) for idx in indices) + "]" if indices else "[TO VERIFY]"


def _citation_label(idx: int, item: object) -> str:
    pmid = _field(item, "uid")
    title = _field(item, "title")
    year = _field(item, "year") or "[Year TO VERIFY]"
    pmid_text = f"PMID {pmid}" if pmid else "PMID [TO VERIFY]"
    return f"[{idx}] {title} ({year}; {pmid_text})"


def _theme_summary(theme: str, category_items: List[Tuple[int, object]]) -> str:
    if not category_items:
        return "[TO VERIFY: no selected PubMed item was classified into this theme.]"
    cites = cite_items(category_items)
    findings = []
    for idx, item in category_items[:3]:
        finding = infer_finding_from_item(item)
        findings.append(f"{finding} [{idx}]")
    finding_text = " ".join(findings)
    prefix = {
        "repair": "The disease or condition background should be interpreted only from the selected evidence.",
        "mechanical": "The intervention and comparator evidence should be interpreted only where the selected abstracts directly describe the strategy, control, protocol, or exposure.",
        "mechanism": "Mechanistic interpretation should be limited to the biological or clinical mechanism explicitly present in the selected abstracts.",
        "rapamycin": "Outcome-level claims are relevant only to the endpoints and statistical results stated in the selected abstracts.",
        "delivery": "Technology, delivery, or translational evidence supports rationale only where the selected abstracts directly describe it.",
    }[theme]
    verify_note = " [TO VERIFY: at least one selected item has insufficient abstract detail.]" if any(_is_abstract_missing(item) for _idx, item in category_items) else ""
    return f"{prefix} {finding_text} {cites}.{verify_note}"


def _remaining_gaps(evidence_map: Dict[str, List[Tuple[int, object]]]) -> str:
    gaps = []
    if not evidence_map.get("mechanical"):
        gaps.append("intervention/comparator-specific evidence is absent from the selected set")
    if not evidence_map.get("mechanism"):
        gaps.append("mechanistic support is limited")
    if not evidence_map.get("rapamycin"):
        gaps.append("primary or secondary outcome evidence is not represented")
    if not evidence_map.get("delivery"):
        gaps.append("technology, delivery, implementation, or translational evidence is not represented")
    if not gaps:
        return (
            "Across the selected PubMed items, the rationale for the present study is the remaining need to connect "
            f"the studied intervention/comparator {cite_items(evidence_map['mechanical'])}, mechanism {cite_items(evidence_map['mechanism'])}, "
            f"and implementation or translational considerations {cite_items(evidence_map['delivery'])} within the input-specified medical context. "
            "The selected abstracts do not by themselves prove long-term clinical efficacy, so causal and translational claims should remain bounded."
        )
    return "The selected literature leaves specific gaps: " + "; ".join(gaps) + ". These gaps should be framed as [TO VERIFY] until additional selected PubMed abstracts or full texts support them."


def _reference_snapshot(items: List[object]) -> str:
    lines = ["## Evidence Appendix: PubMed Records", ""]
    for idx, item in enumerate(items, 1):
        doi = _field(item, "doi") or "[DOI TO VERIFY]"
        pmid = _field(item, "uid") or "[PMID TO VERIFY]"
        authors = _field(item, "authors") or "[Authors TO VERIFY]"
        journal = _field(item, "journal") or "[Journal TO VERIFY]"
        year = _field(item, "year") or "[Year TO VERIFY]"
        finding = infer_finding_from_item(item)
        lines.append(f"- [{idx}] {authors}. {_field(item, 'title')} {journal}, {year}. DOI: {doi}. PMID: {pmid}. Inferred finding: {finding}")
    return "\n".join(lines)


def _items_with_terms(items: Iterable[Tuple[int, object]], keywords: Iterable[str]) -> List[Tuple[int, object]]:
    selected = []
    for idx, item in items:
        if _has_any(_item_text(item), keywords):
            selected.append((idx, item))
    return selected


def _tendon_bone_items(items: Iterable[Tuple[int, object]]) -> List[Tuple[int, object]]:
    terms = ["tendon-bone", "tendon-to-bone", "tbi", "fibrocartilage", "osteogenesis", "tenogenesis", "collagen"]
    selected = []
    for idx, item in items:
        text = _item_text(item)
        title = _field(item, "title").lower()
        if "tendon adhesion" in title:
            continue
        if _has_any(text, terms):
            selected.append((idx, item))
    return selected


def _non_review_items(items: Iterable[Tuple[int, object]]) -> List[Tuple[int, object]]:
    selected = []
    for idx, item in items:
        text = _item_text(item)
        title = _field(item, "title").lower()
        if (
            "review" in title
            or "systematic review" in text
            or "pathogenesis, biomechanics, and repair" in title
            or "biology and biomechanics" in title
        ):
            continue
        selected.append((idx, item))
    return selected


def _first_supported_sentence(items: List[Tuple[int, object]], sentence: str) -> str:
    if not items:
        return ""
    return f"{sentence} {cite_items(items)}"


def _natural_review_body(evidence_map: Dict[str, List[Tuple[int, object]]]) -> str:
    paragraphs: List[str] = []
    theme_leads = {
        "repair": "The selected literature should first define the target disease or condition, population/model, and clinical or experimental problem.",
        "mechanical": "Intervention and comparator evidence should be interpreted only where the selected records directly describe the studied strategy, control condition, dose, device, procedure, or protocol.",
        "mechanism": "Mechanistic claims should remain bounded to the biological or clinical mechanism described in the selected titles, abstracts, or user-provided source materials.",
        "rapamycin": "Outcome claims should be limited to the primary and secondary endpoints actually reported by the selected records.",
        "delivery": "Technology, delivery, implementation, and translational claims require direct support from the selected evidence.",
    }
    for theme, lead in theme_leads.items():
        items = evidence_map.get(theme, [])
        if items:
            paragraphs.append(_first_supported_sentence(items, lead))
            summaries = []
            for idx, item in items[:3]:
                summaries.append(f"{infer_finding_from_item(item)} [{idx}]")
            if summaries:
                paragraphs.append(" ".join(summaries))

    represented = [EVIDENCE_THEMES[k]["heading"] for k, items in evidence_map.items() if items]
    missing = [EVIDENCE_THEMES[k]["heading"] for k, items in evidence_map.items() if not items]
    gap_citations = sorted({idx for items in evidence_map.values() for idx, _item in items})
    if gap_citations:
        gap_cite = "[" + ",".join(str(idx) for idx in gap_citations[:8]) + "]"
        paragraphs.append(
            "Across the selected evidence, the rationale for the manuscript should be framed around the supported themes: "
            + "; ".join(str(x) for x in represented)
            + ". The selected records do not justify importing unprovided disease types, interventions, mechanisms, sample sizes, or clinical conclusions "
            + gap_cite
            + "."
        )
    else:
        paragraphs.append(
            "[TO BE CONFIRMED: the available selected records do not provide enough directly relevant evidence to support a full literature review body.]"
        )
    if missing:
        paragraphs.append("Additional support is needed for: " + "; ".join(str(x) for x in missing) + ".")

    return "\n\n".join(paragraphs)


def extract_relevance_profile(corpus: str) -> Dict[str, List[str]]:
    low = corpus.lower()
    profile = {
        "disease": [],
        "tissue": [],
        "intervention": [],
        "model": [],
        "outcome": [],
    }
    mapping = {
        "disease": {
            "input disease/condition": ["disease", "condition", "patient", "population", "model", "疾病", "患者", "模型"],
            "injury or repair context": ["injury", "repair", "healing", "损伤", "修复", "愈合"],
        },
        "tissue": {
            "target tissue/system": ["tissue", "organ", "cell", "system", "组织", "器官", "细胞"],
            "study interface/domain": ["interface", "microenvironment", "domain", "界面", "微环境"],
        },
        "intervention": {
            "studied intervention": ["intervention", "treatment", "therapy", "drug", "device", "procedure", "干预", "治疗", "药物", "器械"],
            "comparator/control": ["comparator", "control", "placebo", "standard care", "对照"],
        },
        "model": {
            "preclinical model": ["rabbit", "rabbits", "rat", "mouse", "animal", "兔", "大鼠", "小鼠", "动物"],
            "clinical population": ["patient", "patients", "cohort", "clinical", "患者", "临床", "队列"],
            "animal model": ["animal", "preclinical", "动物"],
        },
        "outcome": {
            "functional/clinical outcome": ["outcome", "endpoint", "function", "score", "survival", "结局", "评分", "生存"],
            "imaging/laboratory outcome": ["imaging", "mri", "ct", "histology", "biomarker", "assay", "影像", "组织学", "标志物"],
        },
    }
    for bucket, entries in mapping.items():
        for label, markers in entries.items():
            if any(marker in low for marker in markers):
                profile[bucket].append(label)
    return profile


def relevance_score(item: object, profile: Dict[str, List[str]]) -> Tuple[int, List[str], List[str]]:
    if score_literature_item is not None:
        score, hits, negatives = score_literature_item(item)
        misses = ["off-topic-anatomy"] if negatives and score < 3 else []
        return score, [f"keyword:{h}" for h in hits], misses
    text = _norm(" ".join([
        getattr(item, "title", ""),
        getattr(item, "abstract", ""),
        getattr(item, "journal", ""),
    ])).lower()
    score = 0
    hits: List[str] = []
    misses: List[str] = []
    weights = {"disease": 4, "tissue": 3, "intervention": 3, "model": 2, "outcome": 2}
    anti_terms = ["clearly unrelated topic", "non-medical"]
    for bucket, labels in profile.items():
        bucket_hit = False
        for label in labels:
            tokens = [t for t in re.split(r"[^a-zA-Z0-9]+", label.lower()) if len(t) >= 3]
            if label.lower() in text or any(t in text for t in tokens):
                score += weights[bucket]
                hits.append(f"{bucket}:{label}")
                bucket_hit = True
                break
        if labels and not bucket_hit:
            misses.append(bucket)
    if any(term in text for term in anti_terms):
        score -= 8
        misses.append("off-topic-anatomy")
    return score, hits, misses


def rerank_literature(corpus: str, items: List[object], min_score: int = 3) -> Tuple[List[object], LiteratureSynthesisAudit]:
    profile = extract_relevance_profile(corpus)
    scored = []
    relevance_scores: Dict[str, int] = {}
    off_topic: List[str] = []
    for item in items:
        score, _hits, misses = relevance_score(item, profile)
        key = getattr(item, "uid", "") or getattr(item, "title", "")[:80]
        relevance_scores[key] = score
        if score < min_score or "off-topic-anatomy" in misses:
            off_topic.append(getattr(item, "title", key))
        else:
            scored.append((score, item))
    scored.sort(key=lambda x: x[0], reverse=True)
    kept = [item for _score, item in scored]
    coverage = f"{len(kept)}/{len(items)} references met relevance threshold >= {min_score}."
    audit = LiteratureSynthesisAudit(
        relevance_scores=relevance_scores,
        citation_coverage=coverage,
        unsupported_claims=[],
        off_topic_references=off_topic,
    )
    return kept, audit


def _legacy_citation_range(count: int) -> str:
    return "[TO VERIFY]"


def _legacy_synthesize_literature_review(corpus: str, items: List[object], language: str = "en") -> Tuple[str, LiteratureSynthesisAudit]:
    reranked, audit = rerank_literature(corpus, items)
    count = len(reranked)
    cites = _legacy_citation_range(count)
    profile = extract_relevance_profile(corpus)
    disease = ", ".join(profile.get("disease") or ["the target disease or condition"])
    tissue = ", ".join(profile.get("tissue") or ["the target tissue, system, or study domain"])
    intervention = ", ".join(profile.get("intervention") or ["repair strategy"])
    outcome = ", ".join(profile.get("outcome") or ["healing outcomes"])

    if count == 0:
        audit.unsupported_claims.append("No sufficiently relevant references remained after reranking.")
    elif count < max(3, len(items) // 2):
        audit.unsupported_claims.append("Citation coverage is limited after relevance filtering; avoid broad claims.")

    if language == "zh":
        review = f"""# 文献综述

## A. 疾病背景

既往研究表明，{disease}相关损伤的修复结局不仅取决于手术固定，还取决于{tissue}的结构成熟和生物学整合{cites}。肩袖修复失败常与早期力学环境、界面组织质量和愈合反应不足有关，因此单纯描述修复方式并不足以解释最终愈合质量。

## B. 现有策略

现有研究主要围绕固定构型、局部生物调控、材料递送和组织学/生物力学评价展开。previous studies demonstrated that 不同修复或递送策略可以改变{outcome}，但不同研究之间在模型、时间点和评价终点上存在差异{cites}。与既往 scaffold 或递送系统不同，本研究关注{intervention}在局部修复环境中的作用。

## C. 当前局限

然而，既往 approaches were limited by 模型异质性、随访时间不一致、对腱骨界面定量评价不足，以及部分研究缺乏与真实修复构型直接对应的力学指标。相反或不一致的证据也提示，改善影像学或组织学表现并不必然等同于长期力学优势，尤其是在动物模型和临床场景之间转换时。

## D. 本研究意义

因此，本研究的意义在于把疾病背景、修复结构和多维结局评价连接起来，考察{intervention}是否能够在{tissue}层面产生与{outcome}一致的改善。该研究可补充现有文献中关于修复构型、早期愈合质量和功能性力学恢复之间关系的证据缺口。

## Contradictory Evidence

现有文献并非完全单向支持某一策略。部分研究提示组织学成熟、影像学改善和生物力学强度之间可能不同步；另一些研究则显示材料或药物递送系统在不同组织、剂量和模型中效果不一致。因此，本文引言和讨论应避免把单一机制解释为确定性因果链。
"""
    else:
        review = f"""# Literature Review

## A. Disease Background

This legacy synthesis block is superseded by the evidence-map implementation below and is retained only for compatibility with older imports.

## B. Existing Approaches

Compatibility note: active review generation now maps selected PubMed records to concrete repair, mechanism, rapamycin, and delivery themes before writing paragraphs.

## C. Current Limitations

However, prior approaches were limited by model heterogeneity, inconsistent time points, incomplete quantitative linkage between measured outcomes and functional or clinical interpretation, and variable relevance to the input-specified disease or condition. Contradictory evidence is also important: improvements in surrogate markers do not always translate into durable clinical or functional benefit, and effects observed in unrelated tissues, populations, or models may not generalize to the current study context.

## D. Why This Study Matters

Compatibility note: active rationale writing now reports only gaps supported by the selected records or marks them as [TO VERIFY].

## Contradictory Evidence

Compatibility note: active contradiction handling now requires item-level support from selected titles and abstracts.
"""
    review = review.strip() + "\n"
    if refine_literature_review is not None:
        review = refine_literature_review(review)
    return review, audit


def synthesize_literature_review(corpus: str, items: List[object], language: str = "en") -> Tuple[str, LiteratureSynthesisAudit]:
    """Synthesize an evidence-bounded review from user-selected PubMed items."""
    _reranked, audit = rerank_literature(corpus, items)
    evidence_items = list(items)
    count = len(evidence_items)
    evidence_map = build_evidence_map(evidence_items)

    if count == 0:
        audit.unsupported_claims.append("No selected references were provided.")
    elif audit.off_topic_references:
        audit.unsupported_claims.append("Some selected references scored as low relevance; keep their claims explicitly tied to title/abstract evidence or mark [TO VERIFY].")

    review = "# Literature Review\n\n"
    review += _natural_review_body(evidence_map) + "\n\n"
    review += _reference_snapshot(evidence_items) + "\n"
    review = review.strip() + "\n"
    return review, audit


def literature_audit_markdown(audit: LiteratureSynthesisAudit) -> str:
    lines = ["# Literature Review Audit", ""]
    if audit.relevance_scores:
        lines.append("## Literature relevance score")
        for key, score in sorted(audit.relevance_scores.items(), key=lambda x: x[1], reverse=True):
            lines.append(f"- {key}: {score}")
    lines.extend(["", "## Citation coverage", f"- {audit.citation_coverage}"])
    lines.append("")
    lines.append("## Unsupported claims")
    lines.extend(f"- {claim}" for claim in (audit.unsupported_claims or ["No unsupported literature-level claim was automatically flagged."]))
    lines.append("")
    lines.append("## Off-topic references")
    lines.extend(f"- {ref}" for ref in (audit.off_topic_references or ["No off-topic reference was automatically flagged."]))
    return "\n".join(lines) + "\n"
