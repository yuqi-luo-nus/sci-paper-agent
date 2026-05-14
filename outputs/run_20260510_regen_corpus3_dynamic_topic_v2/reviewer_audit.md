# Reviewer Audit

- Study type: Clinical observational study
- Reporting guideline: STROBE
- Readiness: Level 3: full draft with audit flags
- Score: 90/100

## Missing or Unverified Items
- 缺少伦理批准/IACUC/IRB 信息。
- 缺少已核验参考文献列表。
- Protocol detail missing: rabbit strain.
- Protocol detail missing: randomization method.
- Protocol detail missing: anesthesia.
- Protocol detail missing: suture material.
- Protocol detail missing: loading speed.
- Protocol detail missing: MRI parameters.
- Protocol detail missing: microscope magnification.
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
- Removed prompt/template leakage from manuscript output.
- Removed prompt/template leakage from manuscript output.
- Removed prompt/template leakage from manuscript output.
- Removed prompt/template leakage from manuscript output.
- Removed prompt/template leakage from manuscript output.
- Removed prompt/template leakage from manuscript output.
- Removed prompt/template leakage from manuscript output.
- Removed prompt/template leakage from manuscript output.
- Removed manuscript line containing banned phrase(s): 缺失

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
- image detected: 7 markdown image tag(s)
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

## Results uncertainty transferred from manuscript
- Direction and exact source figure/table for stiffness could not be determined automatically.
- Methods missing detail: rabbit strain
- Methods missing detail: randomization method
- Methods missing detail: anesthesia
- Methods missing detail: suture material
- Methods missing detail: loading speed
- Methods missing detail: MRI parameters
- Methods missing detail: microscope magnification
- Methods missing detail: statistical software
- Methods missing detail: statistical tests
- Discussion guard: Removed unsupported mechanism involving `gene expression`.
- Citation grounding: No verified references were selected; citation grounding was skipped.
- Reviewer refinement: Replaced `may inform future translational studies`.
- Reviewer refinement: Replaced `structural maturation`.
- Reviewer refinement: Replaced `important modifiable factor`.
- Reviewer refinement: Potential missing in-text citations despite available references.

# Reference Validation Report

- Status: PASS
- Retrieved count: 175
- Accepted references: 12
- Rejected references: 49

## PubMed Query

(("rotator cuff"[Title/Abstract]) AND ("fatty infiltration"[Title/Abstract]) AND (rapamycin[Title/Abstract] OR mTOR[Title/Abstract])) OR ((rapamycin[Title/Abstract]) AND (nanoparticle[Title/Abstract] OR nanoparticles[Title/Abstract] OR delivery[Title/Abstract]) AND tendon[Title/Abstract]) OR (("rotator cuff tear"[Title/Abstract]) AND ("fatty infiltration"[Title/Abstract] OR "muscle atrophy"[Title/Abstract])) OR (("rotator cuff"[Title/Abstract]) AND (PCL[Title/Abstract] OR PEG[Title/Abstract] OR polycaprolactone[Title/Abstract])) OR (("tendon-to-bone"[Title/Abstract] OR "tendon to bone"[Title/Abstract]) AND (rapamycin[Title/Abstract] OR nanoparticle[Title/Abstract])) OR (("rotator cuff"[Title/Abstract]) AND (MRI[Title/Abstract] OR "signal-to-noise quotient"[Title/Abstract] OR SNQ[Title/Abstract])) OR (("rotator cuff"[Title/Abstract]) AND (biomechanical[Title/Abstract] OR stiffness[Title/Abstract] OR "maximum load"[Title/Abstract])) OR ((adipogenesis[Title/Abstract] OR PPAR[Title/Abstract] OR "C/EBP"[Title/Abstract]) AND (rapamycin[Title/Abstract] OR mTOR[Title/Abstract])) OR ((supraspinatus[Title/Abstract]) AND ("fatty infiltration"[Title/Abstract] OR atrophy[Title/Abstract])) OR ((rapamycin[Title/Abstract]) AND ("controlled release"[Title/Abstract] OR sustained-release[Title/Abstract]) AND nanoparticle[Title/Abstract])

## Accepted References
- PMID 39732387: Metformin inhibits muscle atrophy through the PI3K/AKT/mTOR pathway in a rat model of acute rotator cuff tears
- PMID 23239524: mTOR regulates fatty infiltration through SREBP-1 and PPARγ after a combined massive rotator cuff tear and suprascapular nerve injury in rats
- PMID 25974842: Rat rotator cuff muscle responds differently from hindlimb muscle to a combined tendon-nerve injury
- PMID 39704218: NEDD4 enhances bone‑tendon healing in rotator cuff tears by reducing fatty infiltration
- PMID 34421646: Transcriptional Time Course After Rotator Cuff Tear
- PMID 37027927: Radial extracorporeal shockwave therapy reduces pain and promotes proximal tendon healing after rotator cuff repair: Randomized clinical trial
- PMID 36199502: Fatty infiltration in the intact supraspinatus tendon; a normal physiological response with increasing age and female gender
- PMID 35940739: Editorial Commentary: Rotator Cuff Repairs Fail at an Alarmingly High Rate During Long-Term Follow-Up: Graft Augmentation and Biologics May Improve Future Outcomes
- PMID 24875732: Upregulation of transforming growth factor-β signaling in a rat model of rotator cuff tears
- PMID 38707576: Quantitative evaluation of natural progression of fatty infiltration and muscle atrophy in chronic rotator cuff tears without tear extension using magnetic resonance imaging
- PMID 32603896: Relationship between fatty infiltration and gene expression in patients with medium rotator cuff tear
- PMID 40938084: GLP-1RA Reduces Supraspinatus Fatty Infiltration and Promotes Functional Recovery in a Rat Model of Rotator Cuff Repair

