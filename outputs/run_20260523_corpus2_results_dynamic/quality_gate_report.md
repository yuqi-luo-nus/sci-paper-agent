## LLM Provider

- LLM provider: deepseek
- Model intro: deepseek-chat
- Model review: deepseek-chat
- Execution mode: real_api
- DEEPSEEK_API_KEY loaded: yes

# Quality Gate Report

- Status: STRUCTURED_DRAFT_NOT_SUBMISSION_READY

## Failures
- Methods are missing general structure categories: study design / experiment design, grouping / intervention / exposure / comparator, procedure / protocol / data collection, statistical analysis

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
- Reproducibility: 0/100
- AI language score: 18/100
- Overall manuscript quality: 33/100

## Quality Interpretation
- Results density rewards direction, time point, metric, P value, and figure/table citation.
- Literature grounding rewards real citation use and study-to-study comparison language.
- Mechanism reasoning rewards an evidence-bounded MRI/vascularity/fibrocartilage/biomechanics chain.
- Reproducibility rewards protocol details and penalizes missing details that must remain in audit.
- AI language score penalizes meta language and generic manuscript phrasing.

## Publication Readiness Score

- SCI Draft Score: 34/100
- AJSM Readiness Score: 36/100
- ARRIVE Compliance: 0/100
- Literature Grounding Score: 0/100
- Quantitative Density Score: 100/100
- AI Language Score: 18/100
- Readiness Label: Structured SCI Draft

- Near Submission-Level Draft requires SCI Draft Score > 80.

## Reviewer Scorecard

- Topic Consistency: 100/100
- Human Writing Score: 100/100
- Scientific Narrative Score: 100/100
- Literature Reasoning Score: 100/100
- IMRaD completeness: 100/100
- AJSM style: 100/100
- AI repetition risk: 82/100
- Methods completeness: 33/100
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
- Overall reviewer score: 92/100
- Final output gate: PASS

## Reviewer Issues
- Methods missing general structure categories: study design / experiment design, grouping / intervention / exposure / comparator, procedure / protocol / data collection, statistical analysis
- Discussion missing required depth subsections: Main Findings, Mechanism Explanation, Comparison With Previous Studies, Clinical Relevance, Limitations, Conclusion
- Draft still contains generic/meta drafting language.

## Reviewer Suggestions
- Complete Methods with source-grounded design, study object, grouping/exposure, procedures, outcomes, and statistical analysis details; mark unknown items as [TO VERIFY].
- Expand Discussion into main findings, mechanism, literature comparison, clinical relevance, limitations, and conclusion.
- Rewrite meta-language into manuscript prose or move it to audit files.

## Section Word Count Gate

| Section | Words | Min | Target | Max | Status |
|---|---:|---:|---:|---:|---|
| Abstract | 1426 | 250 | 300 | 400 | FAIL: above max |
| Introduction | 0 | 1000 | 1200 | 1500 | FAIL: below min |
| Main Text | 0 | 5000 | 7000 | 9000 | FAIL: below min |
| Discussion or Perspective | 0 | 1500 | 2200 | 3000 | FAIL: below min |
| Conclusion | 428 | 200 | 350 | 500 | PASS |
| Total Body Words | 7603 | 8000 | 10000 | 12000 | FAIL |

## Reference Count Gate

| Item | Count | Min | Target | Max | Status |
|---|---:|---:|---:|---:|---|
| References | 12 | 60 | 80 | 120 | FAIL: below minimum |

## Placeholder Phrase Gate

| Phrase | Count | Status |
|---|---:|---|
| None | 0 | PASS |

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
| Article type | narrative_review |
| Word count | 834 |
| Required range | 600-1400 |
| Structure completeness | PASS |
| Source grounding | PASS |
| Unsupported details | PASS |
| Rewrite required | no |
| Hallucinated parameters detected | 0 |
| Statistical analysis present | N/A |

## Methods Subsection Gate
- Status: PASS

## Results Quality Gate

| Item | Result |
|---|---|
| Article type | narrative_review |
| Word count | 1381 |
| Required range | 800-1800 |
| Objectivity | FAIL |
| Discussion contamination | FAIL |
| Hallucinated findings | FAIL |
| Source grounding | FAIL |
| Unsupported outcomes | IL-1; IL-10; statistical significance language |
| Rewrite required | yes |

- Results rewrite required
- Results discussion contamination is too high: 5 discussion-like phrase hits.
- Results contain unsupported findings/statistics/outcomes: IL-1; IL-10; statistical significance language
- Results contain discussion-like phrase(s): suggests that, indicates that
- Unsupported Results finding count: 3.

## Results Fact Constraint Gate
- Status: FAIL
- Results discussion contamination is too high: 5 discussion-like phrase hits.
- Results contain unsupported findings/statistics/outcomes: IL-1; IL-10; statistical significance language

## Final Output Gate

- FAIL
- FINAL OUTPUT BLOCKED
- Abstract above maximum word count: 1426 > 400
- Introduction below minimum word count: 0 < 1000
- Main Text below minimum word count: 0 < 5000
- Discussion or Perspective below minimum word count: 0 < 1500
- References below minimum count: 12 < 60
- Total body words below minimum: 7603 < 8000
- Results discussion contamination is too high: 5 discussion-like phrase hits.
- Results contain unsupported findings/statistics/outcomes: IL-1; IL-10; statistical significance language
- Introduction below required range: 0 < 1000
- Introduction missing a clear, specific study gap.
- Introduction missing a clear study purpose.
- Introduction missing a clear hypothesis.
