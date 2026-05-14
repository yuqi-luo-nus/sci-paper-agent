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
- Citation grounding: No verified references were selected; citation grounding was skipped.
- Reviewer refinement: Replaced `may inform future translational studies`.
- Reviewer refinement: Replaced `structural maturation`.
- Reviewer refinement: Potential missing in-text citations despite available references.
- Reviewer refinement: Softened overclaiming language.

# Reference Validation Report

- Status: PASS
- Retrieved count: 211
- Accepted references: 12
- Rejected references: 71

## PubMed Query

(("rotator cuff repair"[Title/Abstract]) AND ("tendon-to-bone"[Title/Abstract] OR "tendon to bone"[Title/Abstract])) OR (("rotator cuff repair"[Title/Abstract]) AND (biomechanical[Title/Abstract] OR biomechanics[Title/Abstract] OR "load to failure"[Title/Abstract])) OR (("suture bridge"[Title/Abstract]) AND ("rotator cuff repair"[Title/Abstract] OR supraspinatus[Title/Abstract])) OR (("double-row"[Title/Abstract] OR "double row"[Title/Abstract]) AND ("rotator cuff repair"[Title/Abstract])) OR ((knotless[Title/Abstract]) AND ("rotator cuff repair"[Title/Abstract] OR supraspinatus[Title/Abstract])) OR ((rabbit[Title/Abstract]) AND ("rotator cuff"[Title/Abstract] OR supraspinatus[Title/Abstract]) AND repair[Title/Abstract]) OR (("supraspinatus tendon"[Title/Abstract]) AND (repair[Title/Abstract] OR healing[Title/Abstract])) OR ((fibrocartilage[Title/Abstract]) AND ("rotator cuff"[Title/Abstract] OR "tendon-to-bone"[Title/Abstract])) OR ((CD31[Title/Abstract] OR vascularity[Title/Abstract]) AND ("rotator cuff"[Title/Abstract] OR "tendon-to-bone"[Title/Abstract])) OR ((MRI[Title/Abstract] OR "signal-to-noise quotient"[Title/Abstract] OR SNQ[Title/Abstract]) AND ("rotator cuff repair"[Title/Abstract]))

## Accepted References
- PMID 35536125: H-loop Knotless Double-Row Repair Versus Knotted Suture Bridge for Rotator Cuff Tears: A Biomechanical and Histological Study in an Animal Model
- PMID 28586622: Atelocollagen Enhances the Healing of Rotator Cuff Tendon in Rabbit Model
- PMID 37681499: The Effect of Combining Hyaluronic Acid and Human Dermal Fibroblasts on Tendon Healing
- PMID 34986173: Improved biomechanics in experimental chronic rotator cuff repair after shockwaves is not reflected by bone microarchitecture
- PMID 37866869: Rip-Stop Fixation Constructs for Rotator Cuff Repair
- PMID 21986052: Arthroscopic transosseous rotator cuff repair
- PMID 31616993: Trans-tendon suture bridge rotator cuff repair with tenotomized pathologic biceps tendon augmentation in high-grade PASTA lesions
- PMID 29587870: Supraspinatus tendon repair using anchors: a biomechanical evaluation in the rabbit
- PMID 26190097: Rotator cuff repair with a tendon-fibrocartilage-bone composite bridging patch
- PMID 17574875: Biologic augmentation of rotator cuff tendon repair
- PMID 28149729: Arthroscopic Rotator Cuff Repair: Double-Row Transosseous Equivalent Suture Bridge Technique
- PMID 34101516: Minimum 10-Year Outcomes of Primary Arthroscopic Transosseous-Equivalent Double-Row Rotator Cuff Repair

