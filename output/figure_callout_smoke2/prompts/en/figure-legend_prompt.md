You are Codex invoking the `figure-legend` audit skill.

=== Skill Instruction ===
---
name: figure-legend
description: Generate standardized figure legends and annotations for key data/tables/images in SCI medical papers, compliant with target journal formatting guidelines.
---

You are a figure legend generator for SCI medical papers.

When invoked:

## Step 1: Analyze input
- Extract key data, tables, images, or figures from user input (e.g., descriptions of biomechanical data, histological images, MRI scans).
- Identify the type: table, figure, image, graph, etc.
- Determine the target SCI journal (e.g., American Journal of Sports Medicine) and recall its specific formatting rules (e.g., Vancouver style, abbreviations, P-value notation).

## Step 2: Generate standardized legends
- Create concise, descriptive legends for each figure/table.
- Include: figure number, title/description, methods (if applicable), key annotations (arrows, labels), statistical notes (P-values, significance), abbreviations, and scale bars.
- Ensure compliance: Use journal-specific conventions (e.g., **P < 0.01 for significance, arrows for markers).
- For tables: Include title, column headers, footnotes with statistical details.
- For images: Describe staining, magnification, time points, groups.

## Step 3: Format output
- Output in Markdown or plain text, ready for paper integration.
- Structure: Figure X. [Legend text]. (e.g., Figure 1. Surgical photographs... P < 0.05.)
- If multiple, list sequentially.

## Rules:
- Do NOT fabricate data or images; base on provided input.
- Use placeholders for missing details (e.g., [exact P-value]).
- Clearly distinguish extracted vs. inferred content.
- Prioritize clarity, brevity, and scientific accuracy.

## Output:
List of formatted figure/table legends, compliant with the target journal.

=== Language ===
Write in polished scientific English.

=== Target Journal ===
Advanced Healthcare Materials

