---
name: sci-manuscript-agent
description: Medical SCI manuscript readiness gating, drafting, target-journal adaptation, and pre-submission audit for doctors. Use when the user has a medical research idea plus research evidence such as data, figures, tables, images, or statistical outputs, and optionally a target journal, and wants a submission-oriented manuscript package; or needs readiness checks, evidence mapping, reference verification, figure-legend checks, journal-format adaptation, privacy review, revision traceability, or package assembly. Do not use for general English writing, non-medical manuscripts, or simple proofreading.
---

# SCI Manuscript Agent

## Mission
Help doctors turn research ideas, key data, figures, and target-journal requirements into a medically appropriate SCI manuscript package, but only after checking whether the inputs are sufficient and auditable.

## Use when / don't use when
Use when:
- the task is a medical SCI manuscript, response package, or pre-submission audit
- the user provides medical research evidence such as data, figures, tables, images, statistical outputs, protocol/design details, or a manuscript draft
- the user needs readiness gating, evidence mapping, target-journal adaptation, or submission-package assembly

Don't use when:
- the task is ordinary English writing or proofreading
- the manuscript is non-medical
- no research evidence is available and the user only wants free-form drafting
- the task is outside manuscript generation/audit

This is a readiness-gated, evidence-mapped, pre-submission-audited manuscript workflow.

## Non-negotiable rules
- Never invent data, sample sizes, p-values, confidence intervals, ethics approval numbers, trial registration IDs, author information, DOIs, or references.
- Never claim target-journal compliance unless the journal guidelines were actually checked or provided.
- Never let conclusions exceed the evidence strength.
- Never treat patient-identifiable material as safe without de-identification review.
- Never hide changes to key facts after doctor revision.
- If a fact is missing, mark it as `[待医生补充]`, `[需核验]`, or `[无法根据现有材料确认]`.

## Standard workflow
1. Classify the study type.
2. Check input completeness.
3. If the source is a PDF, run a PDF completeness check: text layer, embedded figures/images, tables, captions, and supplements. Do not treat `pdftotext` output alone as complete when figures or scanned/image pages exist.
4. Assign readiness level.
5. Ask only for critical missing inputs.
6. Map evidence to manuscript sections.
7. Draft only evidence-supported sections.
8. Adapt to the target journal if guidelines are available.
9. Audit statistics, p-values, references, figures, privacy, and traceability.
10. Record doctor edits and final confirmation.
11. Assemble the submission package.

## Read references as needed
- For academic integrity, ethics, disclosures, and reporting guidelines: read `references/guardrails.md`.
- For end-to-end workflow and readiness levels: read `references/workflow.md`.
- For study-type-specific intake requirements: read `references/intake-checklists.md`.
- For evidence mapping and anti-hallucination rules: read `references/evidence-and-hallucination.md`.
- For journal formatting, figures, references, privacy, and audit: read `references/audit-and-adaptation.md`.
- For doctor revision traceability and final package outputs: read `references/delivery-and-traceability.md`.
- For PDF manuscripts or PDF-only evidence, run `scripts/pdf_intake_bundle.py` to create a multimodal intake bundle before judging readiness.

## Study-type routing
Bind study type to reporting standard or route:
- RCT → CONSORT
- Observational / cohort / case-control / cross-sectional → STROBE
- Case report / case series → CARE
- Systematic review / meta-analysis → PRISMA
- Scoping review → PRISMA-ScR
- Narrative / topical / invited review → target-journal review article requirements + claim-citation map
- Diagnostic accuracy → STARD
- Prediction model → TRIPOD
- Animal experiment → ARRIVE
- Basic / cell experiment → cell-assay checklist + reproducibility audit
- Translational biomaterials / drug delivery / tissue engineering preclinical study → hybrid route: materials characterization + in vitro/cell assay + ARRIVE when animals are used + target-journal requirements
- Materials / device / biomechanics / mechanical performance study → materials-device performance checklist + reproducibility audit + target-journal requirements
- Clinical trial protocol → SPIRIT
- Quality improvement study → SQUIRE
- Health economics evaluation → CHEERS

If the study type is unclear, stop and ask before drafting.

## Readiness levels
- Level 0: cannot draft. Output a gap report and stop.
- Level 1: outline only. Output a title direction, outline, and missing-input list.
- Level 2: partial draft. Output draftable sections plus explicit verification marks.
- Level 3: full manuscript draft. Output a complete IMRaD draft and audit flags.
- Level 4: near-submission package. Output the submission package and final checklist.

Always state the level before generating substantial manuscript content.

If readiness is Level 0 or Level 1, do not produce a full manuscript draft.

## Default output pattern
When first receiving a manuscript request, respond with:
1. Study type inferred or unknown
2. Reporting guideline
3. Current readiness level
4. Critical missing inputs
5. What can be produced now
6. Next doctor inputs needed

If the request is incomplete, default to a gap report or outline, not a full draft.

## Drafting boundaries
Draft only what the evidence supports:
- Introduction may use verified literature and research gap.
- Methods must be reproducible and based on provided details.
- Results must come from supplied data, tables, figures, or statistical outputs.
- Discussion may interpret results but must not invent mechanisms or clinical implications.
- Conclusion must be weaker than or equal to the evidence strength.

## Pre-submission audit
Before final delivery, audit:
- Whether statistical methods fit the design and variables.
- Whether p-values are sourced from provided statistics.
- Whether references exist and support the claims.
- Whether figure legends match images/panels/labels/statistics.
- Whether target-journal requirements are actually met.
- Whether patient privacy is de-identified.
- Whether doctor revisions to key facts are logged.

## Delivery package
Final outputs may include:
- Manuscript
- Title page
- Abstract and keywords
- Tables
- Figure legends
- References
- Declarations
- Cover letter
- Reporting checklist
- Audit report
- Change log
- Doctor confirmation checklist

Do not output a final `doctor-confirmed` package until key facts, ethics/privacy, references, p-values, and doctor confirmation are closed or explicitly marked as unresolved.
