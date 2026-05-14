#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Codex + Skills bilingual SCI manuscript generator.

This script treats the uploaded corpus as the Codex input, invokes the local
section skills in sequence, exports every prompt, and saves complete English
and Chinese manuscript drafts.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Dict, List

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

try:
    from journal_standard_preflight import build_generation_constraints
except Exception:  # pragma: no cover
    build_generation_constraints = None

os.environ.setdefault("PYTHONIOENCODING", "utf-8")
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parents[1]
SKILLS_DIR = ROOT / ".agents" / "skills"
OPENAI_CONFIG_PATH = ROOT / "config" / "openai_config.json"
SKILL_ORDER = ["title", "abstract", "introduction", "methods", "results", "discussion", "paper-draft"]
AUDIT_SKILL_ORDER = ["figure-legend", "gap-analysis", "ethics-review", "peer-review", "plagiarism-check"]


def load_openai_config() -> None:
    """Load local OpenAI-compatible config for CLI and frontend workflows."""
    if not OPENAI_CONFIG_PATH.exists():
        return
    try:
        with open(OPENAI_CONFIG_PATH, encoding="utf-8") as f:
            config = json.load(f)
    except Exception:
        return
    for key in ["OPENAI_API_KEY", "OPENAI_BASE_URL", "OPENAI_MODEL"]:
        value = str(config.get(key, "")).strip()
        if value and not os.environ.get(key):
            os.environ[key] = value


load_openai_config()


@dataclass
class SkillRun:
    name: str
    language: str
    prompt: str
    output: str
    source: str


def read_text(path: Path) -> str:
    with open(path, encoding="utf-8") as f:
        return f.read().strip()


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text.strip() + "\n")


def load_skill_instruction(skill_name: str) -> str:
    skill_path = SKILLS_DIR / skill_name / "SKILL.md"
    if not skill_path.exists():
        raise FileNotFoundError(f"Missing skill file: {skill_path}")
    return read_text(skill_path)


def detect_target_journal(corpus: str) -> str:
    for line in corpus.splitlines():
        if "目标期刊" in line:
            return line.split("：", 1)[-1].strip()
    return "Advanced Healthcare Materials"


def build_codex_context(corpus: str, target_journal: str) -> str:
    standard_constraints = (
        build_generation_constraints(target_journal)
        if build_generation_constraints
        else "Target-journal standard constraints unavailable."
    )
    return f"""
Target journal: {target_journal}
Corpus:
{corpus}

Target-journal generation constraints:
{standard_constraints}

Evidence rules:
- Use only data and claims present in the corpus.
- Do not invent references, ethics approval numbers, doses, animal metadata, or missing table values.
- When required information is absent, mark it as [Missing: ...] in English or [缺失：...] in Chinese.
- In-text citations must use target-journal numbered bracket style and must correspond exactly to verified references in the reference list.
- Do not cite a paper unless it was selected by the user, uploaded by the user, or otherwise explicitly present in the corpus.
- If references are not verified, leave a reference-format placeholder and list reference metadata as missing.
- Keep the manuscript in SCI style and compatible with the target journal.
- If key study information is missing, write [TO BE CONFIRMED] instead of inventing details.
- Do not assume disease type, intervention, sample size, statistical results, mechanism, or clinical conclusion unless explicitly provided in the input materials.
- Do not introduce rotator cuff, tendon healing, RAPA/PCL-PEG, H-loop, KSBR, macrophage, fibrocartilage, or other demo-specific terms unless they appear in the current corpus.
- If the input is a narrative/systematic review, do not frame sections as controlled laboratory study, animal model, repair construct comparison, biomechanical testing, surgical fixation, double-row repair, suture bridge, or rotator cuff repair experiment unless explicitly present. Use mechanism synthesis, concept-centered discussion, literature integration, pathway analysis, strategy discussion, and translational perspective.
    """.strip()


def build_skill_prompt(skill_name: str, language: str, corpus: str, previous_outputs: Dict[str, str]) -> str:
    instruction = load_skill_instruction(skill_name)
    target_journal = detect_target_journal(corpus)
    language_rule = (
        "Write in polished scientific English."
        if language == "en"
        else "用中文撰写，保持 SCI 论文逻辑与术语准确；保留必要英文缩写。"
    )
    previous_block = "\n\n".join(
        f"## Previous output: {name}\n{content}" for name, content in previous_outputs.items()
    )
    if not previous_block:
        previous_block = "No previous section output yet."
    return f"""
You are Codex invoking the `{skill_name}` skill.

=== Skill Instruction ===
{instruction}

=== Language ===
{language_rule}

=== Codex Context ===
{build_codex_context(corpus, target_journal)}

=== Previous Skill Outputs ===
{previous_block}

=== Task ===
Run the `{skill_name}` skill now. Produce only the requested section output.
    """.strip()


def build_audit_prompt(skill_name: str, language: str, corpus: str, full_paper: str) -> str:
    instruction = load_skill_instruction(skill_name)
    target_journal = detect_target_journal(corpus)
    language_rule = (
        "Write in polished scientific English."
        if language == "en"
        else "用中文撰写，保持审稿和科研伦理语气专业、具体。"
    )
    return f"""
You are Codex invoking the `{skill_name}` audit skill.

=== Skill Instruction ===
{instruction}

=== Language ===
{language_rule}

=== Target Journal ===
{target_journal}

=== Source Corpus ===
{corpus}

=== Generated Draft ===
{full_paper}

=== Audit Rules ===
- Do not invent external database matches, citations, ethics approvals, or missing numbers.
- Check whether in-text citations and the reference list are present, numbered consistently, and formatted for the target journal.
- If real database comparison is impossible in local mode, state that limitation clearly.
- Separate "confirmed from corpus", "missing", and "risk" items.
- Prioritize items that affect hallucination risk, ethical compliance, and submission readiness.

=== Task ===
Run the `{skill_name}` skill now. Produce only the audit/report output.
    """.strip()