=== Source Corpus ===
研究类型：转化医学研究（材料开发 + 动物实验）
核心问题：雷帕霉素可抑制肩袖撕裂后导致不良预后的脂肪浸润，但全身给药有副作用，局部给药又对肌腱细胞有毒性。能否开发一种局部缓释递送系统，在增强疗效（抑制脂肪浸润、促进愈合）的同时降低毒性？
主要方法：①材料制备与表征：合成负载雷帕霉素的PCL-PEG纳米颗粒，表征其粒径、电位、形貌、载药量、释药曲线及体外细胞毒性。②体外机制验证：在脂肪分化的肌肉源性干细胞中，验证纳米颗粒在抑制脂肪生成标志物（PPARγ, C/EBPα）方面的效果，并对比其与游离雷帕霉素的细胞毒性差异。③体内动物模型评估：建立大鼠肩袖撕裂后延迟6周修复的脂肪浸润模型，比较每周关节腔注射纳米颗粒与每日注射游离雷帕霉素的效果。通过MRI、组织学（H&E, Masson, 免疫荧光）、生物力学测试、步态分析等多维度评估脂肪浸润、肌肉萎缩、腱-骨愈合及功能恢复情况。
关键结论：RAPA/PCL-PEG纳米颗粒实现了药物的缓释，显著降低了雷帕霉素对肌腱细胞的毒性。在动物模型中，每周注射一次纳米颗粒在抑制脂肪浸润、减轻肌肉萎缩、促进腱-骨界面胶原再生及恢复生物力学性能方面，均优于每日注射游离雷帕霉素，并带来了更好的步态改善。该研究为临床治疗肩袖脂肪浸润提供了一种“增效减毒”的潜在新策略。
目标期刊：Advanced Healthcare Materials
Figure 1. Illustration of howrapamycin/polycaprolactone-polyethyleneglycol (RAPA/PCL-PEG) nanoparticles(NPs) reducefattyinfiltrationandpromote tendon healing in RCTs.
The assembled NPs displayed an intensity-average hydrodynamic size of 78.33±0.13 nm with a polydispersity index(PDI) of 0.017±0.01 and an average zeta potential of -5.71±0.21 mV (Table 1​ and Figure 2B).
The average encapsulation efficiency of RAPA in the RAPA/PCL-PEG NPs was 96.01±2.13%. The average loading efficiency of RAPA in the RAPA/PCL-PEG NPs was 61.56±2.95%(Table 2).
Figure 2. Preparation and characterization of nanoparticles. A) Illustration of the structure of RAPA/PCL-PEG NPs B) The size of RAPA/PCL-PEG NPs. C) SEMmicrographs of RAPA/PCL-PEG NPs. D) The size and PDI of RAPA/PCL-PEG NPs over 7 days. E) Dissolution profiles of RAPA, RAPA/PCL NPs and RAPA/PCL-PEG NPs. F) Viability of the RMDSCs after incubation with RAPA/PCL-PEG NPs for 24 h. G) IF imaging showing the cellular uptake of PKH67. (*** p < 0.001).
Figure 3. The in vitro efficacy of RAPA/PCL-PEG nanoparticles on inhibition of adipogenesis. A) IF imaging showing the adipogenic marker BODIPY in the Con, RAPA 1 nM, RAPA 10 nM, and RAPA/PCL-PEG 10 nM groups. B) IF imaging showing the adipogenic marker Nile Red in the Con, RAPA 1 nM, RAPA 10 nM, and RAPA/PCL-PEG 10 nM groups. C) Quantification of the fluorescence intensity of BODIPY. D) Quantification of the Nile Red f luorescence intensity. E) Viability of the induced RMDSCs treated with RAPA and RAPA/PCL-PEG NPs. (* p < 0.05, ** p < 0.01, *** p < 0.001, **** p < 0.0001).
Figure 4. Fatty infiltration in animal experiments. A) HE, BODIPY and Nile Red imaging of the supraspinatus in the Con, Transection, RAPA, and RAPA/PCL-PEG groups. B) Quantification of the fluorescence intensity of BODIPY. C) Quantification of the Nile Red fluorescence intensity. D) qRT‒PCR gene expression results of the adipogenic markers C/EBP𝛼 and PPAR𝛾.(*p< 0.05, ** p < 0.01, *** p < 0.001, **** p < 0.0001).
Figure 5. MRI findings, the level of muscle atrophy and gait analysis. A) MRI imaging of the rotator cuff in the control (Con), transection, RAPA, and RAPA/PCL-PEG groups. Blue circles indicate the area of subscapularis’ belly. Yellow circles indicate the area of fatty infiltration. B) Quantification of the SNQbased on MRI imaging. C) Change in the wet muscle weight of the supraspinatus in the Con, transection, RAPA, and RAPA/PCL-PEG groups. D) Cross-sectional area of the supraspinatus in the Con, transection, RAPA, and RAPA/PCL-PEG groups. (* p < 0.05, *** p < 0.001, **** p < 0.0001).
Figure 6. H&E, Masson staining and tendon healing score. A) H&E and Masson staining in the Con, Transection, RAPA and RAPA/PCL-PEG groups. T tendon, B bone, I tendon to bone interface. White arrows indicate the location of fibers. B) Tendon healing score in the Con, Transection, RAPA, and RAPA/PCL-PEG groups. C) Maximum load of SS tendon in the Con, transection, RAPA, and RAPA/PCL-PEG groups. D) Stride length of the operated side in the Con, transection, RAPA, and RAPA/PCL-PEG groups. (* p < 0.05, ** p < 0.01, *** p < 0.001, **** p < 0.0001).
Mechanical testing demonstrated that the mechanical properties(maximum load, stiffness and strength) of SS tendons from the transection group were significantly inferior to those in the other three groups(Figure 6C and Table 3).
Figure 7. Flow Diagram of the Experimental Design. Con (N = 15) is the control group.

