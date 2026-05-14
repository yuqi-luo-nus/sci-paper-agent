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
用中文撰写，保持 SCI 论文逻辑与术语准确；保留必要英文缩写。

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
雷帕霉素负载 PCL-PEG 纳米颗粒减轻肩袖修复后脂肪浸润并改善腱骨愈合

## Previous output: abstract
**背景：** 肩袖撕裂后的脂肪浸润是影响腱骨愈合和功能恢复的重要因素。雷帕霉素可抑制脂肪生成，但全身给药存在不良反应，游离药物局部给药又可能造成肌腱细胞毒性。

**目的：** 构建雷帕霉素负载聚己内酯-聚乙二醇纳米颗粒（RAPA/PCL-PEG NPs）作为局部缓释递送系统，并评价其对脂肪浸润和腱骨愈合的影响。

**方法：** 制备并表征 RAPA/PCL-PEG NPs，检测粒径、多分散指数、Zeta 电位、形貌、包封率、载药率、释放曲线及细胞毒性。体外脂肪分化实验用于评价脂质沉积及 PPARγ、C/EBPα 等脂肪生成标志物。体内采用大鼠肩袖撕裂延迟修复模型，通过 MRI、组织学、脂肪染色、qRT-PCR、生物力学测试和步态分析评估治疗效果。

**结果：** 纳米颗粒水合粒径为 78.33 ± 0.13 nm，PDI 为 0.017 ± 0.01，Zeta 电位为 -5.71 ± 0.21 mV，包封率为 96.01 ± 2.13%，载药率为 61.56 ± 2.95%。RAPA/PCL-PEG NPs 可降低脂质沉积并下调 PPARγ 和 C/EBPα，同时较游离雷帕霉素表现出更低细胞毒性。在动物模型中，每周注射纳米颗粒较每日游离雷帕霉素更能减轻脂肪浸润和肌肉萎缩，促进腱骨界面胶原再生，改善生物力学性能和步态。

**结论：** RAPA/PCL-PEG NPs 可作为一种局部缓释递送策略，在增强雷帕霉素抗脂肪生成作用的同时降低毒性，为改善肩袖修复预后提供潜在转化方案。

**关键词：** 肩袖修复；脂肪浸润；雷帕霉素；PCL-PEG 纳米颗粒；缓释递送；腱骨愈合

## Previous output: introduction
## 引言

肩袖撕裂是导致肩痛、无力和功能障碍的常见疾病。尽管手术修复技术持续进步，慢性肩袖撕裂尤其合并肌肉退变者的结构愈合仍不稳定。肩袖肌群脂肪浸润是影响预后的关键因素，与肌腱质量下降、腱骨愈合受损、生物力学强度降低及术后功能不佳密切相关。

脂肪浸润的发生涉及局部肌源性细胞向脂肪分化方向偏移。PPARγ 和 C/EBPα 等转录因子可促进脂质沉积和异位脂肪生成。抑制这些通路有望保护肌肉质量，并改善肩袖修复后的局部愈合微环境。

雷帕霉素作为 mTOR 通路抑制剂具有抗脂肪生成潜力，但其应用受递送方式限制。全身用药可能带来免疫抑制等不良反应，而游离雷帕霉素局部注射又可能使肌腱和肌肉细胞暴露于较高峰浓度并产生细胞毒性。因此，构建一种可维持局部治疗浓度且降低峰浓度毒性的缓释递送系统具有重要意义。

PCL-PEG 纳米颗粒适合递送疏水性药物，具有改善分散性、支持缓释和提高生物相容性的潜力。本研究构建 RAPA/PCL-PEG NPs，并系统评价其理化性质、体外抗脂肪生成作用、细胞毒性及在大鼠延迟肩袖修复模型中的治疗效果。

本研究假设 RAPA/PCL-PEG NPs 可通过持续局部释放较游离雷帕霉素更安全有效地抑制脂肪浸润，从而改善肌肉保留、腱骨界面愈合、生物力学恢复和步态功能。

