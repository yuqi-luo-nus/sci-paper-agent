# Intake Checklists

## Contents
- Universal required inputs
- PDF/manuscript source completeness
- RCT / CONSORT
- Observational / STROBE
- Case report / CARE
- Systematic review / PRISMA
- Scoping review / PRISMA-ScR
- Narrative / topical / invited review
- Diagnostic accuracy / STARD
- Prediction model / TRIPOD
- Animal / ARRIVE
- Basic/cell experiments
- Translational biomaterials / drug delivery / tissue engineering
- Materials / device / biomechanics / mechanical performance
- Clinical trial protocol / SPIRIT
- Quality improvement / SQUIRE
- Health economics / CHEERS
- Imaging studies

## Universal required inputs
- topic/title
- study background
- research question and objective
- study type
- target journal and article type
- study population/source
- inclusion/exclusion criteria
- sample size
- grouping/exposure/intervention
- primary and secondary outcomes
- methods and reproducible procedure
- statistical methods and software
- main results
- tables/figures/images
- ethics approval and consent
- privacy/de-identification state
- funding, conflict of interest, data availability, author contributions
- AI usage disclosure, when required by the journal or institution

## PDF/manuscript source completeness
When the doctor provides a PDF manuscript, exported draft, or article sample, first check whether the source contains evidence that text extraction may miss.

Need:
- original PDF file, not only extracted text
- page count and whether pages are text-based, scanned, or mixed
- figure/image inventory, including page locations when available
- table inventory and whether tables are selectable text or embedded images
- figure captions/legends captured from text
- supplements, raw tables, original figure files, and statistical outputs if referenced

Block or downgrade if:
- only `pdftotext`/OCR output is available but the PDF contains figures, charts, imaging, microscopy, plots, graphical abstracts, or image-based tables
- results depend on visual panels or curves that have not been inspected
- figure legends, labels, scale bars, or statistical markers are missing from the extracted text

Safe output from text-only extraction:
- preliminary study-type classification
- rough structure check
- likely readiness level with `text-only limitation` flag
- missing-input list

Unsafe output from text-only extraction:
- final figure legend generation
- figure-to-result consistency audit
- image-derived result interpretation
- near-submission readiness judgment

## RCT / CONSORT
Need:
- randomization method
- allocation concealment
- blinding
- intervention and control
- primary/secondary endpoints
- sample size calculation
- trial registration
- CONSORT flow diagram
- dropouts/loss to follow-up
- adverse events

Block if randomization is missing but study claims RCT, or ethics/trial registration is missing when required.

## Observational / STROBE
Need:
- data source
- exposure/group definition
- outcome definition
- confounders
- adjusted variables
- bias-control method
- missing data handling
- follow-up time, if applicable

Block if inclusion/exclusion, outcome definition, or grouping logic is unclear.

## Case report / CARE
Need:
- de-identified patient information
- chief complaint/history
- examination findings
- diagnosis process
- treatment
- follow-up
- timeline
- patient consent
- image de-identification

Block if patient consent or de-identification is missing.

## Systematic review / PRISMA
Need:
- PICO question
- databases
- search strategy
- search date
- inclusion/exclusion criteria
- screening flow
- PRISMA diagram
- risk-of-bias tool
- extracted data table
- heterogeneity/sensitivity/publication-bias analysis when applicable

Block if search strategy, screening flow, included studies, or risk-of-bias assessment is missing.

## Scoping review / PRISMA-ScR
Need:
- review question and scope
- databases and search strategy
- search date
- eligibility criteria
- screening flow
- data-charting fields
- source-of-evidence table
- PRISMA-ScR checklist, when required

Block if the user asks for systematic/scoping claims but cannot provide search, screening, or source-of-evidence records.

## Narrative / topical / invited review
Need:
- confirmed review type and article type
- target journal review instructions
- core argument and section logic
- complete reference library or citation manager export
- claim-citation map for major claims
- table-to-reference mapping
- figure source, copyright, and permission status
- BioRender or adapted-figure license statement, when applicable
- invited/commissioned status, if applicable

