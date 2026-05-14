"""Retrieve and validate real PubMed references for the rotator cuff manuscript.

The module uses NCBI E-utilities only. It never scrapes PubMed pages and never
returns citation-like placeholders as verified references.
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass, asdict
from typing import Iterable


EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
NCBI_TOOL = "sci5_reference_retriever"

REFERENCE_TERMS = [
    "rotator cuff repair",
    "tendon-to-bone healing",
    "knotless repair",
    "suture bridge repair",
    "double-row repair",
    "rabbit rotator cuff model",
    "supraspinatus tendon repair",
    "biomechanical testing",
    "fibrocartilage regeneration",
    "CD31 vascularity",
    "MRI SNQ",
]

REQUIRED_RELEVANCE_TERMS = (
    "rotator cuff",
    "supraspinatus",
    "tendon-to-bone",
    "tendon to bone",
    "tendon bone",
    "repair",
)

SUPPORTING_RELEVANCE_TERMS = (
    "biomechanical",
    "biomechanics",
    "load to failure",
    "stiffness",
    "rabbit",
    "animal model",
    "suture bridge",
    "double-row",
    "double row",
    "knotless",
    "fibrocartilage",
    "vascularity",
    "cd31",
    "signal-to-noise",
    "snq",
    "mri",
    "healing",
)

OFF_TOPIC_TERMS = (
    "rapamycin",
    "stem cell",
    "stem-cell",
    "exosome",
    "extracellular vesicle",
    "nanoparticle",
    "nanoparticles",
    "drug delivery",
    "pcl-peg",
    "fatty infiltration",
    "hedgehog",
    "estrogen",
    "testosterone",
    "hormone",
    "parathyroid",
    "chiral",
    "silicate",
    "film",
    "films",
)


@dataclass
class PubMedReference:
    authors: str
    title: str
    journal: str
    year: str
    pmid: str
    relevance_score: int = 0


def _allowed_off_topic_terms(corpus_text: str) -> set[str]:
    lower = (corpus_text or "").lower()
    allowed = {term for term in OFF_TOPIC_TERMS if term in lower}
    if any(marker in lower for marker in ("rapamycin", "rapa/pcl", "pcl-peg", "fatty infiltration")) or "雷帕霉素" in corpus_text or "脂肪浸润" in corpus_text:
        allowed.update({"rapamycin", "nanoparticle", "nanoparticles", "drug delivery", "pcl-peg", "fatty infiltration"})
    if "stem cell" in lower or "干细胞" in corpus_text:
        allowed.update({"stem cell", "stem-cell"})
    if any(marker in lower for marker in ("biomaterial", "scaffold", "macrophage", "tendon repair", "肌腱修复", "生物材料")):
        allowed.update({"stem cell", "stem-cell", "nanoparticle", "nanoparticles", "drug delivery"})
    return allowed


def build_pubmed_queries(corpus_text: str = "") -> list[str]:
    """Build PubMed E-utilities queries from the current manuscript topic."""
    lower = (corpus_text or "").lower()
    rapamycin_nanoparticle_topic = (
        any(marker in lower for marker in ("rapamycin", "rapa/pcl", "pcl-peg", "fatty infiltration"))
        or "雷帕霉素" in corpus_text
        or "脂肪浸润" in corpus_text
    )
    if rapamycin_nanoparticle_topic:
        return [
            '("rotator cuff"[Title/Abstract]) AND ("fatty infiltration"[Title/Abstract]) AND (rapamycin[Title/Abstract] OR mTOR[Title/Abstract])',
            '(rapamycin[Title/Abstract]) AND (nanoparticle[Title/Abstract] OR nanoparticles[Title/Abstract] OR delivery[Title/Abstract]) AND tendon[Title/Abstract]',
            '("rotator cuff tear"[Title/Abstract]) AND ("fatty infiltration"[Title/Abstract] OR "muscle atrophy"[Title/Abstract])',
            '("rotator cuff"[Title/Abstract]) AND (PCL[Title/Abstract] OR PEG[Title/Abstract] OR polycaprolactone[Title/Abstract])',
            '("tendon-to-bone"[Title/Abstract] OR "tendon to bone"[Title/Abstract]) AND (rapamycin[Title/Abstract] OR nanoparticle[Title/Abstract])',
            '("rotator cuff"[Title/Abstract]) AND (MRI[Title/Abstract] OR "signal-to-noise quotient"[Title/Abstract] OR SNQ[Title/Abstract])',
            '("rotator cuff"[Title/Abstract]) AND (biomechanical[Title/Abstract] OR stiffness[Title/Abstract] OR "maximum load"[Title/Abstract])',
            '(adipogenesis[Title/Abstract] OR PPAR[Title/Abstract] OR "C/EBP"[Title/Abstract]) AND (rapamycin[Title/Abstract] OR mTOR[Title/Abstract])',
            '(supraspinatus[Title/Abstract]) AND ("fatty infiltration"[Title/Abstract] OR atrophy[Title/Abstract])',
            '(rapamycin[Title/Abstract]) AND ("controlled release"[Title/Abstract] OR sustained-release[Title/Abstract]) AND nanoparticle[Title/Abstract]',
        ]
    tendon_biomaterial_review = (
        "biomaterial" in lower
        or "scaffold" in lower
        or "macrophage" in lower
        or "nanoparticle" in lower
        or "growth factor" in lower
        or "tendon repair" in lower
        or "肌腱修复" in corpus_text
        or "巨噬细胞" in corpus_text
        or "生物材料" in corpus_text
    ) and not ("hldr" in lower or "ksbr" in lower)
    if tendon_biomaterial_review:
        return [
            '(tendon[Title/Abstract]) AND (repair[Title/Abstract] OR healing[Title/Abstract]) AND (biomaterial[Title/Abstract] OR scaffold[Title/Abstract])',
            '(tendon[Title/Abstract]) AND (macrophage[Title/Abstract] OR immunomodulation[Title/Abstract]) AND (healing[Title/Abstract] OR regeneration[Title/Abstract])',
            '(tendon[Title/Abstract]) AND (scaffold[Title/Abstract]) AND (tenogenic[Title/Abstract] OR tenogenesis[Title/Abstract] OR collagen[Title/Abstract])',
            '(tendon[Title/Abstract]) AND ("growth factor"[Title/Abstract] OR PDGF[Title/Abstract] OR GDF-5[Title/Abstract]) AND repair[Title/Abstract]',
            '(tendon[Title/Abstract]) AND (nanoparticle[Title/Abstract] OR microparticle[Title/Abstract] OR delivery[Title/Abstract]) AND repair[Title/Abstract]',
            '(tendon[Title/Abstract]) AND ("mesenchymal stem cell"[Title/Abstract] OR tenocyte[Title/Abstract] OR fibroblast[Title/Abstract]) AND regeneration[Title/Abstract]',
            '(tendon[Title/Abstract]) AND ("extracellular matrix"[Title/Abstract] OR ECM[Title/Abstract]) AND scaffold[Title/Abstract]',
            '(tendon[Title/Abstract]) AND (inflammation[Title/Abstract]) AND (regeneration[Title/Abstract] OR healing[Title/Abstract])',
            '(tendon[Title/Abstract]) AND (mechanical[Title/Abstract] OR biomechanical[Title/Abstract]) AND scaffold[Title/Abstract]',
            '(tendon[Title/Abstract]) AND (biomaterial[Title/Abstract]) AND ("Acta biomaterialia"[Journal])',
        ]
    return [
        '("rotator cuff repair"[Title/Abstract]) AND ("tendon-to-bone"[Title/Abstract] OR "tendon to bone"[Title/Abstract])',
        '("rotator cuff repair"[Title/Abstract]) AND (biomechanical[Title/Abstract] OR biomechanics[Title/Abstract] OR "load to failure"[Title/Abstract])',
        '("suture bridge"[Title/Abstract]) AND ("rotator cuff repair"[Title/Abstract] OR supraspinatus[Title/Abstract])',
        '("double-row"[Title/Abstract] OR "double row"[Title/Abstract]) AND ("rotator cuff repair"[Title/Abstract])',
        '(knotless[Title/Abstract]) AND ("rotator cuff repair"[Title/Abstract] OR supraspinatus[Title/Abstract])',
        '(rabbit[Title/Abstract]) AND ("rotator cuff"[Title/Abstract] OR supraspinatus[Title/Abstract]) AND repair[Title/Abstract]',
        '("supraspinatus tendon"[Title/Abstract]) AND (repair[Title/Abstract] OR healing[Title/Abstract])',
        '(fibrocartilage[Title/Abstract]) AND ("rotator cuff"[Title/Abstract] OR "tendon-to-bone"[Title/Abstract])',
        '(CD31[Title/Abstract] OR vascularity[Title/Abstract]) AND ("rotator cuff"[Title/Abstract] OR "tendon-to-bone"[Title/Abstract])',
        '(MRI[Title/Abstract] OR "signal-to-noise quotient"[Title/Abstract] OR SNQ[Title/Abstract]) AND ("rotator cuff repair"[Title/Abstract])',
    ]


def _request_payload(params: dict[str, str]) -> dict[str, str]:
    payload = dict(params)
    payload["tool"] = NCBI_TOOL
    api_key = os.environ.get("NCBI_API_KEY", "").strip()
    email = os.environ.get("NCBI_EMAIL", "").strip()
    if api_key:
        payload["api_key"] = api_key
    if email:
        payload["email"] = email
    return payload


def fetch(url: str, params: dict[str, str], timeout: int = 25, retries: int = 3) -> bytes:
    query = urllib.parse.urlencode(_request_payload(params))
    request = urllib.request.Request(
        f"{url}?{query}",
        headers={"User-Agent": f"{NCBI_TOOL}/1.0 (E-utilities; manuscript references)"},
    )
    last_error: Exception | None = None
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return response.read()
        except Exception as exc:  # pragma: no cover - network dependent
            last_error = exc
            if attempt == retries - 1:
                break
            time.sleep(1.0 + attempt)
    raise RuntimeError(f"NCBI E-utilities request failed: {last_error}")


def search_pubmed(query: str, retmax: int = 20) -> list[str]:
    payload = fetch(
        f"{EUTILS}/esearch.fcgi",
        {
            "db": "pubmed",
            "term": query,
            "retmode": "xml",
            "retmax": str(retmax),
            "sort": "relevance",
        },
    )
    root = ET.fromstring(payload)
    return [node.text.strip() for node in root.findall(".//Id") if node.text]


def article_text(article: ET.Element, path: str) -> str:
    node = article.find(path)
    if node is None:
        return ""
    return " ".join("".join(node.itertext()).split())


def authors(article: ET.Element) -> str:
    names: list[str] = []
    for author in article.findall(".//AuthorList/Author"):
        collective = article_text(author, "CollectiveName")
        if collective:
            names.append(collective)
            continue
        last = article_text(author, "LastName")
        initials = article_text(author, "Initials")
        if last:
            names.append(f"{last} {initials}".strip())
    if not names:
        return ""
    if len(names) > 6:
        return ", ".join(names[:6]) + ", et al"
    return ", ".join(names)


def publication_year(article: ET.Element) -> str:
    for path in (
        ".//JournalIssue/PubDate/Year",
        ".//ArticleDate/Year",
        ".//PubMedPubDate[@PubStatus='pubmed']/Year",
    ):
        year = article_text(article, path)
        if year:
            return year[:4]
    medline_date = article_text(article, ".//JournalIssue/PubDate/MedlineDate")
    return medline_date[:4] if medline_date[:4].isdigit() else ""


def fetch_details(pmids: Iterable[str]) -> list[dict[str, str]]:
    ids = [pmid for pmid in pmids if pmid]
    if not ids:
        return []
    payload = fetch(
        f"{EUTILS}/efetch.fcgi",
        {
            "db": "pubmed",
            "id": ",".join(ids),
            "retmode": "xml",
            "rettype": "abstract",
        },
    )
    root = ET.fromstring(payload)
    records: list[dict[str, str]] = []
    for article in root.findall(".//PubmedArticle"):
        pmid = article_text(article, ".//MedlineCitation/PMID") or article_text(article, ".//PMID")
        title = html.unescape(article_text(article, ".//ArticleTitle")).rstrip(".")
        journal = html.unescape(article_text(article, ".//Journal/Title") or article_text(article, ".//Journal/ISOAbbreviation"))
        year = publication_year(article)
        author_text = authors(article)
        abstract = html.unescape(article_text(article, ".//Abstract"))
        records.append(
            {
                "authors": author_text,
                "title": title,
                "journal": journal,
                "year": year,
                "pmid": pmid,
                "abstract": abstract,
            }
        )
    return records


def reference_relevance_filter(
    records: list[dict[str, str]],
    corpus_text: str = "",
) -> tuple[list[PubMedReference], list[dict[str, str]]]:
    """Keep topic-matched references and record rejection reasons."""
    accepted: list[PubMedReference] = []
    rejected: list[dict[str, str]] = []
    allowed_off_topic = _allowed_off_topic_terms(corpus_text)
    lower_corpus = (corpus_text or "").lower()
    rapamycin_nanoparticle_topic = (
        any(marker in lower_corpus for marker in ("rapamycin", "rapa/pcl", "pcl-peg", "fatty infiltration"))
        or "雷帕霉素" in corpus_text
        or "脂肪浸润" in corpus_text
    )
    tendon_biomaterial_review = any(
        marker in lower_corpus
        for marker in ("biomaterial", "scaffold", "macrophage", "tendon repair", "肌腱修复", "生物材料")
    ) and not ("hldr" in lower_corpus or "ksbr" in lower_corpus or rapamycin_nanoparticle_topic)
    for record in records:
        combined = f"{record.get('title', '')} {record.get('abstract', '')} {record.get('journal', '')}".lower()
        missing = [field for field in ("authors", "title", "journal", "year", "pmid") if not record.get(field)]
        if missing:
            rejected.append({"pmid": record.get("pmid", ""), "title": record.get("title", ""), "reason": "missing metadata: " + ", ".join(missing)})
            continue
        off_topic_hits = [term for term in OFF_TOPIC_TERMS if term in combined and term not in allowed_off_topic]
        if off_topic_hits:
            rejected.append({"pmid": record["pmid"], "title": record["title"], "reason": "off-topic keyword: " + ", ".join(off_topic_hits)})
            continue
        if rapamycin_nanoparticle_topic:
            rapa_primary_terms = ("rotator cuff", "tendon", "supraspinatus", "fatty infiltration", "adipogenesis", "rapamycin", "mtor")
            rapa_support_terms = (
                "nanoparticle", "nanoparticles", "delivery", "pcl", "peg", "polycaprolactone",
                "controlled release", "sustained-release", "mri", "signal-to-noise", "snq",
                "biomechanical", "stiffness", "maximum load", "ppar", "c/ebp", "muscle atrophy",
                "tendon-to-bone", "tendon to bone",
            )
            primary_score = sum(1 for term in rapa_primary_terms if term in combined)
            support_score = sum(1 for term in rapa_support_terms if term in combined)
            if primary_score < 1 or support_score < 1:
                rejected.append({"pmid": record["pmid"], "title": record["title"], "reason": "insufficient rapamycin/nanoparticle rotator cuff relevance"})
                continue
        elif tendon_biomaterial_review:
            review_primary_terms = ("tendon", "repair", "healing", "regeneration")
            review_support_terms = (
                "biomaterial", "scaffold", "macrophage", "immunomodulation", "inflammation",
                "tenogenic", "tenogenesis", "collagen", "growth factor", "pdgf", "gdf-5",
                "extracellular matrix", "ecm", "nanoparticle", "microparticle", "delivery",
                "mesenchymal stem cell", "tenocyte", "fibroblast", "mechanical", "biomechanical",
            )
            primary_score = sum(1 for term in review_primary_terms if term in combined)
            support_score = sum(1 for term in review_support_terms if term in combined)
            if primary_score < 2 or support_score < 1:
                rejected.append({"pmid": record["pmid"], "title": record["title"], "reason": "insufficient tendon biomaterial/immunomodulation relevance"})
                continue
        else:
            primary_score = sum(1 for term in REQUIRED_RELEVANCE_TERMS if term in combined)
            support_score = sum(1 for term in SUPPORTING_RELEVANCE_TERMS if term in combined)
            if primary_score < 2 or support_score < 1:
                rejected.append({"pmid": record["pmid"], "title": record["title"], "reason": "insufficient rotator cuff/tendon-to-bone relevance"})
                continue
        accepted.append(
            PubMedReference(
                authors=record["authors"],
                title=record["title"],
                journal=record["journal"],
                year=record["year"],
                pmid=record["pmid"],
                relevance_score=primary_score * 10 + support_score,
            )
        )
    return accepted, rejected


def reference_deduplicator(records: list[PubMedReference]) -> list[PubMedReference]:
    seen_pmids: set[str] = set()
    seen_titles: set[str] = set()
    unique: list[PubMedReference] = []
    for record in sorted(records, key=lambda item: item.relevance_score, reverse=True):
        title_key = re.sub(r"[^a-z0-9]+", " ", record.title.lower()).strip()
        if record.pmid in seen_pmids or title_key in seen_titles:
            continue
        seen_pmids.add(record.pmid)
        seen_titles.add(title_key)
        unique.append(record)
    return unique


def retrieve_pubmed_references(corpus_text: str = "", min_count: int = 10, limit: int = 12) -> dict[str, object]:
    queries = build_pubmed_queries(corpus_text)
    seen: set[str] = set()
    pmids: list[str] = []
    query_counts: list[dict[str, object]] = []
    for query in queries:
        ids = search_pubmed(query, retmax=25)
        query_counts.append({"query": query, "retrieved_count": len(ids)})
        for pmid in ids:
            if pmid not in seen:
                seen.add(pmid)
                pmids.append(pmid)
        time.sleep(0.34 if not os.environ.get("NCBI_API_KEY") else 0.12)
    raw_records = fetch_details(pmids)
    accepted, rejected = reference_relevance_filter(raw_records, corpus_text)
    unique = reference_deduplicator(accepted)
    selected = unique[:limit]
    report = {
        "pubmed_query": " OR ".join(f"({q})" for q in queries),
        "queries": query_counts,
        "retrieved_count": len(pmids),
        "accepted_references": [asdict(item) for item in selected],
        "accepted_count": len(selected),
        "rejected_references": rejected,
        "rejected_count": len(rejected),
        "minimum_required": min_count,
        "passed": len(selected) >= min_count,
    }
    if len(selected) < min_count:
        raise RuntimeError(f"PubMed retrieval returned {len(selected)} accepted references; at least {min_count} are required.")
    return report


def format_references(records: list[dict[str, object]] | list[PubMedReference], limit: int = 12, heading: str | None = None) -> str:
    selected = records[:limit]
    lines: list[str] = []
    if heading:
        lines.extend([heading, ""])
    for index, record in enumerate(selected, 1):
        item = asdict(record) if isinstance(record, PubMedReference) else record
        lines.append(
            f"{index}. {item['authors']}. {item['title']}. "
            f"{item['journal']}. {item['year']}. PMID: {item['pmid']}."
        )
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def reference_validation_report_markdown(report: dict[str, object]) -> str:
    lines = ["# Reference Validation Report", ""]
    lines.append(f"- Status: {'PASS' if report.get('passed') else 'PUBMED_RETRIEVAL_FAILED'}")
    lines.append(f"- Retrieved count: {report.get('retrieved_count', 0)}")
    lines.append(f"- Accepted references: {report.get('accepted_count', 0)}")
    lines.append(f"- Rejected references: {report.get('rejected_count', 0)}")
    lines.extend(["", "## PubMed Query", "", str(report.get("pubmed_query", "")), "", "## Accepted References"])
    for ref in report.get("accepted_references", []):
        item = ref if isinstance(ref, dict) else asdict(ref)
        lines.append(f"- PMID {item.get('pmid')}: {item.get('title')}")
    lines.extend(["", "## Rejected References and Reasons"])
    rejected = report.get("rejected_references", [])
    if not rejected:
        lines.append("- None")
    else:
        for item in rejected:
            if isinstance(item, dict):
                lines.append(f"- PMID {item.get('pmid', '')}: {item.get('reason', '')} ({item.get('title', '')})")
    return "\n".join(lines).rstrip() + "\n"


def failure_report(error: Exception, corpus_text: str = "") -> dict[str, object]:
    return {
        "pubmed_query": " OR ".join(f"({q})" for q in build_pubmed_queries(corpus_text)),
        "queries": [],
        "retrieved_count": 0,
        "accepted_references": [],
        "accepted_count": 0,
        "rejected_references": [{"pmid": "", "title": "", "reason": f"PubMed retrieval failed: {error}"}],
        "rejected_count": 1,
        "minimum_required": 10,
        "passed": False,
        "error": str(error),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Retrieve real PubMed references for the rotator cuff manuscript.")
    parser.add_argument("--json", action="store_true", help="Print the validation report as JSON instead of Markdown references.")
    parser.add_argument("--report", action="store_true", help="Print the validation report as Markdown.")
    args = parser.parse_args(argv)
    try:
        report = retrieve_pubmed_references()
        if args.json:
            sys.stdout.write(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
        elif args.report:
            sys.stdout.write(reference_validation_report_markdown(report))
        else:
            sys.stdout.write(format_references(report["accepted_references"], heading="## References"))
        return 0
    except Exception as exc:
        sys.stderr.write(f"PubMed retrieval failed: {exc}\n")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
