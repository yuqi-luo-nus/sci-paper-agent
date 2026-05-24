## LLM Provider

- LLM provider: deepseek
- Model intro: deepseek-chat
- Model review: deepseek-chat
- Execution mode: real_api
- DEEPSEEK_API_KEY loaded: yes

# Quality Gate Report

- Status: STRUCTURED_DRAFT_NOT_SUBMISSION_READY

## Failures
- Reviewer score below 80 (91/100).

## Warnings
- Chinese manuscript has moderate English term mixing (score=15).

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
- Markdown image count: 8
- Missing markdown tags: None

## Interpretation
- PASS means the draft satisfies the automatic structural checks.
- STRUCTURED_DRAFT_NOT_SUBMISSION_READY means the files are usable for continued writing but require author revision before journal submission.

## Manuscript Quality Scoring

- Results density: 100/100
- Literature grounding: 0/100
- Mechanism reasoning: 87/100
- Reproducibility: 50/100
- AI language score: 90/100
- Overall manuscript quality: 65/100

## Quality Interpretation
- Results density rewards direction, time point, metric, P value, and figure/table citation.
- Literature grounding rewards real citation use and study-to-study comparison language.
- Mechanism reasoning rewards an evidence-bounded MRI/vascularity/fibrocartilage/biomechanics chain.
- Reproducibility rewards protocol details and penalizes missing details that must remain in audit.
- AI language score penalizes meta language and generic manuscript phrasing.

## Publication Readiness Score

- SCI Draft Score: 66/100
- AJSM Readiness Score: 67/100
- ARRIVE Compliance: 62/100
- Literature Grounding Score: 0/100
- Quantitative Density Score: 100/100
- AI Language Score: 90/100
- Readiness Label: Structured SCI Draft

- Near Submission-Level Draft requires SCI Draft Score > 80.

## Reviewer Scorecard

- Topic Consistency: 100/100
- Human Writing Score: 46/100
- Scientific Narrative Score: 100/100
- Literature Reasoning Score: 70/100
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
- Fake Citation Detection: 100/100
- Forbidden Keyword Check: 100/100
- Overall reviewer score: 91/100
- Final output gate: REVISION_REQUIRED

## Reviewer Issues
- Discussion missing required depth subsections: Main Findings, Mechanism Explanation, Comparison With Previous Studies, Clinical Relevance, Limitations, Conclusion
- Draft still contains generic/meta drafting language.
- AI-style score exceeds threshold (54/100).

## Reviewer Suggestions
- Expand Discussion into main findings, mechanism, literature comparison, clinical relevance, limitations, and conclusion.
- Rewrite meta-language into manuscript prose or move it to audit files.
- Rewrite Results and Discussion with varied sentence openings, trend-based narration, and mechanism-linked reasoning.

## Section Word Count Gate

| Section | Words | Min | Target | Max | Status |
|---|---:|---:|---:|---:|---|
| Abstract | 356 | 300 | 350 | 400 | PASS |
| Introduction | 1003 | 1000 | 1200 | 1500 | PASS |
| Materials and Methods | 1646 | 2200 | 2800 | 3500 | FAIL: below min |
| Results | 250 | 1800 | 2300 | 3000 | FAIL: below min |
| Discussion | 757 | 2200 | 2800 | 3500 | FAIL: below min |
| Conclusion | 195 | 150 | 250 | 400 | PASS |
| Total Body Words | 4207 | 8000 | 10000 | 12000 | FAIL |

## Reference Count Gate

| Item | Count | Min | Target | Max | Status |
|---|---:|---:|---:|---:|---|
| References | 12 | 40 | 55 | 80 | FAIL: below minimum |

## Placeholder Phrase Gate

| Phrase | Count | Status |
|---|---:|---|
| not detected in the source caption | 10 | FAIL |

## Introduction Quality Gate

| Item | Result |
|---|---|
| Word count | 1003 |
| Required range | 1000-1500 |
| AI filler count | 0 |
| Has clear gap | PASS |
| Has purpose | PASS |
| Has hypothesis | PASS |
| Reference support | WARNING |
| Unsupported content | PASS |
- Introduction references insufficient: fewer than 4 real references were available.

## Methods Subsection Gate
- Status: PASS

## Results Fact Constraint Gate
- Status: PASS

## Final Output Gate

- FAIL
- FINAL OUTPUT BLOCKED
- Materials and Methods below minimum word count: 1646 < 2200
- Results below minimum word count: 250 < 1800
- Discussion below minimum word count: 757 < 2200
- References below minimum count: 12 < 40
- Total body words below minimum: 4207 < 8000
- Placeholder phrase detected: not detected in the source caption (10)
