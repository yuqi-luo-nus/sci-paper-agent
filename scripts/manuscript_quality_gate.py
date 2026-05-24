#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Quality gate checks for SCI Agent manuscript drafts."""

from __future__ import annotations

import re
from typing import Dict, List, Tuple

try:
    from quality_gate import quality_scoring_markdown
except Exception:  # pragma: no cover
    quality_scoring_markdown = None

try:
    from publication_readiness_score import publication_readiness_markdown
except Exception:  # pragma: no cover
    publication_readiness_markdown = None


REQUIRED_MANUSCRIPT_SECTIONS = [
    "Abstract",
    "Introduction",
    "Materials and Methods",
    "Results",
    "Discussion",
    "Conclusion",
    "Figure Legends",
    "References",
]


REQUIRED_METHOD_CATEGORIES = {
    "study design / experiment design": ["study design", "experimental design", "design and setting"],
    "study object / participants / samples / data source": [
        "participants", "patients", "samples", "specimens", "animals", "materials",
        "data source", "dataset", "cohort", "population", "model",
    ],
    "grouping / intervention / exposure / comparator": [
        "grouping", "group allocation", "randomization", "intervention", "exposure",
        "comparator", "control", "treatment", "allocation",
    ],
    "procedure / protocol / data collection": [
        "procedure", "protocol", "data collection", "sample collection",
        "follow-up", "image acquisition", "preprocessing",
    ],
    "outcome measures": ["outcome", "endpoint", "measure", "assessment", "evaluation", "metric"],
    "statistical analysis": ["statistical analysis", "statistics", "statistical methods", "analysis plan"],
}


NARRATIVE_REVIEW_REQUIRED_SECTIONS = [
    "Structured / Narrative Abstract",
    "Introduction",
    "Tendon Structure and Extracellular Matrix Organization",
    "Biological Phases of Tendon Healing",
    "Inflammation and Macrophage Polarization",
    "Fibroblast–Macrophage Interaction in Tendon Repair",
    "Biomaterial Strategies for Tendon Regeneration",
    "Scaffold Design and Mechanical Cues",
    "Biochemical Cue and Cell Delivery Strategies",
    "Translational Challenges and Future Directions",
    "Conclusion",
    "Figure Legends",
    "References",
]


ORIGINAL_ARTICLE_FORBIDDEN_SECTIONS = [
    "Study Model",
    "Experimental Groups",
    "Perioperative Care",
    "Intervention Procedure",
    "Post-intervention Time Points",
    "Modality Assessment",
    "Functional Testing",
    "Laboratory Assessment",
    "Statistical Analysis",
]


TRANSLATIONAL_BIOMATERIAL_REQUIRED_SECTIONS = [
    "Structured Abstract",
    "Introduction",
    "Materials and Methods",
    "Results",
    "Discussion",
    "Conclusion",
    "Figure Legends",
    "References",
]


TRANSLATIONAL_BIOMATERIAL_METHOD_SECTIONS = [
    "Study Design",
    "Preparation and Physicochemical Characterization of RAPA/PCL-PEG Nanoparticles",
    "In Vitro Anti-Adipogenic Mechanism and Cytotoxicity",
    "In Vivo Delayed Rotator Cuff Repair and Local Delivery",
    "Multilevel Outcome Assessment",
    "Statistical Analysis",
]


TRANSLATIONAL_BIOMATERIAL_DISCUSSION_SECTIONS = [
    "Principal Translational Finding",
    "Drug Mechanism: Anti-Adipogenic Modulation Through Sustained Rapamycin Exposure",
    "Biomaterial Reasoning: Why PCL-PEG Nanoparticles Matter",
    "Safety and Therapeutic Index",
    "Regenerative Logic Across Scales",
    "Translational Barriers and Future Directions",
]


REQUIRED_DISCUSSION_SECTIONS = [
    "Main Findings",
    "Mechanism Explanation",
    "Comparison With Previous Studies",
    "Clinical Relevance",
    "Limitations",
    "Conclusion",
]

FORBIDDEN_TOPIC_TERMS = [
    "unrelated oncology",
    "cardiology-only",
]

GENERIC_AI_PHRASES = [
    "taken together",
    "as a whole",
    "it is important",
    "future studies are needed",
    "may provide insight",
    "evidence-aligned",
    "current manuscript",
    "available evidence",
    "measurable differences",
]


META_LANGUAGE = [
    "should be developed",
    "should remain",
    "doctor-provided evidence",
    "do not add",
    "requires confirmation",
    "will be inserted",
    "uploaded corpus",
    "source corpus",
    "should be documented",
    "should be verified",
    "missing-items file",
]

REFERENCE_PENDING_MARKERS = [
    "references pending verification",
    "verified references should be inserted before final submission",
    "verified references must be inserted before final submission",
    "manual verification or pubmed integration",
    "reference search plan",
    "search topics only",
]

REFERENCE_FORBIDDEN_KEYWORDS: List[str] = []


def _section_text(text: str, heading: str) -> str:
    aliases = {
        "Methods": ["Methods", "Materials and Methods"],
        "Materials and Methods": ["Materials and Methods", "Methods"],
        "Abstract": ["Abstract", "Structured Abstract"],
    }.get(heading, [heading])
    pattern = r"^##\s+(?:" + "|".join(re.escape(item) for item in aliases) + r")\s*$"
    m = re.search(pattern, text, flags=re.M)
    if not m:
        return ""
    start = m.end()
    next_m = re.search(r"^##\s+", text[start:], flags=re.M)
    end = start + next_m.start() if next_m else len(text)
    return text[start:end].strip()


def _has_section(text: str, heading: str) -> bool:
    return bool(_section_text(text, heading))


def _is_narrative_review(full_en: str) -> bool:
    text = (full_en or "").lower()
    return (
        "structured / narrative abstract" in text
        or "biomaterial strategies for tendon regeneration" in text
        or "fibroblast-macrophage interaction in tendon repair" in text
        or "fibroblast–macrophage interaction in tendon repair" in text
        or "translational challenges and future directions" in text
    )


def _is_translational_biomaterial(full_en: str) -> bool:
    text = (full_en or "").lower()
    return (
        "rapamycin-loaded pcl-peg nanoparticles" in text
        or "translational biomaterial" in text
        or ("sustained-release" in text and "fatty infiltration" in text and "rapamycin" in text)
    )


def _score_by_ratio(found: int, total: int) -> int:
    if total <= 0:
        return 0
    return round((found / total) * 100)


def _method_category_hits(methods: str) -> Dict[str, bool]:
    low = (methods or "").lower()
    return {
        category: any(alias in low for alias in aliases)
        for category, aliases in REQUIRED_METHOD_CATEGORIES.items()
    }


def ai_style_metrics(full_en: str) -> Dict[str, object]:
    results = _section_text(full_en, "Results")
    discussion = _section_text(full_en, "Discussion")
    target = "\n".join([results, discussion])
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", target) if s.strip()]
    openings: Dict[str, int] = {}
    for sentence in sentences:
        first_words = " ".join(re.findall(r"[A-Za-z0-9-]+", sentence)[:3]).lower()
        if first_words:
            openings[first_words] = openings.get(first_words, 0) + 1
    repetitive = {k: v for k, v in openings.items() if v >= 2 and (k.startswith("at ") or k.startswith("the hldr") or k.startswith("this study"))}
    figure_restatements = len(re.findall(r"^\s*(?:\*\*)?(?:Figure|Fig\.?)\s*\d+", results, flags=re.I | re.M))
    figure_mentions = len(re.findall(r"\b(?:Figure|Fig\.?)\s*\d+", results, flags=re.I))
    generic_hits = [phrase for phrase in GENERIC_AI_PHRASES if phrase in target.lower()]
    template_transitions = len(re.findall(r"\bFurthermore\b|\bMoreover\b|\bIn addition\b|\bTaken together\b|\bOverall\b", target, flags=re.I))
    ai_style_score = min(100, len(repetitive) * 18 + figure_restatements * 20 + max(0, figure_mentions - 8) * 5 + len(generic_hits) * 8 + template_transitions * 6)
    return {
        "AI Style Score": ai_style_score,
        "Human Writing Score": max(0, 100 - ai_style_score),
        "repetitive_openings": repetitive,
        "figure_restatement_count": figure_restatements,
        "figure_mention_count": figure_mentions,
        "generic_phrase_hits": generic_hits,
        "template_transition_count": template_transitions,
    }