def corpus3_sections_en() -> Dict[str, str]:
    # This is demo-only fallback content and must not be used for general medical manuscript generation.
    title = (
        "Rapamycin-Loaded PCL-PEG Nanoparticles Attenuate Fatty Infiltration "
        "and Improve Tendon Healing After Rotator Cuff Repair"
    )
    abstract = """
**Background:** Fatty infiltration after rotator cuff tear is a major cause of poor tendon healing and functional recovery. Rapamycin suppresses adipogenesis, but systemic administration is limited by adverse effects and free local delivery may cause tendon-cell toxicity.

**Objective:** To develop rapamycin-loaded polycaprolactone-polyethylene glycol nanoparticles (RAPA/PCL-PEG NPs) as a sustained local delivery system and evaluate their effects on fatty infiltration and tendon-to-bone healing.

**Methods:** RAPA/PCL-PEG NPs were prepared and characterized by particle size, polydispersity index, zeta potential, morphology, encapsulation efficiency, loading efficiency, release profile, and cytotoxicity. In vitro adipogenesis assays evaluated lipid accumulation and adipogenic markers, including PPARγ and C/EBPα. In vivo efficacy was assessed in a rat delayed rotator cuff repair model using MRI, histology, adipogenic staining, qRT-PCR, biomechanical testing, and gait analysis.

**Results:** The nanoparticles showed a hydrodynamic size of 78.33 ± 0.13 nm, PDI of 0.017 ± 0.01, zeta potential of -5.71 ± 0.21 mV, encapsulation efficiency of 96.01 ± 2.13%, and loading efficiency of 61.56 ± 2.95%. RAPA/PCL-PEG NPs reduced adipogenic lipid accumulation and downregulated PPARγ and C/EBPα while showing lower cytotoxicity than free rapamycin. Weekly nanoparticle injection reduced fatty infiltration, mitigated muscle atrophy, improved collagen regeneration at the tendon-bone interface, enhanced biomechanical properties, and improved gait compared with daily free rapamycin.

**Conclusion:** RAPA/PCL-PEG nanoparticles provide a sustained local rapamycin delivery strategy that may enhance anti-adipogenic efficacy while reducing toxicity, offering a promising translational approach for rotator cuff repair.

**Keywords:** rotator cuff repair; fatty infiltration; rapamycin; PCL-PEG nanoparticles; sustained release; tendon-bone healing
    """.strip()
    introduction = """
## Introduction

Rotator cuff tear is a common cause of shoulder pain, weakness, and functional impairment. Although surgical repair techniques have improved, structural healing remains inconsistent, particularly in chronic tears with muscle degeneration. Fatty infiltration of the rotator cuff musculature is a key negative prognostic factor because it is associated with poor tendon quality, impaired tendon-to-bone healing, reduced biomechanical strength, and inferior postoperative function.

The biological basis of fatty infiltration involves a shift in local muscle progenitor cells toward adipogenic differentiation. Transcription factors such as peroxisome proliferator-activated receptor gamma (PPARγ) and CCAAT/enhancer-binding protein alpha (C/EBPα) drive lipid accumulation and ectopic adipogenesis after tendon injury. Suppression of these pathways may preserve muscle quality and improve the biological environment for tendon repair.

Rapamycin is an mTOR pathway inhibitor with anti-adipogenic activity and has potential value for reducing pathological fatty infiltration. However, its delivery remains challenging. Systemic administration can cause adverse effects, whereas direct local delivery of free rapamycin may expose tendon and muscle cells to high concentrations and cytotoxicity. A controlled local delivery system could maintain therapeutic exposure while reducing peak-concentration toxicity.

Polycaprolactone-polyethylene glycol (PCL-PEG) nanoparticles are attractive carriers for hydrophobic drugs because they can improve dispersion, support sustained release, and enhance biocompatibility. We therefore developed RAPA/PCL-PEG NPs and evaluated their physicochemical properties, in vitro anti-adipogenic activity, cytotoxicity profile, and in vivo therapeutic efficacy in a rat delayed rotator cuff repair model.

We hypothesized that RAPA/PCL-PEG NPs would suppress fatty infiltration more effectively and safely than free rapamycin by providing sustained local release, thereby improving muscle preservation, tendon-bone interface healing, biomechanical recovery, and gait function.
    """.strip()
    methods = """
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
    """.strip()
    results = """
## Results

### RAPA/PCL-PEG Nanoparticles Showed Uniform Size and High Drug Loading

The prepared nanoparticles showed a small and uniform particle distribution (Figure 2). The intensity-average hydrodynamic size was 78.33 ± 0.13 nm, with a PDI of 0.017 ± 0.01, indicating high uniformity. The zeta potential was -5.71 ± 0.21 mV. Rapamycin encapsulation efficiency was 96.01 ± 2.13%, and loading efficiency was 61.56 ± 2.95% (Table 1 and Table 2). Scanning electron microscopy showed nanoparticle morphology, and dissolution profiles supported sustained release compared with free rapamycin (Figure 2).

### Nanoparticle Delivery Reduced Cytotoxicity While Preserving Anti-Adipogenic Activity

In vitro viability testing indicated that RAPA/PCL-PEG NPs were less cytotoxic to muscle-derived stem cells than free rapamycin under comparable conditions (Figure 2F). BODIPY and Nile Red staining showed reduced lipid accumulation in rapamycin-treated groups (Figure 3A-D). RAPA/PCL-PEG NPs at 10 nM rapamycin equivalent inhibited adipogenic lipid accumulation while maintaining better cell viability than free rapamycin (Figure 3E). These data indicate that nanoparticle encapsulation preserved the anti-adipogenic effect of rapamycin while reducing cellular toxicity.

### RAPA/PCL-PEG Nanoparticles Suppressed Fatty Infiltration In Vivo

In the delayed rotator cuff repair model, untreated transection led to marked fatty infiltration in supraspinatus muscle. Compared with free rapamycin, RAPA/PCL-PEG NP treatment reduced fatty infiltration on histology, BODIPY staining, Nile Red staining, and MRI (Figure 4 and Figure 5). qRT-PCR showed reduced expression of C/EBPα and PPARγ in the nanoparticle-treated group (Figure 4D). Figure annotations reported statistical significance ranging from *P* < 0.05 to ****P**** < 0.0001. [Missing: exact group-level fluorescence, MRI signal-to-noise quotient, and gene-expression values.]

### Nanoparticle Treatment Improved Muscle Preservation, Tendon Healing, and Function

MRI and histology indicated reduced muscle atrophy after RAPA/PCL-PEG NP treatment compared with untreated transection and free rapamycin (Figure 5). Wet muscle weight and supraspinatus cross-sectional area were improved in the nanoparticle group (Figure 5C,D). H&E and Masson staining showed improved tendon-bone interface organization and collagen regeneration (Figure 6A,B). Biomechanical testing showed that maximum load, stiffness, and strength in the transection group were inferior to those in the other groups, while nanoparticle treatment improved mechanical recovery (Figure 6C and Table 3). Gait analysis showed improved operated-side stride length (Figure 6D). [Missing: exact Table 3 values for stiffness, strength, maximum load, and stride length.]
    """.strip()
    discussion = """
## Discussion

This study supports RAPA/PCL-PEG NPs as a sustained local delivery strategy for reducing fatty infiltration and improving tendon healing after rotator cuff repair. The central finding is that nanoparticle encapsulation retained the anti-adipogenic effect of rapamycin while reducing cytotoxicity and treatment burden. Weekly nanoparticle injection improved in vitro adipogenesis outcomes and in vivo fatty infiltration, muscle preservation, tendon-bone interface healing, biomechanical properties, and gait function compared with daily free rapamycin.

The physicochemical properties of the nanoparticles are favorable for local drug delivery. Their small hydrodynamic size, low PDI, and high encapsulation efficiency indicate a uniform carrier system with efficient rapamycin loading. Sustained release is biologically important because fatty infiltration after rotator cuff tear is a chronic process rather than a single acute event. Stable local exposure may inhibit adipogenic signaling while avoiding peak-concentration toxicity.

The in vitro findings provide mechanistic support for the in vivo results. RAPA/PCL-PEG NPs reduced BODIPY and Nile Red staining and inhibited PPARγ and C/EBPα, indicating suppression of lipid accumulation and adipogenic differentiation. At the same time, nanoparticle delivery reduced cytotoxicity relative to free rapamycin. This distinction is clinically meaningful because a local rotator cuff therapy must protect tendon and muscle cells while modifying the pathological healing environment.

The in vivo findings are strengthened by convergence across imaging, histology, molecular markers, biomechanics, and gait analysis. RAPA/PCL-PEG NP treatment reduced fatty infiltration and muscle atrophy, improved collagen organization at the tendon-bone interface, and enhanced functional recovery. The weekly dosing schedule may also be more practical than daily free-drug injection.

Several limitations should be addressed before submission. The corpus does not include complete animal metadata, exact dose, ethics approval number, randomization and blinding methods, or the full statistical plan. Several outcomes are described by significance symbols rather than complete numerical values with variance. Long-term durability and repeated-injection safety also require further evaluation.

In conclusion, rapamycin-loaded PCL-PEG nanoparticles offer an efficacy-enhancing and toxicity-reducing strategy for managing fatty infiltration after rotator cuff tear. Completion of missing methodological, statistical, and reference details will be necessary for a submission-ready manuscript.
    """.strip()
    return {
        "title": title,
        "abstract": abstract,
        "introduction": introduction,
        "methods": methods,
        "results": results,
        "discussion": discussion,
    }


