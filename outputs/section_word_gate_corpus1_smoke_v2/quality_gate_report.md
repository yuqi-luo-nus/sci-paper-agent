# Quality Gate Report

- Status: STRUCTURED_DRAFT_NOT_SUBMISSION_READY

## Failures
- Methods are missing ARRIVE-oriented subsections: Animal Model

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
- Markdown image count: 8
- Missing markdown tags: None

## Interpretation
- PASS means the draft satisfies the automatic structural checks.
- STRUCTURED_DRAFT_NOT_SUBMISSION_READY means the files are usable for continued writing but require author revision before journal submission.

## Manuscript Quality Scoring

- Results density: 100/100
- Literature grounding: 100/100
- Mechanism reasoning: 87/100
- Reproducibility: 70/100
- AI language score: 34/100
- Overall manuscript quality: 78/100

## Quality Interpretation
- Results density rewards direction, time point, metric, P value, and figure/table citation.
- Literature grounding rewards real citation use and study-to-study comparison language.
- Mechanism reasoning rewards an evidence-bounded MRI/vascularity/fibrocartilage/biomechanics chain.
- Reproducibility rewards protocol details and penalizes missing details that must remain in audit.
- AI language score penalizes meta language and generic manuscript phrasing.

## Publication Readiness Score

- SCI Draft Score: 83/100
- AJSM Readiness Score: 88/100
- ARRIVE Compliance: 88/100
- Literature Grounding Score: 100/100
- Quantitative Density Score: 100/100
- AI Language Score: 34/100
- Readiness Label: Near Submission-Level Draft

- Near Submission-Level Draft requires SCI Draft Score > 80.

## Reviewer Scorecard

- Topic Consistency: 100/100
- Human Writing Score: 95/100
- Scientific Narrative Score: 100/100
- Literature Reasoning Score: 100/100
- IMRaD completeness: 100/100
- AJSM style: 100/100
- AI repetition risk: 10/100
- Methods completeness: 88/100
- Results data support: 100/100
- Figure Completeness Score: 100/100
- DOCX Figure Extraction Score: 100/100
- Figure Mapping Validation: 100/100
- Markdown Image Integrity Check: 100/100
- Figure Rendering Score: 100/100
- Renderer Validation: 100/100
- Prompt Leakage Detection: 100/100
- Discussion depth: 100/100
- References completeness: 100/100
- Reference Completeness Check: 100/100
- Reference Candidate Count: 100/100
- Reference Relevance Check: 100/100
- Fake Citation Detection: 100/100
- Forbidden Keyword Check: 100/100
- Overall reviewer score: 95/100
- Final output gate: PASS

## Reviewer Issues
- Methods missing required subsections: Animal Model
- Draft still contains generic/meta drafting language.

## Reviewer Suggestions
- Complete the Methods subsections with protocol details, marking unknown items as [TO VERIFY].
- Rewrite meta-language into manuscript prose or move it to audit files.

## Section Word Count Gate

| Section | Words | Min | Target | Max | Status |
|---|---:|---:|---:|---:|---|
| Abstract | 207 | 300 | 350 | 400 | FAIL: below min |
| Introduction | 273 | 1200 | 1500 | 1800 | FAIL: below min |
| Materials and Methods | 345 | 2200 | 2800 | 3500 | FAIL: below min |
| Results | 482 | 1800 | 2300 | 3000 | FAIL: below min |
| Discussion | 669 | 2200 | 2800 | 3500 | FAIL: below min |
| Conclusion | 79 | 150 | 250 | 400 | FAIL: below min |
| Total Body Words | 2055 | 8000 | 10000 | 12000 | FAIL |

## Reference Count Gate

| Item | Count | Min | Target | Max | Status |
|---|---:|---:|---:|---:|---|
| References | 12 | 40 | 55 | 80 | FAIL: below minimum |

## Placeholder Phrase Gate

| Phrase | Count | Status |
|---|---:|---|
| input-derived | 2 | FAIL |
| target disease or condition | 2 | FAIL |
| studied intervention | 2 | FAIL |
| comparator/control group | 2 | FAIL |
| according to the input materials | 1 | FAIL |
| source-supported findings | 1 | FAIL |
| evidence-supported findings | 1 | FAIL |
| modality-specific assessment | 1 | FAIL |
| where applicable | 1 | FAIL |
| this input-derived medical study | 1 | FAIL |
| the provided materials | 1 | FAIL |
| source text | 3 | FAIL |
| not detected in the source caption | 10 | FAIL |

## Methods Subsection Gate
- Status: FAIL
- Methods subsection too short: study_design 61 < 80
- Methods subsection too short: surgical_procedure 33 < 250
- Methods subsection too short: mri_assessment 27 < 80
- Methods subsection too short: biomechanical_testing 28 < 180
- Methods subsection too short: histological_assessment 39 < 250
- Methods subsection too short: immunohistochemical_assessment 27 < 80

## Results Fact Constraint Gate
- Status: PASS

## Final Output Gate

- FAIL
- FINAL OUTPUT BLOCKED
- Abstract below minimum word count: 207 < 300
- Introduction below minimum word count: 273 < 1200
- Materials and Methods below minimum word count: 345 < 2200
- Results below minimum word count: 482 < 1800
- Discussion below minimum word count: 669 < 2200
- Conclusion below minimum word count: 79 < 150
- References below minimum count: 12 < 40
- Total body words below minimum: 2055 < 8000
- Placeholder phrase detected: input-derived (2)
- Placeholder phrase detected: target disease or condition (2)
- Placeholder phrase detected: studied intervention (2)
- Placeholder phrase detected: comparator/control group (2)
- Placeholder phrase detected: according to the input materials (1)
- Placeholder phrase detected: source-supported findings (1)
- Placeholder phrase detected: evidence-supported findings (1)
- Placeholder phrase detected: modality-specific assessment (1)
- Placeholder phrase detected: where applicable (1)
- Placeholder phrase detected: this input-derived medical study (1)
- Placeholder phrase detected: the provided materials (1)
- Placeholder phrase detected: source text (3)
- Placeholder phrase detected: not detected in the source caption (10)
- Methods subsection too short: study_design 61 < 80
- Methods subsection too short: surgical_procedure 33 < 250
- Methods subsection too short: mri_assessment 27 < 80
- Methods subsection too short: biomechanical_testing 28 < 180
- Methods subsection too short: histological_assessment 39 < 250
- Methods subsection too short: immunohistochemical_assessment 27 < 80
