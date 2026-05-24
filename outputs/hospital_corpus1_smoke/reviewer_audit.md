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
- Removed manuscript line containing banned phrase(s): should remain limited, should remain
- Removed manuscript line containing banned phrase(s): should remain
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
- Citation grounding: No verified references were selected; citation grounding was skipped.
- Reviewer refinement: Replaced `structural maturation`.
- Reviewer refinement: Softened overclaiming language.

# Reference Validation Report

- Status: PUBMED_RETRIEVAL_FAILED
- Retrieved count: 0
- Accepted references: 0
- Rejected references: 1

## PubMed Query

(("rotator cuff repair"[Title/Abstract]) AND ("tendon-to-bone"[Title/Abstract] OR "tendon to bone"[Title/Abstract])) OR (("rotator cuff repair"[Title/Abstract]) AND (biomechanical[Title/Abstract] OR biomechanics[Title/Abstract] OR "load to failure"[Title/Abstract])) OR (("suture bridge"[Title/Abstract]) AND ("rotator cuff repair"[Title/Abstract] OR supraspinatus[Title/Abstract])) OR (("double-row"[Title/Abstract] OR "double row"[Title/Abstract]) AND ("rotator cuff repair"[Title/Abstract])) OR ((knotless[Title/Abstract]) AND ("rotator cuff repair"[Title/Abstract] OR supraspinatus[Title/Abstract])) OR ((rabbit[Title/Abstract]) AND ("rotator cuff"[Title/Abstract] OR supraspinatus[Title/Abstract]) AND repair[Title/Abstract]) OR (("supraspinatus tendon"[Title/Abstract]) AND (repair[Title/Abstract] OR healing[Title/Abstract])) OR ((fibrocartilage[Title/Abstract]) AND ("rotator cuff"[Title/Abstract] OR "tendon-to-bone"[Title/Abstract])) OR ((CD31[Title/Abstract] OR vascularity[Title/Abstract]) AND ("rotator cuff"[Title/Abstract] OR "tendon-to-bone"[Title/Abstract])) OR ((MRI[Title/Abstract] OR "signal-to-noise quotient"[Title/Abstract] OR SNQ[Title/Abstract]) AND ("rotator cuff repair"[Title/Abstract]))

## Accepted References

## Rejected References and Reasons
- PMID : PubMed retrieval failed: NCBI E-utilities request failed: HTTPSConnectionPool(host='eutils.ncbi.nlm.nih.gov', port=443): Max retries exceeded with url: /entrez/eutils/efetch.fcgi?db=pubmed&id=37545569%2C40676668%2C17574875%2C37867219%2C20727196%2C31401128%2C28792082%2C41482071%2C24500915%2C22011882%2C31194057%2C30696479%2C24409812%2C24485111%2C39876582%2C32989199%2C12957558%2C26912283%2C22374944%2C32299772%2C41660541%2C25911389%2C31536372%2C30453215%2C32700497%2C21705172%2C40697287%2C39933685%2C41397807%2C17448699%2C11694920%2C21327764%2C17210431%2C28149729%2C38538703%2C37811506%2C34778485%2C16260468%2C26456434%2C32566858%2C24279017%2C19663651%2C27500782%2C26851271%2C21146445%2C34116193%2C28606577%2C25416099%2C39299643%2C31413684%2C41072716%2C33681845%2C33897889%2C37499368%2C41785459%2C22951762%2C39157255%2C36947666%2C15650666%2C38619003%2C25819324%2C23375878%2C23040552%2C35536125%2C32272201%2C41425332%2C30625277%2C27090262%2C31485401%2C31561236%2C39574962%2C36375872%2C32953136%2C29039871%2C36951620%2C26866316%2C29435813%2C33384094%2C35646565%2C31565664&retmode=xml&rettype=abstract&tool=sci5_reference_retriever (Caused by NameResolutionError("HTTPSConnection(host='eutils.ncbi.nlm.nih.gov', port=443): Failed to resolve 'eutils.ncbi.nlm.nih.gov' ([Errno 11001] getaddrinfo failed)")) ()

## Literature integration
- No selected references were provided; Introduction and Discussion use non-citation-specific literature synthesis only.
- References require manual verification or PubMed integration.
- References are unverified candidates and require PubMed/manual verification before submission.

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
