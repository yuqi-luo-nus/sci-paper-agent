#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SCI Medical Paper Orchestrator: Codex + Skills Framework

This orchestrator:
1. Loads medical research corpus (codex)
2. Runs skills sequentially (title, abstract, introduction, methods, results, discussion, etc.)
3. Supports both OpenAI API (auto mode) and local templates (demo mode)
4. Synthesizes final SCI paper draft
5. Performs ethics review, plagiarism check, peer review (optional)

Architecture: Codex (input) → Skills (processing) → Paper (output)
"""

import argparse
import json
import os
import sys
import textwrap
from pathlib import Path
from typing import Dict, Any, Optional

os.environ.setdefault("PYTHONIOENCODING", "utf-8")
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OPENAI_CONFIG_PATH = PROJECT_ROOT / "config" / "openai_config.json"


def load_openai_config() -> None:
    """Load local OpenAI-compatible config if environment variables are absent."""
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

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None


class SciPaperOrchestrator:
    def __init__(
        self,
        corpus_path: str,
        mode: str = "auto",
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        demo_mode: bool = False,
    ):
        """
        Initialize the orchestrator.
        
        Args:
            corpus_path: Path to medical corpus/codex file
            mode: 'auto' (OpenAI if available), 'local' (templates only), 'openai' (force OpenAI)
            api_key: OpenAI API key (overrides environment)
            base_url: OpenAI-compatible base URL (overrides environment)
        """
        self.corpus = self._load_corpus(corpus_path)
        self.mode = mode
        self.demo_mode = demo_mode
        self.api_key = self._clean_api_key(api_key or os.environ.get("OPENAI_API_KEY"))
        self.base_url = self._clean_base_url(base_url or os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1"))
        self.client = None
        self.outputs = {}
        
        if mode in ["auto", "openai"]:
            self._setup_openai_client()

    def _generic_prompt_guardrails(self) -> str:
        rules = (
            "If key study information is missing, write [TO BE CONFIRMED] instead of inventing details.\n"
            "Do not assume disease type, intervention, sample size, statistical results, mechanism, or clinical conclusion unless explicitly provided.\n"
            "Preserve all verified details from the uploaded source materials.\n"
            "Do not introduce rotator cuff, tendon healing, RAPA/PCL-PEG, H-loop, KSBR, macrophage, fibrocartilage, or other demo-specific terms unless they appear in the current input materials."
        )
        if self._is_review_corpus():
            rules += (
                "\nThis input is routed as a review manuscript. Do not frame it as a controlled laboratory study, animal model, "
                "repair construct comparison, biomechanical testing study, surgical fixation experiment, double-row repair, "
                "suture bridge, or rotator cuff repair experiment unless explicitly stated in the input. Use mechanism synthesis, "
                "concept-centered discussion, literature integration, pathway analysis, strategy discussion, and translational perspective."
            )
        return rules
    
    def _load_corpus(self, corpus_path: str) -> str:
        """Load medical research corpus from file."""
        with open(corpus_path, "r", encoding="utf-8") as f:
            return f.read().strip()

    @staticmethod
    def _clean_api_key(api_key: Optional[str]) -> Optional[str]:
        """Normalize manually pasted keys without exposing or logging them."""
        if not api_key:
            return None
        cleaned = api_key.strip().strip("\"'")
        return cleaned or None

    @staticmethod
    def _clean_base_url(base_url: Optional[str]) -> str:
        """Normalize OpenAI-compatible base URLs."""
        cleaned = (base_url or "https://api.openai.com/v1").strip().strip("\"'").rstrip("/")
        if cleaned and not cleaned.endswith("/v1"):
            cleaned = f"{cleaned}/v1"
        return cleaned or "https://api.openai.com/v1"
    
    def _setup_openai_client(self) -> None:
        """Initialize OpenAI client if available."""
        if self.mode == "openai" and not self.api_key:
            raise RuntimeError(
                "OpenAI 模式需要 OPENAI_API_KEY。请设置环境变量或传入 api_key 参数。"
            )
        if self.api_key and OpenAI:
            self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)
            print(f"✓ OpenAI 客户端已初始化 (base_url: {self.base_url})")
    
    def _call_openai(self, prompt: str, model: str = "gpt-3.5-turbo", max_tokens: int = 1000) -> str:
        """Call OpenAI API with prompt."""
        if not self.client:
            raise RuntimeError("OpenAI 客户端未初始化。")
        response = self.client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=max_tokens,
            temperature=0.6,
        )
        return response.choices[0].message.content.strip()

    def _is_corpus3_nanoparticle_study(self) -> bool:
        """Detect demo-only RAPA/PCL-PEG rotator cuff corpus.

        This is demo-only fallback content and must not be used for general medical manuscript generation.
        """
        if self.demo_mode:
            return True
        low = self.corpus.lower()
        has_delivery = any(marker in low for marker in ["rapa/pcl-peg", "rapa/pcl", "pcl-peg"])
        has_drug = any(marker in low for marker in ["rapamycin", "rapa", "雷帕霉素"])
        has_condition = any(marker in low for marker in ["rotator cuff", "肩袖"])
        has_mechanism = any(marker in low for marker in ["fatty infiltration", "adipogenesis", "ppar", "c/ebp", "脂肪浸润", "成脂"])
        return has_delivery and has_drug and has_condition and has_mechanism

    def _is_review_corpus(self) -> bool:
        low = self.corpus.lower()
        review_terms = ["narrative review", "systematic review", "meta-analysis", "meta analysis", "review", "综述", "系统评价"]
        conceptual_terms = ["mechanism", "pathway", "literature", "synthesis", "biomaterial strategy", "机制", "通路", "文献", "综合"]
        return any(term in low for term in review_terms) or sum(term in low for term in conceptual_terms) >= 2

    def _local_title(self) -> str:
        if self._is_corpus3_nanoparticle_study():
            return (
                "Rapamycin-Loaded PCL-PEG Nanoparticles Attenuate Fatty Infiltration "
                "and Improve Tendon Healing After Rotator Cuff Repair"
            )
        first_line = next((line.strip() for line in self.corpus.splitlines() if line.strip()), "")
        return first_line.replace("研究类型：", "").strip()[:120] or "Evidence-Based SCI Manuscript Draft"

    def _local_abstract(self) -> str:
        if not self._is_corpus3_nanoparticle_study():
            return self._generic_local_section("abstract")
        return """