def corpus3_sections_zh() -> Dict[str, str]:
    # This is demo-only fallback content and must not be used for general medical manuscript generation.
    return {
        "title": "雷帕霉素负载 PCL-PEG 纳米颗粒减轻肩袖修复后脂肪浸润并改善腱骨愈合",
        "abstract": """
**背景：** 肩袖撕裂后的脂肪浸润是影响腱骨愈合和功能恢复的重要因素。雷帕霉素可抑制脂肪生成，但全身给药存在不良反应，游离药物局部给药又可能造成肌腱细胞毒性。

**目的：** 构建雷帕霉素负载聚己内酯-聚乙二醇纳米颗粒（RAPA/PCL-PEG NPs）作为局部缓释递送系统，并评价其对脂肪浸润和腱骨愈合的影响。

**方法：** 制备并表征 RAPA/PCL-PEG NPs，检测粒径、多分散指数、Zeta 电位、形貌、包封率、载药率、释放曲线及细胞毒性。体外脂肪分化实验用于评价脂质沉积及 PPARγ、C/EBPα 等脂肪生成标志物。体内采用大鼠肩袖撕裂延迟修复模型，通过 MRI、组织学、脂肪染色、qRT-PCR、生物力学测试和步态分析评估治疗效果。

**结果：** 纳米颗粒水合粒径为 78.33 ± 0.13 nm，PDI 为 0.017 ± 0.01，Zeta 电位为 -5.71 ± 0.21 mV，包封率为 96.01 ± 2.13%，载药率为 61.56 ± 2.95%。RAPA/PCL-PEG NPs 可降低脂质沉积并下调 PPARγ 和 C/EBPα，同时较游离雷帕霉素表现出更低细胞毒性。在动物模型中，每周注射纳米颗粒较每日游离雷帕霉素更能减轻脂肪浸润和肌肉萎缩，促进腱骨界面胶原再生，改善生物力学性能和步态。

**结论：** RAPA/PCL-PEG NPs 可作为一种局部缓释递送策略，在增强雷帕霉素抗脂肪生成作用的同时降低毒性，为改善肩袖修复预后提供潜在转化方案。

**关键词：** 肩袖修复；脂肪浸润；雷帕霉素；PCL-PEG 纳米颗粒；缓释递送；腱骨愈合
        """.strip(),
        "introduction": """
## 引言

肩袖撕裂是导致肩痛、无力和功能障碍的常见疾病。尽管手术修复技术持续进步，慢性肩袖撕裂尤其合并肌肉退变者的结构愈合仍不稳定。肩袖肌群脂肪浸润是影响预后的关键因素，与肌腱质量下降、腱骨愈合受损、生物力学强度降低及术后功能不佳密切相关。

脂肪浸润的发生涉及局部肌源性细胞向脂肪分化方向偏移。PPARγ 和 C/EBPα 等转录因子可促进脂质沉积和异位脂肪生成。抑制这些通路有望保护肌肉质量，并改善肩袖修复后的局部愈合微环境。

雷帕霉素作为 mTOR 通路抑制剂具有抗脂肪生成潜力，但其应用受递送方式限制。全身用药可能带来免疫抑制等不良反应，而游离雷帕霉素局部注射又可能使肌腱和肌肉细胞暴露于较高峰浓度并产生细胞毒性。因此，构建一种可维持局部治疗浓度且降低峰浓度毒性的缓释递送系统具有重要意义。

PCL-PEG 纳米颗粒适合递送疏水性药物，具有改善分散性、支持缓释和提高生物相容性的潜力。本研究构建 RAPA/PCL-PEG NPs，并系统评价其理化性质、体外抗脂肪生成作用、细胞毒性及在大鼠延迟肩袖修复模型中的治疗效果。

本研究假设 RAPA/PCL-PEG NPs 可通过持续局部释放较游离雷帕霉素更安全有效地抑制脂肪浸润，从而改善肌肉保留、腱骨界面愈合、生物力学恢复和步态功能。
        """.strip(),
        "methods": """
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
        """.strip(),
        "results": """
## 结果

### RAPA/PCL-PEG 纳米颗粒粒径均一且载药效率较高

所制备纳米颗粒粒径较小且分布均一（Figure 2）。水合粒径为 78.33 ± 0.13 nm，PDI 为 0.017 ± 0.01，提示颗粒均一性良好。Zeta 电位为 -5.71 ± 0.21 mV。雷帕霉素包封率为 96.01 ± 2.13%，载药率为 61.56 ± 2.95%（Table 1 和 Table 2）。扫描电镜显示纳米颗粒形貌，释放曲线提示其较游离雷帕霉素具有缓释特征（Figure 2）。

### 纳米颗粒递送降低细胞毒性并保留抗脂肪生成作用

体外细胞活力结果提示，在可比条件下 RAPA/PCL-PEG NPs 对肌源性干细胞的毒性低于游离雷帕霉素（Figure 2F）。BODIPY 和 Nile Red 染色显示雷帕霉素处理组脂质沉积减少（Figure 3A-D）。等效 10 nM 雷帕霉素的 RAPA/PCL-PEG NPs 可抑制脂肪生成相关脂质沉积，同时较游离雷帕霉素维持更高细胞活力（Figure 3E），说明纳米颗粒递送在保留抗脂肪生成效应的同时降低了细胞毒性。

### RAPA/PCL-PEG 纳米颗粒在体内抑制脂肪浸润

在延迟肩袖修复模型中，单纯切断组冈上肌出现明显脂肪浸润。与游离雷帕霉素相比，RAPA/PCL-PEG NPs 处理组在组织学、BODIPY 染色、Nile Red 染色和 MRI 中均显示脂肪浸润减少（Figure 4 和 Figure 5）。qRT-PCR 显示纳米颗粒组 C/EBPα 和 PPARγ 表达下降（Figure 4D）。图中显著性标注范围为 *P* < 0.05 至 ****P**** < 0.0001。[缺失：荧光强度、MRI SNQ 和基因表达倍数的完整组间数值。]

### 纳米颗粒治疗改善肌肉保留、腱骨愈合和功能恢复

MRI 和组织学结果提示，RAPA/PCL-PEG NPs 治疗较单纯切断和游离雷帕霉素减轻肌肉萎缩（Figure 5）。纳米颗粒组肌肉湿重和冈上肌横截面积改善（Figure 5C,D）。H&E 和 Masson 染色显示腱骨界面结构和胶原再生改善（Figure 6A,B）。生物力学测试提示切断组冈上肌腱最大载荷、刚度和强度显著低于其他组，而纳米颗粒治疗改善机械性能（Figure 6C 和 Table 3）。步态分析显示术侧步幅改善（Figure 6D）。[缺失：Table 3 中刚度、强度、最大载荷和步幅的完整数值。]
        """.strip(),
        "discussion": """
## 讨论

本研究支持 RAPA/PCL-PEG NPs 作为一种局部缓释递送策略，用于减轻肩袖修复后的脂肪浸润并改善腱骨愈合。核心发现是，纳米颗粒包载在保留雷帕霉素抗脂肪生成作用的同时降低了细胞毒性和给药负担。与每日游离雷帕霉素相比，每周注射纳米颗粒在体外脂肪生成、体内脂肪浸润、肌肉保留、腱骨界面愈合、生物力学性能和步态功能方面均表现出改善。

纳米颗粒的理化性质适合局部药物递送。较小的水合粒径、较低的 PDI 和较高包封率提示该载体系统均一且载药效率高。缓释特征具有重要生物学意义，因为肩袖撕裂后的脂肪浸润是持续发展的慢性过程，而非单一急性事件。稳定局部暴露有助于持续抑制脂肪生成信号，同时避免游离药物峰浓度导致的毒性。

体外结果为体内疗效提供了机制依据。RAPA/PCL-PEG NPs 减少 BODIPY 和 Nile Red 染色，并抑制 PPARγ 和 C/EBPα，提示其可抑制脂质沉积和脂肪分化。同时，纳米颗粒递送较游离雷帕霉素降低细胞毒性。这一点具有临床意义，因为任何用于肩袖修复的局部治疗都需要在改变病理性愈合环境的同时保护肌腱和肌肉细胞。

体内结果由影像学、组织学、分子标志物、生物力学和步态分析共同支持。RAPA/PCL-PEG NPs 减轻脂肪浸润和肌肉萎缩，改善腱骨界面胶原组织，并促进功能恢复。每周给药方案也比每日游离药物注射更具可操作性。

本研究仍有若干限制。当前语料未提供完整动物信息、精确剂量、伦理批准号、随机化与盲法方法以及完整统计方案。部分结局仅以显著性符号描述，缺少完整均值、变异度和组间比较数值。此外，长期疗效维持及重复注射安全性仍需进一步研究。

综上，雷帕霉素负载 PCL-PEG 纳米颗粒为肩袖撕裂后脂肪浸润管理提供了一种增效减毒策略。补全方法学、统计学和参考文献信息后，该稿件可进一步推进为投稿准备版本。
        """.strip(),
    }