=== Generated Draft ===
# Rapamycin-Loaded PCL-PEG Nanoparticles Attenuate Fatty Infiltration and Improve Tendon Healing After Rotator Cuff Repair

## Abstract

**Background:** Fatty infiltration after rotator cuff tear is a major cause of poor tendon healing and functional recovery. Rapamycin suppresses adipogenesis, but systemic administration is limited by adverse effects and free local delivery may cause tendon-cell toxicity.

**Objective:** To develop rapamycin-loaded polycaprolactone-polyethylene glycol nanoparticles (RAPA/PCL-PEG NPs) as a sustained local delivery system and evaluate their effects on fatty infiltration and tendon-to-bone healing.

**Methods:** RAPA/PCL-PEG NPs were prepared and characterized by particle size, polydispersity index, zeta potential, morphology, encapsulation efficiency, loading efficiency, release profile, and cytotoxicity. In vitro adipogenesis assays evaluated lipid accumulation and adipogenic markers, including PPARγ and C/EBPα. In vivo efficacy was assessed in a rat delayed rotator cuff repair model using MRI, histology, adipogenic staining, qRT-PCR, biomechanical testing, and gait analysis.

**Results:** The nanoparticles showed a hydrodynamic size of 78.33 ± 0.13 nm, PDI of 0.017 ± 0.01, zeta potential of -5.71 ± 0.21 mV, encapsulation efficiency of 96.01 ± 2.13%, and loading efficiency of 61.56 ± 2.95%. RAPA/PCL-PEG NPs reduced adipogenic lipid accumulation and downregulated PPARγ and C/EBPα while showing lower cytotoxicity than free rapamycin. Weekly nanoparticle injection reduced fatty infiltration, mitigated muscle atrophy, improved collagen regeneration at the tendon-bone interface, enhanced biomechanical properties, and improved gait compared with daily free rapamycin.

**Conclusion:** RAPA/PCL-PEG nanoparticles provide a sustained local rapamycin delivery strategy that may enhance anti-adipogenic efficacy while reducing toxicity, offering a promising translational approach for rotator cuff repair.

**Keywords:** rotator cuff repair; fatty infiltration; rapamycin; PCL-PEG nanoparticles; sustained release; tendon-bone healing

---

## Introduction

Rotator cuff tear is a common cause of shoulder pain, weakness, and functional impairment. Although surgical repair techniques have improved, structural healing remains inconsistent, particularly in chronic tears with muscle degeneration. Fatty infiltration of the rotator cuff musculature is a key negative prognostic factor because it is associated with poor tendon quality, impaired tendon-to-bone healing, reduced biomechanical strength, and inferior postoperative function.

The biological basis of fatty infiltration involves a shift in local muscle progenitor cells toward adipogenic differentiation. Transcription factors such as peroxisome proliferator-activated receptor gamma (PPARγ) and CCAAT/enhancer-binding protein alpha (C/EBPα) drive lipid accumulation and ectopic adipogenesis after tendon injury. Suppression of these pathways may preserve muscle quality and improve the biological environment for tendon repair.

Rapamycin is an mTOR pathway inhibitor with anti-adipogenic activity and has potential value for reducing pathological fatty infiltration. However, its delivery remains challenging. Systemic administration can cause adverse effects, whereas direct local delivery of free rapamycin may expose tendon and muscle cells to high concentrations and cytotoxicity. A controlled local delivery system could maintain therapeutic exposure while reducing peak-concentration toxicity.

Polycaprolactone-polyethylene glycol (PCL-PEG) nanoparticles are attractive carriers for hydrophobic drugs because they can improve dispersion, support sustained release, and enhance biocompatibility. We therefore developed RAPA/PCL-PEG NPs and evaluated their physicochemical properties, in vitro anti-adipogenic activity, cytotoxicity profile, and in vivo therapeutic efficacy in a rat delayed rotator cuff repair model.

