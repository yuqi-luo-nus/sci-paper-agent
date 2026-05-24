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
- Retrieved count: 512
- Accepted references: 12
- Rejected references: 165

## PubMed Query

(("rotator cuff repair"[Title/Abstract]) AND ("tendon-to-bone"[Title/Abstract] OR "tendon to bone"[Title/Abstract])) OR (("rotator cuff repair"[Title/Abstract]) AND (biomechanical[Title/Abstract] OR biomechanics[Title/Abstract] OR "load to failure"[Title/Abstract])) OR (("suture bridge"[Title/Abstract]) AND ("rotator cuff repair"[Title/Abstract] OR supraspinatus[Title/Abstract])) OR (("double-row"[Title/Abstract] OR "double row"[Title/Abstract]) AND ("rotator cuff repair"[Title/Abstract])) OR ((knotless[Title/Abstract]) AND ("rotator cuff repair"[Title/Abstract] OR supraspinatus[Title/Abstract])) OR ((rabbit[Title/Abstract]) AND ("rotator cuff"[Title/Abstract] OR supraspinatus[Title/Abstract]) AND repair[Title/Abstract]) OR (("supraspinatus tendon"[Title/Abstract]) AND (repair[Title/Abstract] OR healing[Title/Abstract])) OR ((fibrocartilage[Title/Abstract]) AND ("rotator cuff"[Title/Abstract] OR "tendon-to-bone"[Title/Abstract])) OR ((CD31[Title/Abstract] OR vascularity[Title/Abstract]) AND ("rotator cuff"[Title/Abstract] OR "tendon-to-bone"[Title/Abstract])) OR ((MRI[Title/Abstract] OR "signal-to-noise quotient"[Title/Abstract] OR SNQ[Title/Abstract]) AND ("rotator cuff repair"[Title/Abstract]))