## Previous output: methods
## 方法

### 研究设计

本研究为转化医学材料研究，包含纳米颗粒制备与表征、体外机制验证以及大鼠延迟肩袖修复模型体内评价。稿件结构参考 Advanced Healthcare Materials 论文格式。语料中未提供的信息不进行虚构，而以缺失项标注。

### RAPA/PCL-PEG 纳米颗粒制备与表征

制备雷帕霉素负载 PCL-PEG 纳米颗粒作为局部缓释递送系统，并检测粒径、多分散指数、Zeta 电位、形貌、包封率、载药率和释放曲线。语料显示，纳米颗粒水合粒径为 78.33 ± 0.13 nm，PDI 为 0.017 ± 0.01，Zeta 电位为 -5.71 ± 0.21 mV，平均包封率为 96.01 ± 2.13%，平均载药率为 61.56 ± 2.95%。通过扫描电镜观察颗粒形貌，并比较 RAPA、RAPA/PCL NPs 和 RAPA/PCL-PEG NPs 的释放行为。

### 体外脂肪分化与细胞毒性检测

采用脂肪诱导分化的肌源性干细胞评价 RAPA/PCL-PEG NPs 对脂质沉积的抑制作用。实验组包括对照组、游离雷帕霉素 1 nM、游离雷帕霉素 10 nM 和等效 10 nM 雷帕霉素的 RAPA/PCL-PEG NPs 组。使用 BODIPY 和 Nile Red 染色观察脂质沉积，检测 PPARγ 和 C/EBPα 等脂肪生成标志物，并通过细胞活力实验比较游离雷帕霉素与纳米颗粒递送雷帕霉素的细胞毒性。

### 动物模型与干预

采用大鼠延迟肩袖修复模型模拟肌肉脂肪浸润。语料显示，肩袖撕裂后延迟 6 周进行修复，并比较对照、单纯切断、游离雷帕霉素和 RAPA/PCL-PEG NPs 各组疗效。纳米颗粒组每周关节腔注射，游离雷帕霉素组每日注射。[缺失：动物品系、性别、体重、麻醉方案、随机化、盲法、精确剂量、注射体积和伦理批准号。]

### 影像学、组织学、生物力学和功能评价

MRI 用于评估脂肪浸润和肌肉萎缩。组织学检测包括 H&E 染色、Masson 染色、BODIPY 染色、Nile Red 染色和免疫荧光。qRT-PCR 用于检测 C/EBPα 和 PPARγ 表达。腱骨愈合通过组织学和 tendon healing score 评价。生物力学测试检测冈上肌腱最大载荷、刚度和强度。步态分析包括术侧步幅。

### 统计学分析

语料使用 *P* < 0.05、**P** < 0.01、***P*** < 0.001 和 ****P**** < 0.0001 标注显著性。[缺失：具体统计检验、事后比较、样本量计算、统计软件和正态性检验。]

## Previous output: results
## 结果

### RAPA/PCL-PEG 纳米颗粒粒径均一且载药效率较高

所制备纳米颗粒粒径较小且分布均一。水合粒径为 78.33 ± 0.13 nm，PDI 为 0.017 ± 0.01，提示颗粒均一性良好。Zeta 电位为 -5.71 ± 0.21 mV。雷帕霉素包封率为 96.01 ± 2.13%，载药率为 61.56 ± 2.95%。扫描电镜显示纳米颗粒形貌，释放曲线提示其较游离雷帕霉素具有缓释特征。

### 纳米颗粒递送降低细胞毒性并保留抗脂肪生成作用

体外细胞活力结果提示，在可比条件下 RAPA/PCL-PEG NPs 对肌源性干细胞的毒性低于游离雷帕霉素。BODIPY 和 Nile Red 染色显示雷帕霉素处理组脂质沉积减少。等效 10 nM 雷帕霉素的 RAPA/PCL-PEG NPs 可抑制脂肪生成相关脂质沉积，同时较游离雷帕霉素维持更高细胞活力，说明纳米颗粒递送在保留抗脂肪生成效应的同时降低了细胞毒性。

