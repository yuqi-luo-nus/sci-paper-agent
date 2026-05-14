# Quality Gate Report

- Status: STRUCTURED_DRAFT_NOT_SUBMISSION_READY

## Failures
- Results do not contain enough time-point/outcome/P-value sentences.
- Chinese manuscript contains obvious English mixing (score=71).
- Reviewer score below 80 (74/100).

## Warnings
- References are not available because no literature set was selected.

## Interpretation
- PASS means the draft satisfies the automatic structural checks.
- STRUCTURED_DRAFT_NOT_SUBMISSION_READY means the files are usable for continued writing but require author revision before journal submission.

## Manuscript Quality Scoring

- Results density: 17/100
- Literature grounding: 50/100
- Mechanism reasoning: 31/100
- Reproducibility: 80/100
- AI language score: 91/100
- Overall manuscript quality: 54/100

## Quality Interpretation
- Results density rewards direction, time point, metric, P value, and figure/table citation.
- Literature grounding rewards real citation use and study-to-study comparison language.
- Mechanism reasoning rewards an evidence-bounded MRI/vascularity/fibrocartilage/biomechanics chain.
- Reproducibility rewards protocol details and penalizes missing details that must remain in audit.
- AI language score penalizes meta language and generic manuscript phrasing.

## Publication Readiness Score

- SCI Draft Score: 54/100
- AJSM Readiness Score: 55/100
- ARRIVE Compliance: 100/100
- Literature Grounding Score: 50/100
- Quantitative Density Score: 17/100
- AI Language Score: 91/100
- Readiness Label: Structured SCI Draft

- Near Submission-Level Draft requires SCI Draft Score > 80.

## Reviewer Scorecard

- Topic Consistency: 100/100
- Human Writing Score: 72/100
- Scientific Narrative Score: 100/100
- Literature Reasoning Score: 100/100
- IMRaD completeness: 88/100
- AJSM style: 100/100
- AI repetition risk: 100/100
- Methods completeness: 100/100
- Results data support: 0/100
- Figure Completeness Score: 42/100
- Figure Mapping Validation: 45/100
- Prompt Leakage Detection: 75/100
- Discussion depth: 100/100
- References completeness: 20/100
- Overall reviewer score: 74/100
- Final output gate: REVISION_REQUIRED

## Reviewer Issues
- Missing required manuscript sections: References
- Results contain limited table/figure/statistical anchors.
- Figure Completeness Score is below 90 (42/100); missing image files: Figure 2.
- Prompt Leakage Detection failed; manuscript contains prompt/template artifacts.
- References are missing or not fully verified.

## Reviewer Suggestions
- Regenerate or manually add the missing required sections before final output.
- Add continuous Results narrative grounded in raw tables, figure panels, exact metrics, variance, and P values.
- Upload each referenced figure image so every Figure legend has a matching Markdown image and embedded PDF asset.
- Automatically rewrite or clean affected sections so final manuscript contains only journal-facing prose.
- Provide selected, verified references; keep DOI/PMID/citation details out of the final manuscript unless verified.
