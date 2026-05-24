## LLM Provider

- LLM provider: deepseek
- Model intro: deepseek-chat
- Model review: deepseek-chat
- Execution mode: real_api
- DEEPSEEK_API_KEY loaded: yes

# Quality Gate Report

- Status: PASS

## Failures
- None

## Warnings
- None

## Reference Completeness Check
- Status: PASS
- Score: 100/100
- Finding: Verified references are present.
- Reference PubMed Count: 12
- Reference Search-Plan Candidate Count: 0
- References require at least 10 real PubMed records before final-ready status.
- Fake Citation Detection: PASS
- Forbidden Keyword Check: PASS

## Markdown Image Integrity Check
- Status: PASS
- Score: 100/100
- Markdown image count: 5
- Missing markdown tags: None

## Interpretation
- PASS means the draft satisfies the automatic structural checks.
- STRUCTURED_DRAFT_NOT_SUBMISSION_READY means the files are usable for continued writing but require author revision before journal submission.

## Manuscript Quality Scoring

- Results density: 100/100
- Literature grounding: 0/100
- Mechanism reasoning: 47/100
- Reproducibility: 20/100
- AI language score: 0/100
- Overall manuscript quality: 33/100

## Quality Interpretation
- Results density rewards direction, time point, metric, P value, and figure/table citation.
- Literature grounding rewards real citation use and study-to-study comparison language.
- Mechanism reasoning rewards an evidence-bounded MRI/vascularity/fibrocartilage/biomechanics chain.
- Reproducibility rewards protocol details and penalizes missing details that must remain in audit.
- AI language score penalizes meta language and generic manuscript phrasing.

## Publication Readiness Score

- SCI Draft Score: 37/100
- AJSM Readiness Score: 41/100
- ARRIVE Compliance: 25/100
- Literature Grounding Score: 0/100
- Quantitative Density Score: 100/100
- AI Language Score: 0/100
- Readiness Label: Structured SCI Draft

- Near Submission-Level Draft requires SCI Draft Score > 80.

## Reviewer Scorecard

- Topic Consistency: 100/100
- Human Writing Score: 92/100
- Scientific Narrative Score: 100/100
- Literature Reasoning Score: 90/100
- IMRaD completeness: 100/100
- AJSM style: 100/100
- AI repetition risk: 0/100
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
- Fake Citation Detection: 100/100
- Forbidden Keyword Check: 100/100
- Overall reviewer score: 91/100
- Final output gate: PASS

## Reviewer Issues
- Discussion missing required depth subsections: Main Findings, Mechanism Explanation, Comparison With Previous Studies, Clinical Relevance, Limitations, Conclusion
- Draft still contains generic/meta drafting language.

## Reviewer Suggestions
- Expand Discussion into main findings, mechanism, literature comparison, clinical relevance, limitations, and conclusion.
- Rewrite meta-language into manuscript prose or move it to audit files.

## Section Word Count Gate

| Section | Words | Min | Target | Max | Status |
|---|---:|---:|---:|---:|---|
| Abstract | 1700 | 250 | 300 | 400 | FAIL: above max |
| Introduction | 0 | 1000 | 1200 | 1500 | FAIL: below min |
| Main Text | 0 | 5000 | 7000 | 9000 | FAIL: below min |
| Discussion or Perspective | 0 | 1500 | 2200 | 3000 | FAIL: below min |
| Conclusion | 662 | 200 | 350 | 500 | FAIL: above max |
| Total Body Words | 8305 | 8000 | 10000 | 12000 | PASS |

## Reference Count Gate

| Item | Count | Min | Target | Max | Status |
|---|---:|---:|---:|---:|---|
| References | 12 | 60 | 80 | 120 | FAIL: below minimum |

## Placeholder Phrase Gate

| Phrase | Count | Status |
|---|---:|---|
| where applicable | 1 | FAIL |

## Introduction Quality Gate

| Item | Result |
|---|---|
| Word count | 0 |
| Required range | 1000-1500 |
| AI filler count | 0 |
| Has clear gap | FAIL |
| Has purpose | FAIL |
| Has hypothesis | FAIL |
| Reference support | WARNING |
| Unsupported content | PASS |

- Introduction rewrite required
- Introduction below required range: 0 < 1000
- Introduction missing a clear, specific study gap.
- Introduction missing a clear study purpose.
- Introduction missing a clear hypothesis.
- Introduction references insufficient: fewer than 4 real references were available.

## Methods Quality Gate

| Item | Result |
|---|---|
| Word count | 1554 |
| Required range | 1800-2800 |
| Structure completeness | PASS |
| Unsupported details | WARNING |
| Hallucinated parameters detected | 2 |
| Statistical analysis present | PASS |
| Source grounding | FAIL |

- Methods rewrite required
- Methods below required range: 1554 < 1800
- Methods contain unsupported experimental detail(s): version for publication and agreed to be accoun; version
- unsupported details detected
- version for publication and agreed to be accoun (version_or_catalog)
- version (high_risk_term)
- Unsupported experimental detail detected: 2 high-risk item(s).

## Methods Subsection Gate
- Status: PASS

## Results Fact Constraint Gate
- Status: PASS

## Final Output Gate

- FAIL
- FINAL OUTPUT BLOCKED
- Abstract above maximum word count: 1700 > 400
- Introduction below minimum word count: 0 < 1000
- Main Text below minimum word count: 0 < 5000
- Discussion or Perspective below minimum word count: 0 < 1500
- Conclusion above maximum word count: 662 > 500
- References below minimum count: 12 < 60
- Placeholder phrase detected: where applicable (1)
- Introduction below required range: 0 < 1000
- Introduction missing a clear, specific study gap.
- Introduction missing a clear study purpose.
- Introduction missing a clear hypothesis.
- Methods below required range: 1554 < 1800
- Methods contain unsupported experimental detail(s): version for publication and agreed to be accoun; version
