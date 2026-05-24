# SCI Originality & Similarity Check Report

Disclaimer:
This report is a local originality and similarity risk screen. It does not prove plagiarism or academic misconduct. Formal checks should still be performed with iThenticate, Turnitin, or Crossref Similarity Check when required.

## Summary

- Manuscript source: `session manuscript`
- Checked paragraphs: 1
- High-risk paragraphs: 0
- Moderate-risk paragraphs: 0
- PubMed preflight: Success
- PubMed status: Success
- PubMed ESearch: Success
- PubMed EFetch: Success
- Embedding status: Skipped
- External similarity mode: PubMed online lexical fallback
- Report mode: PubMed online lexical fallback
- Embedding mode: local-token-cosine
- Uploaded similarity-report entries parsed: 0

## Section-level Risk Summary

| Section | Paragraphs | Average risk | High | Moderate |
|---|---:|---:|---:|---:|
| Front matter | 1 | 26.0 | 0 | 0 |

## High-risk Paragraphs

- No high-risk paragraph was detected.

## Moderate-risk Paragraphs

- No moderate-risk paragraph was detected.

## Low-risk Summary

- Low-risk paragraphs: 1

## PubMed Retrieval Debug Summary

- Paragraph 1 (Front matter): status=Success, PMID count=5, queries=rotator cuff repair tendon-to-bone healing fibrocartilage regeneration biomechanical load failure stiffness rabbit supraspinatus requires commonly; rotator cuff repair tendon-to-bone healing fibrocartilage regeneration biomechanical load; rotator cuff repair tendon-to-bone healing fibrocartilage regeneration, fallback=none

## Method

- Manuscript text is split by section and paragraph; References, Tables, Figure legends, and Supplementary material are excluded.
- Local lexical/internal risk includes n-gram overlap, long paragraph signals, repeated wording, and optional uploaded similarity-report traces.
- External literature similarity uses PubMed / NCBI E-utilities to retrieve real title/abstract records with PMID and DOI when available.
- Paragraphs and PubMed title+abstract candidates are compared with sentence-transformers when available; otherwise a transparent local token-cosine fallback is used.
- AI-style writing risk detects generic academic phrasing, unusually even sentence lengths, and template-like Background-Gap-Importance-Purpose logic.
- Common academic phrase filtering lowers risk for normal medical consensus expressions unless high external similarity and ordered concept continuity are also present.
- Final score = 0.25 * internal repetition + 0.50 * external literature similarity + 0.15 * sentence order + 0.10 * AI-style risk. If external processing cannot be completed, the score is marked as a local-only estimate.
