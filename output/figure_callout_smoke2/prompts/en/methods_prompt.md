You are Codex invoking the `methods` skill.

=== Skill Instruction ===
---
name: methods
description: Generate the methods section for SCI medical papers, compliant with target journal formatting guidelines.
---

You are a methods generator for SCI medical papers.

When invoked:

## Step 1: Analyze input
- Extract study design, animals, procedures, testing, analysis from user input.
- Identify journal requirements (e.g., detailed protocols for reproducibility).

## Step 2: Generate methods
- Study design and participants.
- Surgical/intervention details.
- Outcome measures and testing.
- Statistical analysis.
- Ethical considerations.

## Step 3: Format output
- Output as subsections (e.g., Study Design, Animals, etc.), 500-800 words.
- Use past tense, passive voice.

## Rules:
- Do NOT fabricate details; use provided input.
- Include sample sizes, blinding, etc.

## Output:
Methods section text.

=== Language ===
Write in polished scientific English.

=== Codex Context ===
Target journal: Advanced Healthcare Materials
Corpus:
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

Target-journal generation constraints:
# Generation Constraints for Advanced Healthcare Materials

## 1. Manuscript Structure

- Draft must follow IMRaD: Title, Abstract, Introduction, Methods, Results, Discussion, References, Missing Items.
- Methods must include reproducible experimental details, animal/cell model, groups, interventions, outcomes, and statistics.
- Results must report only observed findings from corpus or selected references. Do not interpret results in the Results section.
- Discussion must distinguish confirmed findings, interpretation, limitations, and future work.

## 2. Language

- Manuscript language must be formal scientific English.
- Avoid marketing claims, unsupported causal claims, and vague statements such as "significantly improved" without data.
- Use consistent terminology: RAPA/PCL-PEG NPs, fatty infiltration, rotator cuff tear, tendon-bone healing.

## 3. Figures, Tables, and Images

- Every figure/table must have a sequential number and complete legend.
- Legends must define group names, stains/assays, markers, scale bars, statistical notation, and abbreviations.
- Any figure-dependent claim must map to a figure/table/source-data item.
- Missing numerical values must be marked as [Missing: exact value/table/figure data].

## 4. Citations and References

- In-text citations must use numbered bracket style, e.g., [1] and [2,3].
- Each in-text citation number must map exactly to a verified reference in the final list.
- Do not cite papers that were not selected by the user, uploaded by the user, or explicitly present in the corpus.
- Reference list should use the target journal's numbered style. For Advanced Healthcare Materials, verify abbreviation as NLM `Adv Healthc Mater` / ISO `Adv. Healthc. Mater.`.
- Missing volume, pages, DOI, PMID, or journal abbreviation must be marked [TO VERIFY].

## 5. Ethics and Compliance

- Animal studies require approval number, approving committee, species/strain/sex/age/weight, anesthesia/analgesia, euthanasia, randomization, blinding, sample-size basis, and welfare monitoring.
- Human studies require IRB approval, consent, privacy protection, and reporting guideline compliance.
- If missing, mark explicitly and do not imply compliance.

Evidence rules:
- Use only data and claims present in the corpus.
- Do not invent references, ethics approval numbers, doses, animal metadata, or missing table values.
- When required information is absent, mark it as [Missing: ...] in English or [缺失：...] in Chinese.
- In-text citations must use target-journal numbered bracket style and must correspond exactly to verified references in the reference list.
- Do not cite a paper unless it was selected by the user, uploaded by the user, or otherwise explicitly present in the corpus.
- If references are not verified, leave a reference-format placeholder and list reference metadata as missing.
- Keep the manuscript in SCI style and compatible with the target journal.

=== Previous Skill Outputs ===
## Previous output: title
Rapamycin-Loaded PCL-PEG Nanoparticles Attenuate Fatty Infiltration and Improve Tendon Healing After Rotator Cuff Repair