Block if the user asks for a complete cited review but no verified reference library or claim-citation map is available.

## Diagnostic accuracy / STARD
Need:
- index test
- reference standard
- thresholds
- blinded interpretation
- sensitivity/specificity
- PPV/NPV
- ROC/AUC

Block if reference standard or diagnostic threshold is unclear.

## Prediction model / TRIPOD
Need:
- prediction target
- candidate variables
- modeling method
- training/validation split
- internal/external validation
- AUC/C-index/calibration metrics
- missing data handling
- overfitting control

Block if no validation exists but strong generalization is claimed.

## Animal / ARRIVE
Need:
- species/strain/sex/age/weight
- grouping
- randomization/blinding
- housing conditions
- intervention
- euthanasia method
- animal ethics approval
- sample-size rationale

Block if animal ethics or basic animal details are missing.

## Basic/cell experiments
Need:
- cell/sample source
- cell authentication, if relevant
- mycoplasma status, if relevant
- reagent/antibody/primer details
- biological/technical replicates
- controls
- raw data or representative images
- statistics

Block if controls, repeats, or image-result linkage are missing.

## Translational biomaterials / drug delivery / tissue engineering
Use the hybrid route when one manuscript combines materials development, in vitro assays, and animal experiments.

Need:
- material/polymer composition
- synthesis protocol and key parameters
- particle/scaffold morphology and imaging source
- particle size, PDI, zeta potential, stability, or mechanical properties as applicable
- encapsulation efficiency, loading efficiency, and release profile when drug delivery is claimed
- cytotoxicity and cell uptake assay details
- cell source, authentication, culture conditions, and mycoplasma status
- reagent, antibody, primer, and kit details
- in vivo dosing route, dose, frequency, duration, and comparator definitions
- animal model details, ethics approval, randomization/blinding, and group n values
- raw or summary data for material characterization, in vitro assays, imaging, histology, biomechanics, and functional tests
- target materials journal article type and author instructions

Block if the manuscript claims material efficacy but lacks material characterization, control/comparator definitions, or animal/cell reproducibility details.

## Materials / device / biomechanics / mechanical performance
Need:
- material/device source and specifications
- sample preparation method
- testing equipment, model, calibration state, and parameters
- test environment and loading conditions
- mechanical outcome definitions
- failure criteria
- number of specimens and repeats
- comparator/control material or device
- raw or summary performance data
- standards followed, if applicable

Block if sample preparation, test parameters, controls, or failure definitions are unclear but performance superiority is claimed.

## Clinical trial protocol / SPIRIT
Need:
- trial rationale and objectives
- eligibility criteria
- intervention and comparator
- outcomes and assessment schedule
- randomization/allocation/blinding plan
- sample-size calculation
- statistical analysis plan
- trial registration plan or ID
- ethics approval/status
- consent process
- data management and monitoring plan

Block if the user asks for a completed trial report from a protocol only, or if intervention/outcomes/randomization/statistical plan are missing.

## Quality improvement / SQUIRE
Need:
- local problem and context
- intervention description
- study of the intervention
- process and outcome measures
- balancing measures, if applicable
- implementation timeline
- analysis method
- ethical/organizational approval or waiver
- sustainability and unintended consequences

Block if the manuscript claims general clinical efficacy from a local QI intervention without appropriate evidence.

## Health economics / CHEERS
Need:
- study perspective
- target population and setting
- comparators
- time horizon and discount rate
- cost categories and sources
- outcome measure, e.g. QALY/LYG/cost per event avoided
- model structure and assumptions
- uncertainty/sensitivity analysis
- currency, price year, and conversion method
- funding and conflict disclosures

Block if cost-effectiveness claims lack cost sources, outcome measures, model assumptions, or sensitivity analysis.

## Imaging studies
Need:
- modality
- scan parameters
- acquisition workflow
- annotation/segmentation method
- reader number/qualification
- inter-reader reliability if relevant
- representative images
- de-identification

Block if images include identifiers or interpretation standard is missing.