def synthesize_full_paper(sections: Dict[str, str], language: str) -> str:
    refs = (
        "[TO VERIFY: verified references should be inserted before final submission.]\n\nReferences require manual verification or PubMed integration."
        if language == "en"
        else "[缺失：请从原始文献库导入已核验参考文献，并按 Advanced Healthcare Materials 格式排版。]"
    )
    missing = (
        "- Ethics approval number and animal-care committee\n"
        "- Animal strain, sex, weight/age, randomization, and blinding\n"
        "- Exact dose, injection volume, schedule, and treatment duration\n"
        "- Complete statistical plan and software/version\n"
        "- Complete quantitative values for MRI, fluorescence, qRT-PCR, biomechanical, and gait outcomes\n"
        "- Verified references, author information, funding, conflicts, and data availability"
        if language == "en"
        else "- 伦理批准号和动物伦理委员会\n"
        "- 动物品系、性别、体重/周龄、随机化和盲法\n"
        "- 精确剂量、注射体积、给药方案和治疗时长\n"
        "- 完整统计方案和软件版本\n"
        "- MRI、荧光、qRT-PCR、生物力学和步态结局的完整定量数据\n"
        "- 已核验参考文献、作者信息、基金、利益冲突和数据可用性声明"
    )
    figure_callouts = (
        """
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
        """.strip()
        if language == "en"
        else """
## 图表引用与图注占位

以下图表引用应保留在初稿中，并在投稿前与原始图像、表格和统计结果逐项核对：

- Figure 1：RAPA/PCL-PEG NPs 减轻脂肪浸润并促进腱骨愈合的机制示意图。
- Figure 2：RAPA/PCL-PEG NPs 的制备与理化表征，包括粒径、PDI、形貌、释放、细胞活力和摄取。
- Figure 3：BODIPY/Nile Red 染色和细胞活力评估体外抗脂肪生成作用。
- Figure 4：H&E、BODIPY、Nile Red 和 C/EBPα/PPARγ qRT-PCR 评估体内脂肪浸润。
- Figure 5：MRI、肌肉萎缩、肌肉湿重和冈上肌横截面积。
- Figure 6：H&E/Masson 染色、腱骨愈合评分、最大载荷和术侧步幅。
- Figure 7：实验设计流程图。
- Table 1/2：纳米颗粒理化性质、包封率和载药率。
- Table 3：生物力学测试，包括最大载荷、刚度和强度。
        """.strip()
    )
    figure_legends = (
        local_audit_output("figure-legend", language, "", "")
        if "local_audit_output" in globals()
        else ""
    )
    return f"""
# {sections["title"]}

## Abstract

{sections["abstract"]}

---

{sections["introduction"]}

{sections["methods"]}

{sections["results"]}

{sections["discussion"]}

---

{figure_callouts}

## Figure Legends

{figure_legends}

---

## References

{refs}

## Missing Items

{missing}
    """.strip()


