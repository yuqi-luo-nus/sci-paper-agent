# Quality Gate Report

- Status: STRUCTURED_DRAFT_NOT_SUBMISSION_READY

## Failures
- Reference Candidate Count is below 10 (0 detected).
- References contain DOI/PMID-like identifiers that are not marked [TO VERIFY].
- Markdown Image Integrity Check failed; figure files may exist without retained markdown image tags.
- Reviewer score below 80 (76/100).
- Topic Consistency below 90 (30/100).

## Warnings
- None

## Reference Completeness Check
- Status: PASS
- Score: 100/100
- Finding: Verified references are present.
- Reference Candidate Count: 0
- References require manual verification or PubMed integration.
- References are unverified candidates and require PubMed/manual verification before submission.

## Markdown Image Integrity Check
- Status: REVISION_REQUIRED
- Score: 70/100
- Markdown image count: 0
- Missing markdown tags: None

## Interpretation
- PASS means the draft satisfies the automatic structural checks.
- STRUCTURED_DRAFT_NOT_SUBMISSION_READY means the files are usable for continued writing but require author revision before journal submission.

## Manuscript Quality Scoring

- Results density: 100/100
- Literature grounding: 100/100
- Mechanism reasoning: 87/100
- Reproducibility: 80/100
- AI language score: 78/100
- Overall manuscript quality: 89/100

## Quality Interpretation
- Results density rewards direction, time point, metric, P value, and figure/table citation.
- Literature grounding rewards real citation use and study-to-study comparison language.
- Mechanism reasoning rewards an evidence-bounded MRI/vascularity/fibrocartilage/biomechanics chain.
- Reproducibility rewards protocol details and penalizes missing details that must remain in audit.
- AI language score penalizes meta language and generic manuscript phrasing.

## Publication Readiness Score

- SCI Draft Score: 92/100
- AJSM Readiness Score: 95/100
- ARRIVE Compliance: 100/100
- Literature Grounding Score: 100/100
- Quantitative Density Score: 100/100
- AI Language Score: 78/100
- Readiness Label: Near Submission-Level Draft

- Near Submission-Level Draft requires SCI Draft Score > 80.

## Reviewer Scorecard

- Topic Consistency: 30/100
- Human Writing Score: 95/100
- Scientific Narrative Score: 100/100
- Literature Reasoning Score: 100/100
- IMRaD completeness: 100/100
- AJSM style: 100/100
- AI repetition risk: 100/100
- Methods completeness: 100/100
- Results data support: 100/100
- Figure Completeness Score: 0/100
- Figure Mapping Validation: 0/100
- Markdown Image Integrity Check: 70/100
- Renderer Validation: 70/100
- Prompt Leakage Detection: 100/100
- Discussion depth: 100/100
- References completeness: 100/100
- Reference Completeness Check: 100/100
- Reference Candidate Count: 0/100
- Overall reviewer score: 76/100
- Final output gate: REVISION_REQUIRED

## Reviewer Issues
- Figure Completeness Score is below 90 (0/100); missing image files: Figure 1, Figure 2, Figure 3, Figure 4, Figure 5, Figure 6, Figure 7, Figure 8.
- Figure captions exist without matching figure files: Figure 1, Figure 2, Figure 3, Figure 4, Figure 5, Figure 6, Figure 7, Figure 8
- Markdown Image Integrity Check failed; missing markdown image tags: path mismatch
- Reference Candidate Count is below 10 (0 detected).
- References contain DOI/PMID-like identifiers that are not marked [TO VERIFY].
- Topic Consistency is below 90 (30/100).

## Reviewer Suggestions
- Upload each referenced figure image so every Figure legend has a matching Markdown image and embedded PDF asset.
- Resolve caption-image mismatches before final output; caption-only figures are penalized automatically.
- Run render_fix pipeline so every present figure keeps a ![Figure X](figures/figureX.ext) markdown tag.
- Add at least 10 topic-matched [TO VERIFY] reference candidates for demonstration drafts.
- Remove unverified DOI/PMID values or replace them with DOI/PMID: [TO VERIFY].
- Remove off-topic content and ensure the manuscript remains locked to HLDR vs KSBR in a rabbit acute rotator cuff tear model.
