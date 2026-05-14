# Reviewer Audit

- Study type: Animal preclinical study
- Reporting guideline: ARRIVE
- Readiness: Level 3: full draft with audit flags
- Score: 90/100

## Missing or Unverified Items
- 缺少伦理批准/IACUC/IRB 信息。
- 缺少已核验参考文献列表。
- Protocol detail missing: rabbit number.
- Protocol detail missing: rabbit strain.
- Protocol detail missing: randomization method.
- Protocol detail missing: anesthesia.
- Protocol detail missing: suture material.
- Protocol detail missing: loading speed.
- Protocol detail missing: MRI parameters.
- Protocol detail missing: statistical software.
- Protocol detail missing: statistical tests.

## Cleaner Actions
- Removed prompt/template leakage from manuscript output.
- Removed prompt/template leakage from manuscript output.
- Removed prompt/template leakage from manuscript output.
- Removed prompt/template leakage from manuscript output.
- Removed prompt/template leakage from manuscript output.
- Removed prompt/template leakage from manuscript output.
- Removed prompt/template leakage from manuscript output.
- Removed prompt/template leakage from manuscript output.
- Removed prompt/template leakage from manuscript output.
- Removed prompt/template leakage from manuscript output.

## Literature review audit
- Literature relevance score: see appended literature audit when selected references are provided.
- Citation coverage: limited unless the frontend literature module has generated and passed a review.
- Unsupported claims: broad literature claims should be checked against selected references.
- Off-topic references: reranking is used in the literature module to flag non-shoulder/non-tendon papers.
- References require manual verification or PubMed integration.

## Reviewer-Facing Revision Priorities
- Verify ethics approval, animal-care details, randomization, blinding, sample size, statistical tests, and software.
- Cross-check all Results statements against raw tables and figure panels.
- Add a verified reference list before journal submission.
- Keep clinical implications proportional to the preclinical animal model.

## Image Path Validation
- image detected: 8 markdown image tag(s)
- image mapped: Figure 1 -> figures/figure1.png
- image rendered: Figure 1 markdown tag retained
- image mapped: Figure 2 -> figures/figure2.png
- image rendered: Figure 2 markdown tag retained
- image mapped: Figure 3 -> figures/figure3.png
- image rendered: Figure 3 markdown tag retained
- image mapped: Figure 4 -> figures/figure4.png
- image rendered: Figure 4 markdown tag retained
- image mapped: Figure 5 -> figures/figure5.png
- image rendered: Figure 5 markdown tag retained
- image mapped: Figure 6 -> figures/figure6.png
- image rendered: Figure 6 markdown tag retained
- image mapped: Figure 7 -> figures/figure7.png
- image rendered: Figure 7 markdown tag retained
- image mapped: Figure 8 -> figures/figure8.png
- image rendered: Figure 8 markdown tag retained

## Results uncertainty transferred from manuscript
- Methods missing detail: rabbit number
- Methods missing detail: rabbit strain
- Methods missing detail: randomization method
- Methods missing detail: anesthesia
- Methods missing detail: suture material
- Methods missing detail: loading speed
- Methods missing detail: MRI parameters
- Methods missing detail: statistical software
- Methods missing detail: statistical tests
- AI-style rewrite: Rewrote Results and Discussion because AI-style score was 44 > 35.
- AI-style detector triggered automatic Results/Discussion rewrite while preserving source-linked P values and figure anchors.
- Citation grounding: Introduction disease background citation
- Citation grounding: Introduction repair approach citation
- Citation grounding: Introduction construct-mechanics citation
- Citation grounding: Literature synthesis citation
- Citation grounding: Conflicting/limitation literature citation
- Citation grounding: Inserted explicit comparison-with-previous-studies sentence.
- Reviewer refinement: Replaced `may inform future translational studies`.
- Reviewer refinement: Replaced `structural maturation`.
- Reviewer refinement: Softened overclaiming language.

## Literature integration
- No selected references were provided; Introduction and Discussion use non-citation-specific literature synthesis only.
- References require manual verification or PubMed integration.
- References are unverified candidates and require PubMed/manual verification before submission.

# Literature Review Audit

## Literature relevance score
- 25475598: 19
- 40081255: 17
- 37984013: 16
- 39574962: 15
- 27916191: 15
- 37017497: 15
- 40845626: 12

## Citation coverage
- 7/7 references met relevance threshold >= 3.

## Unsupported claims
- No unsupported literature-level claim was automatically flagged.

## Off-topic references
- No off-topic reference was automatically flagged.

## Figure Module Audit

- Extracted figures: 8
- Results-ready quantitative figure sentences: 13
- Missing scale bars: Figure 4, Figure 5, Figure 6, Figure 7, Figure 8
- Missing legends: None detected
- Missing figure files: None detected
- Inconsistent P value style: None detected
- Unresolved abbreviations: None detected
- Quantitative claims not written into manuscript:
  - Figure 1: descriptive figure; no quantitative Results sentence generated.