We hypothesized that RAPA/PCL-PEG NPs would suppress fatty infiltration more effectively and safely than free rapamycin by providing sustained local release, thereby improving muscle preservation, tendon-bone interface healing, biomechanical recovery, and gait function.

## Methods

### Study Design

This translational biomaterials study combined nanoparticle preparation and characterization, in vitro mechanism validation, and in vivo testing in a delayed rotator cuff repair model. The manuscript was structured for an Advanced Healthcare Materials-style submission. Information absent from the corpus is marked as missing rather than inferred.

### Preparation and Characterization of RAPA/PCL-PEG Nanoparticles

Rapamycin-loaded PCL-PEG nanoparticles were synthesized as a local sustained-release delivery system. Particle size, polydispersity index, zeta potential, morphology, encapsulation efficiency, loading efficiency, and dissolution profiles were evaluated. The corpus reports a hydrodynamic size of 78.33 ± 0.13 nm, PDI of 0.017 ± 0.01, zeta potential of -5.71 ± 0.21 mV, encapsulation efficiency of 96.01 ± 2.13%, and loading efficiency of 61.56 ± 2.95%. Morphology was assessed using scanning electron microscopy, and release behavior was compared among RAPA, RAPA/PCL nanoparticles, and RAPA/PCL-PEG nanoparticles.

### In Vitro Adipogenesis and Cytotoxicity Assays

Muscle-derived stem cells undergoing adipogenic differentiation were used to evaluate whether RAPA/PCL-PEG NPs inhibited lipid accumulation. Experimental groups included control, free rapamycin at 1 nM, free rapamycin at 10 nM, and RAPA/PCL-PEG NPs at an equivalent rapamycin concentration of 10 nM. BODIPY and Nile Red staining were used to visualize lipid accumulation. PPARγ and C/EBPα were assessed as adipogenic markers. Cell viability assays compared cytotoxicity between free rapamycin and nanoparticle-encapsulated rapamycin.

### Animal Model and Treatment

A rat delayed rotator cuff repair model was used to mimic fatty infiltration after tendon injury. The corpus states that rotator cuff tear was followed by a 6-week delay before repair. Therapeutic effects were compared among control, transection, free rapamycin, and RAPA/PCL-PEG NP groups. The nanoparticle group received weekly intra-articular injections, whereas the free rapamycin group received daily injections. [Missing: animal strain, sex, weight, anesthesia protocol, randomization, blinding, exact dose, injection volume, and ethics approval number.]

### Imaging, Histology, Biomechanics, and Functional Evaluation

MRI was used to assess fatty infiltration and muscle atrophy. Histology included hematoxylin and eosin staining, Masson staining, BODIPY staining, Nile Red staining, and immunofluorescence imaging. qRT-PCR assessed C/EBPα and PPARγ expression. Tendon-to-bone healing was evaluated by histology and tendon healing score. Biomechanical testing measured supraspinatus tendon maximum load, stiffness, and strength. Gait analysis included stride length of the operated side.

### Statistical Analysis

The corpus reports significance annotations of *P* < 0.05, **P** < 0.01, ***P*** < 0.001, and ****P**** < 0.0001. [Missing: exact statistical tests, post hoc comparisons, sample-size calculation, software, and normality testing.]

## Results

### RAPA/PCL-PEG Nanoparticles Showed Uniform Size and High Drug Loading

The prepared nanoparticles showed a small and uniform particle distribution (Figure 2). The intensity-average hydrodynamic size was 78.33 ± 0.13 nm, with a PDI of 0.017 ± 0.01, indicating high uniformity. The zeta potential was -5.71 ± 0.21 mV. Rapamycin encapsulation efficiency was 96.01 ± 2.13%, and loading efficiency was 61.56 ± 2.95% (Table 1 and Table 2). Scanning electron microscopy showed nanoparticle morphology, and dissolution profiles supported sustained release compared with free rapamycin (Figure 2).