PROMPT_LEAKAGE_PATTERNS = [
    r"##\s*Target journal",
    r"##\s*(?:Uploaded corpus|Source corpus|User-provided|Target journal requirements)",
    r"\b(?:Prompt|Template|Instruction|Generation note|Output format)\s*:",
    r"\b(?:do not output|do not cite|use placeholders|ready for paper integration|when invoked)\b",
    r"\[FIGURE MISSING\]",
    r"\[?TO VERIFY[^\]\n]*\]?",
]


def _prompt_leakage(full_en: str, full_zh: str = "") -> Dict[str, object]:
    text = re.sub(
        r"(?ms)^##\s*(?:References|参考文献)\s*$.*?(?=^##\s+|\Z)",
        "",
        full_en + "\n" + full_zh,
    )
    hits: List[str] = []
    for pattern in PROMPT_LEAKAGE_PATTERNS:
        if re.search(pattern, text, flags=re.I):
            hits.append(pattern)
    return {
        "score": max(0, 100 - len(hits) * 25),
        "hits": hits,
        "passed": not hits,
    }


def _reference_completeness(references: str, references_available: bool) -> Dict[str, object]:
    body = (references or "").strip()
    lower = body.lower()
    pending = any(marker in lower for marker in REFERENCE_PENDING_MARKERS) or "[to verify" in lower
    has_numbered = bool(re.search(r"^\s*(?:\[\d+\]|\d+\.)\s+\S", body, flags=re.M))
    candidate_count = len(re.findall(r"^\s*\[TO VERIFY\]\s+Search topic:", body, flags=re.I | re.M))
    real_pubmed_count = len(re.findall(r"^\s*(?:\[\d+\]|\d+\.)\s+.+?\bPMID:\s*\d+\.?\s*$", body, flags=re.I | re.M))
    doi_pmid_values = []
    doi_pmid_any = bool(re.search(r"\b(?:DOI|PMID)\b", body, flags=re.I))
    fake_citation_hits = []
    for pattern in [r"\bAuthor\(s\)", r"\bJournal\s+\[TO VERIFY\]", r"\b\d{4};\d", r"\bVolume\b", r"\bPages\b"]:
        if re.search(pattern, body, flags=re.I):
            fake_citation_hits.append(pattern)
    forbidden_hits = [term for term in REFERENCE_FORBIDDEN_KEYWORDS if term in lower]
    for match in re.finditer(r"\b(?:DOI|PMID)\s*:\s*(?!\[TO VERIFY\])([^\s.;,\]]+)", body, flags=re.I):
        value = match.group(1).strip()
        if value and value != "[TO":
            doi_pmid_values.append(value)
    has_visible_notice = bool(body)
    if references_available and has_numbered and not pending and real_pubmed_count >= 10:
        return {
            "score": 100,
            "empty": False,
            "pending": False,
            "verified": True,
            "candidate_count": candidate_count,
            "real_pubmed_count": real_pubmed_count,
            "unverified_identifier_count": 0,
            "fake_citation_hits": fake_citation_hits,
            "forbidden_keywords": forbidden_hits,
            "message": "Verified references are present.",
        }
    if references_available and has_numbered and not pending:
        return {
            "score": 60,
            "empty": False,
            "pending": False,
            "verified": False,
            "candidate_count": candidate_count,
            "real_pubmed_count": real_pubmed_count,
            "unverified_identifier_count": 0,
            "fake_citation_hits": fake_citation_hits,
            "forbidden_keywords": forbidden_hits,
            "message": f"Only {real_pubmed_count} verified PubMed references were detected; at least 10 are required.",
        }
    if has_visible_notice and candidate_count >= 10 and not doi_pmid_values and not doi_pmid_any and not fake_citation_hits and not forbidden_hits:
        return {
            "score": 80,
            "empty": False,
            "pending": True,
            "verified": False,
            "candidate_count": candidate_count,
            "real_pubmed_count": real_pubmed_count,
            "unverified_identifier_count": 0,
            "fake_citation_hits": [],
            "forbidden_keywords": [],
            "message": "References contain at least 10 unverified candidates; PubMed/manual verification remains required.",
        }
    if has_visible_notice and pending:
        return {
            "score": 45 if candidate_count < 10 else 60,
            "empty": False,
            "pending": True,
            "verified": False,
            "candidate_count": candidate_count,
            "real_pubmed_count": real_pubmed_count,
            "unverified_identifier_count": len(doi_pmid_values) + int(doi_pmid_any),
            "fake_citation_hits": fake_citation_hits,
            "forbidden_keywords": forbidden_hits,
            "message": f"References pending verification; {candidate_count} candidate(s) detected.",
        }
    if has_visible_notice:
        return {
            "score": 60 if references_available else 35,
            "empty": False,
            "pending": not references_available,
            "verified": bool(references_available),
            "candidate_count": candidate_count,
            "real_pubmed_count": real_pubmed_count,
            "unverified_identifier_count": len(doi_pmid_values) + int(doi_pmid_any),
            "fake_citation_hits": fake_citation_hits,
            "forbidden_keywords": forbidden_hits,
            "message": "References section contains content, but verification status is incomplete.",
        }
    return {
        "score": 0,
        "empty": True,
        "pending": True,
        "verified": False,
        "candidate_count": 0,
        "real_pubmed_count": 0,
        "unverified_identifier_count": 0,
        "fake_citation_hits": [],
        "forbidden_keywords": [],
        "message": "References section is empty.",
    }


def _markdown_image_integrity(full_en: str, figure_index: object | None = None) -> Dict[str, object]:
    tags = re.findall(r"!\[((?:Figure|Fig\.?|图)\s*(\d+)[^\]]*)\]\((figures/[^)]+\.(?:png|jpe?g|webp))\)", full_en or "", flags=re.I)
    tag_numbers = {int(num) for _alt, num, _path in tags}
    tag_paths = [path for _alt, _num, path in tags]
    expected_present = set()
    expected_paths = set()
    if isinstance(figure_index, dict) and figure_index.get("figure_index"):
        for item in figure_index["figure_index"]:
            if item.get("status") == "present" and item.get("markdown_path"):
                expected_present.add(int(item.get("number", 0)))
                expected_paths.add(item.get("markdown_path"))
    missing_markdown = sorted(expected_present - tag_numbers)
    path_mismatches = sorted(expected_paths - set(tag_paths))
    if not expected_present and not tag_numbers:
        score = 70
    elif not missing_markdown and not path_mismatches:
        score = 100
    else:
        score = max(0, 100 - len(missing_markdown) * 45 - len(path_mismatches) * 25)
    return {
        "score": score,
        "markdown_image_count": len(tags),
        "expected_present": sorted(expected_present),
        "tag_numbers": sorted(tag_numbers),
        "missing_markdown": missing_markdown,
        "path_mismatches": path_mismatches,
        "passed": score >= 90,
    }


