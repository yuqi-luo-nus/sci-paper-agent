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
- Reviewer refinement: Potential missing in-text citations despite available references.
- Reviewer refinement: Softened overclaiming language.

# Reference Validation Report

- Status: PASS
- Retrieved count: 224
- Accepted references: 12
- Rejected references: 74

## PubMed Query

(("rotator cuff repair"[Title/Abstract]) AND ("tendon-to-bone"[Title/Abstract] OR "tendon to bone"[Title/Abstract])) OR (("rotator cuff repair"[Title/Abstract]) AND (biomechanical[Title/Abstract] OR biomechanics[Title/Abstract] OR "load to failure"[Title/Abstract])) OR (("suture bridge"[Title/Abstract]) AND ("rotator cuff repair"[Title/Abstract] OR supraspinatus[Title/Abstract])) OR (("double-row"[Title/Abstract] OR "double row"[Title/Abstract]) AND ("rotator cuff repair"[Title/Abstract])) OR ((knotless[Title/Abstract]) AND ("rotator cuff repair"[Title/Abstract] OR supraspinatus[Title/Abstract])) OR ((rabbit[Title/Abstract]) AND ("rotator cuff"[Title/Abstract] OR supraspinatus[Title/Abstract]) AND repair[Title/Abstract]) OR (("supraspinatus tendon"[Title/Abstract]) AND (repair[Title/Abstract] OR healing[Title/Abstract])) OR ((fibrocartilage[Title/Abstract]) AND ("rotator cuff"[Title/Abstract] OR "tendon-to-bone"[Title/Abstract])) OR ((CD31[Title/Abstract] OR vascularity[Title/Abstract]) AND ("rotator cuff"[Title/Abstract] OR "tendon-to-bone"[Title/Abstract])) OR ((MRI[Title/Abstract] OR "signal-to-noise quotient"[Title/Abstract] OR SNQ[Title/Abstract]) AND ("rotator cuff repair"[Title/Abstract]))

## Accepted References
- PMID 37470279: Enhancement of Tendon-to-Bone Healing: Choose a Monophasic or Hierarchical Scaffold?
- PMID 33507808: Enhanced Tendon-to-Bone Healing via IKKβ Inhibition in a Rat Rotator Cuff Model
- PMID 37587547: Partial Articular Supraspinatus Tendon Avulsion Repair and Patch: A Technical Note for Augmenting the Supraspinatus Reinsertion with the Long Head of the Biceps Tendon
- PMID 35996032: Knotted and knotless double row transosseous equivalent repair techniques for arthroscopic rotator cuff repair demonstrate comparable post-operative outcomes
- PMID 37866869: Rip-Stop Fixation Constructs for Rotator Cuff Repair
- PMID 33817988: Rotator cuff anchor repair: Histological changes associated with the recovering mechanical properties in a rabbit model
- PMID 29620913: Into-Tunnel Repair Versus Onto-Surface Repair for Rotator Cuff Tears in a Rabbit Model
- PMID 36515732: Combination of autologous osteochondral and periosteum transplantation effectively promotes fibrocartilage regeneration at the tendon-bone junction of the rotator cuff in rabbits
- PMID 26190097: Rotator cuff repair with a tendon-fibrocartilage-bone composite bridging patch
- PMID 21986052: Arthroscopic transosseous rotator cuff repair
- PMID 31616993: Trans-tendon suture bridge rotator cuff repair with tenotomized pathologic biceps tendon augmentation in high-grade PASTA lesions
- PMID 33681845: Comparison of clinical outcomes between knotted and knotless double-row arthroscopic rotator cuff repairs: a meta-analysis