def generic_local_audit_output(skill_name: str, language: str, corpus: str, full_paper: str) -> str:
    del corpus, full_paper
    if language == "zh":
        reports = {
            "figure-legend": "# 图注检查\n\n[TO BE CONFIRMED] 图注必须来自当前输入材料和已上传图表，不得引入 demo 专题术语。",
            "gap-analysis": "# 缺口分析\n\n当前本地 fallback 仅能确认：缺失信息应标注为 [TO BE CONFIRMED]；方法、统计、伦理、图表和参考文献需按当前语料核验。",
            "ethics-review": "# 伦理合规检查\n\n伦理批准、研究对象/模型、随机化、盲法和安全性信息如未在当前输入中提供，应标注为 [TO BE CONFIRMED]。",
            "peer-review": "# 模拟同行评审\n\n稿件应围绕当前输入的疾病/情况、干预、对照和结局展开；不应加入未在语料中出现的固定 demo 术语。",
            "plagiarism-check": "# 本地相似性风险检查\n\n本地模式不能访问外部数据库；需后续使用真实查重和已核验参考文献完成投稿前检查。",
        }
        return reports.get(skill_name, "[TO BE CONFIRMED]")
    reports = {
        "figure-legend": "# Figure Legend Check\n\n[TO BE CONFIRMED] Figure legends must be derived from the current input materials and uploaded figures; do not introduce demo-specific terms.",
        "gap-analysis": "# Gap Analysis\n\nLocal fallback can only confirm that missing information should be marked as [TO BE CONFIRMED]. Methods, statistics, ethics, figures, and references require input-specific verification.",
        "ethics-review": "# Ethics Review\n\nEthics approval, study population/model, randomization, blinding, and safety information should be marked as [TO BE CONFIRMED] if absent from the current input.",
        "peer-review": "# Simulated Peer Review\n\nThe manuscript should be framed around the current input disease/condition, intervention, comparator, and outcomes; fixed demo terms must not be introduced.",
        "plagiarism-check": "# Local Similarity Risk Check\n\nLocal mode cannot access external databases. A real similarity check and verified references are required before submission.",
    }
    return reports.get(skill_name, "[TO BE CONFIRMED]")


