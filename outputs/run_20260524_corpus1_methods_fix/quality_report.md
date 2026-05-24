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
- Reviewer score below 80 (88/100).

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
- Mechanism reasoning: 87/100
- Reproducibility: 56/100
- AI language score: 66/100
- Overall manuscript quality: 70/100

## Quality Interpretation
- Results density rewards direction, time point, metric, P value, and figure/table citation.
- Literature grounding rewards real citation use and study-to-study comparison language.
- Mechanism reasoning rewards an evidence-bounded MRI/vascularity/fibrocartilage/biomechanics chain.
- Reproducibility rewards protocol details and penalizes missing details that must remain in audit.
- AI language score penalizes meta language and generic manuscript phrasing.

## Publication Readiness Score

- SCI Draft Score: 73/100
- AJSM Readiness Score: 76/100
- ARRIVE Compliance: 75/100
- Literature Grounding Score: 40/100
- Quantitative Density Score: 100/100
- AI Language Score: 66/100
- Readiness Label: Structured SCI Draft

- Near Submission-Level Draft requires SCI Draft Score > 80.

## Reviewer Scorecard

- Topic Consistency: 100/100
- Human Writing Score: 49/100
- Scientific Narrative Score: 100/100
- Literature Reasoning Score: 100/100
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
- Overall reviewer score: 88/100
- Final output gate: REVISION_REQUIRED

## Reviewer Issues
- Discussion missing required depth subsections: Main Findings, Mechanism Explanation, Comparison With Previous Studies, Clinical Relevance, Limitations, Conclusion
- Fake Citation Detection failed; citation-like template fields remain in References.
- Draft still contains generic/meta drafting language.
- AI-style score exceeds threshold (51/100).

## Reviewer Suggestions
- Expand Discussion into main findings, mechanism, literature comparison, clinical relevance, limitations, and conclusion.
- Remove template citation fields and rerun PubMed reference retrieval.
- Rewrite meta-language into manuscript prose or move it to audit files.
- Rewrite Results and Discussion with varied sentence openings, trend-based narration, and mechanism-linked reasoning.

## Section Word Count Gate

| Section | Words | Min | Target | Max | Status |
|---|---:|---:|---:|---:|---|
| Abstract | 336 | 300 | 350 | 400 | PASS |
| Introduction | 1107 | 1000 | 1200 | 1500 | PASS |
| Materials and Methods | 1919 | 1800 | 2300 | 2800 | PASS |
| Results | 413 | 1400 | 1900 | 2400 | FAIL: below min |
| Discussion | 2965 | 1800 | 2500 | 3200 | PASS |
| Conclusion | 348 | 150 | 250 | 400 | PASS |
| Total Body Words | 7088 | 7500 | 9500 | 12000 | FAIL |

| Item | Result |
|---|---|
| Article type | biomechanical_study |
| Total body words | 7088 |
| Required range | 7500-12000 |
| References count | 90 |
| References required minimum | 40 |

Failed section word-count checks:
- Results failed: current word count 413, required minimum 1400; rewrite attempted: see section_rewrite_attempts.json when present.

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
| the provided materials | 15 | FAIL |
| not detected in the source caption | 10 | FAIL |

## Introduction Quality Gate

| Item | Result |
|---|---|
| Article type | biomechanical_study |
| Word count | 1107 |
| Required range | 1000-1500 |
| Citation markers | 7 |
| Required citation markers | 6 |
| AI filler count | 0 |
| Source grounding | PASS |
| Has clear gap | PASS |
| Has purpose/aim | PASS |
| Has hypothesis if applicable | PASS |
| Rewrite attempted | yes |
| Protected assets unchanged | PASS |
| Reference support | PASS |
| Supported source terms | CD31, HLDR, KSBR, MRI SNQ, Safranin O, collagen type I, rabbit, rabbit model, rat, rotator cuff tear, tendon-to-bone healing |
| Abbreviation support | HLDR=h loop double row repair, KSBR=suture bridge repair, Safranin O=safranin o fast green |

## Methods Quality Gate

| Item | Result |
|---|---|
| Article type | biomechanical_study |
| Word count | 1919 |
| Required range | 1800-2800 |
| Structure completeness | PASS |
| Source grounding | PASS |
| Unsupported details | PASS |
| Rewrite attempted | yes |
| Protected assets unchanged | PASS |
| Rewrite required | no |
| Hallucinated parameters detected | 0 |
| Statistical analysis present | PASS |
- Methods contains discussion-style phrase(s): better healing

## Methods Subsection Gate
- Status: PASS

## Results Quality Gate

| Item | Result |
|---|---|
| Article type | biomechanical_study |
| Word count | 413 |
| Required range | 1400-2400 |
| Objectivity | PASS |
| Discussion contamination | PASS |
| Hallucinated findings | FAIL |
| Source grounding | FAIL |
| Unsupported outcomes | P < .01; collagen organization |
| Rewrite required | yes |

- Results rewrite required
- Results below required range for biomechanical_study: 413 < 1400
- Results contain unsupported findings/statistics/outcomes: P < .01; collagen organization
- Unsupported Results finding count: 2.

## Results Fact Constraint Gate
- Status: FAIL
- Results below required range for biomechanical_study: 413 < 1400
- Results contain unsupported findings/statistics/outcomes: P < .01; collagen organization

## Discussion Quality Gate

| Item | Result |
|---|---|
| Article type | biomechanical_study |
| Word count | 2965 |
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
- Results below minimum word count: 413 < 1400
- Total body words below minimum: 7088 < 7500
- Placeholder phrase detected: the provided materials (15)
- Placeholder phrase detected: not detected in the source caption (10)
- Results below required range for biomechanical_study: 413 < 1400
- Results contain unsupported findings/statistics/outcomes: P < .01; collagen organization

## Section Word Count Rewrite Attempts

| Section | Status | Rewrite attempted |
|---|---|---|
| introduction | failed | yes |
| materials_and_methods | targeted_expansion | yes |