**Background:** Fatty infiltration after rotator cuff tear is a major contributor to poor tendon healing and unsatisfactory functional recovery. Rapamycin can suppress adipogenesis, but systemic administration is limited by adverse effects and direct local delivery may cause tendon-cell toxicity.

**Objective:** To develop a local sustained-release rapamycin delivery system based on polycaprolactone-polyethylene glycol (PCL-PEG) nanoparticles and evaluate whether it can reduce fatty infiltration while promoting tendon-to-bone healing.

**Methods:** Rapamycin-loaded PCL-PEG nanoparticles (RAPA/PCL-PEG NPs) were prepared and characterized by particle size, polydispersity index, zeta potential, morphology, encapsulation efficiency, loading efficiency, release behavior, and cytotoxicity. In vitro adipogenesis assays were performed in muscle-derived stem cells to evaluate lipid accumulation and adipogenic markers, including PPARγ and C/EBPα. In vivo efficacy was assessed in a rat delayed rotator cuff repair model with comparisons among control, transection, free rapamycin, and RAPA/PCL-PEG NP treatment groups. Outcomes included MRI, histology, adipogenic staining, qRT-PCR, biomechanical testing, and gait analysis.

**Results:** The nanoparticles showed a hydrodynamic size of 78.33 ± 0.13 nm, PDI of 0.017 ± 0.01, zeta potential of -5.71 ± 0.21 mV, encapsulation efficiency of 96.01 ± 2.13%, and loading efficiency of 61.56 ± 2.95%. RAPA/PCL-PEG NPs reduced adipogenic lipid accumulation and downregulated PPARγ and C/EBPα while showing lower cytotoxicity than free rapamycin. In the animal model, weekly RAPA/PCL-PEG NP injection reduced fatty infiltration, mitigated muscle atrophy, improved collagen regeneration at the tendon-bone interface, enhanced biomechanical properties, and improved gait compared with daily free rapamycin.