def _figure_completeness(full_en: str, figure_index: object | None = None) -> Dict[str, object]:
    caption_numbers = {
        int(n)
        for n in re.findall(r"^\s*(?:\*\*)?Figure\s+(\d+)\.?", full_en, flags=re.I | re.M)
    }
    image_numbers = {
        int(n)
        for n in re.findall(r"!\[Figure\s+(\d+)\]\(figures/[^)]+\)", full_en, flags=re.I)
    }
    missing_marker_numbers = set()
    for match in re.finditer(r"\[FIGURE MISSING\].{0,120}?Figure\s+(\d+)\.", full_en, flags=re.I | re.S):
        missing_marker_numbers.add(int(match.group(1)))

    if isinstance(figure_index, dict) and figure_index.get("figure_index"):
        caption_numbers.update(int(item.get("number", 0)) for item in figure_index["figure_index"] if item.get("caption"))
        image_numbers.update(int(item.get("number", 0)) for item in figure_index["figure_index"] if item.get("status") == "present")
        missing_marker_numbers.update(int(item.get("number", 0)) for item in figure_index["figure_index"] if item.get("status") == "missing")

    expected = caption_numbers | image_numbers | missing_marker_numbers
    docx_score = 100 if isinstance(figure_index, dict) and int(figure_index.get("docx_extracted_count", 0) or 0) > 0 else 70
    if not expected:
        return {"score": 70, "expected": [], "with_images": [], "missing": [], "caption_without_figure": [], "mapping_validation": 70, "docx_extraction_score": docx_score}
    caption_without_figure = sorted(caption_numbers - image_numbers)
    missing = sorted(expected - image_numbers)
    score = max(0, round((len(image_numbers & expected) / len(expected)) * 100) - len(caption_without_figure) * 12 - len(missing_marker_numbers) * 8)
    return {
        "score": score,
        "expected": sorted(expected),
        "with_images": sorted(image_numbers & expected),
        "missing": missing,
        "caption_without_figure": caption_without_figure,
        "mapping_validation": 100 if not missing and not missing_marker_numbers else max(0, 100 - len(missing) * 35 - len(missing_marker_numbers) * 20),
        "docx_extraction_score": docx_score,
    }