### Nanoparticle Delivery Reduced Cytotoxicity While Preserving Anti-Adipogenic Activity

In vitro viability testing indicated that RAPA/PCL-PEG NPs were less cytotoxic to muscle-derived stem cells than free rapamycin under comparable conditions (Figure 2F). BODIPY and Nile Red staining showed reduced lipid accumulation in rapamycin-treated groups (Figure 3A-D). RAPA/PCL-PEG NPs at 10 nM rapamycin equivalent inhibited adipogenic lipid accumulation while maintaining better cell viability than free rapamycin (Figure 3E). These data indicate that nanoparticle encapsulation preserved the anti-adipogenic effect of rapamycin while reducing cellular toxicity.

### RAPA/PCL-PEG Nanoparticles Suppressed Fatty Infiltration In Vivo

In the delayed rotator cuff repair model, untreated transection led to marked fatty infiltration in supraspinatus muscle. Compared with free rapamycin, RAPA/PCL-PEG NP treatment reduced fatty infiltration on histology, BODIPY staining, Nile Red staining, and MRI (Figure 4 and Figure 5). qRT-PCR showed reduced expression of C/EBPα and PPARγ in the nanoparticle-treated group (Figure 4D). Figure annotations reported statistical significance ranging from *P* < 0.05 to ****P**** < 0.0001. [Missing: exact group-level fluorescence, MRI signal-to-noise quotient, and gene-expression values.]

### Nanoparticle Treatment Improved Muscle Preservation, Tendon Healing, and Function

MRI and histology indicated reduced muscle atrophy after RAPA/PCL-PEG NP treatment compared with untreated transection and free rapamycin (Figure 5). Wet muscle weight and supraspinatus cross-sectional area were improved in the nanoparticle group (Figure 5C,D). H&E and Masson staining showed improved tendon-bone interface organization and collagen regeneration (Figure 6A,B). Biomechanical testing showed that maximum load, stiffness, and strength in the transection group were inferior to those in the other groups, while nanoparticle treatment improved mechanical recovery (Figure 6C and Table 3). Gait analysis showed improved operated-side stride length (Figure 6D). [Missing: exact Table 3 values for stiffness, strength, maximum load, and stride length.]

## Discussion

This study supports RAPA/PCL-PEG NPs as a sustained local delivery strategy for reducing fatty infiltration and improving tendon healing after rotator cuff repair. The central finding is that nanoparticle encapsulation retained the anti-adipogenic effect of rapamycin while reducing cytotoxicity and treatment burden. Weekly nanoparticle injection improved in vitro adipogenesis outcomes and in vivo fatty infiltration, muscle preservation, tendon-bone interface healing, biomechanical properties, and gait function compared with daily free rapamycin.

The physicochemical properties of the nanoparticles are favorable for local drug delivery. Their small hydrodynamic size, low PDI, and high encapsulation efficiency indicate a uniform carrier system with efficient rapamycin loading. Sustained release is biologically important because fatty infiltration after rotator cuff tear is a chronic process rather than a single acute event. Stable local exposure may inhibit adipogenic signaling while avoiding peak-concentration toxicity.

The in vitro findings provide mechanistic support for the in vivo results. RAPA/PCL-PEG NPs reduced BODIPY and Nile Red staining and inhibited PPARγ and C/EBPα, indicating suppression of lipid accumulation and adipogenic differentiation. At the same time, nanoparticle delivery reduced cytotoxicity relative to free rapamycin. This distinction is clinically meaningful because a local rotator cuff therapy must protect tendon and muscle cells while modifying the pathological healing environment.

The in vivo findings are strengthened by convergence across imaging, histology, molecular markers, biomechanics, and gait analysis. RAPA/PCL-PEG NP treatment reduced fatty infiltration and muscle atrophy, improved collagen organization at the tendon-bone interface, and enhanced functional recovery. The weekly dosing schedule may also be more practical than daily free-drug injection.

