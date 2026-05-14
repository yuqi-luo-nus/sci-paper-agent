# Audit and Adaptation

## Contents
- Target journal adaptation
- Source/PDF completeness audit
- Statistics audit
- P-value audit
- Reference audit
- Figure and visual audit
- Privacy audit
- Materials / device / biomechanics audit
- Biomaterials / translational preclinical audit
- Audit report template

## Target journal adaptation
Check:
- accepted article type
- abstract structure and word count
- main text word count and section order
- keywords count
- figure/table limits
- reference style
- declaration requirements
- reporting checklist
- supplementary material requirements

Levels:
- A: guidelines checked and adapted
- B: partially checked/adapted
- C: generic SCI format only

If guidelines are unavailable, label output as generic formatting only.

## Source/PDF completeness audit
Before auditing a manuscript from a PDF-derived source, check whether the evidence source is complete.

Check:
- whether original PDF, extracted text, original figures, tables, and statistical outputs are available
- whether PDF contains embedded images or scanned pages
- whether text extraction captured figure captions, table text, labels, abbreviations, and statistical markers
- whether image/table evidence is compressed, cropped, or unreadable
- whether supplements or raw data are referenced but not provided

Classify source completeness:
- complete source: text + figures/tables/statistical outputs available and inspectable
- partial source: text available but figures/tables/statistics incomplete
- text-only source: only extracted text available; visual evidence not inspectable
- blocked source: scanned/visual PDF with insufficient OCR or unreadable images

Rules:
- Do not mark Level 4 from text-only PDF extraction.
- Do not complete figure audit or result-figure consistency audit without visual inspection.
- If figures/tables are central to the Results, cap readiness at Level 2 unless original visual/statistical evidence is available.
- Mark figure-dependent claims as `[需图像核验]` when only text is available.

## Statistics audit
Check:
- study design vs statistical method
- variable type vs statistical method
- group comparison method
- normality/distribution assumptions
- multiple comparison correction
- sample size support
- statistical software/version

Output: reasonable / suspicious / insufficient information.

Do not confirm statistical correctness without raw data, statistical output, and method details; label the audit scope as method-description review when only summary information is available.

## P-value audit
Check:
- whether p-values come from supplied statistical output
- consistency across text, tables, and figures
- correct formatting
- whether p-values actually support the claims

If source is missing, label: `P 值来源未核验`.

## Reference audit
Check:
- every in-text citation has a reference entry
- every reference is cited in text
- DOI/PMID/URL if available
- author/title/journal/year/volume/pages
- whether the reference supports the claim
- target-journal style

For review articles, also check:
- claim-citation map for major claims
- table-to-reference mapping
- whether review type matches evidence collection method
- whether PRISMA/PRISMA-ScR is claimed only when search and screening records exist

Classify references:
- verified exists
- unverified
- incomplete
- suspected nonexistent

## Figure and visual audit
Check:
- resolution and readability
- labels, units, scale bars, abbreviations
- group/color/marker consistency
- figure panel mapping
- legend vs image consistency
- p-value/statistical-marker explanation
- patient identifiers
- manipulation or misleading crop risks
- original/adapted/reproduced/BioRender source status
- permission or license status for adapted or reproduced figures

Figure legend must include:
- figure number/title
- panel explanation
- abbreviations
- statistical markers
- sample size/repeats when applicable
- modality/stain/magnification/scale bar when applicable
- source/permission statement when adapted, reproduced, or tool-created

## Privacy audit
Check:
- names, IDs, hospital numbers, dates, faces
- DICOM metadata
- rare-identifying timeline/details
- consent for patient images/case reports

If uncertain, require doctor confirmation.

## Materials / device / biomechanics audit
For material/device/mechanical performance studies, check:
- whether sample preparation is reproducible
- whether equipment, calibration, loading conditions, and environment are specified
- whether outcome definitions and failure criteria are explicit
- whether comparator/control setup is appropriate
- whether specimen number and repeats support the claims
- whether results distinguish bench/mechanical performance from biological or clinical efficacy

Classify as:
- ready for performance draft
- partial draft only
- blocked pending reproducibility/statistics/control details

## Biomaterials / translational preclinical audit
For manuscripts combining materials, in vitro assays, and animal experiments, check:
- whether material composition and synthesis are reproducible
- whether characterization data support material claims
- whether release, loading, stability, cytotoxicity, and uptake claims are sourced
- whether controls/comparators are defined
- whether cell source/authentication/mycoplasma and reagent details are provided
- whether animal ARRIVE items are covered when animal models are used
- whether efficacy claims distinguish in vitro, animal, and clinical-translational evidence
- whether clinical implication language is conservative and not presented as proven human efficacy

Classify as:
- ready for integrated draft
- partial draft only
- blocked pending reproducibility/ethics/statistics

## Audit report template
```markdown
# Pre-submission Audit

## Overall status
- Ready / revise first / blocked / insufficient evidence
- Highest risks:
- Doctor confirmations required:

## Statistics
- Judgment:
- Scope: full statistical audit / method-description review only
- Issues:

## P-values
- Verified:
- Unverified:
- Conflicts:

## References
- Verified:
- Unverified:
- Suspected nonexistent:

## Figures
- Figure 1:
- Figure 2:

## Journal fit
- Guidelines source:
- Fit level A/B/C:
- Unverified requirements:

## Privacy
- Status:
- Risk locations:

## Traceability
- Current version:
- Key fact changes logged: yes/no
- Doctor confirmation missing:
```