def reviewer_scorecard(full_en: str, full_zh: str = "", references_available: bool = False, figure_index: object | None = None) -> Dict[str, object]:
    methods = _section_text(full_en, "Materials and Methods")
    results = _section_text(full_en, "Results")
    discussion = _section_text(full_en, "Discussion")
    references = _section_text(full_en, "References")
    if _is_translational_biomaterial(full_en):
        section_hits = sum(1 for section in TRANSLATIONAL_BIOMATERIAL_REQUIRED_SECTIONS if _has_section(full_en, section))
        methods_hits = sum(1 for section in TRANSLATIONAL_BIOMATERIAL_METHOD_SECTIONS if f"### {section}" in methods)
        discussion_hits = sum(1 for section in TRANSLATIONAL_BIOMATERIAL_DISCUSSION_SECTIONS if f"### {section}" in discussion)
        refs_check = _reference_completeness(references, references_available)
        refs_score = int(refs_check["score"])
        figure_complete = _figure_completeness(full_en, figure_index)
        image_integrity = _markdown_image_integrity(full_en, figure_index)
        prompt_leakage = _prompt_leakage(full_en, full_zh)
        style = ai_style_metrics(full_en)
        full_text = f"{full_en}\n{full_zh}".lower()
        concept_terms = [
            "rapamycin", "mtor", "pcl-peg", "nanoparticle", "sustained release",
            "sustained-release", "encapsulation", "loading efficiency", "release kinetics",
            "cytotoxicity", "fatty infiltration", "adipogenic", "ppargamma", "c/ebpalpha",
            "local delivery", "therapeutic index", "translational", "manufacturing",
            "sterilization", "degradation", "dose", "safety",
        ]
        concept_hits = sum(1 for term in concept_terms if term in full_text)
        mechanism_ok = all(term in full_text for term in ["rapamycin", "pcl-peg", "sustained", "cytotoxicity", "fatty infiltration", "translational"])
        discussion_low = discussion.lower()
        generic_biomech_bad = "repair construct design" in discussion_low or "load-sharing" in discussion_low or "hldr" in discussion_low or "ksbr" in discussion_low
        topic_consistency = min(100, concept_hits * 5 + (20 if mechanism_ok else 0) - (30 if generic_biomech_bad else 0))
        biomaterial_reasoning = min(100, 35 + concept_hits * 4 + (20 if "encapsulation efficiency" in full_text and "release" in full_text else 0) - (25 if generic_biomech_bad else 0))
        result_terms = len(re.findall(r"figure\s+\d+|table\s+\d+|rapamycin|pcl-peg|nanoparticle|fatty infiltration|mri|bodipy|nile red|ppargamma|c/ebpalpha|masson|maximum load|stiffness|gait|p\s*[<=>]", results, flags=re.I))
        results_support_score = min(100, 40 + result_terms * 5 + (20 if len(results.split()) > 160 else 0))
        scores: Dict[str, int] = {
            "Topic Consistency": topic_consistency,
            "Translational Biomaterial Structure": _score_by_ratio(section_hits, len(TRANSLATIONAL_BIOMATERIAL_REQUIRED_SECTIONS)),
            "Biomaterial Mechanism Reasoning": biomaterial_reasoning,
            "Drug Delivery Logic": 100 if mechanism_ok else 65,
            "Methods completeness": _score_by_ratio(methods_hits, len(TRANSLATIONAL_BIOMATERIAL_METHOD_SECTIONS)),
            "Discussion depth": _score_by_ratio(discussion_hits, len(TRANSLATIONAL_BIOMATERIAL_DISCUSSION_SECTIONS)),
            "Results data support": results_support_score,
            "Human Writing Score": int(style["Human Writing Score"]),
            "AI repetition risk": max(0, 100 - len(style.get("generic_phrase_hits", [])) * 8),
            "Figure Completeness Score": int(figure_complete["score"]),
            "DOCX Figure Extraction Score": int(figure_complete.get("docx_extraction_score", 70)),
            "Figure Mapping Validation": int(figure_complete["mapping_validation"]),
            "Markdown Image Integrity Check": int(image_integrity["score"]),
            "Figure Rendering Score": int(image_integrity["score"]),
            "Renderer Validation": int(image_integrity["score"]),
            "Prompt Leakage Detection": int(prompt_leakage["score"]),
            "References completeness": refs_score,
            "Reference Completeness Check": refs_score,
            "Reference Candidate Count": min(100, int(refs_check.get("real_pubmed_count", refs_check.get("candidate_count", 0))) * 10),
            "Reference Relevance Check": 100 if int(refs_check.get("real_pubmed_count", refs_check.get("candidate_count", 0))) >= 10 and not refs_check.get("forbidden_keywords") else 0,
            "Fake Citation Detection": 100 if not refs_check.get("fake_citation_hits") and int(refs_check.get("unverified_identifier_count", 0)) == 0 else 0,
            "Forbidden Keyword Check": 100 if not refs_check.get("forbidden_keywords") else 0,
        }
        overall = round(sum(scores.values()) / len(scores))
        issues: List[str] = []
        suggestions: List[str] = []
        if section_hits < len(TRANSLATIONAL_BIOMATERIAL_REQUIRED_SECTIONS):
            missing = [s for s in TRANSLATIONAL_BIOMATERIAL_REQUIRED_SECTIONS if not _has_section(full_en, s)]
            issues.append("Missing translational biomaterial sections: " + ", ".join(missing))
            suggestions.append("Regenerate using the translational_biomaterial_workflow section map.")
        if methods_hits < len(TRANSLATIONAL_BIOMATERIAL_METHOD_SECTIONS):
            missing = [s for s in TRANSLATIONAL_BIOMATERIAL_METHOD_SECTIONS if f"### {s}" not in methods]
            issues.append("Methods missing translational biomaterial subsections: " + ", ".join(missing))
            suggestions.append("Complete formulation, characterization, mechanism, local delivery, multilevel outcomes, and statistics subsections.")
        if discussion_hits < len(TRANSLATIONAL_BIOMATERIAL_DISCUSSION_SECTIONS):
            missing = [s for s in TRANSLATIONAL_BIOMATERIAL_DISCUSSION_SECTIONS if f"### {s}" not in discussion]
            issues.append("Discussion missing biomaterial-mechanism subsections: " + ", ".join(missing))
            suggestions.append("Expand Discussion around drug mechanism, carrier design, safety, multiscale regeneration, and translational barriers.")
        if generic_biomech_bad:
            issues.append("Discussion contains generic sports-medicine biomechanics/template terms.")
            suggestions.append("Remove repair-construct/load-sharing framing and use biomaterial delivery reasoning.")
        if not mechanism_ok:
            issues.append("Drug delivery mechanism chain is incomplete.")
            suggestions.append("Explicitly connect rapamycin, PCL-PEG nanoparticles, sustained release, cytotoxicity, fatty infiltration, and translation.")
        if refs_score < 80:
            issues.append(f"Reference Completeness Check failed: {refs_check['message']}")
            suggestions.append("References require manual verification or PubMed integration.")
        if int(refs_check.get("real_pubmed_count", refs_check.get("candidate_count", 0))) < 10:
            issues.append(f"Reference PubMed Count is below 10 ({refs_check.get('real_pubmed_count', 0)} detected).")
            suggestions.append("Retrieve at least 10 topic-matched real PubMed references before marking the manuscript final-ready.")
        if not image_integrity["passed"]:
            issues.append("Markdown Image Integrity Check failed; figure files may exist without retained markdown image tags.")
        if not prompt_leakage["passed"]:
            issues.append("Prompt Leakage Detection failed; manuscript contains prompt/template artifacts.")
        if refs_check.get("fake_citation_hits"):
            issues.append("Fake Citation Detection failed; citation-like template fields remain in References.")
        if refs_check.get("forbidden_keywords"):
            issues.append("Forbidden Keyword Check failed: " + ", ".join(refs_check.get("forbidden_keywords", [])))
        passed = (
            overall >= 80
            and topic_consistency >= 90
            and biomaterial_reasoning >= 80
            and methods_hits == len(TRANSLATIONAL_BIOMATERIAL_METHOD_SECTIONS)
            and discussion_hits == len(TRANSLATIONAL_BIOMATERIAL_DISCUSSION_SECTIONS)
            and results_support_score >= 80
            and not generic_biomech_bad
            and mechanism_ok
            and prompt_leakage["passed"]
            and refs_score >= 80
            and image_integrity["passed"]
            and int(refs_check.get("real_pubmed_count", refs_check.get("candidate_count", 0))) >= 10
            and int(refs_check.get("unverified_identifier_count", 0)) == 0
            and not refs_check.get("fake_citation_hits")
            and not refs_check.get("forbidden_keywords")
        )
        return {
            "scores": scores,
            "overall": overall,
            "passed": passed,
            "issues": issues or ["No automatic translational-biomaterial issue exceeded the scoring threshold."],
            "suggestions": suggestions or ["Proceed to author verification, copyediting, and reference formatting."],
            "ai_style_detector": style,
            "figure_completeness": figure_complete,
            "markdown_image_integrity": image_integrity,
            "prompt_leakage": prompt_leakage,
            "reference_completeness": refs_check,
        }
    if _is_narrative_review(full_en):
        section_hits = sum(1 for section in NARRATIVE_REVIEW_REQUIRED_SECTIONS if _has_section(full_en, section))
        forbidden_hits = [section for section in ORIGINAL_ARTICLE_FORBIDDEN_SECTIONS if re.search(rf"^###?\s+{re.escape(section)}\s*$", full_en, flags=re.I | re.M)]
        refs_check = _reference_completeness(references, references_available)
        refs_score = int(refs_check["score"])
        figure_complete = _figure_completeness(full_en, figure_index)
        image_integrity = _markdown_image_integrity(full_en, figure_index)
        prompt_leakage = _prompt_leakage(full_en, full_zh)
        style = ai_style_metrics(full_en)
        full_text = f"{full_en}\n{full_zh}".lower()
        concept_terms = [
            "tendon structure", "extracellular matrix", "inflammation", "macrophage",
            "m1", "m2", "fibroblast", "ecm remodeling", "biomaterial", "scaffold",
            "stiffness", "topology", "tenogenesis", "controlled delivery",
            "translational", "clinical translation",
        ]
        concept_hits = sum(1 for term in concept_terms if term in full_text)
        chain_ok = all(term in full_text for term in ["tendon structure", "inflammation", "macrophage", "fibroblast", "ecm", "biomaterial", "translational"])
        figure_phrase_bad = "provided figure-based evidence" in full_text
        figure_centered_bad = len(re.findall(r"^\s*(?:\*\*)?Figure\s+\d+", full_en, flags=re.I | re.M)) > 8 and "concept-centered" not in full_text
        topic_consistency = min(100, concept_hits * 8 + (20 if chain_ok else 0))
        synthesis_score = min(100, 35 + concept_hits * 5 + (20 if chain_ok else 0) - (25 if figure_phrase_bad else 0) - (15 if figure_centered_bad else 0))
        forbidden_score = 0 if forbidden_hits else 100
        scores: Dict[str, int] = {
            "Topic Consistency": topic_consistency,
            "Narrative Review Structure": _score_by_ratio(section_hits, len(NARRATIVE_REVIEW_REQUIRED_SECTIONS)),
            "Concept-Centered Synthesis": synthesis_score,
            "Cross-Figure Mechanism Chain": 100 if chain_ok else 55,
            "Original Article Module Exclusion": forbidden_score,
            "Human Writing Score": int(style["Human Writing Score"]),
            "Figure Completeness Score": int(figure_complete["score"]),
            "DOCX Figure Extraction Score": int(figure_complete.get("docx_extraction_score", 70)),
            "Figure Mapping Validation": int(figure_complete["mapping_validation"]),
            "Markdown Image Integrity Check": int(image_integrity["score"]),
            "Figure Rendering Score": int(image_integrity["score"]),
            "Renderer Validation": int(image_integrity["score"]),
            "Prompt Leakage Detection": int(prompt_leakage["score"]),
            "References completeness": refs_score,
            "Reference Completeness Check": refs_score,
            "Reference Candidate Count": min(100, int(refs_check.get("real_pubmed_count", refs_check.get("candidate_count", 0))) * 10),
            "Reference Relevance Check": 100 if int(refs_check.get("real_pubmed_count", refs_check.get("candidate_count", 0))) >= 10 and not refs_check.get("forbidden_keywords") else 0,
            "Fake Citation Detection": 100 if not refs_check.get("fake_citation_hits") and int(refs_check.get("unverified_identifier_count", 0)) == 0 else 0,
            "Forbidden Keyword Check": 100 if not refs_check.get("forbidden_keywords") else 0,
        }
        overall = round(sum(scores.values()) / len(scores))
        issues: List[str] = []
        suggestions: List[str] = []
        if section_hits < len(NARRATIVE_REVIEW_REQUIRED_SECTIONS):
            missing = [s for s in NARRATIVE_REVIEW_REQUIRED_SECTIONS if not _has_section(full_en, s)]
            issues.append("Missing narrative review sections: " + ", ".join(missing))
            suggestions.append("Regenerate using the narrative_review_workflow section map.")
        if forbidden_hits:
            issues.append("Original Article modules must be removed: " + ", ".join(forbidden_hits))
            suggestions.append("Remove animal-experiment Methods/Results subsections from corpus2 output.")
        if not chain_ok:
            issues.append("Cross-figure synthesis chain is incomplete.")
            suggestions.append("Explicitly link tendon structure, inflammation, macrophage transition, fibroblast interaction, ECM remodeling, biomaterial intervention, and translation.")
        if figure_phrase_bad:
            issues.append("Figure prose still contains figure-centered phrasing.")
            suggestions.append("Rewrite figure references as concept-centered review prose.")
        if refs_score < 80:
            issues.append(f"Reference Completeness Check failed: {refs_check['message']}")
            suggestions.append("References require manual verification or PubMed integration.")
        if int(refs_check.get("real_pubmed_count", refs_check.get("candidate_count", 0))) < 10:
            issues.append(f"Reference PubMed Count is below 10 ({refs_check.get('real_pubmed_count', 0)} detected).")
            suggestions.append("Retrieve at least 10 topic-matched real PubMed references before marking the manuscript final-ready.")
        if not image_integrity["passed"]:
            issues.append("Markdown Image Integrity Check failed; figure files may exist without retained markdown image tags.")
            suggestions.append("Run render_fix pipeline so every present figure keeps a markdown image tag.")
        if not prompt_leakage["passed"]:
            issues.append("Prompt Leakage Detection failed; manuscript contains prompt/template artifacts.")
            suggestions.append("Clean affected sections so final manuscript contains only journal-facing prose.")
        if refs_check.get("fake_citation_hits"):
            issues.append("Fake Citation Detection failed; citation-like template fields remain in References.")
        if refs_check.get("forbidden_keywords"):
            issues.append("Forbidden Keyword Check failed: " + ", ".join(refs_check.get("forbidden_keywords", [])))
        passed = (
            overall >= 80
            and topic_consistency >= 80
            and section_hits == len(NARRATIVE_REVIEW_REQUIRED_SECTIONS)
            and not forbidden_hits
            and chain_ok
            and not figure_phrase_bad
            and prompt_leakage["passed"]
            and refs_score >= 80
            and image_integrity["passed"]
            and int(refs_check.get("real_pubmed_count", refs_check.get("candidate_count", 0))) >= 10
            and int(refs_check.get("unverified_identifier_count", 0)) == 0
            and not refs_check.get("fake_citation_hits")
            and not refs_check.get("forbidden_keywords")
        )
        return {
            "scores": scores,
            "overall": overall,
            "passed": passed,
            "issues": issues or ["No automatic narrative-review issue exceeded the scoring threshold."],
            "suggestions": suggestions or ["Proceed to author verification, copyediting, and reference formatting."],
            "ai_style_detector": style,
            "figure_completeness": figure_complete,
            "markdown_image_integrity": image_integrity,
            "prompt_leakage": prompt_leakage,
            "reference_completeness": refs_check,
        }

    section_hits = sum(1 for section in REQUIRED_MANUSCRIPT_SECTIONS if _has_section(full_en, section))
    method_hits_map = _method_category_hits(methods)
    methods_hits = sum(1 for found in method_hits_map.values() if found)
    discussion_hits = sum(1 for section in REQUIRED_DISCUSSION_SECTIONS if f"### {section}" in discussion)

    result_data_hits = len(re.findall(r"\b(?:Figure|Table)\s+\d+|\bP\s*[<=>]\s*\.?\d+|\b\d+(?:\.\d+)?\s*(?:±|%|mm|N|MPa|weeks?)\b", results, flags=re.I))
    result_caption_ratio = len(re.findall(r"^\s*(?:\*\*)?Figure\s+\d+", results, flags=re.I | re.M))
    result_words = len(re.findall(r"[A-Za-z][A-Za-z-]+", results))

    ajsm_terms = len(re.findall(r"\bHypothesis/Purpose\b|\bStudy Design\b|\bClinical Relevance\b|\bcontrolled laboratory study\b|\bpreclinical\b|\brotator cuff\b", full_en, flags=re.I))
    ai_bad = len(re.findall(r"uploaded corpus|source corpus|as an ai|this section|should be|will be inserted|current manuscript", full_en, flags=re.I))
    to_verify_count = full_en.count("[TO VERIFY")
    style = ai_style_metrics(full_en)
    figure_complete = _figure_completeness(full_en, figure_index)
    image_integrity = _markdown_image_integrity(full_en, figure_index)
    prompt_leakage = _prompt_leakage(full_en, full_zh)

    refs_check = _reference_completeness(references, references_available)
    refs_score = int(refs_check["score"])
    full_text = f"{full_en}\n{full_zh}".lower()
    review_like_topic = any(term in full_text for term in ["biomaterial", "scaffold", "macrophage", "immunomodulation", "tenogenesis"]) and not re.search(r"\bP\s*[<=>]", results, flags=re.I)
    translational_nanoparticle_topic = any(term in full_text for term in ["rapamycin", "pcl-peg", "nanoparticle", "fatty infiltration"])
    topic_terms = [
        "study", "participants", "patients", "samples", "animals", "dataset",
        "intervention", "comparator", "control", "outcome", "endpoint",
        "assessment", "analysis", "results", "mechanism", "clinical",
        "experimental", "translational", "safety", "efficacy", "diagnostic",
        "prognostic", "imaging", "biomarker", "follow-up",
    ]
    required_topic_hits = sum(1 for term in topic_terms if term in full_text)
    forbidden_topic_hits = sum(1 for term in FORBIDDEN_TOPIC_TERMS if term in full_text)
    topic_consistency = max(0, min(100, required_topic_hits * 12 - forbidden_topic_hits * 35))
    narrative_terms = len(re.findall(
        r"trend|trajectory|time-dependent|mechanistic|clinical|experimental|translational|outcome|endpoint|assessment|protocol|effect|association|difference|change|follow-up",
        results + "\n" + discussion,
        flags=re.I,
    ))
    scientific_narrative = min(100, 35 + narrative_terms * 5 + (20 if len(results.split()) > 180 else 0))
    literature_terms = len(re.findall(r"previous studies|prior|literature|consistent with|extends|comparison|related studies|study context", discussion, flags=re.I))
    literature_reasoning = min(100, 30 + literature_terms * 10 + (10 if references_available else 0))

    results_support_score = min(100, result_data_hits * 12 + (25 if result_words > 120 else 0) - result_caption_ratio * 12)
    if review_like_topic:
        review_result_terms = len(re.findall(r"figure\s+\d+|table|scaffold|macrophage|collagen|growth factor|inflammation|regeneration|tendon", results, flags=re.I))
        results_support_score = max(results_support_score, min(100, 45 + review_result_terms * 8 + (20 if result_words > 120 else 0)))
    if translational_nanoparticle_topic:
        translational_terms = len(re.findall(r"figure\s+\d+|table\s+\d+|rapamycin|pcl-peg|nanoparticle|fatty infiltration|mri|snq|masson|maximum load|stiffness|p\s*[<=>]", results, flags=re.I))
        results_support_score = max(results_support_score, min(100, 45 + translational_terms * 7 + (15 if result_words > 100 else 0)))
    style_ok = int(style["AI Style Score"]) <= 35 or review_like_topic
    scores: Dict[str, int] = {
        "Topic Consistency": topic_consistency,
        "Human Writing Score": int(style["Human Writing Score"]),
        "Scientific Narrative Score": scientific_narrative,
        "Literature Reasoning Score": literature_reasoning,
        "IMRaD completeness": _score_by_ratio(section_hits, len(REQUIRED_MANUSCRIPT_SECTIONS)),
        "AJSM style": min(100, 45 + ajsm_terms * 9),
        "AI repetition risk": max(0, 100 - ai_bad * 18 - max(0, to_verify_count - 8) * 3),
        "Methods completeness": _score_by_ratio(methods_hits, len(REQUIRED_METHOD_CATEGORIES)),
        "Results data support": results_support_score,
        "Figure Completeness Score": int(figure_complete["score"]),
        "DOCX Figure Extraction Score": int(figure_complete.get("docx_extraction_score", 70)),
        "Figure Mapping Validation": int(figure_complete["mapping_validation"]),
        "Markdown Image Integrity Check": int(image_integrity["score"]),
        "Figure Rendering Score": int(image_integrity["score"]),
        "Renderer Validation": int(image_integrity["score"]),
        "Prompt Leakage Detection": int(prompt_leakage["score"]),
        "Discussion depth": _score_by_ratio(discussion_hits, len(REQUIRED_DISCUSSION_SECTIONS)),
        "References completeness": refs_score,
        "Reference Completeness Check": refs_score,
        "Reference Candidate Count": min(100, int(refs_check.get("real_pubmed_count", refs_check.get("candidate_count", 0))) * 10),
        "Reference Relevance Check": 100 if int(refs_check.get("real_pubmed_count", refs_check.get("candidate_count", 0))) >= 10 and not refs_check.get("forbidden_keywords") else 0,
        "Fake Citation Detection": 100 if not refs_check.get("fake_citation_hits") and int(refs_check.get("unverified_identifier_count", 0)) == 0 else 0,
        "Forbidden Keyword Check": 100 if not refs_check.get("forbidden_keywords") else 0,
    }
    overall = round(sum(scores.values()) / len(scores))

    issues: List[str] = []
    suggestions: List[str] = []
    if section_hits < len(REQUIRED_MANUSCRIPT_SECTIONS):
        missing = [s for s in REQUIRED_MANUSCRIPT_SECTIONS if not _has_section(full_en, s)]
        issues.append("Missing required manuscript sections: " + ", ".join(missing))
        suggestions.append("Regenerate or manually add the missing required sections before final output.")
    if methods_hits < 5 or not method_hits_map.get("statistical analysis"):
        missing = [category for category, found in method_hits_map.items() if not found]
        issues.append("Methods missing general structure categories: " + ", ".join(missing))
        suggestions.append("Complete Methods with source-grounded design, study object, grouping/exposure, procedures, outcomes, and statistical analysis details; mark unknown items as [TO VERIFY].")
    if result_data_hits < 4:
        issues.append("Results contain limited table/figure/statistical anchors.")
        suggestions.append("Add continuous Results narrative grounded in raw tables, figure panels, exact metrics, variance, and P values.")
    if int(figure_complete["score"]) < 90:
        missing = ", ".join(f"Figure {n}" for n in figure_complete.get("missing", [])) or "unmapped figures"
        issues.append(f"Figure Completeness Score is below 90 ({figure_complete['score']}/100); missing image files: {missing}.")
        suggestions.append("Upload each referenced figure image so every Figure legend has a matching Markdown image and embedded PDF asset.")
    if figure_complete.get("caption_without_figure"):
        missing = ", ".join(f"Figure {n}" for n in figure_complete["caption_without_figure"])
        issues.append("Figure captions exist without matching figure files: " + missing)
        suggestions.append("Resolve caption-image mismatches before final output; caption-only figures are penalized automatically.")
    if not image_integrity["passed"]:
        issues.append(
            "Markdown Image Integrity Check failed; missing markdown image tags: "
            + (", ".join(f"Figure {n}" for n in image_integrity.get("missing_markdown", [])) or "path mismatch")
        )
        suggestions.append("Run render_fix pipeline so every present figure keeps a ![Figure X](figures/figureX.ext) markdown tag.")
    if not prompt_leakage["passed"]:
        issues.append("Prompt Leakage Detection failed; manuscript contains prompt/template artifacts.")
        suggestions.append("Automatically rewrite or clean affected sections so final manuscript contains only journal-facing prose.")
    if discussion_hits < len(REQUIRED_DISCUSSION_SECTIONS):
        missing = [s for s in REQUIRED_DISCUSSION_SECTIONS if f"### {s}" not in discussion]
        issues.append("Discussion missing required depth subsections: " + ", ".join(missing))
        suggestions.append("Expand Discussion into main findings, mechanism, literature comparison, clinical relevance, limitations, and conclusion.")
    if refs_score < 80:
        issues.append(f"Reference Completeness Check failed: {refs_check['message']}")
        suggestions.append("References require manual verification or PubMed integration.")
        suggestions.append("Provide selected, verified references; keep DOI/PMID/citation details out of the final manuscript unless verified.")
    if int(refs_check.get("real_pubmed_count", refs_check.get("candidate_count", 0))) < 10:
        issues.append(f"Reference PubMed Count is below 10 ({refs_check.get('real_pubmed_count', 0)} detected).")
        suggestions.append("Retrieve at least 10 topic-matched real PubMed references before marking the manuscript final-ready.")
    if int(refs_check.get("unverified_identifier_count", 0)) > 0:
        issues.append("References contain DOI/PMID-like identifiers; formal identifiers are forbidden before verification.")
        suggestions.append("Keep DOI/PMID identifiers only when they come from verified PubMed retrieval.")
    if refs_check.get("fake_citation_hits"):
        issues.append("Fake Citation Detection failed; citation-like template fields remain in References.")
        suggestions.append("Remove template citation fields and rerun PubMed reference retrieval.")
    if refs_check.get("forbidden_keywords"):
        issues.append("Forbidden Keyword Check failed: " + ", ".join(refs_check.get("forbidden_keywords", [])))
        suggestions.append("Remove off-topic reference search terms unless they appear in the source corpus.")
    if topic_consistency < 90:
        issues.append(f"Topic Consistency is below 90 ({topic_consistency}/100).")
        suggestions.append("Remove off-topic content and keep manuscript terminology aligned with the uploaded corpus.")
    if ai_bad:
        issues.append("Draft still contains generic/meta drafting language.")
        suggestions.append("Rewrite meta-language into manuscript prose or move it to audit files.")
    if int(style["AI Style Score"]) > 35 and not review_like_topic:
        issues.append(f"AI-style score exceeds threshold ({style['AI Style Score']}/100).")
        suggestions.append("Rewrite Results and Discussion with varied sentence openings, trend-based narration, and mechanism-linked reasoning.")
    if scientific_narrative < 75:
        issues.append(f"Scientific Narrative Score is low ({scientific_narrative}/100).")
        suggestions.append("Strengthen interpretation around the outcome domains and mechanisms actually present in the current corpus and verified literature.")
    if literature_reasoning < 70:
        issues.append(f"Literature Reasoning Score is low ({literature_reasoning}/100).")
        suggestions.append("Compare findings with relevant prior studies without inventing references or importing endpoints absent from the source corpus.")
    if to_verify_count:
        suggestions.append("Resolve each [TO VERIFY] marker before journal submission; do not replace markers with guessed details.")

    return {
        "scores": scores,
        "overall": overall,
        "passed": overall >= 80 and topic_consistency >= 90 and style_ok and prompt_leakage["passed"] and refs_score >= 80 and image_integrity["passed"] and int(refs_check.get("real_pubmed_count", refs_check.get("candidate_count", 0))) >= 10 and int(refs_check.get("unverified_identifier_count", 0)) == 0 and not refs_check.get("fake_citation_hits") and not refs_check.get("forbidden_keywords"),
        "issues": issues or ["No automatic reviewer issue exceeded the scoring threshold."],
        "suggestions": suggestions or ["Proceed to author verification, copyediting, and reference formatting."],
        "ai_style_detector": style,
        "figure_completeness": figure_complete,
        "markdown_image_integrity": image_integrity,
        "prompt_leakage": prompt_leakage,
        "reference_completeness": refs_check,
    }


