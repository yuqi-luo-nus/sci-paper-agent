# SCI Originality & Similarity Check Report

Disclaimer:
This report is a local originality and similarity risk screen. It does not prove plagiarism or academic misconduct. Formal checks should still be performed with iThenticate, Turnitin, or Crossref Similarity Check when required.

## Summary

- Manuscript source: `D:\AI_engineer\ai_prompt\sci5 (4)\sci5\outputs\run_20260513_corpus3_post_routing_check_v2\full_paper_en.md`
- Checked paragraphs: 19
- High-risk paragraphs: 0
- Moderate-risk paragraphs: 0
- PubMed preflight: Skipped
- PubMed status: Disabled
- PubMed ESearch: Skipped
- PubMed EFetch: Skipped
- Embedding status: Skipped
- External similarity mode: Local-only
- Report mode: Local-only
- Embedding mode: local-token-cosine
- Top matched literature count: 0
- Average literature similarity: 0%
- Highest literature similarity paragraph: None above threshold
- Uploaded similarity-report entries parsed: 0

## Section-level Risk Summary

| Section | Paragraphs | Average risk | High | Moderate |
|---|---:|---:|---:|---:|
| Structured Abstract | 1 | 22.0 | 0 | 0 |
| Introduction | 1 | 19.0 | 0 | 0 |
| Study Design | 1 | 0.0 | 0 | 0 |
| Preparation And Physicochemical Characterization Of Rapa/Pcl-Peg Nanoparticles | 1 | 0.0 | 0 | 0 |
| In Vitro Anti-Adipogenic Mechanism And Cytotoxicity | 1 | 0.0 | 0 | 0 |
| In Vivo Delayed Rotator Cuff Repair And Local Delivery | 1 | 0.0 | 0 | 0 |
| Multilevel Outcome Assessment | 1 | 0.0 | 0 | 0 |
| Statistical Analysis | 1 | 0.0 | 0 | 0 |
| Nanoparticle Design Supported Sustained Local Rapamycin Delivery | 1 | 0.0 | 0 | 0 |
| Carrier Encapsulation Preserved Anti-Adipogenic Activity While Reducing Cytotoxicity | 1 | 0.0 | 0 | 0 |
| Local Sustained Release Reduced Fatty Infiltration In Vivo | 1 | 0.0 | 0 | 0 |
| Biomaterial Treatment Improved The Regenerative Repair Environment | 1 | 5.0 | 0 | 0 |
| Principal Translational Finding | 1 | 0.0 | 0 | 0 |
| Drug Mechanism: Anti-Adipogenic Modulation Through Sustained Rapamycin Exposure | 1 | 0.0 | 0 | 0 |
| Biomaterial Reasoning: Why Pcl-Peg Nanoparticles Matter | 1 | 0.0 | 0 | 0 |
| Safety And Therapeutic Index | 1 | 0.0 | 0 | 0 |
| Regenerative Logic Across Scales | 1 | 0.0 | 0 | 0 |
| Translational Barriers And Future Directions | 1 | 4.0 | 0 | 0 |
| Conclusion | 1 | 0.0 | 0 | 0 |

## Most Similar Literature

- No matched PubMed literature exceeded the 30% display threshold.

## High-risk Paragraphs

- No high-risk paragraph was detected.

## Moderate-risk Paragraphs

- No moderate-risk paragraph was detected.

## Low-risk Summary

- Low-risk paragraphs: 19

## Method

- Manuscript text is split by section and paragraph; References, Tables, Figure legends, and Supplementary material are excluded.
- Local lexical/internal risk includes n-gram overlap, long paragraph signals, repeated wording, and optional uploaded similarity-report traces.
- External literature similarity uses PubMed / NCBI E-utilities to retrieve real title/abstract records with PMID and DOI when available.
- Paragraphs and PubMed title+abstract candidates are compared with sentence-transformers when available; otherwise a transparent local token-cosine fallback is used.
- AI-style writing risk detects generic academic phrasing, unusually even sentence lengths, and template-like Background-Gap-Importance-Purpose logic.
- Common academic phrase filtering lowers risk for normal medical consensus expressions unless high external similarity and ordered concept continuity are also present.
- Final score = 0.25 * internal repetition + 0.50 * external literature similarity + 0.15 * sentence order + 0.10 * AI-style risk. If external processing cannot be completed, the score is marked as a local-only estimate.