## Rejected References and Reasons
- PMID 39040569: off-topic keyword: stem cell, exosome (Exosomes derived from tendon stem/progenitor cells enhance tendon-bone interface healing after rotator cuff repair in a rat model)
- PMID 39120049: off-topic keyword: stem cell, extracellular vesicle (Circadian Rhythm-Regulated ADSC-Derived sEVs and a Triphasic Microneedle Delivery System to Enhance Tendon-to-Bone Healing)
- PMID 30477699: off-topic keyword: stem cell (Technologies to Augment Rotator Cuff Repair)
- PMID 40325895: off-topic keyword: stem cell (Remodeling the Senescent Microenvironment for Promoting Osteoporotic Tendon-to-Bone Healing via Synergizing Senolytic Quercetin and Aligned Nanowire-Structured Hydrogels)
- PMID 30583662: off-topic keyword: stem cell ([Progress on tendon-to-bone healing after rotator cuff repair])
- PMID 37897335: off-topic keyword: hedgehog (Hedgehog Activation for Enhanced Rotator Cuff Tendon-to-Bone Healing)
- PMID 28872895: off-topic keyword: stem cell (Hyaluronic Acid Accelerates Tendon-to-Bone Healing After Rotator Cuff Repair)
- PMID 40549875: off-topic keyword: stem cell (An Injectable BMP-2-Releasing Porous Hydrogel Regulating the Paracrine Effects of ADSCs Promotes Tendon-to-Bone Healing in Rotator Cuff Repair)
- PMID 29427745: off-topic keyword: film, films (Enhanced tendon-to-bone repair through adhesive films)
- PMID 31395164: insufficient rotator cuff/tendon-to-bone relevance (Editorial Commentary: Aging and Rotator Cuff Tears)
- PMID 38767289: off-topic keyword: chiral, silicate, film, films (Hierarchical Chiral Calcium Silicate Hydrate Films Promote Vascularization for Tendon-to-Bone Healing)
- PMID 30954100: off-topic keyword: hormone, parathyroid (Editorial Commentary: Teriparatide and Rotator Cuff Healing-Maybe Hormones Can Help Tendons to Heal)
- PMID 35386329: off-topic keyword: stem cell, fatty infiltration (Crimped nanofiber scaffold mimicking tendon-to-bone interface for fatty-infiltrated massive rotator cuff repair)
- PMID 25573661: off-topic keyword: stem cell (Advances in biology and mechanics of rotator cuff repair)
- PMID 29435813: off-topic keyword: fatty infiltration (Expectations Following Rotator Cuff Surgery)
- PMID 24806015: off-topic keyword: fatty infiltration (Factors affecting rotator cuff healing)
- PMID 35688652: insufficient rotator cuff/tendon-to-bone relevance (Clinical outcome and repair integrity after arthroscopic full-thickness rotator cuff repair: Triple-row versus suture-bridge techniques)
- PMID 37236874: insufficient rotator cuff/tendon-to-bone relevance (Comparison of clinical outcome and repair integrity after arthroscopic suture-bridge and triple-row rotator cuff repairs of Fosbury flop tears)
- PMID 31899699: off-topic keyword: fatty infiltration (Rotator Cuff Retears)
- PMID 31966965: off-topic keyword: film (Double-row repair of rotator cuff tears: Comparing tendon contact area between techniques)
- PMID 24792075: off-topic keyword: fatty infiltration (Arthroscopic knotless-anchor rotator cuff repair: a clinical and radiological evaluation)
- PMID 39323815: off-topic keyword: stem cell (Rotator cuff repair with all-suture anchor enhances biomechanical properties and tendon-bone integration in a rabbit model)
- PMID 40320220: off-topic keyword: exosome, extracellular vesicle (Editorial Commentary: Rotator Cuff Repairs Augmented With Exosomes in a Rabbit Model Are Stronger and Histologically Superior to Repairs Performed in Isolation)
- PMID 40979147: insufficient rotator cuff/tendon-to-bone relevance (Animal models for study on rotator cuff healing)
- PMID 40470504: off-topic keyword: stem cell (Bioinspired piezoelectric patch design for sonodynamic therapy: a preclinical mechanistic evaluation of rotator cuff repair and functional regeneration)
- PMID 25592085: off-topic keyword: stem cell (EGR1 induces tenogenic differentiation of tendon stem cells and promotes rabbit rotator cuff repair)
- PMID 38219093: off-topic keyword: drug delivery, fatty infiltration, hormone, parathyroid (Editorial Commentary: Biocomposite Implant Combined With Local Human Recombinant Parathyroid Hormone Enhances the Histological Quality and Biomechanical Strength of Rotator Cuff Repairs)
- PMID 38538703: off-topic keyword: stem cell (Acellular porcine Achilles tendon patch encapsulating tendon-derived stem cells for rotator cuff repair in a rabbit model)
- PMID 37027927: off-topic keyword: fatty infiltration (Radial extracorporeal shockwave therapy reduces pain and promotes proximal tendon healing after rotator cuff repair: Randomized clinical trial)
- PMID 37756152: off-topic keyword: estrogen, testosterone, hormone (Estrogen and testosterone supplementation improves tendon healing and functional recovery after rotator cuff repair)
- PMID 16148361: insufficient rotator cuff/tendon-to-bone relevance (Subscapularis tendon tears)
- PMID 38657023: off-topic keyword: drug delivery (The subacromial bursa modulates tendon healing after rotator cuff injury in rats)
- PMID 39314362: off-topic keyword: hormone (Tenascin C Deletion Impairs Tendon Healing and Functional Recovery After Rotator Cuff Repair)
- PMID 28910993: insufficient rotator cuff/tendon-to-bone relevance (Transtendon repair in partial articular supraspinatus tendon tear)
- PMID 38527620: off-topic keyword: rapamycin (Rapamycin facilitates healing of the tendon-bone interface in an aging rat model of chronic rotator cuff injury)
- PMID 30269221: insufficient rotator cuff/tendon-to-bone relevance (Functional outcomes and repair integrity after arthroscopic repair of partial articular supraspinatus tendon avulsion)
- PMID 22926748: off-topic keyword: fatty infiltration (Retraction of supraspinatus muscle and tendon as predictors of success of rotator cuff repair)
- PMID 39601211: off-topic keyword: hormone (Tenascin C deletion impairs tendon healing and functional recovery after rotator cuff repair)
- PMID 37698466: insufficient rotator cuff/tendon-to-bone relevance (Single-cell RNA sequencing reveals cellular and molecular heterogeneity in fibrocartilaginous enthesis formation)
- PMID 39526494: off-topic keyword: stem cell, drug delivery (Inflammation-Responsive Functional Core-Shell Micro-Hydrogels Promote Rotator Cuff Tendon-To-Bone Healing by Recruiting MSCs and Immuno-Modulating Macrophages in Rats)
- PMID 39189009: off-topic keyword: stem cell, exosome, fatty infiltration (Exosomes derived from bone marrow mesenchymal stem cell preconditioned by low-intensity pulsed ultrasound stimulation promote bone-tendon interface fibrocartilage regeneration and ameliorate rotator cuff fatty infiltration)
- PMID 37981385: off-topic keyword: stem cell (Editorial Commentary: Bone Marrow Stimulation and Losartan Augmentation of Shoulder Rotator Cuff Repair)
- PMID 39565093: off-topic keyword: stem cell, exosome (Kartogenin-Loaded Exosomes Derived From Bone Marrow Mesenchymal Stem Cells Enhance Chondrogenesis and Expedite Tendon Enthesis Healing in a Rat Model of Rotator Cuff Injury)
- PMID 39741471: off-topic keyword: stem cell (Injectable Fibrocartilage-Forming Cores Enhance Bone-Tendon Healing in a Rat Rotator Cuff Model)
- PMID 40901255: off-topic keyword: stem cell, exosome (Research advances in mesenchymal stem cells and related therapies for rotator cuff tendon-to-bone healing)
- PMID 29763517: off-topic keyword: stem cell (Novel engineered tendon-fibrocartilage-bone composite with cyclic tension for rotator cuff repair)
- PMID 40766973: off-topic keyword: stem cell (ZIF-8-loaded decellularized porcine annulus fibrosus bioadhesive enhances rotator cuff tendon-to-bone healing in a rat model)
- PMID 36777256: off-topic keyword: stem cell, exosome (Strategies for promoting tendon-bone healing: Current status and prospects)
- PMID 40847364: off-topic keyword: stem cell (Leptin receptor signaling mediates the distinct tendon-bone interface reconstruction in rotator cuff tears and osteoporosis-comorbid rotator cuff tears)
- PMID 34954379: off-topic keyword: hedgehog (Hedgehog signaling underlying tendon and enthesis development and pathology)
- PMID 39370691: off-topic keyword: stem cell (Engineered Tendon-Fibrocartilage-Bone Composite With Mechanical Stimulation for Augmentation of Rotator Cuff Repair: A Study Using an In Vivo Canine Model With a 6-Month Follow-up)
- PMID 18971048: insufficient rotator cuff/tendon-to-bone relevance (Keeping up with the literature: knee ligament, wrist triangular fibrocartilage tear, and suture bridge rotator cuff technique questions)
- PMID 38000485: off-topic keyword: hormone, parathyroid (Recombinant Human Parathyroid Hormone Biocomposite Promotes Bone-to-Tendon Interface Healing by Enhancing Tenogenesis, Chondrogenesis, and Osteogenesis in a Rabbit Model of Chronic Rotator Cuff Tears)
- PMID 20846766: insufficient rotator cuff/tendon-to-bone relevance (Mechanisms of rotator cuff tendinopathy: intrinsic, extrinsic, or both?)
- PMID 40809349: off-topic keyword: stem cell, exosome, nanoparticle (SHED-derived exosome-mimetics promotes rotator cuff tendon-bone healing via macrophage immunomodulation through NF-κB suppression and autophagy activation)
- PMID 19293165: insufficient rotator cuff/tendon-to-bone relevance (Vascularity and tendon pathology in the rotator cuff: a review of literature and implications for rehabilitation and surgery)
- PMID 27535257: insufficient rotator cuff/tendon-to-bone relevance (Tendon Homeostasis in Hypercholesterolemia)
- PMID 31093655: insufficient rotator cuff/tendon-to-bone relevance (Immunohistochemical features of rotator cuff tendinopathy)
- PMID 32010194: off-topic keyword: stem cell (Biology of Tendon Stem Cells and Tendon in Aging)
- PMID 34042553: off-topic keyword: stem cell (Characterization of murine subacromial bursal-derived cells)
- PMID 18264850: off-topic keyword: stem cell (Biological augmentation of rotator cuff tendon repair)
- PMID 21980023: off-topic keyword: fatty infiltration (Biologic and pharmacologic augmentation of rotator cuff repairs)
- PMID 38225847: off-topic keyword: stem cell ([Study on injectable chitosan hydrogel with tendon-derived stem cells for enhancing rotator cuff tendon-to-bone healing])
- PMID 27554609: off-topic keyword: fatty infiltration (Rotator cuff repair: a review of surgical techniques, animal models, and new technologies under development)
- PMID 41660541: off-topic keyword: stem cell (Optimizing tendon-to-bone healing: a comparative study of intratunnel and anatomical repairs in rotator cuff tears)
- PMID 40088076: off-topic keyword: stem cell, fatty infiltration (Mitochondria Isolated From Bone Mesenchymal Stem Cells Restrain Muscle Disuse Atrophy and Fatty Infiltration After Rotator Cuff Tears)
- PMID 38599194: off-topic keyword: stem cell (Considering the Cellular Landscape in Marrow Stimulation Techniques for Cartilage Repair)
- PMID 37979948: off-topic keyword: stem cell, exosome (Age-different BMSCs-derived exosomes accelerate tendon-bone interface healing in rotator cuff tears model)
- PMID 36874651: insufficient rotator cuff/tendon-to-bone relevance (Re-Tear Rates Following Rotator Cuff Repair Surgery)
- PMID 36567014: insufficient rotator cuff/tendon-to-bone relevance (Clinical outcomes and tendon lengthening after arthroscopic rotator cuff repair)
- PMID 24084435: off-topic keyword: fatty infiltration (Fatty infiltration and rotator cuff atrophy)
- PMID 39420970: off-topic keyword: fatty infiltration (Arthroscopic Repair of Rotator Cuff Tears in Older Adults: A Retrospective Case-Series Study)
- PMID 34988632: off-topic keyword: fatty infiltration (Biceps-incorporating rotator cuff repair with footprint medialization in large-to-massive rotator cuff tears)
- PMID 41209066: off-topic keyword: hormone (The impact of osteoporosis on arthroscopic rotator cuff repair and postoperative tendon-to-bone healing)

