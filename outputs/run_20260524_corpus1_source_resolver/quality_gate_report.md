## LLM Provider

- LLM provider: deepseek
- Model intro: deepseek-chat
- Model review: deepseek-chat
- Execution mode: real_api
- DEEPSEEK_API_KEY loaded: yes

# Quality Gate Report

- Status: STRUCTURED_DRAFT_NOT_SUBMISSION_READY

## Failures
- Fake Citation Detection failed; citation-like template fields remain in References.
- Reviewer score below 80 (84/100).

## Warnings
- Chinese manuscript has moderate English term mixing (score=15).

## Reference Completeness Check
- Status: PASS
- Score: 100/100
- Finding: Verified references are present.
- Reference PubMed Count: 90
- Reference Search-Plan Candidate Count: 0
- References require at least 10 real PubMed records before final-ready status.
- Fake Citation Detection: REVISION_REQUIRED
- Forbidden Keyword Check: PASS

## Markdown Image Integrity Check
- Status: PASS
- Score: 100/100
- Markdown image count: 8
- Missing markdown tags: None

## Interpretation
- PASS means the draft satisfies the automatic structural checks.
- STRUCTURED_DRAFT_NOT_SUBMISSION_READY means the files are usable for continued writing but require author revision before journal submission.

## Manuscript Quality Scoring

- Results density: 100/100
- Literature grounding: 20/100
- Mechanism reasoning: 87/100
- Reproducibility: 60/100
- AI language score: 77/100
- Overall manuscript quality: 69/100

## Quality Interpretation
- Results density rewards direction, time point, metric, P value, and figure/table citation.
- Literature grounding rewards real citation use and study-to-study comparison language.
- Mechanism reasoning rewards an evidence-bounded MRI/vascularity/fibrocartilage/biomechanics chain.
- Reproducibility rewards protocol details and penalizes missing details that must remain in audit.
- AI language score penalizes meta language and generic manuscript phrasing.

## Publication Readiness Score

- SCI Draft Score: 71/100
- AJSM Readiness Score: 73/100
- ARRIVE Compliance: 75/100
- Literature Grounding Score: 20/100
- Quantitative Density Score: 100/100
- AI Language Score: 77/100
- Readiness Label: Structured SCI Draft

- Near Submission-Level Draft requires SCI Draft Score > 80.

## Reviewer Scorecard

- Topic Consistency: 100/100
- Human Writing Score: 0/100
- Scientific Narrative Score: 100/100
- Literature Reasoning Score: 60/100
- IMRaD completeness: 100/100
- AJSM style: 100/100
- AI repetition risk: 82/100
- Methods completeness: 100/100
- Results data support: 100/100
- Figure Completeness Score: 100/100
- DOCX Figure Extraction Score: 100/100
- Figure Mapping Validation: 100/100
- Markdown Image Integrity Check: 100/100
- Figure Rendering Score: 100/100
- Renderer Validation: 100/100
- Prompt Leakage Detection: 100/100
- Discussion depth: 0/100
- References completeness: 100/100
- Reference Completeness Check: 100/100
- Reference Candidate Count: 100/100
- Reference Relevance Check: 100/100
- Fake Citation Detection: 0/100
- Forbidden Keyword Check: 100/100
- Overall reviewer score: 84/100
- Final output gate: REVISION_REQUIRED

## Reviewer Issues
- Discussion missing required depth subsections: Main Findings, Mechanism Explanation, Comparison With Previous Studies, Clinical Relevance, Limitations, Conclusion
- Fake Citation Detection failed; citation-like template fields remain in References.
- Draft still contains generic/meta drafting language.
- AI-style score exceeds threshold (100/100).
- Literature Reasoning Score is low (60/100).

## Reviewer Suggestions
- Expand Discussion into main findings, mechanism, literature comparison, clinical relevance, limitations, and conclusion.
- Remove template citation fields and rerun PubMed reference retrieval.
- Rewrite meta-language into manuscript prose or move it to audit files.
- Rewrite Results and Discussion with varied sentence openings, trend-based narration, and mechanism-linked reasoning.
- Compare findings with relevant prior studies without inventing references or importing endpoints absent from the source corpus.

## Section Word Count Gate

| Section | Words | Min | Target | Max | Status |
|---|---:|---:|---:|---:|---|
| Abstract | 359 | 300 | 350 | 400 | PASS |
| Introduction | 858 | 1000 | 1200 | 1500 | FAIL: below min |
| Materials and Methods | 1354 | 1400 | 2000 | 2800 | FAIL: below min |
| Results | 630 | 1000 | 1500 | 2200 | FAIL: below min |
| Discussion | 768 | 1400 | 2000 | 2800 | FAIL: below min |
| Conclusion | 228 | 150 | 250 | 400 | PASS |
| Total Body Words | 4197 | 8000 | 10000 | 12000 | FAIL |