**Conclusion:** RAPA/PCL-PEG nanoparticles provide a sustained local delivery strategy that may enhance the anti-adipogenic effect of rapamycin while reducing toxicity. This platform represents a promising translational approach for improving rotator cuff repair outcomes.

**Keywords:** rotator cuff repair; fatty infiltration; rapamycin; PCL-PEG nanoparticles; sustained release; tendon-bone healing
        """.strip()

    def _local_introduction(self) -> str:
        if not self._is_corpus3_nanoparticle_study():
            return self._generic_local_section("introduction")
        return """
## Introduction

Rotator cuff tear is a common cause of shoulder pain, weakness, and functional impairment. Although surgical repair techniques continue to improve, structural healing remains inconsistent, especially in chronic tears accompanied by muscle degeneration. Fatty infiltration of the rotator cuff musculature is one of the most important negative prognostic factors because it is associated with poor tendon quality, impaired tendon-to-bone healing, reduced biomechanical strength, and inferior postoperative function.

The biological basis of fatty infiltration involves a shift in local muscle progenitor cells toward adipogenic differentiation. Key transcription factors such as peroxisome proliferator-activated receptor gamma (PPARγ) and CCAAT/enhancer-binding protein alpha (C/EBPα) promote lipid accumulation and ectopic adipogenesis after tendon injury. Suppressing these pathways may therefore be a rational strategy to preserve muscle quality and improve the healing environment after rotator cuff repair.

Rapamycin is an mTOR pathway inhibitor with known anti-adipogenic activity and has the potential to reduce pathological fatty infiltration. However, its clinical translation in the setting of rotator cuff repair is constrained by delivery-related problems. Systemic treatment may cause undesirable adverse effects, whereas direct local administration of free rapamycin can expose tendon and muscle cells to high local concentrations and cytotoxicity. A controlled local delivery system could address these limitations by maintaining therapeutic exposure while reducing peak-concentration toxicity.

Polycaprolactone-polyethylene glycol (PCL-PEG) nanoparticles are attractive carriers for hydrophobic drugs because they can improve dispersion, support sustained release, and enhance biocompatibility. We therefore developed rapamycin-loaded PCL-PEG nanoparticles (RAPA/PCL-PEG NPs) and evaluated their physicochemical properties, in vitro anti-adipogenic activity, cytotoxicity profile, and in vivo therapeutic effect in a rat delayed rotator cuff repair model.

We hypothesized that RAPA/PCL-PEG NPs would suppress fatty infiltration more effectively and safely than free rapamycin by providing sustained local release, thereby improving muscle preservation, tendon-bone interface healing, biomechanical recovery, and gait function.
        """.strip()

    def _local_methods(self) -> str:
        if not self._is_corpus3_nanoparticle_study():
            return self._generic_local_section("methods")
        return """
## Methods

### Study Design

This translational biomaterials study combined nanoparticle preparation and characterization, in vitro mechanism validation, and in vivo testing in a delayed rotator cuff repair model. The target journal style was aligned with an Advanced Healthcare Materials manuscript structure. Details not present in the uploaded corpus are explicitly marked as requiring confirmation.

### Preparation and Characterization of RAPA/PCL-PEG Nanoparticles

Rapamycin-loaded PCL-PEG nanoparticles were synthesized as a local sustained-release delivery system. Particle size, polydispersity index (PDI), zeta potential, morphology, encapsulation efficiency, loading efficiency, and dissolution profiles were evaluated. The uploaded corpus reports an intensity-average hydrodynamic size of 78.33 ± 0.13 nm, PDI of 0.017 ± 0.01, zeta potential of -5.71 ± 0.21 mV, average encapsulation efficiency of 96.01 ± 2.13%, and average loading efficiency of 61.56 ± 2.95%. Morphology was assessed using scanning electron microscopy, and in vitro release behavior was compared among RAPA, RAPA/PCL nanoparticles, and RAPA/PCL-PEG nanoparticles.