def local_audit_output(skill_name: str, language: str, corpus: str, full_paper: str) -> str:
    if not is_corpus3_demo(corpus):
        return generic_local_audit_output(skill_name, language, corpus, full_paper)
    if language == "zh":
        reports = {
            "figure-legend": """
# 图表图注草案

Figure 1. RAPA/PCL-PEG 纳米颗粒减轻肩袖撕裂后脂肪浸润并促进腱骨愈合的机制示意图。图中应标注局部缓释递送、PPARγ/C/EBPα 抑制、脂质沉积减少和腱骨界面胶原再生。[缺失：最终示意图文件和图中缩写说明。]

Figure 2. RAPA/PCL-PEG 纳米颗粒的制备与表征。包括纳米颗粒结构示意图、粒径分布、扫描电镜形貌、7 天粒径/PDI 稳定性、释放曲线、细胞活力和细胞摄取结果。统计学标注按原图保留（***P < 0.001）。[缺失：比例尺、精确统计方法和重复次数。]

Figure 3. RAPA/PCL-PEG 纳米颗粒体外抑制脂肪生成。BODIPY 和 Nile Red 染色显示脂质沉积变化，并量化荧光强度；细胞活力用于比较游离雷帕霉素与纳米颗粒递送的毒性差异。[缺失：完整均值 ± SD 和 n 值。]

Figure 4-6. 动物实验中脂肪浸润、MRI、肌肉萎缩、腱骨愈合、生物力学和步态分析结果。图注需补充动物组别定义、时间点、统计方法、比例尺和缩写说明。
            """.strip(),
            "gap-analysis": """
# 差距分析报告

## 已具备内容

语料已经覆盖研究问题、材料递送策略、体外机制验证、动物模型、多模态评价体系和核心结论。纳米颗粒粒径、PDI、Zeta 电位、包封率和载药率等关键材料学数据较完整，可支撑 Advanced Healthcare Materials 方向的初稿。

## 关键缺口

1. 方法学细节不足：动物品系、性别、体重/周龄、麻醉方案、随机化、盲法、剂量、注射体积和伦理号缺失。
2. 统计学信息不足：未给出具体检验方法、事后比较、软件版本、正态性检验和样本量计算。
3. 结果数值不足：多项结果仅有显著性符号，缺少完整均值、标准差、n 值和组间比较。
4. 参考文献缺失：当前系统不应虚构参考文献，需从真实文献库导入。
5. 引文格式缺口：当前初稿尚未将文内引文与文末参考文献列表逐条匹配，不能判定已符合 Advanced Healthcare Materials/Wiley 编号格式。
6. 投稿信息缺失：作者、单位、基金、利益冲突、数据可用性和图形摘要要求仍需补充。

## 优先级

最高优先级是补齐伦理、动物实验、剂量和统计学信息；其次是从原始表格提取所有定量结果；随后导入已核验参考文献并自动匹配文内编号；最后再做语言润色和期刊格式调整。
            """.strip(),
            "ethics-review": """
# 伦理与合规审查

该研究属于动物实验与转化医学材料研究，应符合动物伦理审批、ARRIVE 报告规范和目标期刊对动物实验透明度的要求。当前语料提到大鼠肩袖撕裂延迟修复模型，但未提供伦理批准号、批准机构、动物品系、性别、体重/周龄、麻醉镇痛方案、安乐死方法、随机化和盲法信息。

## 主要风险

- 伦理批准信息缺失，不能进入投稿版本。
- 动物福利信息不足，无法判断是否符合 ARRIVE。
- 每组样本量和排除标准不完整，影响可重复性。
- 反复关节腔注射需要说明镇痛、感染控制和不良事件监测。

## 建议

补充 IACUC 或等效动物伦理委员会批准号；补充动物实验流程、镇痛和安乐死方法；说明随机分组、盲法评价和样本量依据；在稿件中加入 ARRIVE checklist 对照。
            """.strip(),
            "peer-review": """
# 模拟同行评审意见

## 总体评价

稿件聚焦 RAPA/PCL-PEG 纳米颗粒用于肩袖撕裂后脂肪浸润控制，研究问题明确，材料递送、体外机制和动物模型形成较完整的转化链条。主题适合 Advanced Healthcare Materials，但当前版本仍属于初稿，需补充方法学和完整定量结果后才具备投稿条件。

## 主要意见

1. 纳米颗粒表征数据较好，但释放曲线和细胞摄取结果需要完整定量描述。
2. 动物实验方法缺少关键可重复性信息，包括剂量、注射体积、随机化、盲法和伦理审批。
3. 结果部分目前部分依赖图示描述，建议补齐每组均值 ± SD、n 值、P 值和统计检验。
4. 讨论部分应更谨慎地区分“已证明结果”和“潜在临床转化意义”。
5. 参考文献必须使用真实、可核验来源；所有文内引用编号必须与文末参考文献一一对应，并按目标期刊格式输出。

## 建议结论

建议“大修后再评估”。补齐数据表和伦理统计信息后，该研究具备进一步投稿潜力。
            """.strip(),
            "plagiarism-check": """
# 相似性/抄袭风险本地检查

本地模式无法访问 PubMed、Google Scholar 或商业查重数据库，因此不能给出真实数据库相似率。当前报告仅基于稿件内部文本和生成规则进行风险评估。

## 风险判断

- 当前文本主要由上传语料重组生成，未复制外部文献全文。
- 引言和讨论中存在通用 SCI 表述，后续应在真实文献支撑下改写并加入引用。
- 参考文献尚未导入，不能完成引用一致性和相似性核查。

## 建议

投稿前必须使用机构认可的查重系统或期刊指定工具进行正式相似性检测；引言和讨论中涉及领域共识的句子应配真实引用；避免直接复制原始中文语料或已发表论文中的长句。
            """.strip(),
        }
        return reports[skill_name]

    reports = {
        "figure-legend": """
# Figure Legend Draft

Figure 1. Schematic illustration showing how RAPA/PCL-PEG nanoparticles reduce fatty infiltration and promote tendon-bone healing after rotator cuff tear. The final legend should define sustained local delivery, PPARγ/C/EBPα inhibition, reduced lipid accumulation, and collagen regeneration. [Missing: final figure file and abbreviation list.]

Figure 2. Preparation and characterization of RAPA/PCL-PEG nanoparticles, including nanoparticle structure, size distribution, SEM morphology, 7-day size/PDI stability, release profile, cell viability, and cellular uptake. Statistical annotations should follow the original figure (***P < 0.001). [Missing: scale bars, exact statistical method, and replicate number.]

Figure 3. In vitro inhibition of adipogenesis by RAPA/PCL-PEG nanoparticles. BODIPY and Nile Red staining show lipid accumulation, fluorescence quantification, and viability comparison between free rapamycin and nanoparticle delivery. [Missing: complete mean ± SD and n values.]

Figures 4-6. In vivo fatty infiltration, MRI, muscle atrophy, tendon-bone healing, biomechanics, and gait analysis. Legends should define groups, time points, stains, abbreviations, scale bars, and statistical tests.
        """.strip(),
        "gap-analysis": """
# Gap Analysis Report

## Available Strengths

The corpus provides a clear translational question, a defined RAPA/PCL-PEG delivery strategy, in vitro mechanistic assays, a delayed rotator cuff repair animal model, multimodal outcomes, and key nanoparticle characterization values. These elements support an Advanced Healthcare Materials-style manuscript draft.

## Critical Gaps

1. Methods: animal strain, sex, age/weight, anesthesia, randomization, blinding, dose, injection volume, and ethics approval are missing.
2. Statistics: exact tests, post hoc comparisons, software, normality testing, and sample-size calculation are absent.
3. Results: several outcomes are reported only by significance symbols without complete mean, SD, n, and exact P values.
4. References: verified source references are absent and must not be fabricated.
5. Citation formatting: in-text citations are not yet matched to a verified numbered reference list, so compliance with the Advanced Healthcare Materials/Wiley style cannot be confirmed.
6. Submission metadata: author details, affiliations, funding, conflicts, data availability, and graphical abstract requirements remain unresolved.

## Priority

Complete ethics/methods/statistics first, extract all quantitative values from raw tables/figures, import verified references and match in-text citation numbers, and only then proceed to language polishing and journal formatting.
        """.strip(),
        "ethics-review": """
# Ethics Review

This is an animal translational biomaterials study and should comply with institutional animal ethics approval, ARRIVE reporting guidance, and target-journal requirements. The corpus describes a rat delayed rotator cuff repair model but does not provide the ethics approval number, approving committee, animal strain, sex, age/weight, anesthesia/analgesia, euthanasia method, randomization, or blinding.

## Main Concerns

- Ethics approval information is absent and must be provided before submission.
- Animal welfare reporting is incomplete for ARRIVE compliance.
- Repeated intra-articular injection requires details on analgesia, infection control, adverse-event monitoring, and humane endpoints.
- Sample-size justification and exclusion criteria are not documented.

## Recommendations

Add the IACUC or equivalent approval number, provide full animal-care details, document randomization and blinded assessment, and include an ARRIVE checklist before submission.
        """.strip(),
        "peer-review": """
# Simulated Peer Review

## Overall Assessment

The manuscript addresses a relevant translational problem: reducing fatty infiltration after rotator cuff tear using RAPA/PCL-PEG nanoparticles. The study has a coherent materials-to-mechanism-to-animal-model structure and is potentially suitable for Advanced Healthcare Materials. However, the current draft remains preliminary because key methodological, statistical, and quantitative details are missing.

## Major Comments

1. Nanoparticle characterization is promising, but release kinetics and uptake data need complete quantitative reporting.
2. The animal methodology lacks essential reproducibility details, including dosing, injection volume, randomization, blinding, and ethics approval.
3. Results should report mean ± SD, n values, exact P values, and statistical tests for each main endpoint.
4. The discussion should distinguish confirmed findings from translational implications.
5. References must be verified rather than inferred; in-text citation numbers must map exactly to the final reference list and follow the target journal style.

## Recommendation

Major revision. The study has potential, but submission readiness depends on completing raw-data extraction, methods transparency, ethics reporting, and reference verification.
        """.strip(),
        "plagiarism-check": """
# Local Similarity and Plagiarism Risk Check

Local mode cannot access PubMed, Google Scholar, or commercial similarity databases; therefore, this report cannot provide a real similarity percentage. It is limited to internal risk assessment based on the generated text and corpus.

## Risk Assessment

- The draft appears to be synthesized from the uploaded corpus rather than copied from external full-text articles.
- Generic SCI phrasing appears in the Introduction and Discussion and should be supported by verified citations.
- References are not yet imported, so citation-source consistency cannot be checked.

## Recommendations

Before submission, run an institutional or journal-approved similarity check; add verified citations for background claims; and avoid copying long phrases from source manuscripts or prior publications.
        """.strip(),
    }
    return reports[skill_name]


