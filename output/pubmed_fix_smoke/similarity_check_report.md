# SCI Originality & Similarity Check Report

Disclaimer:
This report is a local originality and similarity risk screen. It does not prove plagiarism or academic misconduct. Formal checks should still be performed with iThenticate, Turnitin, or Crossref Similarity Check when required.

## Summary

- Manuscript source: `session manuscript`
- Checked paragraphs: 1
- High-risk paragraphs: 0
- Moderate-risk paragraphs: 0
- PubMed status: Failed
- Embedding status: Failed
- External similarity mode: Local-only estimate
- Report mode: Local-only estimate
- Embedding mode: local-token-cosine
- Uploaded similarity-report entries parsed: 0

## Section-level Risk Summary

| Section | Paragraphs | Average risk | High | Moderate |
|---|---:|---:|---:|---:|
| Front matter | 1 | 0.0 | 0 | 0 |

## High-risk Paragraphs

- No high-risk paragraph was detected.

## Moderate-risk Paragraphs

- No moderate-risk paragraph was detected.

## Low-risk Summary

- Low-risk paragraphs: 1

## PubMed Retrieval Debug Summary

- Paragraph 1 (Front matter): status=Failed, PMID count=0, queries=rotator cuff cuff repair tendon-to-bone healing rat model tendon-to-bone healing rotator cuff repair fibrocartilage regeneration biomechanical; rotator cuff cuff repair tendon-to-bone healing rat model tendon-to-bone healing; rotator cuff cuff repair tendon-to-bone healing rat model, fallback=PubMed request failed after retries: <urlopen error [Errno 2] No such file or directory>

## PubMed Retrieval Notes

- Paragraph 1: PubMed request failed after retries: <urlopen error [Errno 2] No such file or directory>

## Method

- Manuscript text is split by section and paragraph; References, Tables, Figure legends, and Supplementary material are excluded.
- Local lexical/internal risk includes n-gram overlap, long paragraph signals, repeated wording, and optional uploaded similarity-report traces.
- External literature similarity uses PubMed / NCBI E-utilities to retrieve real title/abstract records with PMID and DOI when available.
- Paragraphs and PubMed title+abstract candidates are compared with sentence-transformers when available; otherwise a transparent local token-cosine fallback is used.
- AI-style writing risk detects generic academic phrasing, unusually even sentence lengths, and template-like Background-Gap-Importance-Purpose logic.
- Common academic phrase filtering lowers risk for normal medical consensus expressions unless high external similarity and ordered concept continuity are also present.
- Final score = 0.25 * internal repetition + 0.50 * external literature similarity + 0.15 * sentence order + 0.10 * AI-style risk. If PubMed is unavailable, the score is marked as a local-only estimate.