### In Vitro Adipogenesis and Cytotoxicity Assessment

Muscle-derived stem cells undergoing adipogenic differentiation were used to evaluate whether RAPA/PCL-PEG nanoparticles inhibited lipid accumulation. Experimental groups included control, free rapamycin at 1 nM, free rapamycin at 10 nM, and RAPA/PCL-PEG nanoparticles at an equivalent rapamycin concentration of 10 nM. BODIPY and Nile Red staining were used to visualize and quantify lipid accumulation. Expression of adipogenic markers, including PPARγ and C/EBPα, was assessed to evaluate the anti-adipogenic mechanism. Cell viability assays were performed to compare cytotoxicity between free rapamycin and nanoparticle-encapsulated rapamycin.

### Animal Model and Treatment Groups

A rat delayed rotator cuff repair model was used to mimic fatty infiltration after tendon injury. The uploaded corpus states that rotator cuff tear was followed by a 6-week delay before repair, after which therapeutic effects were compared among control, transection, free rapamycin, and RAPA/PCL-PEG nanoparticle groups. The nanoparticle group received weekly intra-articular injections, whereas the free rapamycin group received daily injections. The exact animal strain, sex, surgical anesthesia protocol, randomization method, blinding method, dose per injection, and ethics approval number require confirmation from the original experimental record.

### Imaging, Histology, Biomechanics, and Functional Evaluation

MRI was used to assess fatty infiltration and muscle atrophy. Histological evaluation included hematoxylin and eosin staining, Masson staining, BODIPY staining, Nile Red staining, and immunofluorescence imaging. qRT-PCR was used to assess adipogenic gene expression of C/EBPα and PPARγ. Tendon-to-bone healing was evaluated histologically and by tendon healing score. Biomechanical testing measured supraspinatus tendon mechanical properties, including maximum load, stiffness, and strength. Gait analysis included stride length of the operated side.

### Statistical Analysis

The corpus reports statistical significance thresholds using *P* < 0.05, **P** < 0.01, ***P*** < 0.001, and ****P**** < 0.0001 across figures. The exact statistical tests, post hoc comparisons, sample-size calculation, normality testing, and software version are not provided in the uploaded corpus and should be confirmed before journal submission.
        """.strip()

    def _local_results(self) -> str:
        if not self._is_corpus3_nanoparticle_study():
            return self._generic_local_section("results")
        return """
## Results

### RAPA/PCL-PEG Nanoparticles Showed Uniform Size and High Drug Loading

The prepared RAPA/PCL-PEG nanoparticles demonstrated a small and uniform particle size distribution. The intensity-average hydrodynamic size was 78.33 ± 0.13 nm, with a PDI of 0.017 ± 0.01, indicating high size uniformity. The average zeta potential was -5.71 ± 0.21 mV. The average encapsulation efficiency of rapamycin was 96.01 ± 2.13%, and the average loading efficiency was 61.56 ± 2.95%. Scanning electron microscopy demonstrated nanoparticle morphology, and dissolution profiles supported sustained release compared with free rapamycin.

### Nanoparticle Delivery Reduced Cytotoxicity While Preserving Anti-Adipogenic Activity

In vitro viability testing showed that RAPA/PCL-PEG nanoparticles were less cytotoxic to muscle-derived stem cells than free rapamycin at comparable treatment conditions. In adipogenic differentiation assays, BODIPY and Nile Red staining showed reduced lipid accumulation in rapamycin-treated groups. RAPA/PCL-PEG nanoparticles at 10 nM equivalent rapamycin inhibited adipogenic lipid accumulation while maintaining better cell viability than free rapamycin. These findings suggest that nanoparticle encapsulation preserved the anti-adipogenic effect of rapamycin while reducing local cellular toxicity.

### RAPA/PCL-PEG Nanoparticles Suppressed Fatty Infiltration In Vivo

