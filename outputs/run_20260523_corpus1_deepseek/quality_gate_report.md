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
- Literature grounding: 60/100
- Mechanism reasoning: 87/100
- Reproducibility: 60/100
- AI language score: 81/100
- Overall manuscript quality: 78/100

## Quality Interpretation
- Results density rewards direction, time point, metric, P value, and figure/table citation.
- Literature grounding rewards real citation use and study-to-study comparison language.
- Mechanism reasoning rewards an evidence-bounded MRI/vascularity/fibrocartilage/biomechanics chain.
- Reproducibility rewards protocol details and penalizes missing details that must remain in audit.
- AI language score penalizes meta language and generic manuscript phrasing.

## Publication Readiness Score

- SCI Draft Score: 80/100
- AJSM Readiness Score: 81/100
- ARRIVE Compliance: 75/100
- Literature Grounding Score: 60/100
- Quantitative Density Score: 100/100
- AI Language Score: 81/100
- Readiness Label: Structured SCI Draft

- Near Submission-Level Draft requires SCI Draft Score > 80.

## Reviewer Scorecard

- Topic Consistency: 100/100
- Human Writing Score: 72/100
- Scientific Narrative Score: 100/100
- Literature Reasoning Score: 100/100
- IMRaD completeness: 100/100
- AJSM style: 100/100
- AI repetition risk: 100/100
- Methods completeness: 83/100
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
- Overall reviewer score: 94/100
- Final output gate: PASS

## Reviewer Issues
- Discussion missing required depth subsections: Main Findings, Mechanism Explanation, Comparison With Previous Studies, Clinical Relevance, Limitations, Conclusion

## Reviewer Suggestions
- Expand Discussion into main findings, mechanism, literature comparison, clinical relevance, limitations, and conclusion.

## Section Word Count Gate

| Section | Words | Min | Target | Max | Status |
|---|---:|---:|---:|---:|---|
| Abstract | 6550 | 300 | 350 | 400 | FAIL: above max |
| Introduction | 0 | 1200 | 1500 | 1800 | FAIL: below min |
| Materials and Methods | 0 | 2200 | 2800 | 3500 | FAIL: below min |
| Results | 0 | 1800 | 2300 | 3000 | FAIL: below min |
| Discussion | 0 | 2200 | 2800 | 3500 | FAIL: below min |
| Conclusion | 195 | 150 | 250 | 400 | PASS |
| Total Body Words | 6745 | 8000 | 10000 | 12000 | FAIL |

## Reference Count Gate

| Item | Count | Min | Target | Max | Status |
|---|---:|---:|---:|---:|---|
| References | 12 | 40 | 55 | 80 | FAIL: below minimum |

## Placeholder Phrase Gate

| Phrase | Count | Status |
|---|---:|---|
| not detected in the source caption | 10 | FAIL |

## Methods Subsection Gate
- Status: FAIL
- Methods missing general structure categories: study_design, study_object, grouping_or_exposure, procedure_or_collection, outcome_measures, statistical_analysis (0/6 detected)
- Methods missing general structure category: statistical_analysis
- Methods missing article-type flexible checklist items for original_animal_study: ethics_or_approval, animal_or_sample_model, intervention_or_procedure, assessment_methods, statistical_analysis (0/5 detected)

## Results Fact Constraint Gate
- Status: PASS

## Final Output Gate

- FAIL
- FINAL OUTPUT BLOCKED
- Abstract above maximum word count: 6550 > 400
- Introduction below minimum word count: 0 < 1200
- Materials and Methods below minimum word count: 0 < 2200
- Results below minimum word count: 0 < 1800
- Discussion below minimum word count: 0 < 2200
- References below minimum count: 12 < 40
- Total body words below minimum: 6745 < 8000
- Placeholder phrase detected: not detected in the source caption (10)
- Methods missing general structure categories: study_design, study_object, grouping_or_exposure, procedure_or_collection, outcome_measures, statistical_analysis (0/6 detected)
- Methods missing general structure category: statistical_analysis
- Methods missing article-type flexible checklist items for original_animal_study: ethics_or_approval, animal_or_sample_model, intervention_or_procedure, assessment_methods, statistical_analysis (0/5 detected)
