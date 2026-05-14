# Evidence Mapping and Anti-Hallucination

## Contents
- Core rule
- Evidence strength
- Section rules
- Conflict handling
- Forbidden
- Figure/table source and copyright
- Evidence map template

## Core rule
Every result, conclusion, and figure legend must trace back to a provided evidence source.

Evidence sources include:
- protocol/design description
- raw data table
- statistical output
- figures/charts
- images
- doctor-confirmed facts
- verified literature

## Evidence strength
Match language strength to evidence:
- strong evidence: "significantly improved", if statistics support it
- association evidence: "was associated with"
- weak/preliminary evidence: "may suggest"
- no evidence: do not state

## Section rules

### Title
Reflect study type, population/context, main variable, and result direction. Do not exaggerate.

### Abstract
Use only information present in the manuscript. Do not introduce new data or stronger conclusions.

### Introduction
Use verified literature for background and research gap. Do not report results early.

### Review articles
For narrative, topical, invited, scoping, or systematic reviews, every major claim must be traceable to a verified citation or explicitly marked `[需核验]`.

Use a claim-citation map before drafting a complete cited review:
- claim
- citation(s)
- citation role: background / mechanism / evidence / controversy / limitation
- support strength
- can write now: yes/no

Do not fabricate citations, infer that a cited paper supports a claim without checking it, or use literature to create unsupported consensus language.

### Methods
Must be reproducible. Do not invent procedures, devices, reagents, thresholds, or analysis steps.

### Results
Write only observed findings from supplied data/figures/statistics. Do not interpret mechanisms here.

### Discussion
Interpret results conservatively. Literature supports interpretation but cannot replace study results.

### Conclusion
Keep it no stronger than the evidence and study design allow.

## Conflict handling
When sources conflict, prefer:
1. doctor-provided raw data
2. doctor-confirmed correction with trace
3. original figure/table file
4. statistical output
5. manuscript draft
6. literature

If conflict remains, stop and ask the doctor to decide.

## Forbidden
- infer numeric values from images
- reverse-engineer p-values from conclusions
- assume common methods were used
- fabricate missing details
- turn hypotheses into findings
- cite papers that were not provided or verified
- describe adapted figures as original unless source and permission are confirmed

## Figure/table source and copyright
For review articles and image-heavy biomedical manuscripts, verify:
- whether each figure is original, adapted, reproduced, or created with tools such as BioRender
- source citation for adapted/reproduced panels
- permission/license status when required
- table source mapping for each summarized study
- whether figure legends accurately disclose adaptation or creation source

If source or permission is unknown, mark `[待医生补充]` and do not claim publication-ready status.

## Evidence map template
```markdown
# Evidence Map

## Major claims
1. Claim:
   Evidence source:
   Strength:
   Can write? yes/no

## Section mapping
- Title:
- Abstract:
- Methods:
- Results:
- Discussion:
- Conclusion:

## Conflicts / hallucination risks
- ...

## Doctor confirmation needed
- ...
```