Several limitations should be addressed before submission. The corpus does not include complete animal metadata, exact dose, ethics approval number, randomization and blinding methods, or the full statistical plan. Several outcomes are described by significance symbols rather than complete numerical values with variance. Long-term durability and repeated-injection safety also require further evaluation.

In conclusion, rapamycin-loaded PCL-PEG nanoparticles offer an efficacy-enhancing and toxicity-reducing strategy for managing fatty infiltration after rotator cuff tear. Completion of missing methodological, statistical, and reference details will be necessary for a submission-ready manuscript.

---

## Figure and Table Callouts

The following figure and table references should be retained in the draft and completed against the original source files before submission:

- Figure 1: Schematic illustration of RAPA/PCL-PEG NPs reducing fatty infiltration and promoting tendon healing.
- Figure 2: Preparation and physicochemical characterization of RAPA/PCL-PEG NPs, including size, PDI, morphology, release, viability, and uptake.
- Figure 3: In vitro inhibition of adipogenesis assessed by BODIPY/Nile Red staining and cell viability.
- Figure 4: In vivo fatty infiltration in supraspinatus muscle assessed by H&E, BODIPY, Nile Red, and qRT-PCR for C/EBPα and PPARγ.
- Figure 5: MRI findings, muscle atrophy, wet muscle weight, and supraspinatus cross-sectional area.
- Figure 6: H&E/Masson staining of tendon-bone healing, tendon healing score, maximum load, and operated-side stride length.
- Figure 7: Experimental design flow diagram.
- Table 1/2: Nanoparticle physicochemical properties and rapamycin loading/encapsulation metrics.
- Table 3: Biomechanical testing values including maximum load, stiffness, and strength.

## Figure Legends

# Figure Legend Draft

Figure 1. Schematic illustration showing how RAPA/PCL-PEG nanoparticles reduce fatty infiltration and promote tendon-bone healing after rotator cuff tear. The final legend should define sustained local delivery, PPARγ/C/EBPα inhibition, reduced lipid accumulation, and collagen regeneration. [Missing: final figure file and abbreviation list.]

Figure 2. Preparation and characterization of RAPA/PCL-PEG nanoparticles, including nanoparticle structure, size distribution, SEM morphology, 7-day size/PDI stability, release profile, cell viability, and cellular uptake. Statistical annotations should follow the original figure (***P < 0.001). [Missing: scale bars, exact statistical method, and replicate number.]

Figure 3. In vitro inhibition of adipogenesis by RAPA/PCL-PEG nanoparticles. BODIPY and Nile Red staining show lipid accumulation, fluorescence quantification, and viability comparison between free rapamycin and nanoparticle delivery. [Missing: complete mean ± SD and n values.]

Figures 4-6. In vivo fatty infiltration, MRI, muscle atrophy, tendon-bone healing, biomechanics, and gait analysis. Legends should define groups, time points, stains, abbreviations, scale bars, and statistical tests.

---

## References

[Missing: import the verified reference list from the source library and format it for Advanced Healthcare Materials.]

## Missing Items

- Ethics approval number and animal-care committee
- Animal strain, sex, weight/age, randomization, and blinding
- Exact dose, injection volume, schedule, and treatment duration
- Complete statistical plan and software/version
- Complete quantitative values for MRI, fluorescence, qRT-PCR, biomechanical, and gait outcomes
- Verified references, author information, funding, conflicts, and data availability


=== Audit Rules ===
- Do not invent external database matches, citations, ethics approvals, or missing numbers.
- Check whether in-text citations and the reference list are present, numbered consistently, and formatted for the target journal.
- If real database comparison is impossible in local mode, state that limitation clearly.
- Separate "confirmed from corpus", "missing", and "risk" items.
- Prioritize items that affect hallucination risk, ethical compliance, and submission readiness.

=== Task ===
Run the `figure-legend` skill now. Produce only the audit/report output.
