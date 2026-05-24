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
- Reviewer score below 80 (83/100).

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
- Literature grounding: 40/100
- Mechanism reasoning: 71/100
- Reproducibility: 60/100
- AI language score: 16/100
- Overall manuscript quality: 57/100

## Quality Interpretation
- Results density rewards direction, time point, metric, P value, and figure/table citation.
- Literature grounding rewards real citation use and study-to-study comparison language.
- Mechanism reasoning rewards an evidence-bounded MRI/vascularity/fibrocartilage/biomechanics chain.
- Reproducibility rewards protocol details and penalizes missing details that must remain in audit.
- AI language score penalizes meta language and generic manuscript phrasing.

## Publication Readiness Score

- SCI Draft Score: 62/100
- AJSM Readiness Score: 68/100
- ARRIVE Compliance: 75/100
- Literature Grounding Score: 40/100
- Quantitative Density Score: 100/100
- AI Language Score: 16/100
- Readiness Label: Structured SCI Draft

- Near Submission-Level Draft requires SCI Draft Score > 80.

## Reviewer Scorecard

- Topic Consistency: 100/100
- Human Writing Score: 9/100
- Scientific Narrative Score: 100/100
- Literature Reasoning Score: 70/100
- IMRaD completeness: 100/100
- AJSM style: 100/100
- AI repetition risk: 28/100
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
- Overall reviewer score: 83/100
- Final output gate: REVISION_REQUIRED

## Reviewer Issues
- Discussion missing required depth subsections: Main Findings, Mechanism Explanation, Comparison With Previous Studies, Clinical Relevance, Limitations, Conclusion
- Fake Citation Detection failed; citation-like template fields remain in References.
- Draft still contains generic/meta drafting language.
- AI-style score exceeds threshold (91/100).

## Reviewer Suggestions
- Expand Discussion into main findings, mechanism, literature comparison, clinical relevance, limitations, and conclusion.
- Remove template citation fields and rerun PubMed reference retrieval.
- Rewrite meta-language into manuscript prose or move it to audit files.
- Rewrite Results and Discussion with varied sentence openings, trend-based narration, and mechanism-linked reasoning.

## Section Word Count Gate

| Section | Words | Min | Target | Max | Status |
|---|---:|---:|---:|---:|---|
| Abstract | 299 | 300 | 350 | 400 | FAIL: below min |
| Introduction | 926 | 1000 | 1200 | 1500 | FAIL: below min |
| Materials and Methods | 1992 | 1800 | 2300 | 2800 | PASS |
| Results | 375 | 1400 | 1900 | 2400 | FAIL: below min |
| Discussion | 2101 | 1800 | 2500 | 3200 | PASS |
| Conclusion | 212 | 150 | 250 | 400 | PASS |
| Total Body Words | 5905 | 7500 | 9500 | 12000 | FAIL |

| Item | Result |
|---|---|
| Article type | biomechanical_study |
| Total body words | 5905 |
| Required range | 7500-12000 |
| References count | 90 |
| References required minimum | 40 |

Failed section word-count checks:
- Abstract failed: current word count 299, required minimum 300; rewrite attempted: see section_rewrite_attempts.json when present.
- Introduction failed: current word count 926, required minimum 1000; rewrite attempted: see section_rewrite_attempts.json when present.
- Results failed: current word count 375, required minimum 1400; rewrite attempted: see section_rewrite_attempts.json when present.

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
| not detected in the source caption | 10 | FAIL |

## Introduction Quality Gate

| Item | Result |
|---|---|
| Article type | biomechanical_study |
| Word count | 926 |
| Required range | 1000-1500 |
| Citation markers | 6 |
| Required citation markers | 6 |
| AI filler count | 0 |
| Source grounding | FAIL |
| Has clear gap | PASS |
| Has purpose/aim | PASS |
| Has hypothesis if applicable | PASS |
| Rewrite attempted | yes |
| Protected assets unchanged | PASS |
| Reference support | FAIL |