In the rat delayed rotator cuff repair model, untreated transection led to substantial fatty infiltration in supraspinatus muscle. Compared with free rapamycin, RAPA/PCL-PEG nanoparticle treatment reduced fatty infiltration as assessed by histological imaging, BODIPY staining, Nile Red staining, and MRI. qRT-PCR analysis showed reduced expression of adipogenic markers C/EBPα and PPARγ in the nanoparticle-treated group. The corpus reports significant differences across these comparisons, with figure annotations ranging from *P* < 0.05 to ****P**** < 0.0001. Exact group-level numerical values for fluorescence intensity, MRI signal-to-noise quotient, and gene-expression fold changes should be inserted after extraction from the original tables or raw data.

### Nanoparticle Treatment Improved Muscle Preservation and Tendon-Bone Healing

MRI and histological analyses indicated that RAPA/PCL-PEG nanoparticle treatment reduced muscle atrophy compared with untreated transection and free rapamycin. Wet muscle weight and supraspinatus cross-sectional area were improved in the nanoparticle group according to the figure descriptions. H&E and Masson staining showed improved tendon-bone interface organization and collagen regeneration after nanoparticle treatment. Tendon healing score was also improved in the RAPA/PCL-PEG group; however, the exact numerical scores require confirmation from the original dataset.

### Biomechanical and Gait Outcomes Were Improved After Nanoparticle Treatment

Mechanical testing showed that maximum load, stiffness, and strength of supraspinatus tendons in the transection group were significantly inferior to those in the other groups. RAPA/PCL-PEG nanoparticle treatment improved biomechanical recovery compared with untreated transection and was described as superior to daily free rapamycin. Gait analysis showed improved stride length of the operated side in the nanoparticle group. Exact numerical values for stiffness, strength, maximum load, and stride length should be imported from Table 3 or the original statistical output before final submission.
        """.strip()

    def _local_discussion(self) -> str:
        if not self._is_corpus3_nanoparticle_study():
            return self._generic_local_section("discussion")
        return """
## Discussion

This study supports RAPA/PCL-PEG nanoparticles as a sustained local delivery strategy for reducing fatty infiltration and improving tendon healing after rotator cuff repair. The central finding is that nanoparticle encapsulation retained the anti-adipogenic effect of rapamycin while reducing cytotoxicity and treatment burden. Weekly nanoparticle injection achieved broader improvements than daily free rapamycin across in vitro adipogenesis, in vivo fatty infiltration, muscle preservation, tendon-bone interface healing, biomechanical strength, and gait function.

The physicochemical properties of the nanoparticles are favorable for local drug delivery. The small hydrodynamic size, low PDI, and high encapsulation efficiency suggest a uniform carrier system with efficient rapamycin loading. The dissolution data described in the corpus indicate sustained release, which is biologically important because fatty infiltration after rotator cuff tear is a chronic process rather than an acute single-time-point event. Sustained exposure may provide more stable inhibition of adipogenic signaling while avoiding high local peaks associated with free rapamycin.

The in vitro findings provide mechanistic support for the in vivo outcomes. RAPA/PCL-PEG nanoparticles reduced BODIPY and Nile Red staining and inhibited adipogenic markers PPARγ and C/EBPα, indicating suppression of lipid accumulation and adipogenic differentiation. At the same time, nanoparticle delivery reduced cytotoxicity relative to free rapamycin. This distinction is clinically meaningful because any local therapy for rotator cuff repair must protect tendon and muscle cells while modifying the pathological healing environment.

In the delayed rotator cuff repair model, nanoparticle treatment reduced fatty infiltration and muscle atrophy and improved the structural quality of tendon-bone healing. These effects were supported by MRI, histology, immunofluorescence, qRT-PCR, biomechanical testing, and gait analysis. The convergence of imaging, molecular, histological, mechanical, and functional endpoints strengthens the translational relevance of the findings. Importantly, the weekly administration schedule may be more practical than daily free-drug injections and may reduce injection-related risks.

Several limitations should be addressed before journal submission. First, the uploaded corpus does not include complete animal metadata, dose details, ethics approval number, randomization and blinding methods, or the full statistical plan. Second, several results are described qualitatively or by significance symbols rather than complete numerical values with variance. Third, the long-term durability of the anti-adipogenic effect and the safety of repeated nanoparticle injection require additional follow-up. Fourth, translation from a rat model to human chronic rotator cuff disease requires caution because muscle degeneration, tendon quality, and rehabilitation conditions differ between species.