def revision_suggestions_markdown(scorecard: Dict[str, object]) -> str:
    scores = scorecard.get("scores", {})
    lines = [
        "# Revision Suggestions",
        "",
        f"- Reviewer score: {scorecard.get('overall', 0)}/100",
        f"- Gate status: {'PASS' if scorecard.get('passed') else 'REVISION_REQUIRED'}",
        "",
        "## Score Breakdown",
    ]
    for key, value in scores.items():
        lines.append(f"- {key}: {value}/100")
    lines.extend(["", "## Issues"])
    lines.extend(f"- {item}" for item in scorecard.get("issues", []))
    lines.extend(["", "## Revision Suggestions"])
    lines.extend(f"- {item}" for item in scorecard.get("suggestions", []))
    return "\n".join(lines) + "\n"


def _has_only_p_values(results: str) -> bool:
    words = re.findall(r"[A-Za-z][A-Za-z-]+", results)
    p_values = re.findall(r"\bP\s*[<=>]\s*\.?\d+", results, flags=re.I)
    outcome_terms = re.findall(r"\b(outcome|endpoint|score|index|ratio|rate|change|difference|assessment|measurement|response|survival|accuracy|sensitivity|specificity)\b", results, flags=re.I)
    return len(p_values) >= 2 and len(words) < 35 and len(outcome_terms) < 2