### RAPA/PCL-PEG 纳米颗粒在体内抑制脂肪浸润

在延迟肩袖修复模型中，单纯切断组冈上肌出现明显脂肪浸润。与游离雷帕霉素相比，RAPA/PCL-PEG NPs 处理组在组织学、BODIPY 染色、Nile Red 染色和 MRI 中均显示脂肪浸润减少。qRT-PCR 显示纳米颗粒组 C/EBPα 和 PPARγ 表达下降。图中显著性标注范围为 *P* < 0.05 至 ****P**** < 0.0001。[缺失：荧光强度、MRI SNQ 和基因表达倍数的完整组间数值。]

### 纳米颗粒治疗改善肌肉保留、腱骨愈合和功能恢复

MRI 和组织学结果提示，RAPA/PCL-PEG NPs 治疗较单纯切断和游离雷帕霉素减轻肌肉萎缩。纳米颗粒组肌肉湿重和冈上肌横截面积改善。H&E 和 Masson 染色显示腱骨界面结构和胶原再生改善。生物力学测试提示切断组冈上肌腱最大载荷、刚度和强度显著低于其他组，而纳米颗粒治疗改善机械性能。步态分析显示术侧步幅改善。[缺失：Table 3 中刚度、强度、最大载荷和步幅的完整数值。]

## Previous output: discussion
## 讨论

本研究支持 RAPA/PCL-PEG NPs 作为一种局部缓释递送策略，用于减轻肩袖修复后的脂肪浸润并改善腱骨愈合。核心发现是，纳米颗粒包载在保留雷帕霉素抗脂肪生成作用的同时降低了细胞毒性和给药负担。与每日游离雷帕霉素相比，每周注射纳米颗粒在体外脂肪生成、体内脂肪浸润、肌肉保留、腱骨界面愈合、生物力学性能和步态功能方面均表现出改善。

纳米颗粒的理化性质适合局部药物递送。较小的水合粒径、较低的 PDI 和较高包封率提示该载体系统均一且载药效率高。缓释特征具有重要生物学意义，因为肩袖撕裂后的脂肪浸润是持续发展的慢性过程，而非单一急性事件。稳定局部暴露有助于持续抑制脂肪生成信号，同时避免游离药物峰浓度导致的毒性。

体外结果为体内疗效提供了机制依据。RAPA/PCL-PEG NPs 减少 BODIPY 和 Nile Red 染色，并抑制 PPARγ 和 C/EBPα，提示其可抑制脂质沉积和脂肪分化。同时，纳米颗粒递送较游离雷帕霉素降低细胞毒性。这一点具有临床意义，因为任何用于肩袖修复的局部治疗都需要在改变病理性愈合环境的同时保护肌腱和肌肉细胞。

体内结果由影像学、组织学、分子标志物、生物力学和步态分析共同支持。RAPA/PCL-PEG NPs 减轻脂肪浸润和肌肉萎缩，改善腱骨界面胶原组织，并促进功能恢复。每周给药方案也比每日游离药物注射更具可操作性。

本研究仍有若干限制。当前语料未提供完整动物信息、精确剂量、伦理批准号、随机化与盲法方法以及完整统计方案。部分结局仅以显著性符号描述，缺少完整均值、变异度和组间比较数值。此外，长期疗效维持及重复注射安全性仍需进一步研究。

综上，雷帕霉素负载 PCL-PEG 纳米颗粒为肩袖撕裂后脂肪浸润管理提供了一种增效减毒策略。补全方法学、统计学和参考文献信息后，该稿件可进一步推进为投稿准备版本。

=== Task ===
Run the `paper-draft` skill now. Produce only the requested section output.