In conclusion, rapamycin-loaded PCL-PEG nanoparticles offer an efficacy-enhancing and toxicity-reducing approach for managing fatty infiltration after rotator cuff tear. By combining sustained local release with reduced cytotoxicity, this platform may improve the biological environment for tendon-bone healing and functional recovery. Completion of the missing methodological and quantitative details will be essential for converting this draft into a submission-ready manuscript.
        """.strip()

    def _generic_local_section(self, section: str) -> str:
        """Evidence-first local fallback for non-corpus3 inputs."""
        if self._is_review_corpus():
            if section == "abstract":
                return (
                    "**Background:** [TO BE CONFIRMED]\n\n"
                    "**Objective:** To synthesize the input-derived review topic using literature integration and mechanism-centered discussion.\n\n"
                    "**Methods:** Review synthesis; search strategy, eligibility criteria, and reference verification are [TO BE CONFIRMED] unless provided.\n\n"
                    "**Synthesis:** Report only mechanisms, pathways, strategy categories, and literature-level themes supported by the input materials.\n\n"
                    "**Conclusion:** [TO BE CONFIRMED]"
                )
            headings = {
                "introduction": "## Introduction",
                "methods": "## Review Scope and Synthesis Approach",
                "results": "## Synthesis",
                "discussion": "## Discussion",
            }
            return (
                f"{headings[section]}\n\n"
                "This review section should focus on mechanism synthesis, concept-centered discussion, literature integration, "
                "biological pathway analysis, biomaterial or therapeutic strategy discussion, and translational perspective. "
                "Do not introduce animal-model, repair-construct, surgical-fixation, or biomechanical-testing framing unless explicitly present in the input."
            )
        if section == "abstract":
            return (
                "**Background:** The uploaded corpus describes a medical research project, but the local generator could not identify enough structured details for a full journal-ready abstract.\n\n"
                "**Objective:** [待补充: study objective extracted from the clinical or experimental question]\n\n"
                "**Methods:** [待补充: study design, population/model, intervention, comparison, and outcomes]\n\n"
                "**Results:** [待补充: numerical findings, effect sizes, and statistical tests]\n\n"
                "**Conclusion:** [待补充: evidence-based conclusion limited to the provided data]\n\n"
                "**Keywords:** [待补充]"
            )
        headings = {
            "introduction": "## Introduction",
            "methods": "## Methods",
            "results": "## Results",
            "discussion": "## Discussion",
        }
        return f"{headings[section]}\n\n[待补充: 上传语料缺少可结构化提取的信息，建议补充研究目的、方法、主要结果、统计数据和伦理信息。]"
    
    def run_title_skill(self) -> str:
        """Generate title using title skill."""
        print("\n[1/7] 生成标题...")
        prompt = f"""
You are a title generator for SCI medical papers.

From this research input:
{self.corpus[:500]}

Generate a concise, descriptive title (10-15 words) for an SCI manuscript.
The title should capture: intervention, outcome, population, design.
{self._generic_prompt_guardrails()}
Output ONLY the title, no explanation.
"""
        if self.client:
            title = self._call_openai(prompt, max_tokens=100)
        else:
            title = self._local_title()
        
        self.outputs["title"] = title
        print(f"  ✓ 标题: {title}")
        return title
    
    def run_abstract_skill(self) -> str:
        """Generate abstract using abstract skill."""
        print("\n[2/7] 生成摘要...")
        prompt = f"""
You are an abstract generator for SCI medical papers.

From this research input:
{self.corpus[:800]}

Title: {self.outputs.get('title', '[待补充]')}

Generate a structured abstract (250-300 words) with:
- Background
- Objective
- Methods
- Results
- Conclusion
- Keywords

{self._generic_prompt_guardrails()}