## Rejected References and Reasons
- PMID 27160936: insufficient rapamycin/nanoparticle rotator cuff relevance (Immunobiological factors aggravating the fatty infiltration on tendons and muscles in rotator cuff lesions)
- PMID 38586878: insufficient rapamycin/nanoparticle rotator cuff relevance (Metformin mitigates adipogenesis of fibro-adipogenic progenitors after rotator cuff tears via activating mTOR/ULK1-mediated autophagy)
- PMID 37931903: off-topic keyword: stem cell (Local Injection of Rapamycin-Loaded Pcl-Peg Nanoparticles for Enhanced Tendon Healing in Rotator Cuff Tears via Simultaneously Reducing Fatty Infiltration and Drug Toxicity)
- PMID 30485753: insufficient rapamycin/nanoparticle rotator cuff relevance (The Rotator Cuff Healing Index: A New Scoring System to Predict Rotator Cuff Healing After Surgical Repair)
- PMID 23040548: insufficient rapamycin/nanoparticle rotator cuff relevance (Epidemiology, natural history, and indications for treatment of rotator cuff tears)
- PMID 32241656: insufficient rapamycin/nanoparticle rotator cuff relevance (MR Imaging of the Rotator Cuff)
- PMID 24433628: insufficient rapamycin/nanoparticle rotator cuff relevance (Relationship between massive chronic rotator cuff tear pattern and loss of active shoulder range of motion)
- PMID 37621014: off-topic keyword: hormone, parathyroid (Parathyroid Hormone Inhibits Fatty Infiltration and Muscle Atrophy After Rotator Cuff Tear by Browning of Fibroadipogenic Progenitors in a Rodent Model)
- PMID 32747057: insufficient rapamycin/nanoparticle rotator cuff relevance (Editorial Commentary: Rotator Cuff Tear: Know When Not to Operate So You Don't Make It Worse)
- PMID 27916191: insufficient rapamycin/nanoparticle rotator cuff relevance (The Rotator Cuff and the Superior Capsule: Why We Need Both)
- PMID 20926731: insufficient rapamycin/nanoparticle rotator cuff relevance (Suprascapular neuropathy)
- PMID 35638644: insufficient rapamycin/nanoparticle rotator cuff relevance (Tendon transfers for massive rotator cuff tears)
- PMID 32681307: insufficient rapamycin/nanoparticle rotator cuff relevance (Factors Influencing the Reparability and Healing Rates of Rotator Cuff Tears)
- PMID 28461921: insufficient rapamycin/nanoparticle rotator cuff relevance (Classification of full-thickness rotator cuff lesions: a review)
- PMID 33428447: insufficient rapamycin/nanoparticle rotator cuff relevance (Retinoic Acid Receptor Agonists Suppress Muscle Fatty Infiltration in Mice)
- PMID 38219093: off-topic keyword: hormone, parathyroid (Editorial Commentary: Biocomposite Implant Combined With Local Human Recombinant Parathyroid Hormone Enhances the Histological Quality and Biomechanical Strength of Rotator Cuff Repairs)
- PMID 40918434: off-topic keyword: stem cell (Enhanced rotator cuff tendon-bone interface regeneration with injectable manganese-based mesoporous silica nanoparticle-loaded dual crosslinked hydrogels)
- PMID 31588948: off-topic keyword: stem cell (Pro-chondrogenic and immunomodulatory melatonin-loaded electrospun membranes for tendon-to-bone healing)
- PMID 39580676: off-topic keyword: stem cell (Electrohydrodynamic-Printed Dual-Triphase Microfibrous Scaffolds Reshaping the Lipidomic Profile for Enthesis Healing in a Rat Rotator Cuff Repair Model)
- PMID 31090359: off-topic keyword: stem cell ([Electrospun polycaprolactone/collagen type Ⅰnanofibers oriented patch for rotator cuff repairing])
- PMID 35514830: off-topic keyword: stem cell (Enhancement of rotator cuff tendon-bone healing using combined aligned electrospun fibrous membranes and kartogenin)
- PMID 39851055: off-topic keyword: stem cell (3D-Printed PCL Scaffolds Loaded with bFGF and BMSCs Enhance Tendon-Bone Healing in Rat Rotator Cuff Tears by Immunomodulation and Osteogenesis Promotion)
- PMID 31441908: off-topic keyword: stem cell, film, films (Bioactive LbL-assembled multilayer nanofilms upregulate tenogenesis and angiogenesis enabling robust healing of degenerative rotator cuff tendons in vivo)
- PMID 40809349: off-topic keyword: stem cell, exosome (SHED-derived exosome-mimetics promotes rotator cuff tendon-bone healing via macrophage immunomodulation through NF-κB suppression and autophagy activation)
- PMID 36645050: off-topic keyword: extracellular vesicle (Evaluation of the Potential of Umbilical Cord Mesenchymal Stromal Cell-Derived Small Extracellular Vesicles to Improve Rotator Cuff Healing: A Pilot Ovine Study)
- PMID 40081255: off-topic keyword: stem cell (Evaluation of the management of rotator cuff injuries utilising superparamagnetic iron oxide tracking stem cells)
- PMID 38529236: insufficient rapamycin/nanoparticle rotator cuff relevance (Partial rotator cuff tears: algorithmic approach to treatment)
- PMID 36874651: insufficient rapamycin/nanoparticle rotator cuff relevance (Re-Tear Rates Following Rotator Cuff Repair Surgery)
- PMID 32296030: off-topic keyword: stem cell, exosome, hedgehog (Targeting cancer stem cell pathways for cancer therapy)
- PMID 35903083: off-topic keyword: hormone (Pathobiology of the Klotho Antiaging Protein and Therapeutic Considerations)
- PMID 30420624: off-topic keyword: hormone (Metabolic reprogramming of natural killer cells in obesity limits antitumor responses)
- PMID 38091839: off-topic keyword: exosome (The current and emerging Klotho-enhancement strategies)
- PMID 28585197: insufficient rapamycin/nanoparticle rotator cuff relevance (Human Protein Kinases and Obesity)
- PMID 41462496: insufficient rapamycin/nanoparticle rotator cuff relevance (The downregulation of RIZ1 activates the AKT/mTOR in pregnant women with obesity)
- PMID 27974395: insufficient rapamycin/nanoparticle rotator cuff relevance (Lamins and metabolism)
- PMID 26700098: insufficient rapamycin/nanoparticle rotator cuff relevance (Recent Advances in Adipose mTOR Signaling and Function: Therapeutic Prospects)
- PMID 26241026: insufficient rapamycin/nanoparticle rotator cuff relevance (The role of mTOR in lipid homeostasis and diabetes progression)
- PMID 26185979: insufficient rapamycin/nanoparticle rotator cuff relevance (The Roles of mTOR Complexes in Lipid Metabolism)
- PMID 39287853: insufficient rapamycin/nanoparticle rotator cuff relevance (Protein Kinases in Obesity, and the Kinase-Targeted Therapy)
- PMID 25109278: off-topic keyword: hormone (Influence of mTOR in energy and metabolic homeostasis)
- PMID 37793000: off-topic keyword: stem cell (Senescence-associated inflammation and inhibition of adipogenesis in subcutaneous fat in Werner syndrome)
- PMID 37438882: insufficient rapamycin/nanoparticle rotator cuff relevance (AMPK/mTOR pathway significance in healthy liver and non-alcoholic fatty liver disease and its progression)
- PMID 39189009: off-topic keyword: stem cell, exosome (Exosomes derived from bone marrow mesenchymal stem cell preconditioned by low-intensity pulsed ultrasound stimulation promote bone-tendon interface fibrocartilage regeneration and ameliorate rotator cuff fatty infiltration)
- PMID 39697518: insufficient rapamycin/nanoparticle rotator cuff relevance (Supraspinous Fossa: Anatomy and Pathology)
- PMID 18451386: insufficient rapamycin/nanoparticle rotator cuff relevance (Humeral insertion of the supraspinatus and infraspinatus. New anatomical findings regarding the footprint of the rotator cuff)
- PMID 41243437: insufficient rapamycin/nanoparticle rotator cuff relevance (The Independent Effect of Nerve Injury and Tendon Injury on Rotator Cuff Fatty Infiltration)
- PMID 39435630: off-topic keyword: stem cell (Single-nucleus transcriptomics reveals subsets of degenerative myonuclei after rotator cuff tear-induced muscle atrophy)
- PMID 39711606: insufficient rapamycin/nanoparticle rotator cuff relevance (Factors Associated With Supraspinatus Atrophy in Patients 50 Years and Older With Atraumatic Shoulder Pain)
- PMID 8677829: insufficient rapamycin/nanoparticle rotator cuff relevance (Rotator cuff disorders)

## Figure Module Audit

- Extracted figures: 7
- Results-ready quantitative figure sentences: 3
- Missing scale bars: Figure 6
- Missing legends: None detected
- Missing figure files: None detected
- Inconsistent P value style: None detected
- Unresolved abbreviations: None detected
- Quantitative claims not written into manuscript:
  - Figure 1: descriptive figure; no quantitative Results sentence generated.
  - Figure 2: descriptive figure; no quantitative Results sentence generated.
  - Figure 7: descriptive figure; no quantitative Results sentence generated.