## Accepted References
- PMID 23070709: Cell-based tissue engineering augments tendon-to-bone healing in a rat supraspinatus model
- PMID 35536125: H-loop Knotless Double-Row Repair Versus Knotted Suture Bridge for Rotator Cuff Tears: A Biomechanical and Histological Study in an Animal Model
- PMID 25911389: Local Application of Gelatin Hydrogel Sheets Impregnated With Platelet-Derived Growth Factor BB Promotes Tendon-to-Bone Healing After Rotator Cuff Repair in Rats
- PMID 20303293: Diabetes mellitus impairs tendon-bone healing after rotator cuff repair
- PMID 37470279: Enhancement of Tendon-to-Bone Healing: Choose a Monophasic or Hierarchical Scaffold?
- PMID 37345646: Bioactive Scaffold With Spatially Embedded Growth Factors Promotes Bone-to-Tendon Interface Healing of Chronic Rotator Cuff Tear in Rabbit Model
- PMID 33507808: Enhanced Tendon-to-Bone Healing via IKKβ Inhibition in a Rat Rotator Cuff Model
- PMID 34094012: Does Demineralized Bone Matrix Enhance Tendon-to-Bone Healing after Rotator Cuff Repair in a Rabbit Model?
- PMID 37551676: Microfracture Lateral to the Greater Tuberosity of the Humerus Enhances Tendon-to-Bone Healing in a Rat Rotator Cuff Model
- PMID 33740995: The effect of the platelet-rich plasma and ozone therapy on tendon-to-bone healing in the rabbit rotator cuff repair model
- PMID 32936496: Treadmill running initiation times and bone-tendon interface repair in a murine rotator cuff repair model
- PMID 33223258: Enhancement of in vivo supraspinatus tendon-to-bone healing with an alginate-chitin scaffold and rhBMP-2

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
- PMID 32139045: off-topic keyword: stem cell (Editorial Commentary: Rotator Cuff Tendon Healing May Be Enhanced With a Blanket)
- PMID 18264850: off-topic keyword: stem cell (Biological augmentation of rotator cuff tendon repair)
- PMID 40766973: off-topic keyword: stem cell (ZIF-8-loaded decellularized porcine annulus fibrosus bioadhesive enhances rotator cuff tendon-to-bone healing in a rat model)
- PMID 41209066: off-topic keyword: hormone (The impact of osteoporosis on arthroscopic rotator cuff repair and postoperative tendon-to-bone healing)
- PMID 22244065: off-topic keyword: stem cell (Cytokines in rotator cuff degeneration and repair)
- PMID 40977708: off-topic keyword: stem cell (The interplay between mesenchymal stem cells and the immune microenvironment in rotator cuff tendon-to-bone healing: current progress and future directions)
- PMID 38295015: off-topic keyword: fatty infiltration (Aging-Related Rotator Cuff Tears: Molecular Mechanisms and Implications for Clinical Management)
- PMID 35324992: off-topic keyword: stem cell (Stem cell sheet interpositioned between the tendon and bone would be better for healing than stem cell sheet overlaid above the tendon-to-bone junction in rotator cuff repair of rats)
- PMID 27750374: off-topic keyword: stem cell (Advances in biologic augmentation for rotator cuff repair)
- PMID 35196571: off-topic keyword: stem cell (The recombinant human fibroblast growth factor-18 (sprifermin) improves tendon-to-bone healing by promoting chondrogenesis in a rat rotator cuff repair model)
- PMID 31588948: off-topic keyword: stem cell (Pro-chondrogenic and immunomodulatory melatonin-loaded electrospun membranes for tendon-to-bone healing)
- PMID 21980023: off-topic keyword: fatty infiltration (Biologic and pharmacologic augmentation of rotator cuff repairs)
- PMID 40021067: off-topic keyword: fatty infiltration (Editorial Commentary: Tension of the Repair During Rotator Cuff Surgery Appears to Matter More Than Medial-Lateral Footprint Coverage)
- PMID 32682057: off-topic keyword: stem cell (Regeneration of the rotator cuff tendon-to-bone interface using umbilical cord-derived mesenchymal stem cells and gradient extracellular matrix scaffolds from adipose tissue in a rat model)
- PMID 16958439: missing metadata: doi (Arthroscopic approach to massive rotator cuff tears)
- PMID 26866316: missing metadata: doi (Subpectoral Biceps Tenodesis)
- PMID 29435813: off-topic keyword: fatty infiltration (Expectations Following Rotator Cuff Surgery)
- PMID 24806015: off-topic keyword: fatty infiltration (Factors affecting rotator cuff healing)
- PMID 27916191: off-topic keyword: fatty infiltration (The Rotator Cuff and the Superior Capsule: Why We Need Both)
- PMID 39323815: off-topic keyword: stem cell (Rotator cuff repair with all-suture anchor enhances biomechanical properties and tendon-bone integration in a rabbit model)
- PMID 35809976: off-topic keyword: stem cell, exosome, extracellular vesicle, fatty infiltration (Editorial Commentary: Stem Cell Exosomes Can Promote Healing and Muscle Function After Rotator Cuff Repair)
- PMID 29264234: off-topic keyword: stem cell (Rotator cuff tear: A detailed update)
- PMID 38219093: off-topic keyword: drug delivery, fatty infiltration, hormone, parathyroid (Editorial Commentary: Biocomposite Implant Combined With Local Human Recombinant Parathyroid Hormone Enhances the Histological Quality and Biomechanical Strength of Rotator Cuff Repairs)
- PMID 31324512: insufficient rotator cuff/tendon-to-bone relevance (Shoulder complex kinematics pre- and post- rotator cuff repair)
- PMID 35694228: off-topic keyword: stem cell, extracellular vesicle, fatty infiltration (Advances in Stem Cell Therapies for Rotator Cuff Injuries)
- PMID 35688652: insufficient rotator cuff/tendon-to-bone relevance (Clinical outcome and repair integrity after arthroscopic full-thickness rotator cuff repair: Triple-row versus suture-bridge techniques)
- PMID 37236874: insufficient rotator cuff/tendon-to-bone relevance (Comparison of clinical outcome and repair integrity after arthroscopic suture-bridge and triple-row rotator cuff repairs of Fosbury flop tears)
- PMID 40486799: insufficient rotator cuff/tendon-to-bone relevance (Clinical outcomes of arthroscopic suture-bridge repair for rotator cuff with subscapularis tendon tear)
- PMID 40361184: off-topic keyword: fatty infiltration (Suture tape anchors for enhancing healing in rotator cuff tears: a retrospective cohort study)
- PMID 31147110: off-topic keyword: fatty infiltration (Arthroscopic Rotator Cuff Repair With a Knotless Suture Bridge Technique: Functional and Radiological Outcomes After a Minimum Follow-Up of 5 Years)
- PMID 21468618: off-topic keyword: film (Contact area and pressure in suture bridge rotator cuff repair using knotless lateral anchors)
- PMID 31899699: off-topic keyword: fatty infiltration (Rotator Cuff Retears)
- PMID 31966965: off-topic keyword: film (Double-row repair of rotator cuff tears: Comparing tendon contact area between techniques)
- PMID 27049183: missing metadata: doi (Arthroscopic Rotator Cuff Repair: Indication and Technique)
- PMID 24753240: off-topic keyword: fatty infiltration (Rotator cuff repair: published evidence on factors associated with repair integrity and clinical outcome)
- PMID 24792075: off-topic keyword: fatty infiltration (Arthroscopic knotless-anchor rotator cuff repair: a clinical and radiological evaluation)
- PMID 30879458: missing metadata: doi (Clinical and radiologic outcomes after arthroscopic rotator cuff repair: Single-row versus Speed-Bridge technique)
- PMID 31062044: off-topic keyword: fatty infiltration (The knotless cinch-bridge technique for delaminated rotator cuff tears leads to a high healing rate and a more favorable short-term clinical outcome than suture-bridge repair)
- PMID 40320220: off-topic keyword: exosome, extracellular vesicle (Editorial Commentary: Rotator Cuff Repairs Augmented With Exosomes in a Rabbit Model Are Stronger and Histologically Superior to Repairs Performed in Isolation)
- PMID 40979147: insufficient rotator cuff/tendon-to-bone relevance (Animal models for study on rotator cuff healing)
- PMID 40470504: off-topic keyword: stem cell (Bioinspired piezoelectric patch design for sonodynamic therapy: a preclinical mechanistic evaluation of rotator cuff repair and functional regeneration)
- PMID 25592085: off-topic keyword: stem cell (EGR1 induces tenogenic differentiation of tendon stem cells and promotes rabbit rotator cuff repair)
- PMID 41162979: off-topic keyword: stem cell, fatty infiltration (The effects of N-acetylcysteine and adipose-derived stem cells on tendon healing in chronic rotator cuff tears: a rabbit model study)
- PMID 38538703: off-topic keyword: stem cell (Acellular porcine Achilles tendon patch encapsulating tendon-derived stem cells for rotator cuff repair in a rabbit model)
- PMID 37898418: off-topic keyword: stem cell (The effect of platelet-rich fibrin, platelet-rich plasma, and concentrated growth factor in the repair of full thickness rotator cuff tears)
- PMID 41243437: off-topic keyword: fatty infiltration (The Independent Effect of Nerve Injury and Tendon Injury on Rotator Cuff Fatty Infiltration)
- PMID 19440695: off-topic keyword: stem cell (Rotator cuff repair with periosteum for enhancing tendon-bone healing: a biomechanical and histological study in rabbits)
- PMID 22836785: off-topic keyword: fatty infiltration (Rabbit supraspinatus motor endplates are unaffected by a rotator cuff tear)
- PMID 38698918: off-topic keyword: stem cell (Facile and rapid fabrication of a novel 3D-printable, visible light-crosslinkable and bioactive polythiourethane for large-to-massive rotator cuff tendon repair)
- PMID 21625052: missing metadata: doi (Rotator cuff tears: what have we learned from animal models?)
- PMID 41431730: off-topic keyword: extracellular vesicle (Turmeric-derived extracellular vesicles loaded microneedle system attenuates rotator cuff degeneration by orchestrating energetic metabolism)
- PMID 37984013: off-topic keyword: stem cell, exosome, nanoparticle (Platelet-rich plasma-derived exosomes promote rotator cuff tendon-bone healing)
- PMID 35726973: off-topic keyword: stem cell, exosome (In Situ-Forming Fibrin Gel Encapsulation of MSC-Exosomes for Partial-Thickness Rotator Cuff Tears in a Rabbit Model: Effectiveness Shown in Preventing Tear Progression and Promoting Healing)
- PMID 18657743: off-topic keyword: fatty infiltration (Fatty infiltration does not progress after rotator cuff repair in a rabbit model)
- PMID 38000485: off-topic keyword: hormone, parathyroid (Recombinant Human Parathyroid Hormone Biocomposite Promotes Bone-to-Tendon Interface Healing by Enhancing Tenogenesis, Chondrogenesis, and Osteogenesis in a Rabbit Model of Chronic Rotator Cuff Tears)
- PMID 32272021: off-topic keyword: stem cell, exosome, fatty infiltration (Adipose Stem Cell-Derived Exosomes Decrease Fatty Infiltration and Enhance Rotator Cuff Healing in a Rabbit Model of Chronic Tears)
- PMID 34421646: off-topic keyword: fatty infiltration (Transcriptional Time Course After Rotator Cuff Tear)
- PMID 28705694: off-topic keyword: stem cell (Rotator cuff bridging repair using acellular dermal matrix in large to massive rotator cuff tears: histologic and clinical analysis)
- PMID 37027927: off-topic keyword: fatty infiltration (Radial extracorporeal shockwave therapy reduces pain and promotes proximal tendon healing after rotator cuff repair: Randomized clinical trial)
- PMID 37756152: off-topic keyword: estrogen, testosterone, hormone (Estrogen and testosterone supplementation improves tendon healing and functional recovery after rotator cuff repair)
- PMID 16148361: insufficient rotator cuff/tendon-to-bone relevance (Subscapularis tendon tears)
- PMID 38657023: off-topic keyword: drug delivery (The subacromial bursa modulates tendon healing after rotator cuff injury in rats)
- PMID 39314362: off-topic keyword: hormone (Tenascin C Deletion Impairs Tendon Healing and Functional Recovery After Rotator Cuff Repair)
- PMID 28910993: insufficient rotator cuff/tendon-to-bone relevance (Transtendon repair in partial articular supraspinatus tendon tear)
- PMID 39601211: off-topic keyword: hormone (Tenascin C deletion impairs tendon healing and functional recovery after rotator cuff repair)
- PMID 30269221: insufficient rotator cuff/tendon-to-bone relevance (Functional outcomes and repair integrity after arthroscopic repair of partial articular supraspinatus tendon avulsion)
- PMID 22926748: off-topic keyword: fatty infiltration (Retraction of supraspinatus muscle and tendon as predictors of success of rotator cuff repair)
- PMID 37596153: off-topic keyword: fatty infiltration (Contrast-Enhanced Ultrasound-Assessed Supraspinatus Muscle Perfusion Indicates Better Tissue Vitality and Outcome After Supraspinatus Tendon Repair and Subacromial Decompression)
- PMID 38521207: off-topic keyword: fatty infiltration (Fascia Lata Autografts Achieve Interface Healing With the Supraspinatus Muscle Histologically and Mechanically in a Rat Supraspinatus Tendon Reconstruction Model for Massive Irreparable Rotator Cuff Tears)
- PMID 30322753: off-topic keyword: fatty infiltration (Clinical and structural outcome twenty years after repair of isolated supraspinatus tendon tears)
- PMID 39189009: off-topic keyword: stem cell, exosome, fatty infiltration (Exosomes derived from bone marrow mesenchymal stem cell preconditioned by low-intensity pulsed ultrasound stimulation promote bone-tendon interface fibrocartilage regeneration and ameliorate rotator cuff fatty infiltration)
- PMID 35638644: off-topic keyword: fatty infiltration (Tendon transfers for massive rotator cuff tears)
- PMID 19499278: off-topic keyword: fatty infiltration (Long-term clinical and MRI results of open repair of the supraspinatus tendon)
- PMID 35931330: insufficient rotator cuff/tendon-to-bone relevance (Review of human supraspinatus tendon mechanics. Part I: fatigue damage accumulation and failure)
- PMID 36105656: insufficient rotator cuff/tendon-to-bone relevance (Comparison of Open Versus Arthroscopic Repair for Subscapularis Tendon Tears With or Without Concomitant Supraspinatus Tendon Tears)
- PMID 38641016: off-topic keyword: stem cell, fatty infiltration (Editorial Commentary: Collagen Bridging of Massive Rotator Cuff Tears Using Fascia Lata Autograft Could Provide a Lasting Solution)
- PMID 39007033: off-topic keyword: stem cell (Comparative effect of skeletal stem cells versus bone marrow mesenchymal stem cells on rotator cuff tendon-bone healing)
- PMID 26796791: insufficient rotator cuff/tendon-to-bone relevance ([PASTA-lesions--debridement versus repair])
- PMID 36111482: off-topic keyword: film, films ([Evaluation methods of postoperative healing of supraspinatus tendon tear])
- PMID 21277807: insufficient rotator cuff/tendon-to-bone relevance (Partial repair of irreparable supraspinatus tendon tears: clinical and radiographic evaluations at long-term follow-up)
- PMID 30534473: missing metadata: doi (SUPRASPINATUS TENDON PATHOMECHANICS: A CURRENT CONCEPTS REVIEW)
- PMID 41476411: off-topic keyword: exosome (Purified Exosome Product Enhances Tendon-Bone Healing in a Rat Rotator Cuff Repair Model)
- PMID 34628088: off-topic keyword: fatty infiltration (Arthroscopic rotator cuff repair: Is healing enough?)
- PMID 34484806: off-topic keyword: stem cell (Combination of graphene oxide and platelet-rich plasma improves tendon-bone healing in a rabbit model of supraspinatus tendon reconstruction)
- PMID 37698466: insufficient rotator cuff/tendon-to-bone relevance (Single-cell RNA sequencing reveals cellular and molecular heterogeneity in fibrocartilaginous enthesis formation)
- PMID 37981385: off-topic keyword: stem cell (Editorial Commentary: Bone Marrow Stimulation and Losartan Augmentation of Shoulder Rotator Cuff Repair)
- PMID 39565093: off-topic keyword: stem cell, exosome (Kartogenin-Loaded Exosomes Derived From Bone Marrow Mesenchymal Stem Cells Enhance Chondrogenesis and Expedite Tendon Enthesis Healing in a Rat Model of Rotator Cuff Injury)
- PMID 39741471: off-topic keyword: stem cell (Injectable Fibrocartilage-Forming Cores Enhance Bone-Tendon Healing in a Rat Rotator Cuff Model)
- PMID 39526494: off-topic keyword: stem cell, drug delivery (Inflammation-Responsive Functional Core-Shell Micro-Hydrogels Promote Rotator Cuff Tendon-To-Bone Healing by Recruiting MSCs and Immuno-Modulating Macrophages in Rats)
- PMID 40901255: off-topic keyword: stem cell, exosome (Research advances in mesenchymal stem cells and related therapies for rotator cuff tendon-to-bone healing)
- PMID 29763517: off-topic keyword: stem cell (Novel engineered tendon-fibrocartilage-bone composite with cyclic tension for rotator cuff repair)
- PMID 36777256: off-topic keyword: stem cell, exosome (Strategies for promoting tendon-bone healing: Current status and prospects)
- PMID 40847364: off-topic keyword: stem cell (Leptin receptor signaling mediates the distinct tendon-bone interface reconstruction in rotator cuff tears and osteoporosis-comorbid rotator cuff tears)
- PMID 34954379: off-topic keyword: hedgehog (Hedgehog signaling underlying tendon and enthesis development and pathology)
- PMID 39370691: off-topic keyword: stem cell (Engineered Tendon-Fibrocartilage-Bone Composite With Mechanical Stimulation for Augmentation of Rotator Cuff Repair: A Study Using an In Vivo Canine Model With a 6-Month Follow-up)
- PMID 18971048: insufficient rotator cuff/tendon-to-bone relevance (Keeping up with the literature: knee ligament, wrist triangular fibrocartilage tear, and suture bridge rotator cuff technique questions)
- PMID 35514830: off-topic keyword: stem cell (Enhancement of rotator cuff tendon-bone healing using combined aligned electrospun fibrous membranes and kartogenin)
- PMID 29195923: off-topic keyword: stem cell (Calcific tendonitis of the rotator cuff: From formation to resorption)
- PMID 37088163: insufficient rotator cuff/tendon-to-bone relevance (Structural and functional heterogeneity of mineralized fibrocartilage at the Achilles tendon-bone insertion)
- PMID 40548746: insufficient rotator cuff/tendon-to-bone relevance (Compressive Graft Fit Promotes Tendon-to-Bone Integration After Anterior Cruciate Ligament Reconstruction)
- PMID 40259663: off-topic keyword: stem cell, nanoparticle, nanoparticles (Porous Se@SiO2 nanoparticle composite hydrogels loaded with adipose stem cells improves the local microenvironment to promote rotator cuff tendon-bone healing in rats)
- PMID 41281634: off-topic keyword: stem cell (Multidimensional biomimetic strategy integrating structural, functional and biological cues for enhanced tendon-to-bone interface regeneration)
- PMID 37146960: off-topic keyword: hedgehog (Targeting the hedgehog signaling pathway to improve tendon-to-bone integration)
- PMID 30453215: off-topic keyword: stem cell (Engineered tendon-fibrocartilage-bone composite and bone marrow-derived mesenchymal stem cell sheet augmentation promotes rotator cuff healing in a non-weight-bearing canine model)
- PMID 20190378: missing metadata: doi (The development and morphogenesis of the tendon-to-bone insertion - what development can teach us about healing -)
- PMID 37979948: off-topic keyword: stem cell, exosome (Age-different BMSCs-derived exosomes accelerate tendon-bone interface healing in rotator cuff tears model)
- PMID 34400706: insufficient rotator cuff/tendon-to-bone relevance (Local anisotropy in mineralized fibrocartilage and subchondral bone beneath the tendon-bone interface)
- PMID 37227145: off-topic keyword: stem cell (Cryopreserved Adipose-Derived Stem Cell Sheets: An Off-the-Shelf Scaffold for Augmenting Tendon-to-Bone Healing in a Rabbit Model of Chronic Rotator Cuff Tear)
- PMID 39326562: off-topic keyword: stem cell, exosome (M2 Macrophage-Derived Exosomes Promote Tendon-to-Bone Healing by Alleviating Cellular Senescence in Aged Rats)
- PMID 37545569: off-topic keyword: stem cell, nanoparticle, nanoparticles (Bi-lineage inducible and immunoregulatory electrospun fibers scaffolds for synchronous regeneration of tendon-to-bone interface)
- PMID 41913328: off-topic keyword: hedgehog (Localized Delivery of a Small Molecule Hedgehog Agonist via Poly(ε-caprolactone) Scaffolds Enhances Tendon-to-Bone Integration)
- PMID 39914613: off-topic keyword: exosome (Dermal Fibroblast-Derived Exosomes Promotes Bone-to-Tendon Interface Healing of Chronic Rotator Cuff Tear in Rabbit Model)
- PMID 33888287: insufficient rotator cuff/tendon-to-bone relevance (Negative impact of disuse and unloading on tendon enthesis structure and function)
- PMID 20846766: insufficient rotator cuff/tendon-to-bone relevance (Mechanisms of rotator cuff tendinopathy: intrinsic, extrinsic, or both?)
- PMID 40809349: off-topic keyword: stem cell, exosome, nanoparticle (SHED-derived exosome-mimetics promotes rotator cuff tendon-bone healing via macrophage immunomodulation through NF-κB suppression and autophagy activation)
- PMID 19293165: insufficient rotator cuff/tendon-to-bone relevance (Vascularity and tendon pathology in the rotator cuff: a review of literature and implications for rehabilitation and surgery)
- PMID 1934098: missing metadata: doi (The vascularity of the rotator cuff)
- PMID 27535257: insufficient rotator cuff/tendon-to-bone relevance (Tendon Homeostasis in Hypercholesterolemia)
- PMID 31093655: insufficient rotator cuff/tendon-to-bone relevance (Immunohistochemical features of rotator cuff tendinopathy)
- PMID 32010194: off-topic keyword: stem cell (Biology of Tendon Stem Cells and Tendon in Aging)
- PMID 34042553: off-topic keyword: stem cell (Characterization of murine subacromial bursal-derived cells)
- PMID 38225847: off-topic keyword: stem cell ([Study on injectable chitosan hydrogel with tendon-derived stem cells for enhancing rotator cuff tendon-to-bone healing])
- PMID 27554609: off-topic keyword: fatty infiltration (Rotator cuff repair: a review of surgical techniques, animal models, and new technologies under development)
- PMID 41660541: off-topic keyword: stem cell (Optimizing tendon-to-bone healing: a comparative study of intratunnel and anatomical repairs in rotator cuff tears)
- PMID 40088076: off-topic keyword: stem cell, fatty infiltration (Mitochondria Isolated From Bone Mesenchymal Stem Cells Restrain Muscle Disuse Atrophy and Fatty Infiltration After Rotator Cuff Tears)
- PMID 38599194: off-topic keyword: stem cell (Considering the Cellular Landscape in Marrow Stimulation Techniques for Cartilage Repair)
- PMID 35815483: missing metadata: doi ([Arthroscopic Transosseous Rotator Cuff Repair: First Experience])
- PMID 42119938: off-topic keyword: stem cell (An Icariin-Loaded PCL Electrospun Scaffold for Enhanced Tendon-Bone Healing in Rotator Cuff Repair)
- PMID 42130859: off-topic keyword: fatty infiltration (Subacromial bursa augmentation in arthroscopic rotator cuff repair: Clinical and doppler ultrasound assessment-A preliminary study)
- PMID 28502669: off-topic keyword: stem cell (Biomimetic tendon extracellular matrix composite gradient scaffold enhances ligament-to-bone junction reconstruction)
- PMID 33418763: off-topic keyword: stem cell (Regenerative Engineering of the Rotator Cuff of the Shoulder)
- PMID 34754735: off-topic keyword: stem cell (Arthroscopic Biological Augmentation for Massive Rotator Cuff Tears: The Biceps-Cuff-Bursa Composite Repair)
- PMID 31808573: off-topic keyword: fatty infiltration (Beige FAPs Transplantation Improves Muscle Quality and Shoulder Function After Massive Rotator Cuff Tears)
- PMID 22091372: insufficient rotator cuff/tendon-to-bone relevance (Correlation between Rotator Cuff Tears and Systemic Atherosclerotic Disease)
- PMID 36563131: insufficient rotator cuff/tendon-to-bone relevance (Are the Pathologic Features of Enthesopathy, Tendinopathy, and Labral and Articular Disc Disease Related to Mucoid Degeneration? A Systematic Review)
- PMID 38576016: insufficient rotator cuff/tendon-to-bone relevance (Investigation of the pressure value while performing biceps tenodesis for superior capsuler reconstruction)
- PMID 26036250: off-topic keyword: stem cell (Characterization of bursa subacromialis-derived mesenchymal stem cells)
- PMID 36874651: insufficient rotator cuff/tendon-to-bone relevance (Re-Tear Rates Following Rotator Cuff Repair Surgery)
- PMID 36567014: insufficient rotator cuff/tendon-to-bone relevance (Clinical outcomes and tendon lengthening after arthroscopic rotator cuff repair)
- PMID 24084435: off-topic keyword: fatty infiltration (Fatty infiltration and rotator cuff atrophy)
- PMID 25137495: missing metadata: doi (Tears of the rotator cuff. Causes--diagnosis--treatment)
- PMID 39420970: off-topic keyword: fatty infiltration (Arthroscopic Repair of Rotator Cuff Tears in Older Adults: A Retrospective Case-Series Study)
- PMID 34988632: off-topic keyword: fatty infiltration (Biceps-incorporating rotator cuff repair with footprint medialization in large-to-massive rotator cuff tears)
- PMID 40454124: off-topic keyword: fatty infiltration (Antegrade Supraspinatus Advancement Yields Promising Clinical and Structural Outcomes for Retracted Irreducible Rotator Cuff Tears)
- PMID 39914736: off-topic keyword: fatty infiltration (Predicting rotator cuff retear after arthroscopic repair: a lipoprotein-based model)
- PMID 28255656: off-topic keyword: fatty infiltration (Influence of patient and diagnostic parameters on reported retear rates after arthroscopic rotator cuff repair)
- PMID 37353825: off-topic keyword: fatty infiltration (Intact revision rotator cuff repair stabilizes muscle atrophy and fatty infiltration after minimum follow up of two years)
- PMID 37736603: off-topic keyword: fatty infiltration (Structural Musculotendinous Parameters That Predict Failed Tendon Healing After Rotator Cuff Repair)
- PMID 26837222: off-topic keyword: fatty infiltration (Serial MRI evaluation following arthroscopic rotator cuff repair in double-row technique)
- PMID 31658873: off-topic keyword: fatty infiltration (Long-term clinical and imaging outcomes after primary repair of small- to medium-sized rotator cuff tears)
- PMID 38681467: off-topic keyword: fatty infiltration (Dermal Allograft Augmentation for Large and Massive Rotator Cuff Tears and Revisions: A Case Series)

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