- Introduction rewrite required
- Introduction below required range: 926 < 1000
- Introduction contains source-unsupported content: collagen type I, device parameter: matrix composition of the healing enthesis
- Introduction paragraph citation support insufficient: 4/5 substantive paragraph(s) contain citation markers.

## Methods Quality Gate

| Item | Result |
|---|---|
| Article type | biomechanical_study |
| Word count | 1992 |
| Required range | 1800-2800 |
| Structure completeness | PASS |
| Source grounding | FAIL |
| Unsupported details | FAIL |
| Rewrite required | yes |
| Hallucinated parameters detected | 26 |
| Statistical analysis present | PASS |

- Methods rewrite required
- Methods contain unsupported experimental detail(s): 35 mg/kg; 5 mg/kg; 0.01 mg/kg; 150 mg/kg; 50%; 10%; 3%; 22°C; 2°C; 4°C; 2.0 mm; 0.2 mm
- unsupported details detected
- 35 mg/kg (dose_mg_per_kg)
- 5 mg/kg (dose_mg_per_kg)
- 0.01 mg/kg (dose_mg_per_kg)
- 150 mg/kg (dose_mg_per_kg)
- 50% (percentage)
- 10% (percentage)
- 3% (percentage)
- 22°C (temperature_c)
- 2°C (temperature_c)
- 4°C (temperature_c)
- 2.0 mm (millimeter)
- 0.2 mm (millimeter)
- Unsupported experimental detail detected: 26 high-risk item(s).

## Methods Subsection Gate
- Status: PASS

## Results Quality Gate

| Item | Result |
|---|---|
| Article type | biomechanical_study |
| Word count | 375 |
| Required range | 1400-2400 |
| Objectivity | PASS |
| Discussion contamination | PASS |
| Hallucinated findings | FAIL |
| Source grounding | FAIL |
| Unsupported outcomes | P < .01; collagen organization |
| Rewrite required | yes |

- Results rewrite required
- Results below required range for biomechanical_study: 375 < 1400
- Results contain unsupported findings/statistics/outcomes: P < .01; collagen organization
- Unsupported Results finding count: 2.

## Results Fact Constraint Gate
- Status: FAIL
- Results below required range for biomechanical_study: 375 < 1400
- Results contain unsupported findings/statistics/outcomes: P < .01; collagen organization

## Discussion Quality Gate

| Item | Result |
|---|---|
| Article type | biomechanical_study |
| Word count | 2101 |
| Required range | 1800-3200 |
| Results redundancy | PASS |
| AI filler density | PASS |
| Critical analysis | PASS |
| Translational discussion | PASS |
| Limitations discussion | PASS |
| Rewrite required | no |

## Final Output Gate

- FAIL
- FINAL OUTPUT BLOCKED
- Abstract below minimum word count: 299 < 300
- Introduction below minimum word count: 926 < 1000
- Results below minimum word count: 375 < 1400
- Total body words below minimum: 5905 < 7500
- Placeholder phrase detected: not detected in the source caption (10)
- Results below required range for biomechanical_study: 375 < 1400
- Results contain unsupported findings/statistics/outcomes: P < .01; collagen organization
- Introduction below required range: 926 < 1000
- Introduction contains source-unsupported content: collagen type I, device parameter: matrix composition of the healing enthesis
- Introduction paragraph citation support insufficient: 4/5 substantive paragraph(s) contain citation markers.
- Methods contain unsupported experimental detail(s): 35 mg/kg; 5 mg/kg; 0.01 mg/kg; 150 mg/kg; 50%; 10%; 3%; 22°C; 2°C; 4°C; 2.0 mm; 0.2 mm

## Section Word Count Rewrite Attempts

| Section | Status | Rewrite attempted |
|---|---|---|
| introduction | failed | yes |
| introduction | failed | yes |