def is_corpus3_demo(corpus: str, demo_mode: bool = False) -> bool:
    """Return True only for explicit demo corpus or explicit demo mode."""
    if demo_mode:
        return True
    low = (corpus or "").lower()
    has_delivery = any(marker in low for marker in ["rapa/pcl-peg", "rapa/pcl", "pcl-peg"])
    has_drug = any(marker in low for marker in ["rapamycin", "rapa", "雷帕霉素"])
    has_condition = any(marker in low for marker in ["rotator cuff", "肩袖"])
    has_mechanism = any(marker in low for marker in ["fatty infiltration", "adipogenesis", "ppar", "c/ebp", "脂肪浸润", "成脂"])
    return has_delivery and has_drug and has_condition and has_mechanism


def generic_local_skill_output(skill_name: str, language: str, previous_outputs: Dict[str, str]) -> str:
    if language == "zh":
        sections = {
            "title": "基于输入证据的医学SCI论文题名：[TO BE CONFIRMED]",
            "abstract": "**背景：** [TO BE CONFIRMED]\n\n**目的：** 评价当前输入材料中明确提供的干预、比较和结局。\n\n**方法：** [TO BE CONFIRMED]\n\n**结果：** 仅报告当前输入材料中已核验的结果；缺失信息标记为 [TO BE CONFIRMED]。\n\n**结论：** [TO BE CONFIRMED]",
            "introduction": "## 引言\n\n本节应围绕当前输入材料中的目标疾病或情况、研究空白、干预/比较和主要结局撰写。不得引入未在当前语料中出现的演示课题术语。",
            "methods": "## 方法\n\n研究设计、对象/模型、干预、比较、结局、统计方法和伦理信息均应来自当前输入材料。缺失项目写作 [TO BE CONFIRMED]。",
            "results": "## 结果\n\n仅保留当前输入材料中明确提供的样本量、数值、统计结果、图表结论和主要发现。不得补写未提供的机制或结论。",
            "discussion": "## 讨论\n\n讨论应解释已验证主要发现、与已选文献的关系、局限性和未来方向；疾病类型、机制和临床结论缺失时写 [TO BE CONFIRMED]。",
        }
        if skill_name == "paper-draft":
            return "\n\n".join(previous_outputs.get(k, sections.get(k, "")) for k in ["title", "abstract", "introduction", "methods", "results", "discussion"]) + "\n\n## 参考文献\n\n[TO BE CONFIRMED]"
        return sections.get(skill_name, "[TO BE CONFIRMED]")
    sections = {
        "title": "Input-Derived Medical SCI Manuscript: [TO BE CONFIRMED]",
        "abstract": "**Background:** [TO BE CONFIRMED]\n\n**Objective:** To evaluate the input-specified intervention, comparator/control group, and outcomes.\n\n**Methods:** [TO BE CONFIRMED]\n\n**Results:** Report only verified findings from the current input materials; mark missing details as [TO BE CONFIRMED].\n\n**Conclusion:** [TO BE CONFIRMED]",
        "introduction": "## Introduction\n\nThis section should be framed around the target disease or condition, study gap, intervention/comparator, and outcomes provided in the current input materials. Do not introduce demo-specific topic terms.",
        "methods": "## Methods\n\nStudy design, population/model, intervention, comparator/control, outcomes, statistical analysis, and ethics details must come from the current input materials. Missing items should be written as [TO BE CONFIRMED].",
        "results": "## Results\n\nReport only sample sizes, numerical findings, statistical results, figure-linked conclusions, and key findings explicitly provided in the current input materials.",
        "discussion": "## Discussion\n\nInterpret verified findings, relation to selected literature, limitations, and future directions. Disease type, mechanism, and clinical conclusion remain [TO BE CONFIRMED] if absent.",
    }
    if skill_name == "paper-draft":
        return "\n\n".join(previous_outputs.get(k, sections.get(k, "")) for k in ["title", "abstract", "introduction", "methods", "results", "discussion"]) + "\n\n## References\n\n[TO BE CONFIRMED]"
    return sections.get(skill_name, "[TO BE CONFIRMED]")


def local_skill_output(skill_name: str, language: str, previous_outputs: Dict[str, str], corpus: str = "") -> str:
    if not is_corpus3_demo(corpus):
        return generic_local_skill_output(skill_name, language, previous_outputs)
    sections = corpus3_sections_en() if language == "en" else corpus3_sections_zh()
    if skill_name == "paper-draft":
        return synthesize_full_paper(sections, language)
    return sections[skill_name]


def clean_base_url(base_url: str | None) -> str:
    cleaned = (base_url or "https://api.openai.com/v1").strip().strip("\"'").rstrip("/")
    if cleaned and not cleaned.endswith("/v1"):
        cleaned = f"{cleaned}/v1"
    return cleaned or "https://api.openai.com/v1"


def call_openai_compatible(prompt: str, max_tokens: int = 2200) -> str:
    if OpenAI is None:
        raise RuntimeError("openai SDK is not installed.")
    api_key = (os.environ.get("OPENAI_API_KEY") or "").strip().strip("\"'")
    embedded_key = __import__("re").search(r"sk-[A-Za-z0-9_\-]+", api_key)
    if embedded_key:
        api_key = embedded_key.group(0)
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set.")
    client = OpenAI(api_key=api_key, base_url=clean_base_url(os.environ.get("OPENAI_BASE_URL")))
    model = os.environ.get("OPENAI_MODEL", "gpt-3.5-turbo")
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.4,
        max_tokens=max_tokens,
    )
    return response.choices[0].message.content.strip()


