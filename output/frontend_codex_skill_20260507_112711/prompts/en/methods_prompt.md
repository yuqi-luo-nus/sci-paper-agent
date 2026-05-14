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
Target journal: American Journal of Sports Medicine(Am J Sports Med)
Corpus:
研究类型：对照实验室研究 (动物模型)
核心问题：在兔急性肩袖撕裂模型中，比较新型H环无结双排修复术与经典打结缝合桥修复术，在术后不同时间点（0, 2, 4, 8周）的生物力学性能（极限负荷、刚度）和组织学愈合质量（纤维软骨再生、胶原构成、血管化）方面的差异。
主要方法：使用46只新西兰白兔，建立双侧冈上肌急性撕裂模型，随机一侧接受HLDR修复，另一侧接受KSBR修复。在术后0、2、4、8周处死动物，进行生物力学测试（极限失效负荷、刚度）、组织学分析（改良Watkins评分、Safranin O染色、Masson染色、Picrosirius红偏振光染色）、免疫组化（CD31标记血管）及MRI扫描（计算信号-噪声商数评估愈合）。
关键结论：两种技术均能实现腱-骨愈合。但HLDR组在术后0周（初始强度）和8周（愈合成熟后）​ 的生物力学性能（极限负荷与刚度）均显著优于KSBR组。在组织学上，HLDR组在术后4周和8周表现出更优的肌腱成熟度评分、更大的纤维软骨再生面积、更高的Ⅰ型胶原比例以及更显著的血管生成。其优势可能源于无结设计对血运的保留以及构造提供的动态压应力。
目标期刊：American Journal of Sports Medicine(Am J Sports Med)


Figure 1. Surgical repair photographs for the torn supraspinatus tendon (SSP) to the greater tuberosity (GT) using the H-loop knotless double-row repair and knotted suture bridge repair in rabbits. (A) Observation of the intact tendon-to-bone insertion. (B) The crescent-shaped torn supraspinatus model. (C) The H-loop knotless double-row repair performed at the left shoulder. (D) The knotted suture bridge repair performed at the right shoulder.


Figure 2. Illustrations of the (A) H-loop knotless double repair and (B) knotted suture bridge repair. 


The modified Watkins tendon maturation scoring system was used to quantitatively evaluate the healing of the tendon-to-bone insertion, including 5 histological parameters: the cellularity, parallel cells, fiber organization, fibrocytes, and insertion histologic pattern (Table 1). A higher score indicates better tendon-to-bone healing.

Figure 3. (A) Magnetic resonance imaging scans of the H-loop knotless double repair (HLDR) and knotted suture bridge repair (KSBR) groups at 2, 4, and 8 weeks postoperatively. (B) Quantitative analysis of signal-to-noise quotient (SNQ). ****P <.0001. The tendon-to-bone interface is marked by a bright arrow. W, weeks.



The ultimate load to failure and stiffness of tendon-to-bone integration increased with time postoperatively in the HLDR and KSBR groups. The HLDR group showed a significantly higher ultimate load to failure (P = .007 and P < .001, respectively) and stiffness (P = .025 and P = .007, respectively) than those of the KSBR group at 0 and 8 weeks. However, no significant differences were presented in terms of the ultimate load to failure and stiffness between the groups at 2 and 4 weeks (P > .05) (Tables 2 and 3).


Figure 4. (A) Representative hematoxylin and eosin staining (*40 magnification) of the tendon-to-bone interface formation in the H-loop knotless double-row repair (HLDR) and knotted suture bridge repair (KSBR) groups at 2, 4, and 8 weeks postoperatively. (B) The healing of the repaired tendon-to-bone insertion was quantified by the modified Watkins Tendon Maturity Scoring System. **P <.01, ***P<.001. B, bone; I, tendon-to-bone interface; T, tendon; W, weeks.


Figure 5. (A) Representative Safranin O/fast green staining (*40 magnification) of the tendon-to-bone healing in the H-loop knot less double-row repair (HLDR) and knotted suture bridge repair (KSBR) groups at 2, 4, and 8 weeks postoperatively. (B) The meta chromasia was stained red and represented the newly formed fibrocartilage. ****P<.0001. B, bone; I, tendon-to bone-interface; T, tendon; W, weeks.


Figure 6. Representative Masson trichrome staining (*40 magnification) of the tendon-to-bone healing in the H-loop knotless double-row repair (HLDR) and knotted suture bridge repair (KSBR) groups at 2, 4, and 8 weeks postoperatively. B, bone; I, tendon-to bone-interface; T, tendon; W, weeks.


Figure 7. (A) Representative picrosirius red staining (*100 magnification) of the tendon-to-bone healing in the H-loop knotless double-row repair (HLDR) and knotted suture bridge repair (KSBR) groups at 2, 4, and 8 weeks postoperatively. (B) Semiquan titative analysis of the collagen type 1 composition across the tendon-to-bone interface based on the brightness. ****P<.0001. B, bone; I, tendon-to bone-interface; T, tendon; W, weeks.


Figure 8. (A) Representative CD31 immunohistochemical staining (*200 magnification) of repaired site near the suture in the H-loop knotless double-row repair (HLDR) and knotted suture bridge repair (KSBR) groups at 2, 4, and 8 weeks postoperatively. (B) Quantitative analysis of CD31+ cell counts. ****P < .0001. Dark arrows identify the CD31+ vessels. W, weeks.

Target-journal generation constraints:
# Generation Constraints for American Journal of Sports Medicine(Am J Sports Med)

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
- Reference list should use the target journal's numbered style. For American Journal of Sports Medicine(Am J Sports Med), verify abbreviation as NLM `[TO VERIFY]` / ISO `[TO VERIFY]`.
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
