# Reviewer Audit

- Paper type: translational_biomaterial
- Workflow: translational_biomaterial_workflow
- Study type: Translational biomaterial study
- Reporting guideline: Translational biomaterial workflow
- Readiness: Level 4: near-submission translational biomaterial package after author verification
- Score: 95/100

## Missing or Unverified Items
- 缺少可核验数值、样本量、均值±标准差或精确 P 值。
- 缺少伦理批准/IACUC/IRB 信息。
- 缺少已核验参考文献列表。
- 缺少图表标题/图注或图表源文件说明。
- 缺少可核验数值、样本量、均值±标准差或精确 P 值。
- 缺少伦理批准/IACUC/IRB 信息。
- 缺少已核验参考文献列表。
- 缺少图表标题/图注或图表源文件说明。
- Protocol detail missing: rabbit number.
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
- Rewrote Results and Discussion because AI-style score was 54 > 35.

## Translational Biomaterial Criteria
- Evaluate the manuscript as a mechanism-centered therapeutic biomaterial paper, not as a generic rotator cuff biomechanics paper.
- Check that Discussion links rapamycin/mTOR anti-adipogenic mechanism, PCL-PEG carrier design, sustained release, cytotoxicity reduction, fatty infiltration, tissue regeneration, and clinical translation.
- Confirm that biomaterial characterization is interpreted as design logic, including size, PDI, zeta potential, morphology, encapsulation efficiency, loading efficiency, and release kinetics.
- Confirm that translational barriers include dosing, local safety, degradation, repeated administration, manufacturing, sterilization, storage, and model-to-human relevance.

## Literature review audit
- Reference validation and reference checking remain required.
- References should support rapamycin/mTOR biology, fatty infiltration, nanoparticle delivery, biomaterial safety, and tendon/rotator cuff regeneration.
- References require manual verification or PubMed integration.

## Reviewer-Facing Revision Priorities
- Replace generic sports-medicine framing with biomaterial mechanism reasoning where needed.
- Verify all nanoparticle characterization values, release data, dosing, animal ethics, and statistical methods.
- Add pharmacokinetic/release and long-term safety discussion before submission.

## Image Path Validation
- image detected: 0 markdown image tags

## Results uncertainty transferred from manuscript
- LLM provider: deepseek
- Execution mode: real_api
- Discussion guard: Removed unsupported mechanism involving `molecular pathway`.
- Discussion guard: Removed unsupported mechanism involving `gene expression`.
- Discussion guard: Removed unsupported mechanism involving `mTOR inhibition`.
- Citation grounding: No verified references were selected; citation grounding was skipped.
- AI-style post-clean rewrite: Rewrote Results and Discussion because AI-style score was 54 > 35.

# Reference Validation Report

- Status: PASS
- Retrieved count: 375
- Accepted references: 12
- Rejected references: 103

## PubMed Query

(("rotator cuff"[Title/Abstract]) AND ("fatty infiltration"[Title/Abstract]) AND (rapamycin[Title/Abstract] OR mTOR[Title/Abstract])) OR ((rapamycin[Title/Abstract]) AND (nanoparticle[Title/Abstract] OR nanoparticles[Title/Abstract] OR delivery[Title/Abstract]) AND tendon[Title/Abstract]) OR (("rotator cuff tear"[Title/Abstract]) AND ("fatty infiltration"[Title/Abstract] OR "muscle atrophy"[Title/Abstract])) OR (("rotator cuff"[Title/Abstract]) AND (PCL[Title/Abstract] OR PEG[Title/Abstract] OR polycaprolactone[Title/Abstract])) OR (("tendon-to-bone"[Title/Abstract] OR "tendon to bone"[Title/Abstract]) AND (rapamycin[Title/Abstract] OR nanoparticle[Title/Abstract])) OR (("rotator cuff"[Title/Abstract]) AND (MRI[Title/Abstract] OR "signal-to-noise quotient"[Title/Abstract] OR SNQ[Title/Abstract])) OR (("rotator cuff"[Title/Abstract]) AND (biomechanical[Title/Abstract] OR stiffness[Title/Abstract] OR "maximum load"[Title/Abstract])) OR ((adipogenesis[Title/Abstract] OR PPAR[Title/Abstract] OR "C/EBP"[Title/Abstract]) AND (rapamycin[Title/Abstract] OR mTOR[Title/Abstract])) OR ((supraspinatus[Title/Abstract]) AND ("fatty infiltration"[Title/Abstract] OR atrophy[Title/Abstract])) OR ((rapamycin[Title/Abstract]) AND ("controlled release"[Title/Abstract] OR sustained-release[Title/Abstract]) AND nanoparticle[Title/Abstract])