Output the abstract in the above structure.
"""
        if self.client:
            abstract = self._call_openai(prompt, max_tokens=400)
        else:
            abstract = self._local_abstract()
        
        self.outputs["abstract"] = abstract
        print(f"  ✓ 摘要已生成 ({len(abstract)} 字符)")
        return abstract
    
    def run_introduction_skill(self) -> str:
        """Generate introduction using introduction skill."""
        print("\n[3/7] 生成引言...")
        prompt = f"""
You are an introduction generator for SCI medical papers.

From this research input:
{self.corpus}

Generate a 400-500 word introduction with:
1. Background and clinical significance
2. Current gap in knowledge
3. Research question and hypothesis
4. Study objectives

{self._generic_prompt_guardrails()}

Output the introduction in markdown format.
"""
        if self.client:
            introduction = self._call_openai(prompt, max_tokens=600)
        else:
            introduction = self._local_introduction()
        
        self.outputs["introduction"] = introduction
        print(f"  ✓ 引言已生成 ({len(introduction)} 字符)")
        return introduction
    
    def run_methods_skill(self) -> str:
        """Generate methods using methods skill."""
        print("\n[4/7] 生成方法...")
        prompt = f"""
You are a methods section generator for SCI medical papers.

From this research input:
{self.corpus}

Generate a detailed methods section (500-600 words) with:
1. Study design and participants
2. Intervention/treatment protocol
3. Outcome measures
4. Data collection and analysis
5. Ethics and safety

{self._generic_prompt_guardrails()}

Output in markdown format.
"""
        if self.client:
            methods = self._call_openai(prompt, max_tokens=700)
        else:
            methods = self._local_methods()
        
        self.outputs["methods"] = methods
        print(f"  ✓ 方法已生成 ({len(methods)} 字符)")
        return methods
    
    def run_results_skill(self) -> str:
        """Generate results using results skill."""
        print("\n[5/7] 生成结果...")
        prompt = f"""
You are a results section generator for SCI medical papers.

From this research input:
{self.corpus}

Generate a results section (300-400 words) with:
1. Sample characteristics
2. Primary findings
3. Secondary findings
4. Statistical significance

{self._generic_prompt_guardrails()}

Output in markdown format. Use [待医生补充数据] for missing numeric values.
"""
        if self.client:
            results = self._call_openai(prompt, max_tokens=500)
        else:
            results = self._local_results()
        
        self.outputs["results"] = results
        print(f"  ✓ 结果已生成 ({len(results)} 字符)")
        return results
    
    def run_discussion_skill(self) -> str:
        """Generate discussion using discussion skill."""
        print("\n[6/7] 生成讨论...")
        prompt = f"""
You are a discussion generator for SCI medical papers.

From this research input:
{self.corpus}

Title: {self.outputs.get('title', '[待补充]')}
Key findings: [见结果部分]

Generate a discussion section (400-500 words) with:
1. Summary of main findings
2. Comparison with existing literature
3. Implications and mechanisms
4. Limitations
5. Future directions

{self._generic_prompt_guardrails()}

Output in markdown format.
"""
        if self.client:
            discussion = self._call_openai(prompt, max_tokens=600)
        else:
            discussion = self._local_discussion()
        
        self.outputs["discussion"] = discussion
        print(f"  ✓ 讨论已生成 ({len(discussion)} 字符)")
        return discussion
    
    def run_paper_draft_skill(self) -> str:
        """Synthesize full paper draft using paper-draft skill."""
        print("\n[7/7] 综合论文...")
        if self._is_corpus3_nanoparticle_study():
            references_block = """
[待补充: 请从原始 EndNote/投稿文献库导入真实参考文献，并按 Advanced Healthcare Materials 格式排版。当前本地模式不会虚构参考文献。]
            """.strip()
            missing_items = """
- Ethics approval number and approving animal-care committee
- Exact animal strain, sex, weight/age range, randomization method, and blinding method
- Exact rapamycin and RAPA/PCL-PEG NP injection dose, injection volume, dosing schedule confirmation, and treatment duration
- Statistical test names, post hoc methods, software/version, normality testing, and sample-size calculation
- Complete numerical values for MRI SNQ, fluorescence quantification, qRT-PCR fold changes, tendon healing score, stiffness, strength, maximum load, and stride length
- Original reference list formatted for Advanced Healthcare Materials
- Author information, affiliations, funding, conflicts of interest, data availability, and graphical abstract requirements
            """.strip()
        else:
            references_block = "[待补充参考文献]"
            missing_items = """