## Rejected References and Reasons
- PMID 39040569: off-topic keyword: stem cell, exosome (Exosomes derived from tendon stem/progenitor cells enhance tendon-bone interface healing after rotator cuff repair in a rat model)
- PMID 31395164: insufficient rotator cuff/tendon-to-bone relevance (Editorial Commentary: Aging and Rotator Cuff Tears)
- PMID 38767289: off-topic keyword: chiral, silicate, film, films (Hierarchical Chiral Calcium Silicate Hydrate Films Promote Vascularization for Tendon-to-Bone Healing)
- PMID 39120049: off-topic keyword: stem cell, extracellular vesicle (Circadian Rhythm-Regulated ADSC-Derived sEVs and a Triphasic Microneedle Delivery System to Enhance Tendon-to-Bone Healing)
- PMID 32139045: off-topic keyword: stem cell (Editorial Commentary: Rotator Cuff Tendon Healing May Be Enhanced With a Blanket)
- PMID 30583662: off-topic keyword: stem cell ([Progress on tendon-to-bone healing after rotator cuff repair])
- PMID 37897335: off-topic keyword: hedgehog (Hedgehog Activation for Enhanced Rotator Cuff Tendon-to-Bone Healing)
- PMID 38295015: off-topic keyword: fatty infiltration (Aging-Related Rotator Cuff Tears: Molecular Mechanisms and Implications for Clinical Management)
- PMID 40549875: off-topic keyword: stem cell (An Injectable BMP-2-Releasing Porous Hydrogel Regulating the Paracrine Effects of ADSCs Promotes Tendon-to-Bone Healing in Rotator Cuff Repair)
- PMID 27750374: off-topic keyword: stem cell (Advances in biologic augmentation for rotator cuff repair)
- PMID 28872895: off-topic keyword: stem cell (Hyaluronic Acid Accelerates Tendon-to-Bone Healing After Rotator Cuff Repair)
- PMID 38219093: off-topic keyword: drug delivery, fatty infiltration, hormone, parathyroid (Editorial Commentary: Biocomposite Implant Combined With Local Human Recombinant Parathyroid Hormone Enhances the Histological Quality and Biomechanical Strength of Rotator Cuff Repairs)
- PMID 21980023: off-topic keyword: fatty infiltration (Biologic and pharmacologic augmentation of rotator cuff repairs)
- PMID 30477699: off-topic keyword: stem cell (Technologies to Augment Rotator Cuff Repair)
- PMID 29435813: off-topic keyword: fatty infiltration (Expectations Following Rotator Cuff Surgery)
- PMID 24806015: off-topic keyword: fatty infiltration (Factors affecting rotator cuff healing)
- PMID 27916191: off-topic keyword: fatty infiltration (The Rotator Cuff and the Superior Capsule: Why We Need Both)
- PMID 40361184: off-topic keyword: fatty infiltration (Suture tape anchors for enhancing healing in rotator cuff tears: a retrospective cohort study)
- PMID 35688652: insufficient rotator cuff/tendon-to-bone relevance (Clinical outcome and repair integrity after arthroscopic full-thickness rotator cuff repair: Triple-row versus suture-bridge techniques)
- PMID 31899699: off-topic keyword: fatty infiltration (Rotator Cuff Retears)
- PMID 31019557: off-topic keyword: stem cell (Evaluating strategies and outcomes following rotator cuff tears)
- PMID 24792075: off-topic keyword: fatty infiltration (Arthroscopic knotless-anchor rotator cuff repair: a clinical and radiological evaluation)
- PMID 40979147: insufficient rotator cuff/tendon-to-bone relevance (Animal models for study on rotator cuff healing)
- PMID 41431730: off-topic keyword: extracellular vesicle (Turmeric-derived extracellular vesicles loaded microneedle system attenuates rotator cuff degeneration by orchestrating energetic metabolism)
- PMID 41243437: off-topic keyword: fatty infiltration (The Independent Effect of Nerve Injury and Tendon Injury on Rotator Cuff Fatty Infiltration)
- PMID 39323815: off-topic keyword: stem cell (Rotator cuff repair with all-suture anchor enhances biomechanical properties and tendon-bone integration in a rabbit model)
- PMID 37984013: off-topic keyword: stem cell, exosome, nanoparticle (Platelet-rich plasma-derived exosomes promote rotator cuff tendon-bone healing)
- PMID 34421646: off-topic keyword: fatty infiltration (Transcriptional Time Course After Rotator Cuff Tear)
- PMID 35386329: off-topic keyword: stem cell, fatty infiltration (Crimped nanofiber scaffold mimicking tendon-to-bone interface for fatty-infiltrated massive rotator cuff repair)
- PMID 36684112: off-topic keyword: stem cell (Tissue-engineered tendon nano-constructs for repair of chronic rotator cuff tears in large animal models)
- PMID 40320220: off-topic keyword: exosome, extracellular vesicle (Editorial Commentary: Rotator Cuff Repairs Augmented With Exosomes in a Rabbit Model Are Stronger and Histologically Superior to Repairs Performed in Isolation)
- PMID 37027927: off-topic keyword: fatty infiltration (Radial extracorporeal shockwave therapy reduces pain and promotes proximal tendon healing after rotator cuff repair: Randomized clinical trial)
- PMID 28910993: insufficient rotator cuff/tendon-to-bone relevance (Transtendon repair in partial articular supraspinatus tendon tear)
- PMID 38657023: off-topic keyword: drug delivery (The subacromial bursa modulates tendon healing after rotator cuff injury in rats)
- PMID 35931330: insufficient rotator cuff/tendon-to-bone relevance (Review of human supraspinatus tendon mechanics. Part I: fatigue damage accumulation and failure)
- PMID 36111482: off-topic keyword: film, films ([Evaluation methods of postoperative healing of supraspinatus tendon tear])
- PMID 36113007: insufficient rotator cuff/tendon-to-bone relevance (Compound betamethasone in the treatment of pain after supraspinatus tendon repair)
- PMID 26796791: insufficient rotator cuff/tendon-to-bone relevance ([PASTA-lesions--debridement versus repair])
- PMID 32324303: insufficient rotator cuff/tendon-to-bone relevance (Ultrasound Findings Aid Decisions to Repair Partial Articular Supraspinatus Tendon Avulsion)
- PMID 41476411: off-topic keyword: exosome (Purified Exosome Product Enhances Tendon-Bone Healing in a Rat Rotator Cuff Repair Model)
- PMID 20458629: insufficient rotator cuff/tendon-to-bone relevance (Infraspinatus and supraspinatus tendon strain explained using multiple regression models)
- PMID 39007033: off-topic keyword: stem cell (Comparative effect of skeletal stem cells versus bone marrow mesenchymal stem cells on rotator cuff tendon-bone healing)
- PMID 37756152: off-topic keyword: estrogen, testosterone, hormone (Estrogen and testosterone supplementation improves tendon healing and functional recovery after rotator cuff repair)
- PMID 37698466: insufficient rotator cuff/tendon-to-bone relevance (Single-cell RNA sequencing reveals cellular and molecular heterogeneity in fibrocartilaginous enthesis formation)
- PMID 34954379: off-topic keyword: hedgehog (Hedgehog signaling underlying tendon and enthesis development and pathology)
- PMID 36777256: off-topic keyword: stem cell, exosome (Strategies for promoting tendon-bone healing: Current status and prospects)
- PMID 39189009: off-topic keyword: stem cell, exosome, fatty infiltration (Exosomes derived from bone marrow mesenchymal stem cell preconditioned by low-intensity pulsed ultrasound stimulation promote bone-tendon interface fibrocartilage regeneration and ameliorate rotator cuff fatty infiltration)
- PMID 29195923: off-topic keyword: stem cell (Calcific tendonitis of the rotator cuff: From formation to resorption)
- PMID 40548746: insufficient rotator cuff/tendon-to-bone relevance (Compressive Graft Fit Promotes Tendon-to-Bone Integration After Anterior Cruciate Ligament Reconstruction)
- PMID 18264850: off-topic keyword: stem cell (Biological augmentation of rotator cuff tendon repair)
- PMID 39526494: off-topic keyword: stem cell, drug delivery (Inflammation-Responsive Functional Core-Shell Micro-Hydrogels Promote Rotator Cuff Tendon-To-Bone Healing by Recruiting MSCs and Immuno-Modulating Macrophages in Rats)
- PMID 39741471: off-topic keyword: stem cell (Injectable Fibrocartilage-Forming Cores Enhance Bone-Tendon Healing in a Rat Rotator Cuff Model)
- PMID 35694228: off-topic keyword: stem cell, extracellular vesicle, fatty infiltration (Advances in Stem Cell Therapies for Rotator Cuff Injuries)
- PMID 33888287: insufficient rotator cuff/tendon-to-bone relevance (Negative impact of disuse and unloading on tendon enthesis structure and function)
- PMID 40901255: off-topic keyword: stem cell, exosome (Research advances in mesenchymal stem cells and related therapies for rotator cuff tendon-to-bone healing)
- PMID 39326562: off-topic keyword: stem cell, exosome (M2 Macrophage-Derived Exosomes Promote Tendon-to-Bone Healing by Alleviating Cellular Senescence in Aged Rats)
- PMID 29763517: off-topic keyword: stem cell (Novel engineered tendon-fibrocartilage-bone composite with cyclic tension for rotator cuff repair)
- PMID 40115882: off-topic keyword: stem cell (3D bioprinted multi-layered cell constructs with gradient core-shell interface for tendon-to-bone tissue regeneration)
- PMID 20846766: insufficient rotator cuff/tendon-to-bone relevance (Mechanisms of rotator cuff tendinopathy: intrinsic, extrinsic, or both?)
- PMID 31093655: insufficient rotator cuff/tendon-to-bone relevance (Immunohistochemical features of rotator cuff tendinopathy)
- PMID 32010194: off-topic keyword: stem cell (Biology of Tendon Stem Cells and Tendon in Aging)
- PMID 27554609: off-topic keyword: fatty infiltration (Rotator cuff repair: a review of surgical techniques, animal models, and new technologies under development)
- PMID 40809349: off-topic keyword: stem cell, exosome, nanoparticle (SHED-derived exosome-mimetics promotes rotator cuff tendon-bone healing via macrophage immunomodulation through NF-κB suppression and autophagy activation)
- PMID 28502669: off-topic keyword: stem cell (Biomimetic tendon extracellular matrix composite gradient scaffold enhances ligament-to-bone junction reconstruction)
- PMID 34754735: off-topic keyword: stem cell (Arthroscopic Biological Augmentation for Massive Rotator Cuff Tears: The Biceps-Cuff-Bursa Composite Repair)
- PMID 33418763: off-topic keyword: stem cell (Regenerative Engineering of the Rotator Cuff of the Shoulder)
- PMID 31808573: off-topic keyword: fatty infiltration (Beige FAPs Transplantation Improves Muscle Quality and Shoulder Function After Massive Rotator Cuff Tears)
- PMID 36874651: insufficient rotator cuff/tendon-to-bone relevance (Re-Tear Rates Following Rotator Cuff Repair Surgery)
- PMID 24084435: off-topic keyword: fatty infiltration (Fatty infiltration and rotator cuff atrophy)
- PMID 39420970: off-topic keyword: fatty infiltration (Arthroscopic Repair of Rotator Cuff Tears in Older Adults: A Retrospective Case-Series Study)
- PMID 39914736: off-topic keyword: fatty infiltration (Predicting rotator cuff retear after arthroscopic repair: a lipoprotein-based model)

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
