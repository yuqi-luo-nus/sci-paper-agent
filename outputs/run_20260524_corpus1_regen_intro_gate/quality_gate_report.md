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
- Reviewer score below 80 (90/100).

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
- Mechanism reasoning: 79/100
- Reproducibility: 50/100
- AI language score: 61/100
- Overall manuscript quality: 62/100

## Quality Interpretation
- Results density rewards direction, time point, metric, P value, and figure/table citation.
- Literature grounding rewards real citation use and study-to-study comparison language.
- Mechanism reasoning rewards an evidence-bounded MRI/vascularity/fibrocartilage/biomechanics chain.
- Reproducibility rewards protocol details and penalizes missing details that must remain in audit.
- AI language score penalizes meta language and generic manuscript phrasing.

## Publication Readiness Score

- SCI Draft Score: 64/100
- AJSM Readiness Score: 66/100
- ARRIVE Compliance: 62/100
- Literature Grounding Score: 20/100
- Quantitative Density Score: 100/100
- AI Language Score: 61/100
- Readiness Label: Structured SCI Draft

- Near Submission-Level Draft requires SCI Draft Score > 80.

## Reviewer Scorecard

- Topic Consistency: 100/100
- Human Writing Score: 100/100
- Scientific Narrative Score: 100/100
- Literature Reasoning Score: 100/100
- IMRaD completeness: 100/100
- AJSM style: 100/100
- AI repetition risk: 64/100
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
- Overall reviewer score: 90/100
- Final output gate: REVISION_REQUIRED

## Reviewer Issues
- Discussion missing required depth subsections: Main Findings, Mechanism Explanation, Comparison With Previous Studies, Clinical Relevance, Limitations, Conclusion
- Fake Citation Detection failed; citation-like template fields remain in References.
- Draft still contains generic/meta drafting language.

## Reviewer Suggestions
- Expand Discussion into main findings, mechanism, literature comparison, clinical relevance, limitations, and conclusion.
- Remove template citation fields and rerun PubMed reference retrieval.
- Rewrite meta-language into manuscript prose or move it to audit files.

## Introduction Rewrite Protection

- FAIL
- Introduction rewrite attempted to modify protected assets.
- Methods/Results/Discussion/Conclusion/Figure Legends changed

## Section Word Count Gate

| Section | Words | Min | Target | Max | Status |
|---|---:|---:|---:|---:|---|
| Abstract | 335 | 300 | 350 | 400 | PASS |
| Introduction | 819 | 1000 | 1200 | 1500 | FAIL: below min |
| Materials and Methods | 1734 | 1800 | 2300 | 2800 | FAIL: below min |
| Results | 241 | 1400 | 1900 | 2400 | FAIL: below min |
| Discussion | 1212 | 1800 | 2500 | 3200 | FAIL: below min |
| Conclusion | 190 | 150 | 250 | 400 | PASS |
| Total Body Words | 4531 | 7500 | 9500 | 12000 | FAIL |

| Item | Result |
|---|---|
| Article type | biomechanical_study |
| Total body words | 4531 |
| Required range | 7500-12000 |
| References count | 90 |
| References required minimum | 40 |

Failed section word-count checks:
- Introduction failed: current word count 819, required minimum 1000; rewrite attempted: see section_rewrite_attempts.json when present.
- Materials and Methods failed: current word count 1734, required minimum 1800; rewrite attempted: see section_rewrite_attempts.json when present.
- Results failed: current word count 241, required minimum 1400; rewrite attempted: see section_rewrite_attempts.json when present.
- Discussion failed: current word count 1212, required minimum 1800; rewrite attempted: see section_rewrite_attempts.json when present.

## Reference Count Gate

| Item | Count | Min | Target | Max | Status |
|---|---:|---:|---:|---:|---|
| References | 90 | 40 | 55 | 100 | PASS |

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
| Cache used | yes |
| PubMed retrieval count | 0 |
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
| the provided materials | 4 | FAIL |
| not detected in the source caption | 10 | FAIL |

## Introduction Quality Gate