## Reference Count Gate

| Item | Count | Min | Target | Max | Status |
|---|---:|---:|---:|---:|---|
| References | 90 | 40 | 55 | 80 | PASS |

## Reference Quality Gate

| Item | Result |
|---|---|
| Article type | biomechanical_study |
| Reference count | 90 |
| Required minimum | 40 |
| Duplicate rate | 0.0% |
| PMID completeness | 100.0% |
| DOI completeness | 100.0% |
| Fake references detected | 0 |
| Cache used | no |
| PubMed retrieval count | 10 |
| Rewrite required | no |

## Figure Image Gate

| Figure | Image path | Exists | Caption exists | Status |
|---|---|---|---|---|
| Figure 1 | figures/figure1.png | yes | yes | PASS |
| Figure 2 | figures/figure2.png | yes | yes | PASS |
| Figure 3 | figures/figure3.png | yes | yes | PASS |
| Figure 4 | figures/figure4.png | yes | yes | PASS |
| Figure 5 | figures/figure5.png | yes | yes | PASS |
| Figure 6 | figures/figure6.png | yes | yes | PASS |
| Figure 7 | figures/figure7.png | yes | yes | PASS |
| Figure 8 | figures/figure8.png | yes | yes | PASS |

## Placeholder Phrase Gate

| Phrase | Count | Status |
|---|---:|---|
| not detected in the source caption | 5 | FAIL |

## Introduction Quality Gate

| Item | Result |
|---|---|
| Word count | 858 |
| Required range | 1000-1500 |
| AI filler count | 0 |
| Has clear gap | PASS |
| Has purpose | PASS |
| Has hypothesis | PASS |
| Reference support | PASS |
| Unsupported content | FAIL |

- Introduction rewrite required
- Introduction below required range: 858 < 1000
- Introduction contains source-unsupported terms: collagen type I

## Methods Quality Gate

| Item | Result |
|---|---|
| Article type | biomechanical_study |
| Word count | 1354 |
| Required range | 1400-2800 |
| Structure completeness | PASS |
| Source grounding | FAIL |
| Unsupported details | FAIL |
| Rewrite required | yes |
| Hallucinated parameters detected | 4 |
| Statistical analysis present | PASS |

- Methods rewrite required
- Methods below required range for biomechanical_study: 1354 < 1400
- Methods contain unsupported experimental detail(s): 10%; 20°C; °c; μm
- unsupported details detected
- 10% (percentage)
- 20°C (temperature_c)
- °c (high_risk_term)
- μm (high_risk_term)
- Unsupported experimental detail detected: 4 high-risk item(s).

## Methods Subsection Gate
- Status: PASS

## Results Quality Gate

| Item | Result |
|---|---|
| Article type | biomechanical_study |
| Word count | 630 |
| Required range | 1000-2200 |
| Objectivity | PASS |
| Discussion contamination | PASS |
| Hallucinated findings | FAIL |
| Source grounding | FAIL |
| Unsupported outcomes | P < .01; collagen organization |
| Rewrite required | yes |

- Results rewrite required
- Results below required range for biomechanical_study: 630 < 1000
- Results contain unsupported findings/statistics/outcomes: P < .01; collagen organization
- Unsupported Results finding count: 2.

## Results Fact Constraint Gate
- Status: FAIL
- Results below required range for biomechanical_study: 630 < 1000
- Results contain unsupported findings/statistics/outcomes: P < .01; collagen organization

## Discussion Quality Gate

| Item | Result |
|---|---|
| Article type | biomechanical_study |
| Word count | 768 |
| Required range | 1400-2800 |
| Results redundancy | PASS |
| AI filler density | PASS |
| Critical analysis | PASS |
| Translational discussion | FAIL |
| Limitations discussion | PASS |
| Rewrite required | yes |

- Discussion rewrite required
- Discussion below required range for biomechanical_study: 768 < 1400

## Final Output Gate

- FAIL
- FINAL OUTPUT BLOCKED
- Introduction below minimum word count: 858 < 1000
- Materials and Methods below minimum word count: 1354 < 1400
- Results below minimum word count: 630 < 1000
- Discussion below minimum word count: 768 < 1400
- Total body words below minimum: 4197 < 8000
- Placeholder phrase detected: not detected in the source caption (5)
- Results below required range for biomechanical_study: 630 < 1000
- Results contain unsupported findings/statistics/outcomes: P < .01; collagen organization
- Discussion below required range for biomechanical_study: 768 < 1400
- Introduction below required range: 858 < 1000
- Introduction contains source-unsupported terms: collagen type I
- Methods below required range for biomechanical_study: 1354 < 1400
- Methods contain unsupported experimental detail(s): 10%; 20°C; °c; μm