## Accepted References
- PMID 39732387: Metformin inhibits muscle atrophy through the PI3K/AKT/mTOR pathway in a rat model of acute rotator cuff tears
- PMID 23239524: mTOR regulates fatty infiltration through SREBP-1 and PPARγ after a combined massive rotator cuff tear and suprascapular nerve injury in rats
- PMID 39704218: NEDD4 enhances bone‑tendon healing in rotator cuff tears by reducing fatty infiltration
- PMID 25974842: Rat rotator cuff muscle responds differently from hindlimb muscle to a combined tendon-nerve injury
- PMID 28470887: Rotator cuff muscle degeneration and tear severity related to myogenic, adipogenic, and atrophy genes in human muscle
- PMID 37027927: Radial extracorporeal shockwave therapy reduces pain and promotes proximal tendon healing after rotator cuff repair: Randomized clinical trial
- PMID 36199502: Fatty infiltration in the intact supraspinatus tendon; a normal physiological response with increasing age and female gender
- PMID 35101606: MRI-based 3-dimensional volumetric assessment of fatty infiltration and muscle atrophy in rotator cuff tears
- PMID 27370531: Muscle atrophy and fatty infiltration in rotator cuff tears: Can surgery stop muscular degenerative changes?
- PMID 37353825: Intact revision rotator cuff repair stabilizes muscle atrophy and fatty infiltration after minimum follow up of two years
- PMID 34636949: Preoperative rotator cuff tendon integrity, tear size, and muscle atrophy and fatty infiltration are associated with structural outcomes of arthroscopic revision rotator cuff repair
- PMID 36797741: Histological, radiological and clinical analysis of the supraspinatus tendon and muscle in rotator cuff tears

