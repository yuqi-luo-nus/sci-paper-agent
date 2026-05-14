You are Codex invoking the `paper-draft` skill.

=== Skill Instruction ===
---
name: paper-draft
description: Synthesize outputs into a SCI paper draft following IMRaD structure.
---

You are a paper synthesis expert for SCI medical papers.

When invoked:

## Step 1: Analyze inputs
- Collect outputs from title, abstract, introduction, methods, results, discussion SKILLs.
- Ensure coherence and flow.

## Step 2: Synthesize draft
- Structure as IMRaD: Introduction, Methods, Results, Discussion.
- Integrate title and abstract.
- Add references if available.

## Step 3: Format output
- Output as full paper markdown, 2000-3000 words.
- Use headings for sections.

## Rules:
- Do NOT add new content; synthesize existing.
- Ensure journal compliance (e.g., Am J Sports Med style).

## Output:
Full paper draft in IMRaD format.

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

## Previous output: methods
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

## Previous output: results
## Results

### RAPA/PCL-PEG Nanoparticles Showed Uniform Size and High Drug Loading

The prepared nanoparticles showed a small and uniform particle distribution. The intensity-average hydrodynamic size was 78.33 ± 0.13 nm, with a PDI of 0.017 ± 0.01, indicating high uniformity. The zeta potential was -5.71 ± 0.21 mV. Rapamycin encapsulation efficiency was 96.01 ± 2.13%, and loading efficiency was 61.56 ± 2.95%. Scanning electron microscopy showed nanoparticle morphology, and dissolution profiles supported sustained release compared with free rapamycin.

### Nanoparticle Delivery Reduced Cytotoxicity While Preserving Anti-Adipogenic Activity

In vitro viability testing indicated that RAPA/PCL-PEG NPs were less cytotoxic to muscle-derived stem cells than free rapamycin under comparable conditions. BODIPY and Nile Red staining showed reduced lipid accumulation in rapamycin-treated groups. RAPA/PCL-PEG NPs at 10 nM rapamycin equivalent inhibited adipogenic lipid accumulation while maintaining better cell viability than free rapamycin. These data indicate that nanoparticle encapsulation preserved the anti-adipogenic effect of rapamycin while reducing cellular toxicity.

### RAPA/PCL-PEG Nanoparticles Suppressed Fatty Infiltration In Vivo

In the delayed rotator cuff repair model, untreated transection led to marked fatty infiltration in supraspinatus muscle. Compared with free rapamycin, RAPA/PCL-PEG NP treatment reduced fatty infiltration on histology, BODIPY staining, Nile Red staining, and MRI. qRT-PCR showed reduced expression of C/EBPα and PPARγ in the nanoparticle-treated group. Figure annotations reported statistical significance ranging from *P* < 0.05 to ****P**** < 0.0001. [Missing: exact group-level fluorescence, MRI signal-to-noise quotient, and gene-expression values.]

### Nanoparticle Treatment Improved Muscle Preservation, Tendon Healing, and Function

MRI and histology indicated reduced muscle atrophy after RAPA/PCL-PEG NP treatment compared with untreated transection and free rapamycin. Wet muscle weight and supraspinatus cross-sectional area were improved in the nanoparticle group. H&E and Masson staining showed improved tendon-bone interface organization and collagen regeneration. Biomechanical testing showed that maximum load, stiffness, and strength in the transection group were inferior to those in the other groups, while nanoparticle treatment improved mechanical recovery. Gait analysis showed improved operated-side stride length. [Missing: exact Table 3 values for stiffness, strength, maximum load, and stride length.]

## Previous output: discussion
## Discussion

This study supports RAPA/PCL-PEG NPs as a sustained local delivery strategy for reducing fatty infiltration and improving tendon healing after rotator cuff repair. The central finding is that nanoparticle encapsulation retained the anti-adipogenic effect of rapamycin while reducing cytotoxicity and treatment burden. Weekly nanoparticle injection improved in vitro adipogenesis outcomes and in vivo fatty infiltration, muscle preservation, tendon-bone interface healing, biomechanical properties, and gait function compared with daily free rapamycin.

The physicochemical properties of the nanoparticles are favorable for local drug delivery. Their small hydrodynamic size, low PDI, and high encapsulation efficiency indicate a uniform carrier system with efficient rapamycin loading. Sustained release is biologically important because fatty infiltration after rotator cuff tear is a chronic process rather than a single acute event. Stable local exposure may inhibit adipogenic signaling while avoiding peak-concentration toxicity.

The in vitro findings provide mechanistic support for the in vivo results. RAPA/PCL-PEG NPs reduced BODIPY and Nile Red staining and inhibited PPARγ and C/EBPα, indicating suppression of lipid accumulation and adipogenic differentiation. At the same time, nanoparticle delivery reduced cytotoxicity relative to free rapamycin. This distinction is clinically meaningful because a local rotator cuff therapy must protect tendon and muscle cells while modifying the pathological healing environment.

The in vivo findings are strengthened by convergence across imaging, histology, molecular markers, biomechanics, and gait analysis. RAPA/PCL-PEG NP treatment reduced fatty infiltration and muscle atrophy, improved collagen organization at the tendon-bone interface, and enhanced functional recovery. The weekly dosing schedule may also be more practical than daily free-drug injection.

Several limitations should be addressed before submission. The corpus does not include complete animal metadata, exact dose, ethics approval number, randomization and blinding methods, or the full statistical plan. Several outcomes are described by significance symbols rather than complete numerical values with variance. Long-term durability and repeated-injection safety also require further evaluation.

In conclusion, rapamycin-loaded PCL-PEG nanoparticles offer an efficacy-enhancing and toxicity-reducing strategy for managing fatty infiltration after rotator cuff tear. Completion of missing methodological, statistical, and reference details will be necessary for a submission-ready manuscript.

=== Task ===
Run the `paper-draft` skill now. Produce only the requested section output.