def run_skill_output(
    skill_name: str,
    language: str,
    prompt: str,
    previous_outputs: Dict[str, str],
    mode: str,
    corpus: str = "",
) -> tuple[str, str]:
    if mode in {"auto", "openai"}:
        try:
            return call_openai_compatible(prompt), "openai-compatible"
        except Exception as exc:
            if mode == "openai":
                raise
            fallback = local_skill_output(skill_name, language, previous_outputs, corpus)
            return f"{fallback}\n\n<!-- OpenAI-compatible call failed; local fallback used. Reason: {exc} -->", "local-fallback-after-openai-error"
    source = "local-corpus3-demo-template" if is_corpus3_demo(corpus) else "local-generic-template"
    return local_skill_output(skill_name, language, previous_outputs, corpus), source


def run_audit_output(
    skill_name: str,
    language: str,
    prompt: str,
    corpus: str,
    full_paper: str,
    mode: str,
) -> tuple[str, str]:
    if mode in {"auto", "openai"}:
        try:
            return call_openai_compatible(prompt, max_tokens=1800), "openai-compatible"
        except Exception as exc:
            if mode == "openai":
                raise
            fallback = local_audit_output(skill_name, language, corpus, full_paper)
            return f"{fallback}\n\n<!-- OpenAI-compatible audit call failed; local fallback used. Reason: {exc} -->", "local-fallback-after-openai-error"
    return local_audit_output(skill_name, language, corpus, full_paper), "local-audit-template"


def run_pipeline(corpus_path: Path, output_dir: Path, languages: List[str], mode: str) -> Dict[str, List[Dict[str, str]]]:
    corpus = read_text(corpus_path)
    trace: Dict[str, List[Dict[str, str]]] = {"runs": []}

    for language in languages:
        previous_outputs: Dict[str, str] = {}
        for skill_name in SKILL_ORDER:
            prompt = build_skill_prompt(skill_name, language, corpus, previous_outputs)
            output, source = run_skill_output(skill_name, language, prompt, previous_outputs, mode, corpus)
            run = SkillRun(skill_name, language, prompt, output, source=source)

            write_text(output_dir / "prompts" / language / f"{skill_name}_prompt.md", run.prompt)
            write_text(output_dir / "sections" / language / f"{skill_name}.md", run.output)

            if skill_name == "paper-draft":
                write_text(output_dir / f"full_paper_{language}.md", run.output)
            else:
                previous_outputs[skill_name] = run.output

            trace["runs"].append(
                {
                    "skill": run.name,
                    "language": run.language,
                    "source": run.source,
                    "prompt_path": str((output_dir / "prompts" / language / f"{skill_name}_prompt.md").resolve()),
                    "output_path": str((output_dir / "sections" / language / f"{skill_name}.md").resolve()),
                }
            )

        full_paper = (output_dir / f"full_paper_{language}.md").read_text(encoding="utf-8")
        for skill_name in AUDIT_SKILL_ORDER:
            prompt = build_audit_prompt(skill_name, language, corpus, full_paper)
            output, source = run_audit_output(skill_name, language, prompt, corpus, full_paper, mode)
            prompt_path = output_dir / "prompts" / language / f"{skill_name}_prompt.md"
            output_path = output_dir / "audits" / language / f"{skill_name}.md"
            write_text(prompt_path, prompt)
            write_text(output_path, output)
            trace["runs"].append(
                {
                    "skill": skill_name,
                    "language": language,
                    "source": source,
                    "prompt_path": str(prompt_path.resolve()),
                    "output_path": str(output_path.resolve()),
                }
            )

    trace["generated_at"] = datetime.now().isoformat(timespec="seconds")
    trace["corpus_path"] = str(corpus_path.resolve())
    trace["output_dir"] = str(output_dir.resolve())
    trace["mode"] = mode
    write_text(output_dir / "workflow_trace.json", json.dumps(trace, ensure_ascii=False, indent=2))
    write_text(output_dir / "README.md", build_output_index(output_dir, languages, mode))
    return trace


def build_output_index(output_dir: Path, languages: List[str], mode: str) -> str:
    rows = []
    for language in languages:
        for skill_name in SKILL_ORDER:
            rows.append(
                f"| {language} | {skill_name} | prompts/{language}/{skill_name}_prompt.md | sections/{language}/{skill_name}.md |"
            )
        for skill_name in AUDIT_SKILL_ORDER:
            rows.append(
                f"| {language} | {skill_name} | prompts/{language}/{skill_name}_prompt.md | audits/{language}/{skill_name}.md |"
            )
    table = "\n".join(rows)
    return f"""
# Codex + Skills Bilingual SCI Draft

Mode: `{mode}`

Main outputs:

- English full draft: `full_paper_en.md`
- Chinese full draft: `full_paper_zh.md`
- Audit reports: `audits/en/` and `audits/zh/`
- Workflow trace: `workflow_trace.json`

Skill prompt/output map:

| Language | Skill | Prompt | Output |
|---|---|---|---|
{table}

The prompts are generated by combining:

- The corresponding `.agents/skills/<skill>/SKILL.md`
- The uploaded corpus
- Target journal information
- Previous section outputs
- Evidence rules that prevent fabricated references, ethics numbers, doses, or missing numeric data
- Citation rules requiring numbered in-text citations to match a verified target-journal reference list
- Post-generation audit rules for figure legends, gap analysis, ethics, peer review, and similarity-risk limitations
    """.strip()


def main() -> None:
    parser = argparse.ArgumentParser(description="Codex + Skills bilingual SCI manuscript generator")
    parser.add_argument("corpus", type=Path, help="Input corpus txt/doc-extracted text")
    parser.add_argument("-o", "--output", type=Path, default=ROOT / "output" / "codex_skill_bilingual")
    parser.add_argument("--languages", default="en,zh", help="Comma-separated languages: en,zh")
    parser.add_argument("--mode", choices=["local", "auto", "openai"], default="local")
    args = parser.parse_args()

    languages = [item.strip() for item in args.languages.split(",") if item.strip()]
    invalid = [item for item in languages if item not in {"en", "zh"}]
    if invalid:
        raise ValueError(f"Unsupported languages: {invalid}")

    trace = run_pipeline(args.corpus, args.output, languages, args.mode)
    print("✓ Codex + Skills bilingual workflow completed")
    print(f"✓ Output: {args.output.resolve()}")
    print(f"✓ Skill runs: {len(trace['runs'])}")


if __name__ == "__main__":
    main()