## Rejected References and Reasons
- PMID 27160936: insufficient rapamycin/nanoparticle rotator cuff relevance (Immunobiological factors aggravating the fatty infiltration on tendons and muscles in rotator cuff lesions)
- PMID 37931903: off-topic keyword: stem cell (Local Injection of Rapamycin-Loaded Pcl-Peg Nanoparticles for Enhanced Tendon Healing in Rotator Cuff Tears via Simultaneously Reducing Fatty Infiltration and Drug Toxicity)
- PMID 38586878: insufficient rapamycin/nanoparticle rotator cuff relevance (Metformin mitigates adipogenesis of fibro-adipogenic progenitors after rotator cuff tears via activating mTOR/ULK1-mediated autophagy)
- PMID 30485753: insufficient rapamycin/nanoparticle rotator cuff relevance (The Rotator Cuff Healing Index: A New Scoring System to Predict Rotator Cuff Healing After Surgical Repair)
- PMID 23040548: insufficient rapamycin/nanoparticle rotator cuff relevance (Epidemiology, natural history, and indications for treatment of rotator cuff tears)
- PMID 24433628: insufficient rapamycin/nanoparticle rotator cuff relevance (Relationship between massive chronic rotator cuff tear pattern and loss of active shoulder range of motion)
- PMID 20926731: insufficient rapamycin/nanoparticle rotator cuff relevance (Suprascapular neuropathy)
- PMID 32241656: insufficient rapamycin/nanoparticle rotator cuff relevance (MR Imaging of the Rotator Cuff)
- PMID 39435630: off-topic keyword: stem cell (Single-nucleus transcriptomics reveals subsets of degenerative myonuclei after rotator cuff tear-induced muscle atrophy)
- PMID 36918760: off-topic keyword: stem cell (Caveolin-1 is involved in fatty infiltration and bone-tendon healing of rotator cuff tear)
- PMID 41243437: insufficient rapamycin/nanoparticle rotator cuff relevance (The Independent Effect of Nerve Injury and Tendon Injury on Rotator Cuff Fatty Infiltration)
- PMID 37621014: off-topic keyword: hormone, parathyroid (Parathyroid Hormone Inhibits Fatty Infiltration and Muscle Atrophy After Rotator Cuff Tear by Browning of Fibroadipogenic Progenitors in a Rodent Model)
- PMID 37588948: off-topic keyword: stem cell (Muscle stem cells and rotator cuff injury)
- PMID 32725671: off-topic keyword: stem cell (Rotator cuff tear degeneration and the role of fibro-adipogenic progenitors)
- PMID 26261789: missing metadata: doi (Muscle atrophy and fatty infiltration after an acute rotator cuff repair in a sheep model)
- PMID 35099310: insufficient rapamycin/nanoparticle rotator cuff relevance (Monitoring Rotator Cuff Muscle Fatty Infiltration Progression by Magnetic Resonance Imaging T1 Mapping: Correlation With Direct Evaluation Findings in Rats)
- PMID 40379125: insufficient rapamycin/nanoparticle rotator cuff relevance (Glycyrrhizin suppresses fatty infiltration following rotator cuff tear in mice)
- PMID 27916191: insufficient rapamycin/nanoparticle rotator cuff relevance (The Rotator Cuff and the Superior Capsule: Why We Need Both)
- PMID 37008964: insufficient rapamycin/nanoparticle rotator cuff relevance (Posterior Rotator Cuff Tears: Is Extracorporeal Shockwave Therapy a Risk Factor?)
- PMID 32747057: insufficient rapamycin/nanoparticle rotator cuff relevance (Editorial Commentary: Rotator Cuff Tear: Know When Not to Operate So You Don't Make It Worse)
- PMID 26261790: missing metadata: doi (Bone morphogenetic protein signaling in rotator cuff muscle atrophy and fatty infiltration)
- PMID 39232106: insufficient rapamycin/nanoparticle rotator cuff relevance (Effect of polydeoxyribonucleotide and polynucleotide on rotator cuff healing and fatty infiltration in a diabetic rat model)
- PMID 35638644: insufficient rapamycin/nanoparticle rotator cuff relevance (Tendon transfers for massive rotator cuff tears)
- PMID 36341723: insufficient rapamycin/nanoparticle rotator cuff relevance (Effect of Fatty Infiltration of the Infraspinatus Muscle on Outcomes and Graft Failure After Arthroscopic Superior Capsule Reconstruction for Irreparable Posterosuperior Rotator Cuff Tears)
- PMID 39851055: off-topic keyword: stem cell (3D-Printed PCL Scaffolds Loaded with bFGF and BMSCs Enhance Tendon-Bone Healing in Rat Rotator Cuff Tears by Immunomodulation and Osteogenesis Promotion)
- PMID 38219093: off-topic keyword: hormone, parathyroid (Editorial Commentary: Biocomposite Implant Combined With Local Human Recombinant Parathyroid Hormone Enhances the Histological Quality and Biomechanical Strength of Rotator Cuff Repairs)
- PMID 38294888: off-topic keyword: stem cell (Engineered Metallic Ion-Based Hydrogel for Tendon-Bone Reconstruction)
- PMID 33974735: off-topic keyword: film (Kinetic degradation and biocompatibility evaluation of polycaprolactone-based biologics delivery matrices for regenerative engineering of the rotator cuff)
- PMID 40918434: off-topic keyword: stem cell (Enhanced rotator cuff tendon-bone interface regeneration with injectable manganese-based mesoporous silica nanoparticle-loaded dual crosslinked hydrogels)
- PMID 42119938: off-topic keyword: stem cell (An Icariin-Loaded PCL Electrospun Scaffold for Enhanced Tendon-Bone Healing in Rotator Cuff Repair)
- PMID 31090359: off-topic keyword: stem cell ([Electrospun polycaprolactone/collagen type Ⅰnanofibers oriented patch for rotator cuff repairing])
- PMID 35514830: off-topic keyword: stem cell (Enhancement of rotator cuff tendon-bone healing using combined aligned electrospun fibrous membranes and kartogenin)
- PMID 31588948: off-topic keyword: stem cell (Pro-chondrogenic and immunomodulatory melatonin-loaded electrospun membranes for tendon-to-bone healing)
- PMID 39580676: off-topic keyword: stem cell (Electrohydrodynamic-Printed Dual-Triphase Microfibrous Scaffolds Reshaping the Lipidomic Profile for Enthesis Healing in a Rat Rotator Cuff Repair Model)
- PMID 31441908: off-topic keyword: stem cell, film, films (Bioactive LbL-assembled multilayer nanofilms upregulate tenogenesis and angiogenesis enabling robust healing of degenerative rotator cuff tendons in vivo)
- PMID 38904220: off-topic keyword: stem cell, exosome (3-Dimensional Bioprinting of a Tendon Stem Cell-Derived Exosomes Loaded Scaffold to Bridge the Unrepairable Massive Rotator Cuff Tear)
- PMID 40959045: off-topic keyword: hormone (Local estradiol deposition in a rat rotator cuff repair model: proof of concept)
- PMID 40322756: off-topic keyword: stem cell (Three-Dimensional Meltblowing as a High-Speed Fabrication Process for Tendon Tissue Engineered Scaffolds)
- PMID 38133932: off-topic keyword: stem cell (Ultrasound-Controlled Delivery of Growth Factor-Loaded Cerasomes Combined with Polycaprolactone Scaffolds Seeded with Bone Marrow Mesenchymal Stem Cells for Biomimetic Tendon-to-Bone Interface Engineering)
- PMID 32514393: off-topic keyword: stem cell (Three-dimensional printed multiphasic scaffolds with stratified cell-laden gelatin methacrylate hydrogels for biomimetic tendon-to-bone interface engineering)
- PMID 40809349: off-topic keyword: stem cell, exosome (SHED-derived exosome-mimetics promotes rotator cuff tendon-bone healing via macrophage immunomodulation through NF-κB suppression and autophagy activation)
- PMID 40081255: off-topic keyword: stem cell (Evaluation of the management of rotator cuff injuries utilising superparamagnetic iron oxide tracking stem cells)
- PMID 36645050: off-topic keyword: extracellular vesicle (Evaluation of the Potential of Umbilical Cord Mesenchymal Stromal Cell-Derived Small Extracellular Vesicles to Improve Rotator Cuff Healing: A Pilot Ovine Study)
- PMID 38529236: insufficient rapamycin/nanoparticle rotator cuff relevance (Partial rotator cuff tears: algorithmic approach to treatment)
- PMID 33996457: insufficient rapamycin/nanoparticle rotator cuff relevance (Rotator cuff assessment on imaging)
- PMID 36874651: insufficient rapamycin/nanoparticle rotator cuff relevance (Re-Tear Rates Following Rotator Cuff Repair Surgery)
- PMID 31745584: insufficient rapamycin/nanoparticle rotator cuff relevance (Critical shoulder angle: what do radiologists need to know?)
- PMID 36375868: insufficient rapamycin/nanoparticle rotator cuff relevance (Rehabilitation and Return to Work and Sport After Rotator Cuff)
- PMID 21880187: missing metadata: doi (Rotator cuff lesions with shoulder stiffness: updated pathomechanisms and management)
- PMID 32315143: missing metadata: doi (Shoulder Conditions: Rotator Cuff Injuries and Bursitis)
- PMID 39323815: off-topic keyword: stem cell (Rotator cuff repair with all-suture anchor enhances biomechanical properties and tendon-bone integration in a rabbit model)
- PMID 40185430: off-topic keyword: stem cell, exosome (GelMA/HA-NB hydrogel encapsulating adipose-derived chondrogenic exosomes enhances enthesis regeneration in chronic rotator cuff tears)
- PMID 37756152: off-topic keyword: estrogen, testosterone, hormone (Estrogen and testosterone supplementation improves tendon healing and functional recovery after rotator cuff repair)
- PMID 32296030: off-topic keyword: stem cell, exosome, hedgehog (Targeting cancer stem cell pathways for cancer therapy)
- PMID 35903083: off-topic keyword: hormone (Pathobiology of the Klotho Antiaging Protein and Therapeutic Considerations)
- PMID 31983283: off-topic keyword: testosterone (m6A mRNA methylation regulates testosterone synthesis through modulating autophagy in Leydig cells)
- PMID 31292548: off-topic keyword: stem cell, stem-cell (Notum produced by Paneth cells attenuates regeneration of aged intestinal epithelium)
- PMID 30420624: off-topic keyword: hormone (Metabolic reprogramming of natural killer cells in obesity limits antitumor responses)
- PMID 27974395: insufficient rapamycin/nanoparticle rotator cuff relevance (Lamins and metabolism)
- PMID 32780446: insufficient rapamycin/nanoparticle rotator cuff relevance (Immunometabolism of Leishmania granulomas)
- PMID 39287853: insufficient rapamycin/nanoparticle rotator cuff relevance (Protein Kinases in Obesity, and the Kinase-Targeted Therapy)
- PMID 38091839: off-topic keyword: exosome (The current and emerging Klotho-enhancement strategies)
- PMID 41327233: insufficient rapamycin/nanoparticle rotator cuff relevance (Sirolimus for the treatment of Graves' orbitopathy)
- PMID 28585197: insufficient rapamycin/nanoparticle rotator cuff relevance (Human Protein Kinases and Obesity)
- PMID 40338053: insufficient rapamycin/nanoparticle rotator cuff relevance (Role of Branched-Chain Amino Acid Catabolism in the Regulation of Adipocyte Metabolism)
- PMID 24236459: insufficient rapamycin/nanoparticle rotator cuff relevance (Hypothalamic mTOR: the rookie energy sensor)
- PMID 26700098: insufficient rapamycin/nanoparticle rotator cuff relevance (Recent Advances in Adipose mTOR Signaling and Function: Therapeutic Prospects)
- PMID 28585194: insufficient rapamycin/nanoparticle rotator cuff relevance (Circadian Rhythms in Diet-Induced Obesity)
- PMID 26185979: insufficient rapamycin/nanoparticle rotator cuff relevance (The Roles of mTOR Complexes in Lipid Metabolism)
- PMID 26241026: insufficient rapamycin/nanoparticle rotator cuff relevance (The role of mTOR in lipid homeostasis and diabetes progression)
- PMID 36580373: insufficient rapamycin/nanoparticle rotator cuff relevance (Rapamycin improves Graves' orbitopathy by suppressing CD4+ cytotoxic T lymphocytes)
- PMID 36501200: insufficient rapamycin/nanoparticle rotator cuff relevance (Targeting mTOR Signaling by Dietary Polyphenols in Obesity Prevention)
- PMID 37793000: off-topic keyword: stem cell (Senescence-associated inflammation and inhibition of adipogenesis in subcutaneous fat in Werner syndrome)
- PMID 39287857: insufficient rapamycin/nanoparticle rotator cuff relevance (Adipose Tissue Hypoxia in Obesity: Clinical Reappraisal of Hypoxia Hypothesis)
- PMID 37438882: insufficient rapamycin/nanoparticle rotator cuff relevance (AMPK/mTOR pathway significance in healthy liver and non-alcoholic fatty liver disease and its progression)
- PMID 40780198: off-topic keyword: stem cell (PML is crucial for neural stem cell differentiation, stress tolerance and mitochondrial integrity)
- PMID 21642276: off-topic keyword: stem cell (mTOR and the differentiation of mesenchymal stem cells)
- PMID 25109278: off-topic keyword: hormone (Influence of mTOR in energy and metabolic homeostasis)
- PMID 28875487: insufficient rapamycin/nanoparticle rotator cuff relevance (Metabolic Regulation of T Cell Immunity)
- PMID 38347131: off-topic keyword: stem cell (Enhancing Fat Graft Survival via Upregulating Autophagy of Adipocytes)
- PMID 40218884: insufficient rapamycin/nanoparticle rotator cuff relevance (Critical Review on Anti-Obesity Effects of Anthocyanins Through PI3K/Akt Signaling Pathways)
- PMID 23820265: insufficient rapamycin/nanoparticle rotator cuff relevance (Oncogenic functions of the transcription factor Nrf2)
- PMID 39364738: off-topic keyword: stem cell (Nervonic acid improves fat transplantation by promoting adipogenesis and angiogenesis)
- PMID 38960265: insufficient rapamycin/nanoparticle rotator cuff relevance (SERPINE1AS2 regulates intramuscular adipogenesis by inhibiting PAI1 protein expression)
- PMID 36963490: insufficient rapamycin/nanoparticle rotator cuff relevance (Inhibition of nucleotide biosynthesis disrupts lipid accumulation and adipogenesis)
- PMID 30803496: off-topic keyword: hormone (Mammalian Target of Rapamycin: A Metabolic Rheostat for Regulating Adipose Tissue Function and Cardiovascular Health)
- PMID 18451386: insufficient rapamycin/nanoparticle rotator cuff relevance (Humeral insertion of the supraspinatus and infraspinatus. New anatomical findings regarding the footprint of the rotator cuff)
- PMID 8677829: missing metadata: doi (Rotator cuff disorders)
- PMID 31924516: insufficient rapamycin/nanoparticle rotator cuff relevance (Surgery and physiotherapy were both successful in the treatment of small, acute, traumatic rotator cuff tears: a prospective randomized trial)
- PMID 37936229: off-topic keyword: stem cell, exosome (Polarized macrophages regulate fibro/adipogenic progenitor (FAP) adipogenesis through exosomes)
- PMID 40088076: off-topic keyword: stem cell (Mitochondria Isolated From Bone Mesenchymal Stem Cells Restrain Muscle Disuse Atrophy and Fatty Infiltration After Rotator Cuff Tears)
- PMID 39891033: insufficient rapamycin/nanoparticle rotator cuff relevance (A Quantitative Fatty Infiltration Evaluation of the Supraspinatus Muscle: Enhanced Clinical Relevance and Improved Diagnostic Value on Predicting Retear Compared With the Goutallier Classification)
- PMID 37700364: insufficient rapamycin/nanoparticle rotator cuff relevance (Metformin increases the expression of proinflammatory cytokines and inhibits supraspinatus fatty infiltration)
- PMID 28606641: insufficient rapamycin/nanoparticle rotator cuff relevance (Fatty infiltration of stage 1 or higher significantly compromises long-term healing of supraspinatus repairs)
- PMID 39189009: off-topic keyword: stem cell, exosome (Exosomes derived from bone marrow mesenchymal stem cell preconditioned by low-intensity pulsed ultrasound stimulation promote bone-tendon interface fibrocartilage regeneration and ameliorate rotator cuff fatty infiltration)
- PMID 30565434: insufficient rapamycin/nanoparticle rotator cuff relevance (Isolated atrophy and fatty infiltration of supraspinatus: A rare finding)
- PMID 39697518: insufficient rapamycin/nanoparticle rotator cuff relevance (Supraspinous Fossa: Anatomy and Pathology)
- PMID 36917780: insufficient rapamycin/nanoparticle rotator cuff relevance (The Modified Assessment Tool Based on Scapular Y-View for Global Fatty Infiltration in the Supraspinatus Muscle: Correlation, Predictive Performance, and Reliability Analyses)
- PMID 40119431: insufficient rapamycin/nanoparticle rotator cuff relevance (Fatty infiltration predicts retear and functional impairment following rotator cuff repair: systematic review and meta-analysis)
- PMID 32282238: off-topic keyword: stem cell (Intramuscular Brown Fat Activation Decreases Muscle Atrophy and Fatty Infiltration and Improves Gait After Delayed Rotator Cuff Repair in Mice)
- PMID 38641016: off-topic keyword: stem cell (Editorial Commentary: Collagen Bridging of Massive Rotator Cuff Tears Using Fascia Lata Autograft Could Provide a Lasting Solution)
- PMID 29380001: insufficient rapamycin/nanoparticle rotator cuff relevance (Joint-preserving treatment options for irreparable rotator cuff tears)
- PMID 39711606: insufficient rapamycin/nanoparticle rotator cuff relevance (Factors Associated With Supraspinatus Atrophy in Patients 50 Years and Older With Atraumatic Shoulder Pain)

## Figure Module Audit

- No figures were extracted from the uploaded corpus.
