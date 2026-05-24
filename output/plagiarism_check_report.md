# SCI Originality & Similarity Check Report

Disclaimer:
This report is a local originality and similarity risk screen. It does not prove plagiarism or academic misconduct. Formal checks should still be performed with iThenticate, Turnitin, or Crossref Similarity Check when required.

## Summary

- Manuscript source: `full_paper_en.md`
- Checked paragraphs: 10
- High-risk paragraphs: 0
- Moderate-risk paragraphs: 0
- PubMed preflight: Failed
- PubMed status: Failed
- PubMed ESearch: Skipped
- PubMed EFetch: Skipped
- Embedding status: Skipped
- External similarity mode: Local-only
- Report mode: Local-only
- Embedding mode: local-token-cosine
- Uploaded similarity-report entries parsed: 0

## Section-level Risk Summary

| Section | Paragraphs | Average risk | High | Moderate |
|---|---:|---:|---:|---:|
| Structured Abstract | 1 | 28.0 | 0 | 0 |
| Introduction | 1 | 38.0 | 0 | 0 |
| Mri Assessment | 1 | 0.0 | 0 | 0 |
| Outcome Measures | 1 | 11.0 | 0 | 0 |
| Main Findings | 1 | 11.0 | 0 | 0 |
| Mechanism Explanation | 1 | 0.0 | 0 | 0 |
| Comparison With Previous Studies | 1 | 20.0 | 0 | 0 |
| Clinical Relevance | 1 | 0.0 | 0 | 0 |
| Limitations | 1 | 3.0 | 0 | 0 |
| Conclusion | 1 | 11.0 | 0 | 0 |

## High-risk Paragraphs

- No high-risk paragraph was detected.

## Moderate-risk Paragraphs

- No moderate-risk paragraph was detected.

## Low-risk Summary

- Low-risk paragraphs: 10

## PubMed Retrieval Notes

- Preflight failed: esearch_request: HTTPSConnectionPool(host='eutils.ncbi.nlm.nih.gov', port=443): Max retries exceeded with url: /entrez/eutils/esearch.fcgi?db=pubmed&term=rotator+cuff+repair+tendon+healing&retmode=json&retmax=10 (Caused by NewConnectionError("HTTPSConnection(host='eutils.ncbi.nlm.nih.gov', port=443): Failed to establish a new connection: [WinError 10013] 以一种访问权限不允许的方式做了一个访问套接字的尝试。"))

## Method

- Manuscript text is split by section and paragraph; References, Tables, Figure legends, and Supplementary material are excluded.
- Local lexical/internal risk includes n-gram overlap, long paragraph signals, repeated wording, and optional uploaded similarity-report traces.
- External literature similarity uses PubMed / NCBI E-utilities to retrieve real title/abstract records with PMID and DOI when available.
- Paragraphs and PubMed title+abstract candidates are compared with sentence-transformers when available; otherwise a transparent local token-cosine fallback is used.
- AI-style writing risk detects generic academic phrasing, unusually even sentence lengths, and template-like Background-Gap-Importance-Purpose logic.
- Common academic phrase filtering lowers risk for normal medical consensus expressions unless high external similarity and ordered concept continuity are also present.
- Final score = 0.25 * internal repetition + 0.50 * external literature similarity + 0.15 * sentence order + 0.10 * AI-style risk. If external processing cannot be completed, the score is marked as a local-only estimate.