| Item | Result |
|---|---|
| Article type | biomechanical_study |
| Word count | 819 |
| Required range | 1000-1500 |
| Citation markers | 0 |
| Required citation markers | 6 |
| AI filler count | 0 |
| Source grounding | FAIL |
| Has clear gap | PASS |
| Has purpose/aim | PASS |
| Has hypothesis if applicable | PASS |
| Rewrite attempted | yes |
| Protected assets unchanged | FAIL |
| Reference support | FAIL |

- Introduction rewrite required
- Introduction below required range: 819 < 1000
- Introduction contains source-unsupported content: percentage: 20%, percentage: 40%, device parameter: matrix deposition
- Introduction citation support insufficient: 0 citation marker(s) < 6 expected.

## Methods Quality Gate

| Item | Result |
|---|---|
| Article type | biomechanical_study |
| Word count | 1734 |
| Required range | 1800-2800 |
| Structure completeness | PASS |
| Source grounding | FAIL |
| Unsupported details | FAIL |
| Rewrite required | yes |
| Hallucinated parameters detected | 5 |
| Statistical analysis present | PASS |

- Methods rewrite required
- Methods below required range for biomechanical_study: 1734 < 1800
- Methods contain unsupported experimental detail(s): 10%; 5 μm; μm; matrix size; dilution
- unsupported details detected
- 10% (percentage)
- 5 μm (micrometer)
- μm (high_risk_term)
- matrix size (high_risk_term)
- dilution (high_risk_term)
- Unsupported experimental detail detected: 5 high-risk item(s).
- Methods contains discussion-style phrase(s): better healing

## Methods Subsection Gate
- Status: PASS

## Results Quality Gate

| Item | Result |
|---|---|
| Article type | biomechanical_study |
| Word count | 241 |
| Required range | 1400-2400 |
| Objectivity | PASS |
| Discussion contamination | PASS |
| Hallucinated findings | FAIL |
| Source grounding | FAIL |
| Unsupported outcomes | P < .01; collagen organization; biomechanical testing |
| Rewrite required | yes |

- Results rewrite required
- Results below required range for biomechanical_study: 241 < 1400
- Results contain unsupported findings/statistics/outcomes: P < .01; collagen organization; biomechanical testing
- Unsupported Results finding count: 3.

## Results Fact Constraint Gate
- Status: FAIL
- Results below required range for biomechanical_study: 241 < 1400
- Results contain unsupported findings/statistics/outcomes: P < .01; collagen organization; biomechanical testing

## Discussion Quality Gate

| Item | Result |
|---|---|
| Article type | biomechanical_study |
| Word count | 1212 |
| Required range | 1800-3200 |
| Results redundancy | PASS |
| AI filler density | PASS |
| Critical analysis | PASS |
| Translational discussion | PASS |
| Limitations discussion | PASS |
| Rewrite required | yes |

- Discussion rewrite required
- Discussion below required range for biomechanical_study: 1212 < 1800

## Final Output Gate

- FAIL
- FINAL OUTPUT BLOCKED
- Introduction below minimum word count: 819 < 1000
- Materials and Methods below minimum word count: 1734 < 1800
- Results below minimum word count: 241 < 1400
- Discussion below minimum word count: 1212 < 1800
- Total body words below minimum: 4531 < 7500
- Placeholder phrase detected: the provided materials (4)
- Placeholder phrase detected: not detected in the source caption (10)
- Results below required range for biomechanical_study: 241 < 1400
- Results contain unsupported findings/statistics/outcomes: P < .01; collagen organization; biomechanical testing
- Discussion below required range for biomechanical_study: 1212 < 1800
- Introduction below required range: 819 < 1000
- Introduction contains source-unsupported content: percentage: 20%, percentage: 40%, device parameter: matrix deposition
- Introduction citation support insufficient: 0 citation marker(s) < 6 expected.
- Methods below required range for biomechanical_study: 1734 < 1800
- Methods contain unsupported experimental detail(s): 10%; 5 μm; μm; matrix size; dilution

## Section Word Count Rewrite Attempts

| Section | Status | Rewrite attempted |
|---|---|---|
| introduction | failed | yes |
| introduction | failed | yes |
| protected_assets | failed | no |