- 具体数据和统计结果
- 参考文献
- 伦理批准号
- 作者信息
            """.strip()
        full_paper = f"""
# {self.outputs.get('title', '[待补充标题]')}

## Abstract

{self.outputs.get('abstract', '[待补充摘要]')}

---

{self.outputs.get('introduction', '[待补充引言]')}

{self.outputs.get('methods', '[待补充方法]')}

{self.outputs.get('results', '[待补充结果]')}

{self.outputs.get('discussion', '[待补充讨论]')}

---

## References

{references_block}

## Missing Items

{missing_items}

---

**Generated with SCI Paper Orchestrator**
**Mode:** {self.mode}
        """.strip()
        
        self.outputs["full_paper"] = full_paper
        print(f"  ✓ 论文已综合 ({len(full_paper)} 字符)")
        return full_paper
    
    def run_all_skills(self) -> Dict[str, str]:
        """Run all skills in sequence."""
        print("=" * 60)
        print("SCI 医学论文自动编排系统 (Codex + Skills)")
        print("=" * 60)
        print(f"模式: {self.mode}")
        print(f"语料文件: 已加载 ({len(self.corpus)} 字符)")
        
        self.run_title_skill()
        self.run_abstract_skill()
        self.run_introduction_skill()
        self.run_methods_skill()
        self.run_results_skill()
        self.run_discussion_skill()
        self.run_paper_draft_skill()
        
        print("\n" + "=" * 60)
        print("✓ 所有 skills 已执行完毕")
        print("=" * 60)
        
        return self.outputs
    
    def save_outputs(self, output_dir: str) -> None:
        """Save all outputs to directory."""
        Path(output_dir).mkdir(parents=True, exist_ok=True)
        
        # Save full paper
        paper_path = Path(output_dir) / "full_paper.md"
        with open(paper_path, "w", encoding="utf-8") as f:
            f.write(self.outputs.get("full_paper", ""))
        print(f"\n✓ 完整论文已保存: {paper_path}")
        
        # Save all sections
        for section, content in self.outputs.items():
            if section != "full_paper":
                section_path = Path(output_dir) / f"{section}.md"
                with open(section_path, "w", encoding="utf-8") as f:
                    f.write(content)
        
        # Save metadata
        metadata = {
            "mode": self.mode,
            "corpus_size": len(self.corpus),
            "sections_generated": list(self.outputs.keys()),
        }
        metadata_path = Path(output_dir) / "metadata.json"
        with open(metadata_path, "w", encoding="utf-8") as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)
        
        print(f"✓ 所有输出已保存到: {output_dir}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="SCI 医学论文自动编排系统 (Codex + Skills 框架)"
    )
    parser.add_argument(
        "corpus",
        help="医学研究语料文件 (.txt)",
    )
    parser.add_argument(
        "-o", "--output",
        default="output",
        help="输出目录 (默认: output)",
    )
    parser.add_argument(
        "--mode",
        choices=["auto", "local", "openai"],
        default="auto",
        help="运行模式: auto=优先OpenAI, local=仅本地, openai=强制OpenAI",
    )
    parser.add_argument(
        "--api-key",
        help="OpenAI API Key (覆盖环境变量)",
    )
    parser.add_argument(
        "--demo-mode",
        action="store_true",
        help="Enable demo-only local fallback templates when explicitly requested.",
    )
    args = parser.parse_args()
    
    orchestrator = SciPaperOrchestrator(
        corpus_path=args.corpus,
        mode=args.mode,
        api_key=args.api_key,
        base_url=os.environ.get("OPENAI_BASE_URL"),
        demo_mode=args.demo_mode,
    )
    
    outputs = orchestrator.run_all_skills()
    orchestrator.save_outputs(args.output)
    
    print("\n✓ 论文编排完成！")


if __name__ == "__main__":
    main()