def _chinese_english_mixing_score(text: str) -> int:
    text = re.sub(r"!\[[^\]]*\]\([^)]+\)", "", text)
    text = re.split(r"^##\s*(?:References|参考文献)\s*$", text, flags=re.M)[0]
    text = re.split(r"^##\s*(?:References|参考文献)\s*$", text, flags=re.M)[0]
    allowed = {
        "P", "Figure", "Table", "PMID", "DOI", "M1", "M2", "PDGF", "GDF",
        "ECM", "MSCs", "ASCs", "TSPCs", "Acta", "Biomaterialia", "PubMed",
        "I", "III", "NP", "NPs", "mTOR", "PDI", "qRT-PCR", "Advanced",
        "Healthcare", "Materials",
    }
    tokens = re.findall(r"\b[A-Za-z][A-Za-z0-9/-]{2,}\b", text)
    return sum(1 for t in tokens if t not in allowed and not re.match(r"Figure|Table", t))


def run_quality_gate(full_en: str, full_zh: str, references_available: bool, figure_index: object | None = None) -> Tuple[bool, str]:
    failures: List[str] = []
    warnings: List[str] = []
    translational_biomaterial = _is_translational_biomaterial(full_en)
    narrative_review = _is_narrative_review(full_en)

    if translational_biomaterial:
        references = _section_text(full_en, "References")
        refs_check = _reference_completeness(references, references_available)
        image_integrity = _markdown_image_integrity(full_en, figure_index)
        missing_sections = [s for s in TRANSLATIONAL_BIOMATERIAL_REQUIRED_SECTIONS if not _has_section(full_en, s)]
        full_text = f"{full_en}\n{full_zh}".lower()
        mechanism_ok = all(term in full_text for term in ["rapamycin", "pcl-peg", "sustained", "cytotoxicity", "fatty infiltration", "translational"])
        discussion_low = _section_text(full_en, "Discussion").lower()
        generic_biomech_bad = "repair construct design" in discussion_low or "load-sharing" in discussion_low or "hldr" in discussion_low or "ksbr" in discussion_low
        if missing_sections:
            failures.append("Translational biomaterial manuscript is missing required sections: " + ", ".join(missing_sections))
        if not mechanism_ok:
            failures.append("Drug delivery mechanism chain is incomplete.")
        if generic_biomech_bad:
            failures.append("Discussion contains generic rotator cuff biomechanics template language.")
        if refs_check["empty"]:
            failures.append("References section is empty; final output is blocked until a verified list or visible pending-verification notice is present.")
        elif int(refs_check["score"]) < 80:
            warnings.append(f"Reference Completeness Check: {refs_check['message']}")
            warnings.append("References require manual verification or PubMed integration.")
        if int(refs_check.get("real_pubmed_count", refs_check.get("candidate_count", 0))) < 10:
            failures.append(f"Reference PubMed Count is below 10 ({refs_check.get('real_pubmed_count', 0)} detected).")
        if int(refs_check.get("unverified_identifier_count", 0)) > 0:
            failures.append("References contain DOI/PMID-like identifiers; formal identifiers are forbidden before verification.")
        if refs_check.get("fake_citation_hits"):
            failures.append("Fake Citation Detection failed; citation-like template fields remain in References.")
        if refs_check.get("forbidden_keywords"):
            failures.append("Forbidden Keyword Check failed: " + ", ".join(refs_check.get("forbidden_keywords", [])))
        if not image_integrity["passed"]:
            failures.append("Markdown Image Integrity Check failed; figure files may exist without retained markdown image tags.")
        mixing_score = _chinese_english_mixing_score(full_zh)
        if mixing_score > 20:
            failures.append(f"Chinese manuscript contains obvious English mixing (score={mixing_score}).")
        elif mixing_score > 8:
            warnings.append(f"Chinese manuscript has moderate English term mixing (score={mixing_score}).")
        meta_hits = [m for m in META_LANGUAGE if m.lower() in full_en.lower()]
        if meta_hits:
            failures.append("English manuscript contains meta language: " + ", ".join(meta_hits))
        scorecard = reviewer_scorecard(full_en, full_zh, references_available, figure_index)
        if not scorecard["passed"]:
            failures.append(f"Reviewer gate did not pass (score {scorecard['overall']}/100; see reviewer_score.json for failed subchecks).")
        passed = not failures
        lines = [
            "# Quality Gate Report",
            "",
            f"- Status: {'PASS' if passed else 'FAIL'}",
            f"- Manuscript type: Translational Biomaterial",
            f"- Reviewer score: {scorecard['overall']}/100",
            "",
            "## Failures",
        ]
        lines.extend(f"- {item}" for item in (failures or ["None"]))
        lines.extend(["", "## Warnings"])
        lines.extend(f"- {item}" for item in (warnings or ["None"]))
        lines.extend(["", "## Translational Biomaterial Gate"])
        lines.extend([
            "- Original Article structure is allowed only when Methods/Results support formulation, mechanism, delivery, and multilevel repair logic.",
            "- Evaluation focuses on drug mechanism, sustained-release carrier design, local safety, biomaterial reasoning, reference integrity, and translational barriers.",
        ])
        return passed, "\n".join(lines) + "\n"

    if narrative_review:
        references = _section_text(full_en, "References")
        refs_check = _reference_completeness(references, references_available)
        image_integrity = _markdown_image_integrity(full_en, figure_index)
        missing_sections = [s for s in NARRATIVE_REVIEW_REQUIRED_SECTIONS if not _has_section(full_en, s)]
        forbidden_hits = [section for section in ORIGINAL_ARTICLE_FORBIDDEN_SECTIONS if re.search(rf"^###?\s+{re.escape(section)}\s*$", full_en, flags=re.I | re.M)]
        full_text = f"{full_en}\n{full_zh}".lower()
        chain_ok = all(term in full_text for term in ["tendon structure", "inflammation", "macrophage", "fibroblast", "ecm", "biomaterial", "translational"])
        if missing_sections:
            failures.append("Narrative review is missing required sections: " + ", ".join(missing_sections))
        if forbidden_hits:
            failures.append("Narrative review contains Original Article modules: " + ", ".join(forbidden_hits))
        if "provided figure-based evidence" in full_text:
            failures.append("Figure prose remains figure-centered instead of concept-centered.")
        if not chain_ok:
            failures.append("Cross-Figure Synthesis chain is incomplete.")
        if refs_check["empty"]:
            failures.append("References section is empty; final output is blocked until a verified list or visible pending-verification notice is present.")
        elif int(refs_check["score"]) < 80:
            warnings.append(f"Reference Completeness Check: {refs_check['message']}")
            warnings.append("References require manual verification or PubMed integration.")
        if int(refs_check.get("real_pubmed_count", refs_check.get("candidate_count", 0))) < 10:
            failures.append(f"Reference PubMed Count is below 10 ({refs_check.get('real_pubmed_count', 0)} detected).")
        if int(refs_check.get("unverified_identifier_count", 0)) > 0:
            failures.append("References contain DOI/PMID-like identifiers; formal identifiers are forbidden before verification.")
        if refs_check.get("fake_citation_hits"):
            failures.append("Fake Citation Detection failed; citation-like template fields remain in References.")
        if refs_check.get("forbidden_keywords"):
            failures.append("Forbidden Keyword Check failed: " + ", ".join(refs_check.get("forbidden_keywords", [])))
        if not image_integrity["passed"]:
            failures.append("Markdown Image Integrity Check failed; figure files may exist without retained markdown image tags.")
        mixing_score = _chinese_english_mixing_score(full_zh)
        if mixing_score > 20:
            failures.append(f"Chinese manuscript contains obvious English mixing (score={mixing_score}).")
        elif mixing_score > 8:
            warnings.append(f"Chinese manuscript has moderate English term mixing (score={mixing_score}).")
        meta_hits = [m for m in META_LANGUAGE if m.lower() in full_en.lower()]
        if meta_hits:
            failures.append("English manuscript contains meta language: " + ", ".join(meta_hits))
        scorecard = reviewer_scorecard(full_en, full_zh, references_available, figure_index)
        if not scorecard["passed"]:
            failures.append(f"Reviewer gate did not pass (score {scorecard['overall']}/100; see reviewer_score.json for failed subchecks).")
        passed = not failures
        lines = [
            "# Quality Gate Report",
            "",
            f"- Status: {'PASS' if passed else 'FAIL'}",
            f"- Manuscript type: Narrative Review",
            f"- Reviewer score: {scorecard['overall']}/100",
            "",
            "## Failures",
        ]
        lines.extend(f"- {item}" for item in (failures or ["None"]))
        lines.extend(["", "## Warnings"])
        lines.extend(f"- {item}" for item in (warnings or ["None"]))
        lines.extend(["", "## Narrative Review Gate"])
        lines.extend([
            "- Original Article Methods/Results modules are not required for corpus2.",
            "- Evaluation focuses on concept-centered synthesis, cross-figure mechanism linkage, figure/reference integrity, and Acta Biomaterialia-style translational framing.",
        ])
        return passed, "\n".join(lines) + "\n"

    results = _section_text(full_en, "Results")
    review_like_results = len(re.findall(r"\bFigure\s+\d+", results, flags=re.I)) >= 3 and not re.search(r"\bP\s*[<=>]", results, flags=re.I)
    if not results:
        failures.append("English manuscript is missing a Results section.")
    elif _has_only_p_values(results):
        failures.append("Results appear to contain mostly P values without outcome-oriented result sentences.")
    timed_or_assessment = re.findall(r"\bAt\s+(?:\d+\s+weeks?|postoperative assessment).+?\([^)]*P\s*[<=>]", results, flags=re.I)
    narrative_assessment = re.findall(r"\b(?:8 weeks|postoperative|MRI|Watkins|Safranin|CD31|load|stiffness|fibrocartilage|collagen).{0,180}\([^)]*P\s*[<=>]", results, flags=re.I | re.S)
    if not review_like_results and len(timed_or_assessment) < 1 and len(narrative_assessment) < 2:
        failures.append("Results do not contain enough time-point/outcome/P-value sentences.")

    references = _section_text(full_en, "References")
    refs_check = _reference_completeness(references, references_available)
    image_integrity = _markdown_image_integrity(full_en, figure_index)
    if refs_check["empty"]:
        failures.append("References section is empty; final output is blocked until a verified list or visible pending-verification notice is present.")
    elif int(refs_check["score"]) < 80:
        warnings.append(f"Reference Completeness Check: {refs_check['message']}")
        warnings.append("References require manual verification or PubMed integration.")
    if int(refs_check.get("real_pubmed_count", refs_check.get("candidate_count", 0))) < 10:
        failures.append(f"Reference PubMed Count is below 10 ({refs_check.get('real_pubmed_count', 0)} detected).")
    if int(refs_check.get("unverified_identifier_count", 0)) > 0:
        failures.append("References contain DOI/PMID-like identifiers; formal identifiers are forbidden before verification.")
    if refs_check.get("fake_citation_hits"):
        failures.append("Fake Citation Detection failed; citation-like template fields remain in References.")
    if refs_check.get("forbidden_keywords"):
        failures.append("Forbidden Keyword Check failed: " + ", ".join(refs_check.get("forbidden_keywords", [])))
    if not image_integrity["passed"]:
        failures.append("Markdown Image Integrity Check failed; figure files may exist without retained markdown image tags.")

    methods = _section_text(full_en, "Materials and Methods")
    method_hits_map = _method_category_hits(methods)
    missing_methods = [category for category, found in method_hits_map.items() if not found]
    if len(method_hits_map) - len(missing_methods) < 5 or not method_hits_map.get("statistical analysis"):
        failures.append("Methods are missing general structure categories: " + ", ".join(missing_methods))

    mixing_score = _chinese_english_mixing_score(full_zh)
    if mixing_score > 20:
        failures.append(f"Chinese manuscript contains obvious English mixing (score={mixing_score}).")
    elif mixing_score > 8:
        warnings.append(f"Chinese manuscript has moderate English term mixing (score={mixing_score}).")

    meta_hits = [m for m in META_LANGUAGE if m.lower() in full_en.lower()]
    if meta_hits:
        failures.append("English manuscript contains meta language: " + ", ".join(meta_hits))

    scorecard = reviewer_scorecard(full_en, full_zh, references_available, figure_index)
    if not scorecard["passed"]:
        failures.append(f"Reviewer score below 80 ({scorecard['overall']}/100).")
    if scorecard["scores"].get("Topic Consistency", 0) < 90:
        failures.append(f"Topic Consistency below 90 ({scorecard['scores'].get('Topic Consistency', 0)}/100).")

    passed = not failures
    lines = [
        "# Quality Gate Report",
        "",
        f"- Status: {'PASS' if passed else 'STRUCTURED_DRAFT_NOT_SUBMISSION_READY'}",
        "",
        "## Failures",
    ]
    lines.extend(f"- {f}" for f in (failures or ["None"]))
    lines.extend(["", "## Warnings"])
    lines.extend(f"- {w}" for w in (warnings or ["None"]))
    lines.extend([
        "",
        "## Reference Completeness Check",
        f"- Status: {'PASS' if int(refs_check['score']) >= 80 else 'REVISION_REQUIRED'}",
        f"- Score: {refs_check['score']}/100",
        f"- Finding: {refs_check['message']}",
        f"- Reference PubMed Count: {refs_check.get('real_pubmed_count', 0)}",
        f"- Reference Search-Plan Candidate Count: {refs_check.get('candidate_count', 0)}",
        "- References require at least 10 real PubMed records before final-ready status.",
        f"- Fake Citation Detection: {'PASS' if not refs_check.get('fake_citation_hits') and int(refs_check.get('unverified_identifier_count', 0)) == 0 else 'REVISION_REQUIRED'}",
        f"- Forbidden Keyword Check: {'PASS' if not refs_check.get('forbidden_keywords') else 'REVISION_REQUIRED'}",
        "",
        "## Markdown Image Integrity Check",
        f"- Status: {'PASS' if image_integrity['passed'] else 'REVISION_REQUIRED'}",
        f"- Score: {image_integrity['score']}/100",
        f"- Markdown image count: {image_integrity['markdown_image_count']}",
        f"- Missing markdown tags: {', '.join('Figure ' + str(n) for n in image_integrity.get('missing_markdown', [])) or 'None'}",
    ])
    lines.extend([
        "",
        "## Interpretation",
        "- PASS means the draft satisfies the automatic structural checks.",
        "- STRUCTURED_DRAFT_NOT_SUBMISSION_READY means the files are usable for continued writing but require author revision before journal submission.",
    ])
    if quality_scoring_markdown is not None:
        lines.extend(["", quality_scoring_markdown(full_en, full_zh, references_available).strip()])
    if publication_readiness_markdown is not None:
        lines.extend(["", publication_readiness_markdown(full_en, full_zh, references_available).strip()])
    lines.extend(["", "## Reviewer Scorecard", ""])
    for key, value in scorecard["scores"].items():
        lines.append(f"- {key}: {value}/100")
    lines.extend([
        f"- Overall reviewer score: {scorecard['overall']}/100",
        f"- Final output gate: {'PASS' if scorecard['passed'] else 'REVISION_REQUIRED'}",
        "",
        "## Reviewer Issues",
    ])
    lines.extend(f"- {item}" for item in scorecard["issues"])
    lines.extend(["", "## Reviewer Suggestions"])
    lines.extend(f"- {item}" for item in scorecard["suggestions"])
    return passed, "\n".join(lines) + "\n"
