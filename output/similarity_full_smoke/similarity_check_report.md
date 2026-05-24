# SCI Originality & Similarity Check Report

Disclaimer:
This report is a local originality and similarity risk screen. It does not prove plagiarism or academic misconduct. Formal checks should still be performed with iThenticate, Turnitin, or Crossref Similarity Check when required.

## Summary

- Manuscript source: `outputs\run_20260517_132917_837262\full_paper_en.md`
- Checked paragraphs: 12
- High-risk paragraphs: 0
- Moderate-risk paragraphs: 0
- External PubMed search: Local-only
- Report mode: Local-only estimate
- Embedding mode: local-token-cosine
- Uploaded similarity-report entries parsed: 0

## Section-level Risk Summary

| Section | Paragraphs | Average risk | High | Moderate |
|---|---:|---:|---:|---:|
| Structured Abstract | 1 | 36.0 | 0 | 0 |
| Introduction | 1 | 38.0 | 0 | 0 |
| Study Design | 1 | 20.0 | 0 | 0 |
| Study Population Or Model | 1 | 0.0 | 0 | 0 |
| Surgical Procedure | 1 | 0.0 | 0 | 0 |
| Postoperative Time Points | 1 | 20.0 | 0 | 0 |
| Mri Assessment | 1 | 0.0 | 0 | 0 |
| Biomechanical Testing | 1 | 0.0 | 0 | 0 |
| Histological Staining | 1 | 0.0 | 0 | 0 |
| Immunohistochemistry | 1 | 0.0 | 0 | 0 |
| Outcome Measures | 1 | 20.0 | 0 | 0 |
| Results | 1 | 38.0 | 0 | 0 |

## High-risk Paragraphs

- No high-risk paragraph was detected.

## Moderate-risk Paragraphs

- No moderate-risk paragraph was detected.

## Low-risk Summary

- Low-risk paragraphs: 12

## Method

- Manuscript text is split by section and paragraph; References, Tables, Figure legends, and Supplementary material are excluded.
- Local lexical/internal risk includes n-gram overlap, long paragraph signals, repeated wording, and optional uploaded similarity-report traces.
- External literature similarity uses PubMed / NCBI E-utilities to retrieve real title/abstract records with PMID and DOI when available.
- Paragraphs and PubMed title+abstract candidates are compared with sentence-transformers when available; otherwise a transparent local token-cosine fallback is used.
- AI-style writing risk detects generic academic phrasing, unusually even sentence lengths, and template-like Background-Gap-Importance-Purpose logic.
- Common academic phrase filtering lowers risk for normal medical consensus expressions unless high external similarity and ordered concept continuity are also present.
- Final score = 0.25 * internal repetition + 0.50 * external literature similarity + 0.15 * sentence order + 0.10 * AI-style risk. If PubMed is unavailable, the score is marked as a local-only estimate.