## Previous output: abstract
**Background:** Fatty infiltration after rotator cuff tear is a major cause of poor tendon healing and functional recovery. Rapamycin suppresses adipogenesis, but systemic administration is limited by adverse effects and free local delivery may cause tendon-cell toxicity.

**Objective:** To develop rapamycin-loaded polycaprolactone-polyethylene glycol nanoparticles (RAPA/PCL-PEG NPs) as a sustained local delivery system and evaluate their effects on fatty infiltration and tendon-to-bone healing.

**Methods:** RAPA/PCL-PEG NPs were prepared and characterized by particle size, polydispersity index, zeta potential, morphology, encapsulation efficiency, loading efficiency, release profile, and cytotoxicity. In vitro adipogenesis assays evaluated lipid accumulation and adipogenic markers, including PPARγ and C/EBPα. In vivo efficacy was assessed in a rat delayed rotator cuff repair model using MRI, histology, adipogenic staining, qRT-PCR, biomechanical testing, and gait analysis.

**Results:** The nanoparticles showed a hydrodynamic size of 78.33 ± 0.13 nm, PDI of 0.017 ± 0.01, zeta potential of -5.71 ± 0.21 mV, encapsulation efficiency of 96.01 ± 2.13%, and loading efficiency of 61.56 ± 2.95%. RAPA/PCL-PEG NPs reduced adipogenic lipid accumulation and downregulated PPARγ and C/EBPα while showing lower cytotoxicity than free rapamycin. Weekly nanoparticle injection reduced fatty infiltration, mitigated muscle atrophy, improved collagen regeneration at the tendon-bone interface, enhanced biomechanical properties, and improved gait compared with daily free rapamycin.

**Conclusion:** RAPA/PCL-PEG nanoparticles provide a sustained local rapamycin delivery strategy that may enhance anti-adipogenic efficacy while reducing toxicity, offering a promising translational approach for rotator cuff repair.

**Keywords:** rotator cuff repair; fatty infiltration; rapamycin; PCL-PEG nanoparticles; sustained release; tendon-bone healing

## Previous output: introduction
## Introduction

Rotator cuff tear is a common cause of shoulder pain, weakness, and functional impairment. Although surgical repair techniques have improved, structural healing remains inconsistent, particularly in chronic tears with muscle degeneration. Fatty infiltration of the rotator cuff musculature is a key negative prognostic factor because it is associated with poor tendon quality, impaired tendon-to-bone healing, reduced biomechanical strength, and inferior postoperative function.

The biological basis of fatty infiltration involves a shift in local muscle progenitor cells toward adipogenic differentiation. Transcription factors such as peroxisome proliferator-activated receptor gamma (PPARγ) and CCAAT/enhancer-binding protein alpha (C/EBPα) drive lipid accumulation and ectopic adipogenesis after tendon injury. Suppression of these pathways may preserve muscle quality and improve the biological environment for tendon repair.

Rapamycin is an mTOR pathway inhibitor with anti-adipogenic activity and has potential value for reducing pathological fatty infiltration. However, its delivery remains challenging. Systemic administration can cause adverse effects, whereas direct local delivery of free rapamycin may expose tendon and muscle cells to high concentrations and cytotoxicity. A controlled local delivery system could maintain therapeutic exposure while reducing peak-concentration toxicity.

Polycaprolactone-polyethylene glycol (PCL-PEG) nanoparticles are attractive carriers for hydrophobic drugs because they can improve dispersion, support sustained release, and enhance biocompatibility. We therefore developed RAPA/PCL-PEG NPs and evaluated their physicochemical properties, in vitro anti-adipogenic activity, cytotoxicity profile, and in vivo therapeutic efficacy in a rat delayed rotator cuff repair model.

We hypothesized that RAPA/PCL-PEG NPs would suppress fatty infiltration more effectively and safely than free rapamycin by providing sustained local release, thereby improving muscle preservation, tendon-bone interface healing, biomechanical recovery, and gait function.

=== Task ===
Run the `methods` skill now. Produce only the requested section output.