# Literature Review Audit

## Literature relevance score
- 39728889: 22
- 38527620: 22
- 25475598: 19
- 30411350: 19
- 40081255: 17
- 37984013: 16
- 39574962: 15
- 32953136: 15
- 27916191: 15
- 37017497: 15
- 40845626: 12
- 32344746: 12
- 18511227: 12
- 37931903: 12
- 40259663: 12
- 9024428: 11
- 40809349: 8
- 37753454: 8
- 25974842: 8
- 40918434: 6
- 29691711: 0
- 41511334: 0
- 38505525: 0
- 30597759: 0
- 32252149: 0
- 26988590: 0

## Citation coverage
- 20/26 references met relevance threshold >= 3.

## Unsupported claims
- No unsupported literature-level claim was automatically flagged.

## Off-topic references
- Biomechanics and mechanical signaling in the ovary: a systematic review.
- The Critical Role of Transcription Factor RUNX2 in Bone Mechanobiology.
- Rapamycin does not alter bone microarchitecture or material properties quality in young-adult and aged female C57BL/6 mice.
- Effect of rapamycin on bone mass and strength in the α2(I)-G610C mouse model of osteogenesis imperfecta.
- Gene Therapy Approach for Intervertebral Disc Degeneration: An Update.
- Pharmacologically Improved Contractility Protects Against Aortic Dissection in Mice With Disrupted Transforming Growth Factor-β Signaling Despite Compromised Extracellular Matrix Properties.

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
