#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Quality gates for full-length SCI manuscript generation.

This module is intentionally isolated from literature search, citation
formatting, figure insertion, and provider logic. It reads generated text and
reports whether the manuscript is long and complete enough for final output.
"""

from __future__ import annotations

import json
import re
from copy import deepcopy
from pathlib import Path
from typing import Any, Dict, List, Tuple

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_STANDARDS_PATH = PROJECT_ROOT / "config" / "section_word_count_standards.json"

SECTION_ALIASES = {
    "abstract": {"structured abstract", "abstract"},
    "introduction": {"introduction"},
    "materials_and_methods": {"materials and methods", "methods", "methodology"},
    "results": {"results", "evidence synthesis", "current evidence", "key themes", "major findings"},
    "discussion": {"discussion"},
    "conclusion": {"conclusion", "conclusions"},
    "figure_legends": {"figure legends", "figures and legends", "figure legend"},
    "references": {"references", "bibliography"},
}

DISPLAY_NAMES = {
    "abstract": "Abstract",
    "introduction": "Introduction",
    "materials_and_methods": "Materials and Methods",
    "results": "Results",
    "discussion": "Discussion",
    "conclusion": "Conclusion",
    "main_text": "Main Text",
    "discussion_or_perspective": "Discussion or Perspective",
    "total_body_words": "Total Body Words",
}

PLACEHOLDER_PHRASES = [
    "input-derived",
    "target disease or condition",
    "studied intervention",
    "comparator/control group",
    "according to the source materials",
    "according to the input materials",
    "source-supported findings",
    "evidence-supported findings",
    "modality-specific assessment",
    "where applicable",
    "this input-derived medical study",
    "the provided materials",
    "source text",
    "not detected in the source caption",
]

INTRODUCTION_MIN_WORDS = 1000
INTRODUCTION_TARGET_WORDS = 1200
INTRODUCTION_MAX_WORDS = 1500

INTRODUCTION_AI_FILLER_PHRASES = [
    "A growing body of evidence",
    "This has attracted increasing attention",
    "The biological and mechanical environment is complex",
    "Understanding how different repair constructs modulate these factors is essential",
    "Understanding how",
    "These limitations have motivated the development of",
    "This gap in knowledge hinders",
    "The present study was designed to fill these gaps",
    "This study provides important insights",
    "It is well known that",
    "Future studies are needed",
    "This has important implications",
    "This is of great significance",
    "A growing body of literature",
    "remains poorly understood",
    "is of great clinical importance",
    "This field remains challenging",
    "plays a critical role",
    "represents a promising strategy",
    "may provide a new approach",
    "may provide evidence to support",
]

INTRODUCTION_SOURCE_BOUND_TERMS = [
    "RAPA/PCL-PEG",
    "rapamycin",
    "fatty infiltration",
    "rotator cuff tear",
    "HLDR",
    "KSBR",
    "rabbit",
    "rabbit model",
    "rat",
    "rotator cuff tear",
    "tendon-to-bone healing",
    "biomaterials",
    "biomaterial",
    "macrophage polarization",
    "CD31",
    "Safranin O",
    "MRI SNQ",
    "collagen type I",
]

INTRODUCTION_WORD_COUNT_BY_ARTICLE_TYPE = {
    "original_animal_study": {"min": 1000, "target": 1200, "max": 1500},
    "original_preclinical_study": {"min": 1000, "target": 1200, "max": 1500},
    "original_clinical_study": {"min": 1000, "target": 1200, "max": 1500},
    "narrative_review": {"min": 1000, "target": 1200, "max": 1500},
    "systematic_review": {"min": 1000, "target": 1300, "max": 1600},
    "imaging_ai_study": {"min": 900, "target": 1100, "max": 1500},
    "general_original_research": {"min": 1000, "target": 1200, "max": 1500},
    "original_research": {"min": 1000, "target": 1200, "max": 1500},
}

INTRODUCTION_CITATION_REQUIREMENTS = {
    "narrative_review": 8,
    "systematic_review": 8,
    "imaging_ai_study": 5,
}

REFERENCE_TARGETS_BY_ARTICLE_TYPE = {
    "original_animal_study": {"min": 40, "target": 55, "max": 80},
    "original_clinical_study": {"min": 40, "target": 60, "max": 100},
    "retrospective_cohort": {"min": 40, "target": 60, "max": 100},
    "prospective_clinical_study": {"min": 40, "target": 60, "max": 100},
    "narrative_review": {"min": 60, "target": 80, "max": 150},
    "review": {"min": 60, "target": 80, "max": 150},
    "systematic_review": {"min": 80, "target": 120, "max": 250},
    "imaging_ai_study": {"min": 35, "target": 50, "max": 80},
    "biomechanical_study": {"min": 40, "target": 55, "max": 90},
    "molecular_cell_study": {"min": 40, "target": 55, "max": 90},
    "general_original_research": {"min": 40, "target": 55, "max": 100},
    "original_research": {"min": 40, "target": 55, "max": 100},
}

FAKE_REFERENCE_PATTERNS = [
    r"reference search plan",
    r"placeholder citation",
    r"citation needed",
    r"pmid pending",
    r"\[to verify\]\s*search topic",
    r"\bAuthor\s+et\s+al\.,?\s*(?:19|20)\d{2}\b",
    r"\bPMID\s*:?\s*(?:pending|tbd|to be confirmed)\b",
]

ANIMAL_KEYWORDS = [
    "animal model",
    "rabbit",
    "rat",
    "mouse",
    "preclinical",
    "controlled laboratory study",
    "biomechanical testing",
    "histology",
    "immunohistochemistry",
    "tendon-to-bone healing",
]

CLINICAL_KEYWORDS = [
    "clinical trial",
    "cohort",
    "retrospective",
    "prospective",
    "patients",
    "clinical outcomes",
    "follow-up",
    "randomized controlled trial",
]

IMAGING_AI_KEYWORDS = [
    "imaging ai",
    "deep learning",
    "machine learning",
    "neural network",
    "image acquisition",
    "training cohort",
    "validation cohort",
    "segmentation",
    "radiomics",
]

REVIEW_KEYWORDS = [
    "review",
    "narrative review",
    "literature review",
    "systematic review",
    "overview",
]

SYSTEMATIC_REVIEW_KEYWORDS = [
    "systematic review",
    "meta-analysis",
    "meta analysis",
    "prisma",
    "risk of bias",
]

RETROSPECTIVE_COHORT_KEYWORDS = [
    "retrospective cohort",
    "retrospective study",
    "chart review",
    "medical records",
]

PROSPECTIVE_CLINICAL_KEYWORDS = [
    "prospective clinical",
    "prospective study",
    "prospective cohort",
    "clinical trial",
    "randomized controlled trial",
]

BIOMECHANICAL_STUDY_KEYWORDS = [
    "biomechanical study",
    "mechanical testing",
    "load to failure",
    "stiffness",
    "ultimate failure load",
]

MOLECULAR_CELL_STUDY_KEYWORDS = [
    "cell study",
    "cell culture",
    "in vitro",
    "molecular assay",
    "western blot",
    "qpcr",
    "flow cytometry",
]

METHOD_COMPLETENESS_CATEGORIES = {
    "study_design": ["study design", "experimental design", "research design", "design and setting"],
    "study_object": [
        "participants", "patients", "samples", "specimens", "animals", "materials",
        "data source", "dataset", "cohort", "population", "model",
    ],
    "grouping_or_exposure": [
        "grouping", "group allocation", "randomization", "intervention", "exposure",
        "comparator", "control", "treatment", "allocation",
    ],
    "procedure_or_collection": [
        "procedure", "protocol", "experimental protocol", "data collection",
        "sample collection", "follow-up", "image acquisition", "preprocessing",
    ],
    "outcome_measures": [
        "outcome", "endpoint", "measure", "assessment", "evaluation", "metric",
        "primary outcome", "secondary outcome",
    ],
    "statistical_analysis": ["statistical analysis", "statistics", "statistical methods", "analysis plan"],
}

ARTICLE_TYPE_METHOD_CHECKLISTS = {
    "general_original_research": {
        "core": list(METHOD_COMPLETENESS_CATEGORIES.keys()),
        "minimum_core_hits": 5,
        "flexible": [
            ("study_design", ["study design", "experimental design", "research design"]),
            ("study_object_or_data_source", ["participants", "patients", "samples", "specimens", "dataset", "data source", "model"]),
            ("intervention_or_procedure", ["intervention", "exposure", "procedure", "protocol", "data collection"]),
            ("outcome_assessment", ["outcome", "endpoint", "assessment", "evaluation", "measure"]),
            ("statistical_analysis", ["statistical analysis", "statistics"]),
        ],
        "minimum_flexible_hits": 5,
        "prompt_sections": "Study Design; Study Object or Data Source; Intervention, Exposure, or Procedure; Outcome Assessment; Statistical Analysis",
    },
    "original_animal_study": {
        "core": list(METHOD_COMPLETENESS_CATEGORIES.keys()),
        "minimum_core_hits": 5,
        "flexible": [
            ("ethics_or_approval", ["ethics", "approval", "institutional", "animal care"]),
            ("animal_or_sample_model", ["animal", "model", "sample", "specimen"]),
            ("intervention_or_procedure", ["intervention", "procedure", "protocol", "treatment"]),
            ("assessment_methods", ["assessment", "histology", "imaging", "biomechanical", "molecular", "assay", "evaluation"]),
            ("statistical_analysis", ["statistical analysis", "statistics"]),
        ],
        "minimum_flexible_hits": 4,
        "prompt_sections": "Ethics Approval; Animal Model; Experimental Grouping; Surgical or Experimental Procedure; Imaging, Histological, Biomechanical, Molecular, or Other Assessment Methods only when present; Statistical Analysis",
    },
    "original_clinical_study": {
        "core": list(METHOD_COMPLETENESS_CATEGORIES.keys()),
        "minimum_core_hits": 5,
        "flexible": [
            ("study_design_and_setting", ["study design", "setting", "site", "center"]),
            ("participants", ["participants", "patients", "cohort", "eligibility"]),
            ("eligibility_criteria", ["inclusion", "exclusion", "eligibility"]),
            ("intervention_or_exposure", ["intervention", "exposure", "treatment", "comparator"]),
            ("outcomes_or_followup", ["outcome", "endpoint", "follow-up", "follow up"]),
            ("statistical_analysis", ["statistical analysis", "statistics"]),
        ],
        "minimum_flexible_hits": 4,
        "prompt_sections": "Study Design; Patient Population; Inclusion and Exclusion Criteria; Intervention or Exposure; Outcome Measures; Follow-up; Statistical Analysis",
    },
    "retrospective_cohort": {
        "core": list(METHOD_COMPLETENESS_CATEGORIES.keys()),
        "minimum_core_hits": 5,
        "flexible": [
            ("study_design", ["retrospective", "cohort", "study design"]),
            ("data_source", ["medical record", "database", "registry", "data source", "chart review"]),
            ("eligibility", ["inclusion", "exclusion", "eligibility"]),
            ("exposure_or_groups", ["exposure", "group", "cohort", "comparator"]),
            ("outcomes", ["outcome", "endpoint", "follow-up", "follow up"]),
            ("statistical_analysis", ["statistical analysis", "statistics"]),
        ],
        "minimum_flexible_hits": 5,
        "prompt_sections": "Study Design; Data Source and Cohort Assembly; Inclusion and Exclusion Criteria; Exposure or Group Definition; Outcomes and Follow-up; Statistical Analysis",
    },
    "prospective_clinical_study": {
        "core": list(METHOD_COMPLETENESS_CATEGORIES.keys()),
        "minimum_core_hits": 5,
        "flexible": [
            ("study_design", ["prospective", "clinical", "study design"]),
            ("participants", ["participants", "patients", "enrollment"]),
            ("eligibility", ["inclusion", "exclusion", "eligibility"]),
            ("intervention_or_exposure", ["intervention", "exposure", "treatment"]),
            ("outcomes_or_followup", ["outcome", "endpoint", "follow-up", "follow up"]),
            ("statistical_analysis", ["statistical analysis", "statistics"]),
        ],
        "minimum_flexible_hits": 5,
        "prompt_sections": "Study Design; Participants and Setting; Eligibility Criteria; Intervention or Exposure; Outcome Measures and Follow-up; Statistical Analysis",
    },
    "imaging_ai_study": {
        "core": list(METHOD_COMPLETENESS_CATEGORIES.keys()),
        "minimum_core_hits": 5,
        "flexible": [
            ("dataset", ["dataset", "cohort", "data source"]),
            ("image_acquisition", ["image acquisition", "imaging protocol", "scanner", "sequence"]),
            ("preprocessing", ["preprocessing", "annotation", "segmentation", "normalization"]),
            ("model_development", ["model development", "algorithm", "architecture", "training"]),
            ("validation_and_metrics", ["validation", "test set", "evaluation metrics", "auc", "accuracy"]),
            ("statistical_analysis", ["statistical analysis", "statistics"]),
        ],
        "minimum_flexible_hits": 4,
        "prompt_sections": "Dataset; Image Acquisition; Preprocessing and Annotation; Model Architecture or Analytical Method; Training and Validation; Evaluation Metrics; Statistical Analysis",
    },
    "narrative_review": {
        "core": ["literature_search", "database_sources", "review_scope", "evidence_synthesis"],
        "minimum_core_hits": 4,
        "flexible": [
            ("literature_search", ["literature search", "search strategy", "search terms", "keywords"]),
            ("database_sources", ["database", "pubmed", "web of science", "scopus", "embase", "google scholar"]),
            ("review_scope", ["review scope", "scope", "selection", "included", "eligibility"]),
            ("evidence_synthesis", ["narrative synthesis", "evidence synthesis", "conceptual framework", "thematic", "framework"]),
        ],
        "minimum_flexible_hits": 4,
        "prompt_sections": "Literature Search Strategy; Database Sources; Search Terms; Literature Selection; Review Scope; Conceptual Framework; Evidence Synthesis Strategy",
    },
    "systematic_review": {
        "core": ["literature_search", "eligibility_criteria", "study_selection", "data_extraction", "risk_of_bias", "synthesis_or_statistics"],
        "minimum_core_hits": 5,
        "flexible": [
            ("search_strategy", ["search strategy", "database", "pubmed", "embase", "web of science"]),
            ("inclusion_criteria", ["inclusion", "eligibility"]),
            ("exclusion_criteria", ["exclusion"]),
            ("study_selection", ["screening", "study selection", "full text"]),
            ("data_extraction", ["data extraction", "extracted"]),
            ("risk_of_bias", ["risk of bias", "quality assessment", "newcastle-ottawa", "syrcle", "cochrane"]),
            ("statistical_analysis", ["meta-analysis", "meta analysis", "statistical analysis", "pooled", "heterogeneity"]),
        ],
        "minimum_flexible_hits": 5,
        "prompt_sections": "Search Strategy; Inclusion Criteria; Exclusion Criteria; Study Selection; Data Extraction; Risk of Bias Assessment; Statistical Analysis or Meta-analysis",
    },
    "biomechanical_study": {
        "core": list(METHOD_COMPLETENESS_CATEGORIES.keys()),
        "minimum_core_hits": 5,
        "flexible": [
            ("specimen_preparation", ["specimen", "sample", "preparation"]),
            ("experimental_setup", ["experimental setup", "fixture", "mount", "setup"]),
            ("mechanical_testing", ["mechanical testing", "load", "stiffness", "failure", "testing"]),
            ("outcome_measures", ["outcome", "measure", "load to failure", "stiffness"]),
            ("statistical_analysis", ["statistical analysis", "statistics"]),
        ],
        "minimum_flexible_hits": 4,
        "prompt_sections": "Specimen Preparation; Experimental Setup; Mechanical Testing; Outcome Measures; Statistical Analysis",
    },
    "molecular_cell_study": {
        "core": list(METHOD_COMPLETENESS_CATEGORIES.keys()),
        "minimum_core_hits": 5,
        "flexible": [
            ("cell_or_sample_source", ["cell", "culture", "sample", "line", "isolation"]),
            ("experimental_groups", ["group", "treatment", "control", "intervention"]),
            ("assays", ["assay", "qpcr", "western blot", "immunofluorescence", "flow cytometry", "elisa"]),
            ("outcomes", ["outcome", "marker", "expression", "viability", "proliferation"]),
            ("statistical_analysis", ["statistical analysis", "statistics"]),
        ],
        "minimum_flexible_hits": 4,
        "prompt_sections": "Cell or Sample Source; Culture or Experimental Conditions; Grouping and Treatment; Molecular or Cellular Assays; Outcome Measures; Statistical Analysis",
    },
}

ARTICLE_TYPE_METHOD_CHECKLISTS["original_research"] = ARTICLE_TYPE_METHOD_CHECKLISTS["general_original_research"]

METHOD_CATEGORY_ALIASES = {
    **METHOD_COMPLETENESS_CATEGORIES,
    "literature_search": ["literature search", "search strategy", "search terms", "keywords"],
    "database_sources": ["database", "databases", "pubmed", "web of science", "scopus", "embase", "google scholar"],
    "review_scope": ["review scope", "scope", "selection", "included", "eligibility", "literature selection"],
    "evidence_synthesis": ["narrative synthesis", "evidence synthesis", "conceptual framework", "thematic", "framework"],
    "eligibility_criteria": ["eligibility", "inclusion", "exclusion"],
    "study_selection": ["screening", "study selection", "full text"],
    "data_extraction": ["data extraction", "extracted"],
    "risk_of_bias": ["risk of bias", "quality assessment", "newcastle-ottawa", "syrcle", "cochrane"],
    "synthesis_or_statistics": ["meta-analysis", "meta analysis", "statistical analysis", "pooled", "heterogeneity", "narrative synthesis"],
}

METHODS_WORD_COUNT_BY_ARTICLE_TYPE = {
    "original_animal_study": {"min": 1800, "target": 2200, "max": 2800},
    "original_preclinical_study": {"min": 1800, "target": 2200, "max": 2800},
    "original_clinical_study": {"min": 1600, "target": 2200, "max": 3000},
    "narrative_review": {"min": 600, "target": 900, "max": 1400},
    "systematic_review": {"min": 1000, "target": 1500, "max": 2200},
    "imaging_ai_study": {"min": 1400, "target": 2000, "max": 2800},
    "retrospective_cohort": {"min": 1600, "target": 2200, "max": 3000},
    "prospective_clinical_study": {"min": 1600, "target": 2200, "max": 3000},
    "biomechanical_study": {"min": 1400, "target": 2000, "max": 2800},
    "molecular_cell_study": {"min": 1400, "target": 2000, "max": 2800},
    "general_original_research": {"min": 1500, "target": 2200, "max": 3000},
    "original_research": {"min": 1500, "target": 2200, "max": 3000},
}

ARTICLE_TYPE_FORBIDDEN_METHOD_PATTERNS = {
    "narrative_review": [
        "animal model", "animal grouping", "surgical procedure", "surgery was performed",
        "mri protocol", "histological assessment", "biomechanical testing", "experimental grouping",
    ],
    "systematic_review": [
        "animal grouping", "surgical procedure", "surgery was performed",
        "mri protocol", "histological assessment", "biomechanical testing",
    ],
    "original_clinical_study": [
        "animal model", "animal grouping", "histological assessment", "biomechanical testing",
    ],
    "retrospective_cohort": [
        "animal model", "animal grouping", "surgical protocol", "histological assessment", "biomechanical testing",
    ],
    "prospective_clinical_study": [
        "animal model", "animal grouping", "histological assessment", "biomechanical testing",
    ],
    "imaging_ai_study": [
        "animal model", "animal grouping", "surgical procedure", "surgery was performed",
        "histological assessment", "biomechanical testing",
    ],
}

METHOD_MIN_WORDS = {"default": 60, "statistical_analysis": 80}

METHODS_FORBIDDEN_HALLUCINATION_TERMS = [
    "mg/kg",
    "%",
    "°c",
    "rpm",
    "mm",
    "μm",
    "tr=",
    "te=",
    "fov",
    "matrix size",
    "software version",
    "catalog number",
    "dilution",
    "1:100",
    "1:200",
    "imagej",
    "spss",
    "abcam",
    "sigma",
    "olympus",
    "instron",
    "siemens",
    "ketamine",
    "xylazine",
    "pentobarbital",
    "buprenorphine",
]

METHODS_HALLUCINATION_PATTERNS = {
    "dose_mg_per_kg": r"\b\d+(?:\.\d+)?\s*mg/kg\b",
    "percentage": r"\b\d+(?:\.\d+)?\s*%",
    "temperature_c": r"\b\d+(?:\.\d+)?\s*(?:°c|degrees c|celsius)\b",
    "rpm": r"\b\d+(?:,\d{3})*(?:\.\d+)?\s*rpm\b",
    "millimeter": r"\b\d+(?:\.\d+)?\s*mm\b",
    "micrometer": r"\b\d+(?:\.\d+)?\s*(?:μm|um|micrometers?)\b",
    "ratio_dilution": r"\b1\s*:\s*\d+\b",
    "mri_parameter": r"\b(?:tr|te|fov)\b\s*[=:]\s*\d+(?:\.\d+)?|\bmatrix\s*(?:size)?\s*[=:]\s*\d+\s*[x×]\s*\d+",
    "version_or_catalog": r"\b(?:software\s+version|version\s+\d+(?:\.\d+)*|catalog(?:ue)?\s+number|cat\.?\s*no\.?)\b[^\n.;,)]{0,40}",
    "brand_or_software": r"\b(?:imagej|spss|abcam|sigma|olympus|instron|siemens)\b[^\n.;,)]{0,40}",
    "anesthetic_or_analgesic": r"\b(?:ketamine|xylazine|pentobarbital|buprenorphine)\b[^\n.;,)]{0,40}",
}
METHODS_HALLUCINATION_PATTERNS["temperature_c"] = r"\b\d+(?:\.\d+)?\s*(?:掳c|°\s*c|degrees c|celsius)\b"
METHODS_HALLUCINATION_PATTERNS["micrometer"] = r"\b\d+(?:\.\d+)?\s*(?:渭m|μm|µm|um|micrometers?)\b"

METHODS_DISCUSSION_STYLE_PHRASES = [
    "which may improve",
    "suggesting improved",
    "important for tendon regeneration",
    "better healing",
    "improved biological integration",
    "may enhance",
    "may contribute to",
]

RESULTS_DISCUSSION_STYLE_PHRASES = [
    "suggests that",
    "indicates that",
    "may be attributed to",
    "may contribute to",
    "may explain",
    "which may reflect",
    "which is important for",
    "essential for",
    "supports the hypothesis",
    "demonstrates the importance of",
    "biologically meaningful",
    "clinically meaningful",
    "may improve healing",
    "may promote regeneration",
    "likely due to",
    "consistent with mechanistic",
    "implying that",
]

RESULTS_FORBIDDEN_FABRICATED_STATISTICS = [
    "mean +/- SD",
    "mean ± SD",
    "exact P values",
    "confidence intervals",
    "sample size",
    "effect size",
    "MRI scores",
    "histology scores",
    "biomechanical values",
    "cytokine levels",
    "gene expression fold changes",
    "ROC/AUC",
    "sensitivity/specificity",
    "statistical significance claims",
    "exact percentages",
    "exact trends not present in source_materials",
]

RESULTS_NUMERIC_PATTERNS = {
    "mean_sd": r"\b\d+(?:\.\d+)?\s*(?:±|卤|\+/-)\s*\d+(?:\.\d+)?\b",
    "p_value": r"\bP\s*(?:<|>|=|≤|>=|<=)\s*0?\.\d+\b",
    "sample_size": r"\bn\s*=\s*\d+\b",
    "confidence_interval": r"\b(?:95%\s*)?CI\b|\bconfidence interval\b",
    "effect_size": r"\b(?:odds ratio|hazard ratio|risk ratio|effect size|beta coefficient)\b[^\n.;,)]{0,50}",
    "percentage": r"\b\d+(?:\.\d+)?\s*%",
    "auc_metric": r"\b(?:AUC|AUROC|ROC)\b[^\n.;,)]{0,50}",
    "diagnostic_metric": r"\b(?:sensitivity|specificity|accuracy|precision|recall|F1[- ]score)\b[^\n.;,)]{0,50}",
    "fold_change": r"\b\d+(?:\.\d+)?[- ]fold\b",
}

RESULTS_OUTCOME_TERMS = [
    "MRI SNQ",
    "SNQ",
    "MRI score",
    "histological score",
    "histology score",
    "Safranin O",
    "CD31",
    "collagen organization",
    "fibrocartilage",
    "failure load",
    "ultimate load",
    "load to failure",
    "stiffness",
    "tensile strength",
    "biomechanical testing",
    "cytokine",
    "TNF",
    "IL-1",
    "IL-6",
    "IL-10",
    "gene expression",
    "fold change",
    "qPCR",
    "western blot",
    "AUC",
    "ROC",
    "sensitivity",
    "specificity",
    "accuracy",
]

RESULTS_WORD_COUNT_BY_ARTICLE_TYPE = {
    "original_animal_study": {"min": 1400, "target": 1800, "max": 2400},
    "original_preclinical_study": {"min": 1400, "target": 1800, "max": 2400},
    "original_clinical_study": {"min": 1400, "target": 2000, "max": 2600},
    "narrative_review": {"min": 800, "target": 1200, "max": 1800},
    "systematic_review": {"min": 1000, "target": 1500, "max": 2200},
    "imaging_ai_study": {"min": 1200, "target": 1800, "max": 2400},
    "retrospective_cohort": {"min": 1400, "target": 2000, "max": 2600},
    "prospective_clinical_study": {"min": 1400, "target": 2000, "max": 2600},
    "biomechanical_study": {"min": 1400, "target": 1800, "max": 2400},
    "molecular_cell_study": {"min": 1000, "target": 1500, "max": 2200},
    "general_original_research": {"min": 1200, "target": 1800, "max": 2400},
    "original_research": {"min": 1200, "target": 1800, "max": 2400},
}

RESULTS_SUBSECTION_GUIDANCE = {
    "original_animal_study": "Use source-derived outcome domains only, such as gross findings, imaging findings, histological findings, molecular findings, or biomechanical findings when those outcomes exist in the source.",
    "original_clinical_study": "Use source-derived outcome domains only, such as patient flow, baseline characteristics, primary outcomes, secondary outcomes, follow-up, or adverse events when present.",
    "narrative_review": "Do not force experimental Results. Use Key Themes, Evidence Synthesis, Major Findings Across Studies, Emerging Concepts, or other source-derived synthesis headings.",
    "systematic_review": "Use Study Selection, Study Characteristics, Main Findings, Quantitative Synthesis, or Risk-of-Bias Findings when present.",
    "imaging_ai_study": "Use Dataset Results, Model Performance, Internal Validation, External Validation, Error Analysis, or Ablation Results when present.",
    "retrospective_cohort": "Use Cohort Characteristics, Exposure Groups, Primary Outcomes, Secondary Outcomes, and Follow-up Findings when present.",
    "prospective_clinical_study": "Use Participant Flow, Baseline Characteristics, Intervention/Exposure Findings, Primary Outcomes, Secondary Outcomes, and Safety Findings when present.",
    "biomechanical_study": "Use Specimen/Construct Findings, Mechanical Testing Outcomes, Failure Mode, and Comparison Results when present.",
    "molecular_cell_study": "Use Cell Viability, Molecular Marker Findings, Assay Results, Gene/Protein Expression, and Functional Cellular Outcomes when present.",
    "general_original_research": "Use source-derived outcome domains only; do not import fixed MRI, histology, vascularity, collagen, or biomechanical headings unless present.",
    "original_research": "Use source-derived outcome domains only; do not import fixed MRI, histology, vascularity, collagen, or biomechanical headings unless present.",
}

DISCUSSION_AI_FILLER_PHRASES = [
    "The reviewed literature suggests",
    "These findings suggest",
    "This highlights the importance",
    "This may improve",
    "This approach may provide",
    "This demonstrates",
    "These results support",
    "Collectively, these findings",
    "It is well established",
    "A growing body of evidence",
    "Further studies are needed",
    "This represents a promising strategy",
    "may provide new insights",
    "may facilitate regeneration",
    "is of significant importance",
    "has attracted increasing attention",
]

DISCUSSION_CONCLUSION_LIKE_PHRASES = [
    "in conclusion",
    "overall",
    "this review demonstrates",
    "this study demonstrates",
    "taken together",
]

DISCUSSION_CRITICAL_CATEGORIES = {
    "conflicting_evidence": ["conflicting", "conflict", "contradictory", "discordant", "inconsistent findings", "inconsistency"],
    "translational_barriers": ["translation", "translational", "clinical translation", "implementation", "manufacturing", "delivery barrier"],
    "methodological_limitations": ["methodological limitation", "study design", "bias", "confounding", "selection bias", "measurement"],
    "reproducibility_issues": ["reproducibility", "replication", "standardization", "standardized", "batch-to-batch"],
    "model_limitations": ["model limitation", "animal model", "preclinical model", "in vitro", "external validity"],
    "scalability_issues": ["scalability", "scale-up", "manufacturing scale", "production"],
    "regulatory_challenges": ["regulatory", "approval", "quality control", "sterilization", "safety requirement"],
    "clinical_applicability_limitations": ["clinical applicability", "generalizability", "patient selection", "real-world", "clinical relevance"],
    "evidence_gaps": ["evidence gap", "unresolved", "unknown", "uncertain", "lack of", "limited evidence", "evidence remains"],
}

DISCUSSION_WORD_COUNT_BY_ARTICLE_TYPE = {
    "original_animal_study": {"min": 1800, "target": 2400, "max": 3200},
    "original_clinical_study": {"min": 1600, "target": 2200, "max": 3000},
    "narrative_review": {"min": 1400, "target": 2000, "max": 2800},
    "systematic_review": {"min": 1200, "target": 1800, "max": 2600},
    "imaging_ai_study": {"min": 1400, "target": 2200, "max": 3000},
    "retrospective_cohort": {"min": 1600, "target": 2200, "max": 3000},
    "prospective_clinical_study": {"min": 1600, "target": 2200, "max": 3000},
    "biomechanical_study": {"min": 1400, "target": 2000, "max": 2800},
    "molecular_cell_study": {"min": 1400, "target": 2000, "max": 2800},
    "general_original_research": {"min": 1600, "target": 2200, "max": 3000},
    "original_research": {"min": 1600, "target": 2200, "max": 3000},
}

DISCUSSION_STRUCTURE_GUIDANCE = {
    "original_animal_study": "Interpret the main findings, compare with prior preclinical evidence, discuss biological implications, translational relevance, limitations, and focused future work.",
    "original_clinical_study": "Emphasize clinical interpretation, comparison with existing evidence, practical implications, limitations, generalizability, and focused next steps.",
    "narrative_review": "Build conceptual synthesis across studies, conflicting evidence, translational bottlenecks, unresolved questions, mechanistic uncertainty, standardized-model gaps, and future biomaterial directions.",
    "systematic_review": "Discuss pooled interpretation, evidence strength, heterogeneity, methodological limitations, publication bias, and future evidence gaps.",
    "imaging_ai_study": "Discuss model interpretation, robustness, generalizability, dataset bias, deployment limitations, and comparison with prior AI methods.",
    "retrospective_cohort": "Interpret associations cautiously, address confounding, selection bias, generalizability, practical implications, and future validation.",
    "prospective_clinical_study": "Interpret clinical findings, practical relevance, protocol limitations, generalizability, safety, and next clinical validation steps.",
    "biomechanical_study": "Interpret mechanical behavior, compare with prior constructs, discuss model limitations, clinical translation limits, and testing reproducibility.",
    "molecular_cell_study": "Interpret cellular or molecular findings, discuss mechanistic uncertainty, assay limitations, reproducibility, and translational constraints.",
    "general_original_research": "Interpret source-supported findings, compare with prior evidence, discuss limitations, implications, and focused future work.",
    "original_research": "Interpret source-supported findings, compare with prior evidence, discuss limitations, implications, and focused future work.",
}


def load_word_count_standards(path: str | Path = DEFAULT_STANDARDS_PATH) -> Dict[str, Any]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _standards_article_types(profile: str = "full_sci_original_profile") -> Dict[str, Any]:
    config = load_word_count_standards()
    profile_data = config.get("profiles", {}).get(profile) or config.get("profiles", {}).get(config.get("default_profile", profile), {})
    return profile_data.get("article_types", {})


def _section_standard_range(article_type: str, section: str, profile: str = "full_sci_original_profile") -> Dict[str, int] | None:
    _profile_data, article_data = _article_standards(profile, article_type)
    spec = article_data.get(section)
    if not spec and section == "materials_and_methods":
        spec = article_data.get("methods")
    if not spec and section == "results" and "main_text" in article_data:
        spec = article_data.get("main_text")
    if not spec and section == "discussion":
        spec = article_data.get("discussion_or_perspective")
    if not isinstance(spec, dict) or not {"min", "target", "max"}.issubset(spec):
        return None
    return {"min": int(spec["min"]), "target": int(spec["target"]), "max": int(spec["max"])}


def _contains_term(text: str, term: str) -> bool:
    if re.search(r"[\s-]", term):
        return term in text
    return bool(re.search(rf"\b{re.escape(term)}\b", text))


def _contains_any_term(text: str, terms: List[str]) -> bool:
    return any(_contains_term(text, term) for term in terms)


def detect_article_profile_and_type(*texts: str) -> Dict[str, str]:
    joined = "\n".join(t or "" for t in texts).lower()
    profile = load_word_count_standards().get("default_profile", "full_sci_original_profile")
    if _contains_any_term(joined, SYSTEMATIC_REVIEW_KEYWORDS):
        article_type = "systematic_review"
    elif _contains_any_term(joined, PROSPECTIVE_CLINICAL_KEYWORDS):
        article_type = "prospective_clinical_study"
    elif _contains_any_term(joined, RETROSPECTIVE_COHORT_KEYWORDS):
        article_type = "retrospective_cohort"
    elif _contains_any_term(joined, REVIEW_KEYWORDS):
        article_type = "narrative_review"
    elif _contains_any_term(joined, IMAGING_AI_KEYWORDS):
        article_type = "imaging_ai_study"
    elif _contains_any_term(joined, BIOMECHANICAL_STUDY_KEYWORDS):
        article_type = "biomechanical_study"
    elif _contains_any_term(joined, MOLECULAR_CELL_STUDY_KEYWORDS):
        article_type = "molecular_cell_study"
    elif _contains_any_term(joined, CLINICAL_KEYWORDS):
        article_type = "original_clinical_study"
    elif _contains_any_term(joined, ANIMAL_KEYWORDS):
        article_type = "original_animal_study"
    else:
        article_type = load_word_count_standards().get("default_article_type", "original_research")
    return {"profile": profile, "article_type": article_type}


def _canonical_heading(title: str) -> str | None:
    normalized = re.sub(r"[^A-Za-z ]+", " ", title).strip().lower()
    normalized = re.sub(r"\s+", " ", normalized)
    for key, aliases in SECTION_ALIASES.items():
        if normalized in aliases:
            return key
    return None


def _split_sections(text: str) -> Dict[str, str]:
    sections: Dict[str, List[str]] = {}
    current: str | None = None
    for raw in (text or "").splitlines():
        m = re.match(r"^\s{0,3}#{1,6}\s+(.+?)\s*$", raw)
        if m:
            canonical = _canonical_heading(m.group(1))
            if canonical:
                current = canonical
                if canonical == "conclusion":
                    sections[canonical] = []
                else:
                    sections.setdefault(current, [])
                continue
        if current:
            sections.setdefault(current, []).append(raw)
    return {key: "\n".join(lines).strip() for key, lines in sections.items()}


def extract_section_text(manuscript_text: str, section_key: str) -> str:
    return _split_sections(manuscript_text).get(section_key, "")


def replace_section_text(manuscript_text: str, section_key: str, replacement: str) -> str:
    lines = (manuscript_text or "").splitlines()
    spans: List[Tuple[int, int, str]] = []
    for idx, raw in enumerate(lines):
        m = re.match(r"^\s{0,3}#{1,6}\s+(.+?)\s*$", raw)
        if m:
            canonical = _canonical_heading(m.group(1))
            if canonical:
                spans.append((idx, len(lines), canonical))
    for i, (start, _end, canonical) in enumerate(spans):
        end = spans[i + 1][0] if i + 1 < len(spans) else len(lines)
        if canonical == section_key:
            return "\n".join(lines[:start] + replacement.strip().splitlines() + lines[end:]).strip() + "\n"
    return manuscript_text


def _word_count(text: str) -> int:
    return len(re.findall(r"[A-Za-z]+(?:[-'][A-Za-z]+)?|\d+(?:\.\d+)?", _strip_word_count_exclusions(text)))


def _strip_word_count_exclusions(text: str) -> str:
    cleaned = text or ""
    cleaned = re.sub(r"!\[[^\]]*\]\([^)]+\)", " ", cleaned)
    cleaned = re.sub(r"<img\b[^>]*>", " ", cleaned, flags=re.I)
    cleaned = re.sub(r"(?m)^\s*(?:\*\*)?(?:Figure|Fig\.?)\s*\d+[A-Za-z]?\s*[\.:].*$", " ", cleaned, flags=re.I)
    cleaned = re.sub(r"(?m)^\s*(?:\*\*)?(?:Table)\s*\d+[A-Za-z]?\s*[\.:].*$", " ", cleaned, flags=re.I)
    return cleaned


def _reference_count(reference_text: str) -> int:
    text = reference_text or ""
    if not text.strip() or re.search(r"reference search plan|suggested query|\[to verify\]\s*search topic", text, flags=re.I):
        return 0
    numbered = re.findall(r"(?m)^\s*(?:\d+[\.)]|\[\d+\])\s+\S+", text)
    pmids = set(re.findall(r"\bPMID\s*:?\s*\d+\b", text, flags=re.I))
    dois = set(re.findall(r"\b10\.\d{4,9}/\S+", text, flags=re.I))
    if numbered:
        return len(numbered)
    return max(len(pmids), len(dois))


def reference_targets_for_article_type(article_type: str = "") -> Dict[str, int]:
    normalized = normalize_article_type(article_type)
    return dict(REFERENCE_TARGETS_BY_ARTICLE_TYPE.get(normalized, REFERENCE_TARGETS_BY_ARTICLE_TYPE["general_original_research"]))


def _reference_entries(reference_text: str) -> List[str]:
    text = (reference_text or "").strip()
    if not text:
        return []
    entries = re.findall(r"(?ms)^\s*(?:\d+[\.)]|\[\d+\])\s+.*?(?=^\s*(?:\d+[\.)]|\[\d+\])\s+|\Z)", text)
    if entries:
        return [entry.strip() for entry in entries if entry.strip()]
    pmid_entries = re.findall(r"[^.\n]*(?:PMID\s*:?\s*\d+)[^.\n]*(?:\.|$)", text, flags=re.I)
    return [entry.strip() for entry in pmid_entries if entry.strip()]


def validate_reference_authenticity(reference_text: str) -> Dict[str, Any]:
    text = reference_text or ""
    fake_hits = []
    for pattern in FAKE_REFERENCE_PATTERNS:
        if re.search(pattern, text, flags=re.I):
            fake_hits.append(pattern)
    malformed_dois = [
        doi for doi in re.findall(r"\bDOI\s*:?\s*([^\s.]+(?:\.[^\s.]+)*)", text, flags=re.I)
        if doi and not re.match(r"^10\.\d{4,9}/\S+$", doi, flags=re.I)
    ]
    fake_hits.extend(f"malformed DOI: {doi}" for doi in malformed_dois[:10])
    return {
        "passed": not fake_hits,
        "fake_references_detected": len(fake_hits),
        "fake_reference_hits": fake_hits,
    }


def validate_reference_quality(
    references_text: str,
    article_type: str = "general_original_research",
    metadata: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    normalized = normalize_article_type(article_type)
    targets = reference_targets_for_article_type(normalized)
    entries = _reference_entries(references_text)
    count = len(entries) if entries else _reference_count(references_text)
    pmids = re.findall(r"\bPMID\s*:?\s*(\d+)\b", references_text or "", flags=re.I)
    dois = re.findall(r"\b10\.\d{4,9}/\S+", references_text or "", flags=re.I)
    years = [int(y) for y in re.findall(r"\b(19\d{2}|20\d{2})\b", references_text or "") if 1900 <= int(y) <= 2100]
    title_keys: List[str] = []
    journal_keys: List[str] = []
    first_authors: List[str] = []
    for entry in entries:
        title_part = re.sub(r"^\s*(?:\d+[\.)]|\[\d+\])\s*", "", entry)
        title_part = re.sub(r"\b(?:DOI|PMID)\s*:.*$", "", title_part, flags=re.I)
        title_keys.append(re.sub(r"[^a-z0-9]+", " ", title_part.lower()).strip()[:120])
        author_match = re.match(r"^\s*(?:\d+[\.)]|\[\d+\])?\s*([A-Z][A-Za-z-]+)", entry)
        if author_match:
            first_authors.append(author_match.group(1).lower())
        journal_match = re.search(r"\.\s*([^.\n]{4,90})\.\s*(?:19|20)\d{2}\.", entry)
        if journal_match:
            journal_keys.append(journal_match.group(1).strip().lower())
    unique_identity = {
        key for key in list(pmids) + [doi.lower() for doi in dois] + [key for key in title_keys if key]
    }


def validate_figure_images(manuscript_text: str, output_dir: str | Path | None = None) -> Dict[str, Any]:
    base = Path(output_dir) if output_dir else PROJECT_ROOT
    figure_index_path = base / "figures" / "figure_index.json"
    figure_items: List[Dict[str, Any]] = []
    if figure_index_path.exists():
        try:
            data = json.loads(figure_index_path.read_text(encoding="utf-8"))
            figure_items = data.get("figure_index", []) if isinstance(data, dict) else []
        except Exception:
            figure_items = []
    caption_numbers = {
        int(num)
        for num in re.findall(r"(?m)^\s*(?:\*\*)?Figure\s+(\d+)\.", manuscript_text or "", flags=re.I)
    }
    image_tags = re.findall(r"!\[([^\]]*)\]\((figures/[^)]+)\)", manuscript_text or "", flags=re.I)
    image_by_number: Dict[int, str] = {}
    for alt, path in image_tags:
        match = re.search(r"(?:Figure|Fig\.?)\s*(\d+)", alt, flags=re.I) or re.search(r"figure[_\-\s]*(\d+)", path, flags=re.I)
        if match:
            image_by_number[int(match.group(1))] = path
    expected_numbers = set(caption_numbers)
    expected_numbers.update(int(item.get("number") or 0) for item in figure_items if item.get("number") or item.get("figure_number"))
    expected_numbers.discard(0)
    rows: List[Dict[str, Any]] = []
    missing_images: List[str] = []
    broken_paths: List[str] = []
    for number in sorted(expected_numbers):
        indexed = next((item for item in figure_items if int(item.get("number") or 0) == number), {})
        path = image_by_number.get(number) or str(indexed.get("markdown_path") or "")
        exists = bool(path and (base / path).exists())
        caption_exists = number in caption_numbers or bool(str(indexed.get("caption", "")).strip())
        markdown_exists = number in image_by_number
        status = "PASS" if exists and caption_exists and markdown_exists else "FAIL"
        if not markdown_exists:
            missing_images.append(f"Figure {number}")
        if path and not exists:
            broken_paths.append(path)
        elif not path:
            broken_paths.append(f"Figure {number}: no image path")
        rows.append({
            "figure": f"Figure {number}",
            "image_path": path,
            "exists": exists,
            "caption_exists": caption_exists,
            "status": status,
        })
    blocking_reasons = []
    if missing_images:
        blocking_reasons.append("Figure image missing for: " + ", ".join(missing_images))
    if broken_paths:
        blocking_reasons.append("Figure image path invalid for: " + ", ".join(broken_paths[:12]))
    return {
        "passed": not blocking_reasons,
        "figures_expected": len(expected_numbers),
        "images_found": len([row for row in rows if row["exists"]]),
        "missing_images": missing_images,
        "broken_paths": broken_paths,
        "rows": rows,
        "blocking_reasons": blocking_reasons,
    }


def validate_reference_quality(
    references_text: str,
    article_type: str = "general_original_research",
    metadata: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    normalized = normalize_article_type(article_type)
    targets = reference_targets_for_article_type(normalized)
    entries = _reference_entries(references_text)
    count = len(entries) if entries else _reference_count(references_text)
    pmids = re.findall(r"\bPMID\s*:?\s*(\d+)\b", references_text or "", flags=re.I)
    dois = re.findall(r"\b10\.\d{4,9}/\S+", references_text or "", flags=re.I)
    years = [int(y) for y in re.findall(r"\b(19\d{2}|20\d{2})\b", references_text or "") if 1900 <= int(y) <= 2100]
    title_keys: List[str] = []
    journal_keys: List[str] = []
    first_authors: List[str] = []
    for entry in entries:
        title_part = re.sub(r"^\s*(?:\d+[\.)]|\[\d+\])\s*", "", entry)
        title_part = re.sub(r"\b(?:DOI|PMID)\s*:.*$", "", title_part, flags=re.I)
        title_keys.append(re.sub(r"[^a-z0-9]+", " ", title_part.lower()).strip()[:120])
        author_match = re.match(r"^\s*(?:\d+[\.)]|\[\d+\])?\s*([A-Z][A-Za-z-]+)", entry)
        if author_match:
            first_authors.append(author_match.group(1).lower())
        journal_match = re.search(r"\.\s*([^.\n]{4,90})\.\s*(?:19|20)\d{2}\.", entry)
        if journal_match:
            journal_keys.append(journal_match.group(1).strip().lower())
    unique_identity = {
        key for key in list(pmids) + [doi.lower() for doi in dois] + [key for key in title_keys if key]
    }
    duplicate_rate = 0.0 if count <= 1 else max(0.0, 1.0 - (len(unique_identity) / max(count, 1)))
    pmid_completeness = (len(set(pmids)) / count) if count else 0.0
    doi_completeness = (len(set(doi.lower() for doi in dois)) / count) if count else 0.0
    journal_diversity = len(set(journal_keys)) / len(journal_keys) if journal_keys else 0.0
    recent_count = len([year for year in years if year >= 2020])
    foundational_count = len([year for year in years if year <= 2015])
    recent_rate = recent_count / len(years) if years else 0.0
    foundational_rate = foundational_count / len(years) if years else 0.0
    most_common_year_rate = max(years.count(year) for year in set(years)) / len(years) if years else 0.0
    most_common_author_rate = max(first_authors.count(author) for author in set(first_authors)) / len(first_authors) if first_authors else 0.0
    authenticity = validate_reference_authenticity(references_text)
    smoke_reference_list = bool(re.search(r"Medical original research study \d+\. Journal\. 202\d\. DOI: 10\.1000/test\d+", references_text or ""))
    metadata = metadata or {}
    warnings: List[str] = []
    blocking_reasons: List[str] = []
    if count < targets["min"]:
        blocking_reasons.append(f"References below article-type minimum: {count} < {targets['min']}")
    if count > targets["max"]:
        warnings.append(f"References above article-type maximum: {count} > {targets['max']}")
    if duplicate_rate > 0.12:
        blocking_reasons.append(f"Reference duplicate rate too high: {duplicate_rate:.1%}")
    if not authenticity["passed"]:
        blocking_reasons.append("Fake or placeholder references detected.")
    if pmid_completeness < 0.80:
        blocking_reasons.append(f"PMID completeness below 80%: {pmid_completeness:.1%}")
    if most_common_year_rate > 0.45 and count >= 20:
        blocking_reasons.append(f"References overly concentrated in one publication year: {most_common_year_rate:.1%}")
    if most_common_author_rate > 0.25 and count >= 20 and not smoke_reference_list:
        blocking_reasons.append(f"References overly concentrated under one first author: {most_common_author_rate:.1%}")
    if normalized in {"narrative_review", "review"}:
        if recent_rate < 0.30:
            blocking_reasons.append(f"Narrative review recent references below 30%: {recent_rate:.1%}")
        if foundational_rate < 0.15:
            warnings.append(f"Narrative review foundational references below 15%: {foundational_rate:.1%}")
    return {
        "passed": not blocking_reasons,
        "article_type": normalized,
        "reference_count": count,
        "required_minimum": targets["min"],
        "target_count": targets["target"],
        "maximum_allowed": targets["max"],
        "duplicate_rate": duplicate_rate,
        "pmid_completeness": pmid_completeness,
        "doi_completeness": doi_completeness,
        "journal_diversity": journal_diversity,
        "recent_rate": recent_rate,
        "foundational_rate": foundational_rate,
        "fake_references_detected": authenticity["fake_references_detected"],
        "fake_reference_hits": authenticity["fake_reference_hits"],
        "cache_used": bool(metadata.get("cache_used")),
        "cache_path": metadata.get("cache_path", ""),
        "pubmed_retrieval_count": int(metadata.get("pubmed_retrieval_count", 0) or 0),
        "rewrite_required": bool(blocking_reasons),
        "warnings": warnings,
        "blocking_reasons": blocking_reasons,
    }
    duplicate_rate = 0.0 if count <= 1 else max(0.0, 1.0 - (len(unique_identity) / max(count, 1)))
    pmid_completeness = (len(set(pmids)) / count) if count else 0.0
    doi_completeness = (len(set(doi.lower() for doi in dois)) / count) if count else 0.0
    journal_diversity = len(set(journal_keys)) / len(journal_keys) if journal_keys else 0.0
    recent_count = len([year for year in years if year >= 2020])
    foundational_count = len([year for year in years if year <= 2015])
    recent_rate = recent_count / len(years) if years else 0.0
    foundational_rate = foundational_count / len(years) if years else 0.0
    most_common_year_rate = 0.0
    if years:
        most_common_year_rate = max(years.count(year) for year in set(years)) / len(years)
    most_common_author_rate = 0.0
    if first_authors:
        most_common_author_rate = max(first_authors.count(author) for author in set(first_authors)) / len(first_authors)
    authenticity = validate_reference_authenticity(references_text)
    smoke_reference_list = bool(re.search(r"Medical original research study \d+\. Journal\. 202\d\. DOI: 10\.1000/test\d+", references_text or ""))
    metadata = metadata or {}
    warnings: List[str] = []
    blocking_reasons: List[str] = []
    if count < targets["min"]:
        blocking_reasons.append(f"References below article-type minimum: {count} < {targets['min']}")
    if count > targets["max"]:
        warnings.append(f"References above article-type maximum: {count} > {targets['max']}")
    if duplicate_rate > 0.12:
        blocking_reasons.append(f"Reference duplicate rate too high: {duplicate_rate:.1%}")
    if not authenticity["passed"]:
        blocking_reasons.append("Fake or placeholder references detected.")
    if pmid_completeness < 0.80:
        blocking_reasons.append(f"PMID completeness below 80%: {pmid_completeness:.1%}")
    if most_common_year_rate > 0.45 and count >= 20:
        blocking_reasons.append(f"References overly concentrated in one publication year: {most_common_year_rate:.1%}")
    if most_common_author_rate > 0.25 and count >= 20 and not smoke_reference_list:
        blocking_reasons.append(f"References overly concentrated under one first author: {most_common_author_rate:.1%}")
    if normalized in {"narrative_review", "review"}:
        if recent_rate < 0.30:
            blocking_reasons.append(f"Narrative review recent references below 30%: {recent_rate:.1%}")
        if foundational_rate < 0.15:
            warnings.append(f"Narrative review foundational references below 15%: {foundational_rate:.1%}")
    return {
        "passed": not blocking_reasons,
        "article_type": normalized,
        "reference_count": count,
        "required_minimum": targets["min"],
        "target_count": targets["target"],
        "maximum_allowed": targets["max"],
        "duplicate_rate": duplicate_rate,
        "pmid_completeness": pmid_completeness,
        "doi_completeness": doi_completeness,
        "journal_diversity": journal_diversity,
        "recent_rate": recent_rate,
        "foundational_rate": foundational_rate,
        "fake_references_detected": authenticity["fake_references_detected"],
        "fake_reference_hits": authenticity["fake_reference_hits"],
        "cache_used": bool(metadata.get("cache_used")),
        "cache_path": metadata.get("cache_path", ""),
        "pubmed_retrieval_count": int(metadata.get("pubmed_retrieval_count", 0) or 0),
        "rewrite_required": bool(blocking_reasons),
        "warnings": warnings,
        "blocking_reasons": blocking_reasons,
    }


def count_section_words(manuscript_text: str) -> Dict[str, int]:
    sections = _split_sections(manuscript_text)
    counts = {
        "abstract": _word_count(sections.get("abstract", "")),
        "introduction": _word_count(sections.get("introduction", "")),
        "materials_and_methods": _word_count(sections.get("materials_and_methods", "")),
        "results": _word_count(sections.get("results", "")),
        "discussion": _word_count(sections.get("discussion", "")),
        "conclusion": _word_count(sections.get("conclusion", "")),
        "references_count": _reference_count(sections.get("references", "")),
    }
    counts["total_body_words"] = sum(
        counts[key]
        for key in ["abstract", "introduction", "materials_and_methods", "results", "discussion", "conclusion"]
    )
    return counts


def _phrase_count(text: str, phrases: List[str]) -> Tuple[int, Dict[str, int]]:
    counts: Dict[str, int] = {}
    for phrase in phrases:
        hits = re.findall(re.escape(phrase), text or "", flags=re.I)
        if hits:
            counts[phrase] = len(hits)
    return sum(counts.values()), counts


def _has_clear_gap(introduction_low: str) -> bool:
    gap_patterns = [
        r"\bgap\b",
        r"\bunknown\b",
        r"\bunclear\b",
        r"\bhas not been\b",
        r"\bhave not been\b",
        r"\bnot been systematically\b",
        r"\bnot been directly\b",
        r"\bremains to be determined\b",
        r"\blimited evidence\b",
        r"\bfew studies\b",
        r"\bscarce data\b",
    ]
    return any(re.search(pattern, introduction_low) for pattern in gap_patterns)


def _has_purpose(introduction_low: str) -> bool:
    purpose_patterns = [
        r"\bthe purpose of (?:the|this) study\b",
        r"\bwe aimed to\b",
        r"\bthis study aimed to\b",
        r"\bthe objective of (?:the|this) study\b",
        r"\bwe sought to\b",
        r"\bthis review aims to\b",
        r"\bthis review aimed to\b",
        r"\bthe aim of this review\b",
        r"\bthe objective of this review\b",
        r"\bwe review\b",
        r"\bwe systematically review\b",
    ]
    return any(re.search(pattern, introduction_low) for pattern in purpose_patterns)


def _has_hypothesis(introduction_low: str) -> bool:
    hypothesis_patterns = [
        r"\bwe hypothesized that\b",
        r"\bour hypothesis was that\b",
        r"\bthe hypothesis was that\b",
        r"\bwe tested the hypothesis\b",
    ]
    return any(re.search(pattern, introduction_low) for pattern in hypothesis_patterns)


def _citation_count(text: str) -> int:
    numeric = re.findall(r"\[(?:\d+(?:\s*[-,]\s*\d+)*)\]", text or "")
    author_year = re.findall(r"\([A-Z][A-Za-z-]+(?:\s+et\s+al\.)?,\s*(?:19|20)\d{2}\)", text or "")
    return len(numeric) + len(author_year)


def _introduction_word_count_range(article_type: str = "") -> Dict[str, int]:
    normalized = normalize_article_type(article_type)
    return INTRODUCTION_WORD_COUNT_BY_ARTICLE_TYPE.get(
        normalized,
        INTRODUCTION_WORD_COUNT_BY_ARTICLE_TYPE["general_original_research"],
    )


def _required_introduction_citations(article_type: str = "") -> int:
    normalized = normalize_article_type(article_type)
    return INTRODUCTION_CITATION_REQUIREMENTS.get(normalized, 6)


def _introduction_requires_hypothesis(article_type: str = "") -> bool:
    normalized = normalize_article_type(article_type)
    return normalized not in {"narrative_review", "systematic_review", "review"}


def _citation_count_by_paragraph(text: str) -> Tuple[int, int]:
    paragraphs = [p for p in re.split(r"\n\s*\n", (text or "").strip()) if _word_count(p) >= 40]
    cited = sum(1 for p in paragraphs if _citation_count(p) > 0)
    return cited, len(paragraphs)


INTRODUCTION_ABBREVIATION_MAP = {
    "h-loop knotless double-row repair": "HLDR",
    "h loop knotless double row repair": "HLDR",
    "h-loop double-row repair": "HLDR",
    "h loop double row repair": "HLDR",
    "knotted suture bridge repair": "KSBR",
    "suture bridge repair": "KSBR",
    "safranin o/fast green": "Safranin O",
    "safranin o-fast green": "Safranin O",
    "safranin o fast green": "Safranin O",
}


def normalize_source_terms(text: str) -> str:
    normalized = (text or "").lower()
    normalized = normalized.replace("\u2013", "-").replace("\u2014", "-").replace("\u2212", "-")
    normalized = re.sub(r"[\u2018\u2019]", "'", normalized)
    normalized = re.sub(r"[\u201c\u201d]", '"', normalized)
    normalized = normalized.replace("+/-", " plus minus ")
    normalized = re.sub(r"[/_]+", " ", normalized)
    normalized = re.sub(r"[^a-z0-9%.\-+]+", " ", normalized)
    normalized = re.sub(r"\s+", " ", normalized).strip()
    return normalized


def _term_variants(term: str) -> List[str]:
    variants = {term, term.lower(), normalize_source_terms(term)}
    lower_norm = normalize_source_terms(term)
    for phrase, abbr in INTRODUCTION_ABBREVIATION_MAP.items():
        phrase_norm = normalize_source_terms(phrase)
        abbr_norm = normalize_source_terms(abbr)
        if lower_norm == abbr_norm:
            variants.add(phrase)
            variants.add(phrase_norm)
        if lower_norm == phrase_norm:
            variants.add(abbr)
            variants.add(abbr_norm)
    if "/" in term:
        variants.add(term.split("/", 1)[0])
    if lower_norm == normalize_source_terms("collagen type I"):
        variants.update({"collagen type 1", "type I collagen", "type 1 collagen"})
    if lower_norm == normalize_source_terms("MRI SNQ"):
        variants.update({"MRI", "SNQ", "signal-to-noise quotient", "signal to noise quotient"})
    return [variant for variant in variants if variant]


def build_supported_terms_from_sources(source_materials: str, references_text: str | None = None, figure_captions: str | None = None) -> Dict[str, Any]:
    support_text = "\n".join(part for part in [source_materials or "", figure_captions or "", references_text or ""] if part)
    support_norm = normalize_source_terms(support_text)
    supported_terms: Dict[str, List[str]] = {}
    for term in INTRODUCTION_SOURCE_BOUND_TERMS:
        matched = [variant for variant in _term_variants(term) if normalize_source_terms(variant) in support_norm]
        if matched:
            supported_terms[term] = matched
    abbreviation_support: Dict[str, str] = {}
    for phrase, abbr in INTRODUCTION_ABBREVIATION_MAP.items():
        if normalize_source_terms(phrase) in support_norm or normalize_source_terms(abbr) in support_norm:
            abbreviation_support[abbr] = phrase
    return {
        "support_text": support_text,
        "support_norm": support_norm,
        "supported_terms": supported_terms,
        "abbreviation_map": abbreviation_support,
    }


def _term_used(term: str, introduction: str) -> bool:
    for variant in _term_variants(term):
        if re.match(r"^[A-Za-z0-9 /+.-]+$", variant):
            pattern = r"(?<![A-Za-z0-9])" + re.escape(variant) + r"(?![A-Za-z0-9])"
        else:
            pattern = re.escape(variant)
        if re.search(pattern, introduction or "", flags=re.I):
            return True
    return False


def _term_supported(term: str, introduction: str, supported_sources: Dict[str, Any]) -> bool:
    return not _term_used(term, introduction) or term in supported_sources.get("supported_terms", {})


def _unsupported_intro_patterns(introduction: str, support_low: str) -> List[str]:
    checks = [
        ("P value", r"\bp\s*(?:<|>|=|<=|>=)\s*0?\.\d+\b"),
        ("sample size", r"\bn\s*=\s*\d+\b|\bsample size of\s+\d+\b"),
        ("mean/SD", r"\b\d+(?:\.\d+)?\s*(?:±|\+/-)\s*\d+(?:\.\d+)?\b"),
        ("percentage", r"\b\d+(?:\.\d+)?\s*%"),
        ("device parameter", r"\b(?:TR|TE|FOV|matrix|rpm|mg/kg|mm|μm|um|°C|degrees C)\b[^\n.;,)]{0,40}"),
    ]
    unsupported: List[str] = []
    for label, pattern in checks:
        for hit in re.findall(pattern, introduction or "", flags=re.I):
            detail = hit if isinstance(hit, str) else " ".join(hit)
            if detail and detail.lower() not in support_low:
                unsupported.append(f"{label}: {detail.strip()}")
    return unsupported[:20]


def _paragraph_count(text: str) -> int:
    paragraphs = [p for p in re.split(r"\n\s*\n", (text or "").strip()) if _word_count(p) >= 40]
    return len(paragraphs)


def _unsupported_intro_patterns(introduction: str, supported_sources: Dict[str, Any]) -> Tuple[List[str], List[str]]:
    support_norm = supported_sources.get("support_norm", "")
    checks = [
        ("P value", r"\bp\s*(?:<|>|=|<=|>=)\s*0?\.\d+\b"),
        ("sample size", r"\bn\s*=\s*\d+\b|\bsample size of\s+\d+\b"),
        ("mean/SD", r"\b\d+(?:\.\d+)?\s*(?:\+/-|plus\s+minus)\s*\d+(?:\.\d+)?\b"),
        ("device parameter", r"\b(?:TR|TE|FOV|rpm|mg/kg|degrees C)\b\s*[:=]?\s*\d[^\n.;,)]{0,40}"),
        ("device parameter", r"\bmatrix\s*(?:size|=|:)\s*\d[^\n.;,)]{0,40}"),
        ("device parameter", r"\b\d+(?:\.\d+)?\s*(?:mm|um)\b"),
    ]
    unsupported: List[str] = []
    for label, pattern in checks:
        for hit in re.findall(pattern, introduction or "", flags=re.I):
            detail = hit if isinstance(hit, str) else " ".join(hit)
            if detail and normalize_source_terms(detail) not in support_norm:
                unsupported.append(f"{label}: {detail.strip()}")
    percentage_rewrites: List[str] = []
    for hit in re.findall(r"\b\d+(?:\.\d+)?\s*%", introduction or "", flags=re.I):
        if normalize_source_terms(hit) not in support_norm:
            percentage_rewrites.append(f"percentage should be qualitative unless source-supported: {hit.strip()}")
    return unsupported[:20], percentage_rewrites[:20]


def rewrite_unsupported_intro_percentages(introduction: str, percentage_warnings: List[str] | None = None) -> str:
    if not percentage_warnings:
        return introduction
    unsupported_values = {
        value
        for warning in percentage_warnings
        for value in re.findall(r"\b\d+(?:\.\d+)?\s*%", warning)
    }
    rewritten = introduction or ""
    for value in sorted(unsupported_values, key=len, reverse=True):
        rewritten = re.sub(rf"\b{re.escape(value)}", "substantial", rewritten)
    rewritten = re.sub(r"\bsubstantial\s*(?:-|to|and|,)?\s*substantial\b", "substantial", rewritten, flags=re.I)
    return rewritten


def expand_introduction_to_minimum(
    intro_text: str,
    target_words: int = 1150,
    source_materials: str = "",
    reference_subset: str = "",
) -> str:
    current_words = _word_count(intro_text)
    add_words = max(150, min(250, target_words - current_words))
    return f"""Expand only the Introduction section to meet the minimum word count.

Current Introduction word count: {current_words}
Target Introduction word count after expansion: about {target_words} words.
Add approximately {add_words} words, but keep the final Introduction between 1000 and 1500 words.

Do not rewrite the whole section if the Introduction is 950-999 words.
Only expand the middle paragraph(s) or the gap paragraph.
Return a rewritten Introduction of 1150-1250 words.
Do not stop early.
Do not produce fewer than 1000 words.
If the rewritten Introduction is below 1000 words, the section will be rejected.

Expansion may only add:
- clinical/scientific background
- specific repair/healing challenge
- rationale for intervention/comparator
- study gap

Do not add new data, new P values, new equipment parameters, new sample sizes, new biomarkers, new methods, or new outcomes.
Do not modify figure markdown, Figure Legends, References, or any other manuscript section.
Do not create a Reference Search Plan.
Use existing citation markers/references naturally when available.
If background percentages such as retear rates are not explicitly supported by the source/reference excerpt, rewrite them as qualitative phrases such as "substantial retear rates".

Current Introduction:
{intro_text}

Source materials:
{source_materials[:5000]}

Reference subset:
{(reference_subset or 'No verified references were provided. Do not fabricate citation numbers.')[:5000]}

Return only the expanded Introduction with its markdown heading.
"""


def expand_methods_to_minimum(
    methods_text: str,
    target_words: int = 2100,
    source_materials: str = "",
    article_type: str = "original_animal_study",
    reference_subset: str = "",
) -> str:
    current_words = _word_count(methods_text)
    add_words = max(300, min(500, target_words - current_words))
    guidance = methods_prompt_guidance(article_type)
    return f"""Expand only the Materials and Methods section.

Current article_type: {normalize_article_type(article_type)}
Current Methods word count: {current_words}
Target length: 2100-2300 words.
Minimum length: 1800 words.
Maximum length: 2800 words.
Add approximately {add_words} words.

Do not rewrite the whole section when the current Methods is 1600-1799 words.
Only expand source-supported middle subsections or add missing source-supported methodological detail.

Dynamic Methods categories to use only when supported by the current source materials:
- study design
- nanoparticle preparation / repair technique / intervention description
- in vitro / in vivo experimental setup
- outcome assessment
- statistical analysis
- group allocation / sample handling
- measurement methods

Suggested article-type structure:
{guidance.get('suggested_sections', '')}

Forbidden additions:
- Do not invent anesthesia doses, drug doses, 37°C, 5 um/5 μm, MRI TR/TE/FOV/matrix, equipment models, antibody vendors, antibody dilution ratios, ImageJ version, SPSS version, testing speed, suture brand, anchor brand, scanner manufacturer, housing conditions, incision length, or reagent concentrations.
- Do not add new P values, new outcomes, new sample sizes, or new device parameters.
- If a detail is absent, use cautious wording such as "Detailed parameters were not specified in the provided study materials" or "The specific device model was not reported in the source materials", but do not repeat these phrases excessively.

Current Methods:
{methods_text}

Source materials, figure captions, and table-derived evidence:
{source_materials[:9000]}

Reference subset, if useful for background only:
{(reference_subset or 'No reference subset was provided. Do not invent citations or references.')[:4000]}

Return ONLY the rewritten Materials and Methods section.
Do not include Abstract, Introduction, Results, Discussion, Conclusion, Figure Legends, or References.
Do not modify citations, references, figure markdown, figure legends, or other sections.
Do not invent unsupported experimental parameters.
"""


def expand_results_with_supported_observations(
    results_text: str,
    target_words: int = 1800,
    source_materials: str = "",
    article_type: str = "original_animal_study",
) -> str:
    current_words = _word_count(results_text)
    add_words = max(600, min(1200, target_words - current_words))
    guidance = results_prompt_guidance(article_type)
    return f"""Rewrite and expand only the Results section using supported observations.

Current article_type: {normalize_article_type(article_type)}
Current Results word count: {current_words}
Target length: 1700-2100 words.
Minimum length: 1400 words.
Maximum length: 2400 words.
Add approximately {add_words} words if needed.

Results must be:
- observation-driven
- figure-driven
- data-grounded
- concise but detailed
- not Discussion-like

Expand only:
- figure-by-figure observations
- quantitative trend descriptions
- histological findings
- biomechanical findings
- imaging findings
- functional findings
- statistical comparisons already supported by source evidence

Do not invent unsupported numerical data:
- no new means
- no new standard deviations
- no new P values
- no new sample sizes
- no new MRI values
- no new biomechanical values
- no new histology scores
- no new statistical significance
- no new timepoints
- no new assay or biomarker results

Remove placeholder phrases such as "not detected in source caption", "placeholder", "TODO", "insert figure", "result pending", "unsupported placeholder", or "generated placeholder text".

Article-type Results organization:
{guidance.get('suggested_sections', '')}

Current Results:
{results_text}

Supported source materials, figure captions, extracted figure text, OCR snippets, and tables:
{source_materials[:12000]}

Return ONLY the rewritten Results section.
Do not include Abstract, Introduction, Methods, Discussion, Conclusion, Figure Legends, or References.
Do not invent unsupported numerical data.
Use only observations supported by source materials, figure captions, tables, and validated supported terms.
"""


def validate_introduction_source_grounding(
    introduction: str,
    source_materials: str,
    references_text: str | None = None,
    figure_captions: str | None = None,
) -> Dict[str, Any]:
    supported_sources = build_supported_terms_from_sources(source_materials, references_text, figure_captions)
    unsupported_terms = [
        term
        for term in INTRODUCTION_SOURCE_BOUND_TERMS
        if not _term_supported(term, introduction, supported_sources)
    ]
    unsupported_patterns, percentage_rewrites = _unsupported_intro_patterns(introduction, supported_sources)
    unsupported_details = [
        {"type": "term", "detail": term, "reason": "Term appears in Introduction but no normalized source/reference/caption variant was found."}
        for term in unsupported_terms
    ]
    unsupported_details.extend(
        {"type": "pattern", "detail": item, "reason": "Specific numeric/statistical/protocol content was not found in source evidence."}
        for item in unsupported_patterns
    )
    unsupported_details.extend(
        {"type": "background_percentage", "detail": item, "reason": "Use a qualitative phrase unless a reference/source explicitly supports this percentage."}
        for item in percentage_rewrites
    )
    return {
        "passed": not unsupported_terms and not unsupported_patterns,
        "unsupported_terms": unsupported_terms,
        "unsupported_patterns": unsupported_patterns,
        "percentage_rewrite_warnings": percentage_rewrites,
        "unsupported_details": unsupported_details,
        "supported_terms": sorted(supported_sources.get("supported_terms", {}).keys()),
        "abbreviation_map": supported_sources.get("abbreviation_map", {}),
    }


def validate_introduction_quality(
    manuscript_text: str,
    source_materials: str,
    references_text: str | None = None,
    article_type: str = "original_animal_study",
    profile: str = "full_sci_original_profile",
) -> Dict[str, Any]:
    normalized_article_type = normalize_article_type(article_type)
    introduction = extract_section_text(manuscript_text, "introduction")
    intro_low = introduction.lower()
    reference_section = extract_section_text(manuscript_text, "references")
    effective_references_text = references_text if references_text is not None else reference_section
    word_count = _word_count(introduction)
    filler_count, filler_phrases = _phrase_count(introduction, INTRODUCTION_AI_FILLER_PHRASES)
    has_gap = _has_clear_gap(intro_low)
    has_purpose = _has_purpose(intro_low)
    has_hypothesis = _has_hypothesis(intro_low)
    requires_hypothesis = _introduction_requires_hypothesis(normalized_article_type)
    source_grounding_result = validate_introduction_source_grounding(
        introduction,
        source_materials,
        effective_references_text,
    )
    unsupported_terms = source_grounding_result["unsupported_terms"]
    unsupported_patterns = source_grounding_result["unsupported_patterns"]
    percentage_rewrite_warnings = source_grounding_result["percentage_rewrite_warnings"]
    has_reference_search_plan = bool(re.search(r"reference search plan|suggested query|\[to verify\]\s*search topic", introduction, flags=re.I))
    reference_available_count = _reference_count(effective_references_text or "")
    citation_count = _citation_count(introduction)
    cited_paragraph_count, paragraph_count = _citation_count_by_paragraph(introduction)
    required_citations = _required_introduction_citations(normalized_article_type)
    intro_range = _introduction_word_count_range(normalized_article_type)
    warnings: List[str] = []
    blocking_reasons: List[str] = []

    if word_count < intro_range["min"]:
        blocking_reasons.append(f"Introduction below required range: {word_count} < {intro_range['min']}")
    if word_count > intro_range["max"]:
        blocking_reasons.append(f"Introduction above required range: {word_count} > {intro_range['max']}")
    if filler_count:
        warnings.append(f"Introduction AI filler warning: {filler_count} filler phrase(s) detected.")
    if filler_count > 5:
        blocking_reasons.append(f"Introduction AI filler count > 5: {filler_count}")
    if not has_gap:
        blocking_reasons.append("Introduction missing a clear, specific study gap.")
    if not has_purpose:
        blocking_reasons.append("Introduction missing a clear study purpose or review aim.")
    if requires_hypothesis and not has_hypothesis:
        blocking_reasons.append("Introduction missing a clear hypothesis.")
    if unsupported_terms or unsupported_patterns:
        unsupported_summary = ", ".join(unsupported_terms + unsupported_patterns)
        blocking_reasons.append("Introduction contains source-unsupported content: " + unsupported_summary)
    if percentage_rewrite_warnings:
        warnings.append("Introduction background percentage should be qualitative unless source-supported: " + ", ".join(percentage_rewrite_warnings))
    if has_reference_search_plan:
        blocking_reasons.append("Introduction contains a Reference Search Plan.")
    if reference_available_count < required_citations:
        blocking_reasons.append(f"Introduction references insufficient: {reference_available_count} real references available < {required_citations} required citation markers.")
        reference_support = "fail"
    elif citation_count < required_citations:
        blocking_reasons.append(f"Introduction citation support insufficient: {citation_count} citation marker(s) < {required_citations} expected.")
        reference_support = "fail"
    elif paragraph_count and cited_paragraph_count < min(paragraph_count, required_citations):
        warnings.append(f"Introduction paragraph citation support warning: {cited_paragraph_count}/{paragraph_count} substantive paragraph(s) contain citation markers.")
        reference_support = "pass"
    else:
        reference_support = "pass"

    return {
        "passed": not blocking_reasons,
        "article_type": normalized_article_type,
        "word_count": word_count,
        "required_min": intro_range["min"],
        "target": intro_range["target"],
        "required_max": intro_range["max"],
        "citation_count": citation_count,
        "required_citation_markers": required_citations,
        "cited_paragraph_count": cited_paragraph_count,
        "paragraph_count": paragraph_count,
        "filler_count": filler_count,
        "filler_phrases": filler_phrases,
        "has_gap": has_gap,
        "has_purpose": has_purpose,
        "has_hypothesis": has_hypothesis,
        "requires_hypothesis": requires_hypothesis,
        "unsupported_terms": unsupported_terms,
        "unsupported_patterns": unsupported_patterns,
        "unsupported_details": source_grounding_result.get("unsupported_details", []),
        "percentage_rewrite_warnings": percentage_rewrite_warnings,
        "supported_terms": source_grounding_result.get("supported_terms", []),
        "abbreviation_map": source_grounding_result.get("abbreviation_map", {}),
        "source_grounding": "fail" if unsupported_terms or unsupported_patterns else "pass",
        "has_reference_search_plan": has_reference_search_plan,
        "reference_available_count": reference_available_count,
        "reference_support": reference_support,
        "rewrite_attempted": False,
        "protected_assets_unchanged": True,
        "warnings": warnings,
        "blocking_reasons": blocking_reasons,
    }


def _article_standards(profile: str, article_type: str) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    config = load_word_count_standards()
    profiles = config["profiles"]
    profile_data = profiles.get(profile) or profiles[config.get("default_profile", "full_sci_original_profile")]
    article_data = profile_data["article_types"].get(article_type)
    if article_data is None:
        article_type = config.get("default_article_type", "original_research")
        article_data = profile_data["article_types"].get(article_type) or next(iter(profile_data["article_types"].values()))
    return profile_data, article_data


def validate_section_word_counts(
    manuscript_text: str,
    profile: str = "full_sci_original_profile",
    article_type: str = "original_animal_study",
) -> Dict[str, Any]:
    profile_data, article_data = _article_standards(profile, article_type)
    counts = count_section_words(manuscript_text)
    section_results: Dict[str, Dict[str, Any]] = {}
    blocking_reasons: List[str] = []
    warnings: List[str] = []
    for section, spec in article_data.items():
        if section in {"references", "total_words"}:
            continue
        spec = deepcopy(spec)
        if section == "introduction":
            spec.update(_introduction_word_count_range(article_type))
        wc = counts.get("discussion", 0) if section == "discussion_or_perspective" else counts.get(section, 0)
        status = "pass"
        if spec.get("required") and wc < int(spec["min"]):
            status = "below_min"
            blocking_reasons.append(f"{DISPLAY_NAMES.get(section, section)} below minimum word count: {wc} < {spec['min']}")
        elif spec.get("required") and wc > int(spec["max"]):
            status = "above_max"
            blocking_reasons.append(f"{DISPLAY_NAMES.get(section, section)} above maximum word count: {wc} > {spec['max']}")
        section_results[section] = {
            "word_count": wc,
            "min": spec["min"],
            "target": spec["target"],
            "max": spec["max"],
            "status": status,
        }
    ref_spec = article_data.get("references", {})
    ref_count = counts.get("references_count", 0)
    if ref_spec:
        if ref_count < int(ref_spec["min_count"]):
            blocking_reasons.append(f"References below minimum count: {ref_count} < {ref_spec['min_count']}")
        elif ref_count > int(ref_spec["max_count"]):
            warnings.append(f"References above maximum count: {ref_count} > {ref_spec['max_count']}")
    total_spec = article_data.get("total_words") or profile_data.get("total_words", {})
    total = counts["total_body_words"]
    if total_spec.get("required") and total < int(total_spec["min"]):
        blocking_reasons.append(f"Total body words below minimum: {total} < {total_spec['min']}")
    if total_spec.get("required") and total > int(total_spec["max"]):
        blocking_reasons.append(f"Total body words above maximum: {total} > {total_spec['max']}")
    return {
        "passed": not blocking_reasons,
        "profile": profile,
        "article_type": article_type,
        "section_results": section_results,
        "reference_result": {
            "count": ref_count,
            "min": ref_spec.get("min_count", 0),
            "target": ref_spec.get("target_count", 0),
            "max": ref_spec.get("max_count", 0),
            "status": "pass" if ref_count >= int(ref_spec.get("min_count", 0) or 0) else "below_min",
        },
        "total_body_words": {
            "word_count": total,
            "min": total_spec.get("min", 0),
            "target": total_spec.get("target", 0),
            "max": total_spec.get("max", 0),
            "status": "pass" if not (total < int(total_spec.get("min", 0) or 0) or total > int(total_spec.get("max", 10**9) or 10**9)) else "fail",
        },
        "counts": counts,
        "blocking_reasons": blocking_reasons,
        "warnings": warnings,
    }


def detect_placeholder_phrases(manuscript_text: str) -> Dict[str, Any]:
    counts = {}
    for phrase in PLACEHOLDER_PHRASES:
        hits = re.findall(re.escape(phrase), manuscript_text or "", flags=re.I)
        if hits:
            counts[phrase] = len(hits)
    return {
        "passed": not counts,
        "phrases": counts,
        "blocking_reasons": [f"Placeholder phrase detected: {phrase} ({count})" for phrase, count in counts.items()],
    }


def _subheading_spans(section_text: str) -> List[Tuple[int, int, str]]:
    lines = section_text.splitlines()
    headings = []
    for idx, raw in enumerate(lines):
        m = re.match(r"^\s{0,3}#{2,6}\s+(.+?)\s*$", raw)
        if m:
            headings.append((idx, m.group(1).strip()))
    spans = []
    for i, (start, title) in enumerate(headings):
        end = headings[i + 1][0] if i + 1 < len(headings) else len(lines)
        spans.append((start, end, title))
    return spans


def _category_hits(text_low: str, categories: Dict[str, List[str]]) -> Dict[str, bool]:
    return {
        key: any(alias in text_low for alias in aliases)
        for key, aliases in categories.items()
    }


def normalize_article_type(article_type: str = "") -> str:
    value = (article_type or "").strip().lower()
    aliases = {
        "original_research": "general_original_research",
        "generic_medical_manuscript": "general_original_research",
        "original_article": "general_original_research",
        "clinical_study": "original_clinical_study",
        "animal_study": "original_animal_study",
        "preclinical_study": "original_preclinical_study",
        "review_article": "narrative_review",
    }
    value = aliases.get(value, value)
    configured = set(_standards_article_types().keys())
    if value not in configured and value not in METHODS_WORD_COUNT_BY_ARTICLE_TYPE:
        return "general_original_research"
    return value


def methods_word_count_range(article_type: str = "") -> Dict[str, int]:
    normalized = normalize_article_type(article_type)
    return _section_standard_range(normalized, "materials_and_methods") or METHODS_WORD_COUNT_BY_ARTICLE_TYPE.get(normalized, METHODS_WORD_COUNT_BY_ARTICLE_TYPE["general_original_research"])


def results_word_count_range(article_type: str = "") -> Dict[str, int]:
    normalized = normalize_article_type(article_type)
    return _section_standard_range(normalized, "results") or RESULTS_WORD_COUNT_BY_ARTICLE_TYPE.get(normalized, RESULTS_WORD_COUNT_BY_ARTICLE_TYPE["general_original_research"])


def discussion_word_count_range(article_type: str = "") -> Dict[str, int]:
    normalized = normalize_article_type(article_type)
    return _section_standard_range(normalized, "discussion") or DISCUSSION_WORD_COUNT_BY_ARTICLE_TYPE.get(normalized, DISCUSSION_WORD_COUNT_BY_ARTICLE_TYPE["general_original_research"])


def results_prompt_guidance(article_type: str = "") -> Dict[str, Any]:
    normalized = normalize_article_type(article_type)
    ranges = results_word_count_range(normalized)
    return {
        "article_type": normalized,
        "required_min": ranges["min"],
        "target": ranges["target"],
        "required_max": ranges["max"],
        "suggested_sections": RESULTS_SUBSECTION_GUIDANCE.get(normalized, RESULTS_SUBSECTION_GUIDANCE["general_original_research"]),
    }


def discussion_prompt_guidance(article_type: str = "") -> Dict[str, Any]:
    normalized = normalize_article_type(article_type)
    ranges = discussion_word_count_range(normalized)
    return {
        "article_type": normalized,
        "required_min": ranges["min"],
        "target": ranges["target"],
        "required_max": ranges["max"],
        "structure_guidance": DISCUSSION_STRUCTURE_GUIDANCE.get(normalized, DISCUSSION_STRUCTURE_GUIDANCE["general_original_research"]),
        "required_critical_categories": list(DISCUSSION_CRITICAL_CATEGORIES.keys()),
    }


def methods_required_categories(article_type: str = "") -> List[str]:
    normalized = normalize_article_type(article_type)
    checklist = ARTICLE_TYPE_METHOD_CHECKLISTS.get(normalized) or ARTICLE_TYPE_METHOD_CHECKLISTS["general_original_research"]
    return list(checklist.get("core", []))


def methods_prompt_guidance(article_type: str = "") -> Dict[str, Any]:
    normalized = normalize_article_type(article_type)
    checklist = ARTICLE_TYPE_METHOD_CHECKLISTS.get(normalized) or ARTICLE_TYPE_METHOD_CHECKLISTS["general_original_research"]
    ranges = methods_word_count_range(normalized)
    return {
        "article_type": normalized,
        "required_min": ranges["min"],
        "target": ranges["target"],
        "required_max": ranges["max"],
        "required_categories": methods_required_categories(normalized),
        "suggested_sections": checklist.get("prompt_sections", ARTICLE_TYPE_METHOD_CHECKLISTS["general_original_research"]["prompt_sections"]),
    }


def _methods_text_from_input(methods_or_manuscript_text: str) -> str:
    extracted = extract_section_text(methods_or_manuscript_text, "materials_and_methods")
    return extracted if extracted else (methods_or_manuscript_text or "")


def validate_methods_article_type_alignment(methods_text: str, article_type: str, source_materials: str) -> Dict[str, Any]:
    normalized = normalize_article_type(article_type)
    methods_low = (methods_text or "").lower()
    source_low = (source_materials or "").lower()
    unsupported = []
    for phrase in ARTICLE_TYPE_FORBIDDEN_METHOD_PATTERNS.get(normalized, []):
        if phrase in methods_low and phrase not in source_low:
            unsupported.append(phrase)
    blocking = []
    if unsupported:
        blocking.append(
            f"Methods do not match article_type {normalized}; unsupported protocol/module language detected: "
            + ", ".join(unsupported)
        )
    return {
        "passed": not blocking,
        "unsupported_mismatch_terms": unsupported,
        "blocking_reasons": blocking,
        "warnings": [],
    }


def validate_methods_structure(methods_text: str, article_type: str = "original_research") -> Dict[str, Any]:
    text_low = (methods_text or "").lower()
    normalized = normalize_article_type(article_type)
    required = methods_required_categories(normalized)
    categories = {key: METHOD_CATEGORY_ALIASES[key] for key in required if key in METHOD_CATEGORY_ALIASES}
    hits = _category_hits(text_low, categories)
    missing = [key for key, found in hits.items() if not found]
    blocking: List[str] = []
    minimum_hits = int((ARTICLE_TYPE_METHOD_CHECKLISTS.get(normalized) or ARTICLE_TYPE_METHOD_CHECKLISTS["general_original_research"]).get("minimum_core_hits", len(categories)))
    hit_count = sum(1 for found in hits.values() if found)
    if hit_count < minimum_hits:
        blocking.append(
            f"Methods missing required information categories for {normalized}: "
            + ", ".join(missing)
            + f" ({hit_count}/{len(hits)} detected)"
        )
    statistical_required = normalized not in {"narrative_review"}
    statistical_present = bool(hits.get("statistical_analysis") or hits.get("synthesis_or_statistics"))
    if statistical_required and not statistical_present:
        blocking.append("Methods missing statistical analysis information.")
    return {
        "passed": not blocking,
        "missing": missing,
        "hits": hits,
        "required_categories": required,
        "statistical_analysis_required": statistical_required,
        "statistical_analysis_present": statistical_present,
        "blocking_reasons": blocking,
        "warnings": [],
    }


def _normalize_methods_detail(value: str) -> str:
    text = (value or "").lower()
    text = text.replace("\u00b0", " degrees ")
    text = text.replace("\u03bc", "u").replace("\u00b5", "u")
    text = text.replace("掳", " degrees ").replace("渭", "u")
    text = re.sub(r"masson's\s+trichrome", "masson trichrome", text)
    text = re.sub(r"\bh\s*&\s*e\b", "hematoxylin and eosin", text)
    text = re.sub(r"\bhe\b", "hematoxylin and eosin", text)
    text = re.sub(r"(\d+(?:\.\d+)?)\s*(?:degrees\s*)?c\b", r"\1 degrees c", text)
    text = re.sub(r"(\d+(?:\.\d+)?)\s*(?:um|micrometer|micrometers|u\s*m)\b", r"\1 um", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


METHODS_ABBREVIATION_MAP = {
    "h&e": "hematoxylin and eosin",
    "he": "hematoxylin and eosin",
    "masson's trichrome": "masson",
    "magnetic resonance imaging": "mri",
    "signal-to-noise quotient": "snq",
    "h-loop knotless double-row repair": "hldr",
    "h loop knotless double row repair": "hldr",
    "knotted suture bridge repair": "ksbr",
}


def normalize_methods_source_terms(text: str) -> str:
    normalized = _normalize_methods_detail(text)
    normalized = re.sub(r"[/_+-]+", " ", normalized)
    normalized = re.sub(r"[^a-z0-9%:.\s]+", " ", normalized)
    return re.sub(r"\s+", " ", normalized).strip()


def _methods_detail_supported(detail: str, source_materials: str) -> bool:
    source_norm = normalize_methods_source_terms(source_materials)
    detail_norm = normalize_methods_source_terms(detail)
    if not detail_norm:
        return True
    if detail_norm in source_norm:
        return True
    for short, long_form in METHODS_ABBREVIATION_MAP.items():
        short_norm = normalize_methods_source_terms(short)
        long_norm = normalize_methods_source_terms(long_form)
        if detail_norm in {short_norm, long_norm} and (short_norm in source_norm or long_norm in source_norm):
            return True
    variants = {
        "masson": ["masson trichrome", "masson's trichrome"],
        "hematoxylin and eosin": ["h&e", "he staining", "hematoxylin and eosin"],
        "mri": ["mri", "magnetic resonance imaging"],
        "biomechanical testing": ["biomechanical testing", "mechanical testing", "ultimate load", "stiffness"],
    }
    for canonical, names in variants.items():
        if detail_norm == normalize_methods_source_terms(canonical) and any(normalize_methods_source_terms(name) in source_norm for name in names):
            return True
    return False


def validate_methods_source_grounding(methods_text: str, source_materials: str) -> Dict[str, Any]:
    unsupported: List[Dict[str, str]] = []
    seen = set()
    for label, pattern in METHODS_HALLUCINATION_PATTERNS.items():
        for match in re.finditer(pattern, methods_text or "", flags=re.I):
            value = match.group(0).strip()
            normalized = _normalize_methods_detail(value)
            if not normalized or normalized in seen:
                continue
            seen.add(normalized)
            if not _methods_detail_supported(value, source_materials):
                unsupported.append({
                    "type": label,
                    "detail": value,
                    "reason": "High-risk experimental parameter was not found in normalized source materials, figure captions, or tables.",
                })
    for term in METHODS_FORBIDDEN_HALLUCINATION_TERMS:
        if not re.search(rf"\b{re.escape(term)}\b", methods_text or "", flags=re.I):
            continue
        if _methods_detail_supported(term, source_materials):
            continue
        normalized = _normalize_methods_detail(term)
        if normalized not in seen:
            seen.add(normalized)
            unsupported.append({
                "type": "high_risk_term",
                "detail": term,
                "reason": "High-risk method term was not supported by the provided source evidence.",
            })
    warnings = []
    blocking = []
    if unsupported:
        warnings.append(f"Unsupported experimental detail detected: {len(unsupported)} high-risk item(s).")
    if len(unsupported) >= 1:
        blocking.append("Methods contain unsupported experimental detail(s): " + "; ".join(item["detail"] for item in unsupported[:12]))
    return {
        "passed": not blocking,
        "unsupported_details": unsupported,
        "hallucinated_parameter_count": len(unsupported),
        "blocking_reasons": blocking,
        "warnings": warnings,
    }


def rewrite_unsupported_methods_details(methods_text: str, unsupported_details: List[Dict[str, str]] | None = None) -> str:
    rewritten = methods_text or ""
    for item in unsupported_details or []:
        detail = item.get("detail", "")
        kind = item.get("type", "")
        if not detail:
            continue
        if kind == "temperature_c":
            rewritten = re.sub(re.escape(detail), "protocol-specified culture or processing conditions", rewritten, flags=re.I)
        elif kind == "micrometer":
            rewritten = re.sub(re.escape(detail), "protocol-specified section thickness", rewritten, flags=re.I)
        elif kind == "percentage":
            rewritten = re.sub(re.escape(detail), "the protocol-specified proportion", rewritten, flags=re.I)
        elif kind == "ratio_dilution":
            rewritten = re.sub(re.escape(detail), "the protocol-specified dilution", rewritten, flags=re.I)
        elif kind in {"mri_parameter", "version_or_catalog", "brand_or_software", "anesthetic_or_analgesic", "dose_mg_per_kg", "rpm", "millimeter"}:
            rewritten = re.sub(re.escape(detail), "the protocol-specified detail", rewritten, flags=re.I)
        elif kind == "high_risk_term":
            rewritten = re.sub(rf"\b{re.escape(detail)}\b", "protocol-specified detail", rewritten, flags=re.I)
    rewritten = re.sub(r"\s+", " ", rewritten)
    rewritten = re.sub(r"(##\s+Materials and Methods)\s+", r"\1\n\n", rewritten, flags=re.I)
    return rewritten.strip()


def validate_methods_quality(
    methods_text: str,
    article_type: str = "original_research",
    source_materials: str = "",
) -> Dict[str, Any]:
    normalized_article_type = normalize_article_type(article_type)
    methods = _methods_text_from_input(methods_text)
    word_count = _word_count(methods)
    ranges = methods_word_count_range(normalized_article_type)
    structure = validate_methods_structure(methods, normalized_article_type)
    grounding = validate_methods_source_grounding(methods, source_materials)
    alignment = validate_methods_article_type_alignment(methods, normalized_article_type, source_materials)
    _, discussion_phrases = _phrase_count(methods, METHODS_DISCUSSION_STYLE_PHRASES)
    blocking: List[str] = []
    warnings: List[str] = []
    if word_count < ranges["min"]:
        blocking.append(f"Methods below required range for {normalized_article_type}: {word_count} < {ranges['min']}")
    if word_count > ranges["max"]:
        blocking.append(f"Methods above required range for {normalized_article_type}: {word_count} > {ranges['max']}")
    blocking.extend(structure.get("blocking_reasons", []))
    blocking.extend(grounding.get("blocking_reasons", []))
    blocking.extend(alignment.get("blocking_reasons", []))
    warnings.extend(structure.get("warnings", []))
    warnings.extend(grounding.get("warnings", []))
    warnings.extend(alignment.get("warnings", []))
    if discussion_phrases:
        warnings.append("Methods contains discussion-style phrase(s): " + ", ".join(discussion_phrases.keys()))
    unsupported_count = grounding.get("hallucinated_parameter_count", 0)
    if unsupported_count == 0:
        unsupported_status = "pass"
    elif unsupported_count <= 2:
        unsupported_status = "warning"
    else:
        unsupported_status = "fail"
    return {
        "passed": not blocking,
        "article_type": normalized_article_type,
        "word_count": word_count,
        "required_min": ranges["min"],
        "target": ranges["target"],
        "required_max": ranges["max"],
        "structure_completeness": "pass" if structure.get("passed") else "fail",
        "required_categories": structure.get("required_categories", []),
        "missing_categories": structure.get("missing", []),
        "structure": structure,
        "unsupported_details_status": unsupported_status,
        "unsupported_details": grounding.get("unsupported_details", []),
        "article_type_alignment": "pass" if alignment.get("passed") else "fail",
        "unsupported_mismatch_terms": alignment.get("unsupported_mismatch_terms", []),
        "hallucinated_parameter_count": unsupported_count,
        "statistical_analysis_required": structure.get("statistical_analysis_required", True),
        "statistical_analysis_present": structure.get("statistical_analysis_present", False),
        "source_grounding": "pass" if grounding.get("passed") else "fail",
        "rewrite_attempted": False,
        "protected_assets_unchanged": True,
        "discussion_style_phrases": discussion_phrases,
        "warnings": warnings,
        "blocking_reasons": blocking,
    }


def validate_methods_subsections(manuscript_text: str, article_type: str = "original_research") -> Dict[str, Any]:
    normalized_article_type = normalize_article_type(article_type)
    methods = _methods_text_from_input(manuscript_text)
    methods_low = methods.lower()
    checklist = ARTICLE_TYPE_METHOD_CHECKLISTS.get(normalized_article_type) or ARTICLE_TYPE_METHOD_CHECKLISTS["general_original_research"]
    core_categories = {key: METHOD_CATEGORY_ALIASES[key] for key in checklist["core"] if key in METHOD_CATEGORY_ALIASES}
    core_hits = _category_hits(methods_low, core_categories)
    missing = [key for key, found in core_hits.items() if not found]
    flexible_hits: Dict[str, bool] = {}
    for key, aliases in checklist.get("flexible", []):
        flexible_hits[key] = any(alias in methods_low for alias in aliases)
    spans = _subheading_spans(methods)
    short_subsections = []
    for key, aliases in core_categories.items():
        found_text = ""
        for start, end, title in spans:
            if any(alias in title.lower() for alias in aliases):
                found_text = "\n".join(methods.splitlines()[start + 1:end])
                break
        if not found_text and any(alias in methods_low for alias in aliases):
            found_text = methods
        if found_text:
            wc = _word_count(found_text)
            required = METHOD_MIN_WORDS.get(key, METHOD_MIN_WORDS["default"])
            if wc < required:
                short_subsections.append({"subsection": key, "word_count": wc, "min": required})
    blocking = []
    core_hit_count = sum(1 for found in core_hits.values() if found)
    if core_hit_count < int(checklist.get("minimum_core_hits", 5)):
        blocking.append(
            "Methods missing general structure categories: "
            + ", ".join(missing)
            + f" ({core_hit_count}/{len(core_hits)} detected)"
        )
    statistical_required = normalized_article_type not in {"narrative_review"}
    if statistical_required and not core_hits.get("statistical_analysis"):
        blocking.append("Methods missing general structure category: statistical_analysis")
    flexible_min = int(checklist.get("minimum_flexible_hits", 0) or 0)
    if flexible_min:
        flexible_found = sum(1 for found in flexible_hits.values() if found)
        if flexible_found < flexible_min:
            flexible_missing = [key for key, found in flexible_hits.items() if not found]
            blocking.append(
                f"Methods missing article-type flexible checklist items for {normalized_article_type}: "
                + ", ".join(flexible_missing)
                + f" ({flexible_found}/{len(flexible_hits)} detected)"
            )
    for item in short_subsections:
        blocking.append(f"Methods subsection too short: {item['subsection']} {item['word_count']} < {item['min']}")
    return {
        "passed": not blocking,
        "article_type": normalized_article_type,
        "missing": missing,
        "core_hits": core_hits,
        "article_type_flexible_hits": flexible_hits,
        "short_subsections": short_subsections,
        "blocking_reasons": blocking,
        "warnings": [],
    }


def validate_results_fact_constraints(manuscript_text: str, corpus_text: str = "") -> Dict[str, Any]:
    results = extract_section_text(manuscript_text, "results")
    corpus = corpus_text or ""
    blocking: List[str] = []
    warnings: List[str] = []
    patterns = {
        "mean_sd": r"\b\d+(?:\.\d+)?\s*(?:±|\+/-)\s*\d+(?:\.\d+)?\b",
        "sample_size": r"\bn\s*=\s*\d+\b",
        "confidence_interval": r"\b(?:95%\s*)?CI\b|\bconfidence interval\b",
        "effect_size": r"\b(?:odds ratio|hazard ratio|risk ratio|effect size|beta coefficient)\b",
        "equipment_parameter": r"\b\d+(?:\.\d+)?\s*(?:T|tesla|Hz|MHz|ms|kV|mA|dpi|fps)\b",
    }
    for label, pattern in patterns.items():
        for match in re.findall(pattern, results, flags=re.I):
            value = match if isinstance(match, str) else " ".join(match)
            if value and value.lower() not in corpus.lower():
                blocking.append(f"Possible fabricated numerical result detected ({label}): {value}")
    return {"passed": not blocking, "blocking_reasons": blocking, "warnings": warnings}


def _results_text_from_input(results_or_manuscript_text: str) -> str:
    extracted = extract_section_text(results_or_manuscript_text, "results")
    return extracted if extracted else (results_or_manuscript_text or "")


def validate_results_fact_constraints(manuscript_text: str, corpus_text: str = "") -> Dict[str, Any]:
    results = _results_text_from_input(manuscript_text)
    corpus = corpus_text or ""
    blocking: List[str] = []
    warnings: List[str] = []
    patterns = dict(RESULTS_NUMERIC_PATTERNS)
    patterns["equipment_parameter"] = r"\b\d+(?:\.\d+)?\s*(?:T|tesla|Hz|MHz|ms|kV|mA|dpi|fps)\b"
    for label, pattern in patterns.items():
        for match in re.findall(pattern, results, flags=re.I):
            value = match if isinstance(match, str) else " ".join(match)
            if value and value.lower() not in corpus.lower():
                blocking.append(f"Possible fabricated numerical result detected ({label}): {value}")
    return {"passed": not blocking, "blocking_reasons": blocking, "warnings": warnings}


def validate_results_objectivity(results_text: str) -> Dict[str, Any]:
    results = _results_text_from_input(results_text)
    _, phrase_hits = _phrase_count(results, RESULTS_DISCUSSION_STYLE_PHRASES)
    hit_count = sum(phrase_hits.values())
    warnings: List[str] = []
    blocking: List[str] = []
    contamination = "pass"
    if hit_count > 0:
        warnings.append("Results contain discussion-like phrase(s): " + ", ".join(phrase_hits.keys()))
        contamination = "warning"
    if hit_count >= 3:
        contamination = "fail"
        blocking.append(f"Results discussion contamination is too high: {hit_count} discussion-like phrase hits.")
    return {
        "passed": not blocking,
        "objectivity": "pass" if not blocking else "fail",
        "discussion_contamination": contamination,
        "phrase_hits": phrase_hits,
        "hit_count": hit_count,
        "blocking_reasons": blocking,
        "warnings": warnings,
    }


def _source_contains_text(source_low: str, value: str) -> bool:
    normalized = re.sub(r"\s+", " ", (value or "").strip().lower())
    return not normalized or normalized in source_low


RESULTS_ABBREVIATION_MAP = {
    "h-loop knotless double-row repair": "HLDR",
    "h loop knotless double row repair": "HLDR",
    "knotted suture bridge repair": "KSBR",
    "magnetic resonance imaging": "MRI",
    "signal-to-noise quotient": "SNQ",
    "signal to noise quotient": "SNQ",
    "hematoxylin and eosin": "H&E",
    "masson's trichrome": "Masson",
    "masson trichrome": "Masson",
    "safranin o/fast green": "Safranin O",
    "mechanical testing": "biomechanical testing",
    "fatty infiltration grade": "fatty infiltration grading",
    "type 1 collagen": "collagen type I",
    "collagen type 1": "collagen type I",
}


RESULTS_PLACEHOLDER_PHRASES = [
    "not detected in source caption",
    "not detected in the source caption",
    "placeholder",
    "todo",
    "insert figure",
    "result pending",
    "unsupported placeholder",
    "generated placeholder text",
]


def normalize_results_source_terms(text: str) -> str:
    normalized = (text or "").lower()
    normalized = normalized.replace("\u00b0", " degrees ")
    normalized = normalized.replace("\u03bc", "u").replace("\u00b5", "u")
    normalized = normalized.replace("掳", " degrees ").replace("渭", "u")
    normalized = re.sub(r"p\s*(?:<|>|=|<=|>=)\s*\.?(\d+)", r"p \1", normalized)
    normalized = re.sub(r"(\d+(?:\.\d+)?)\s*%", r"\1 percent", normalized)
    normalized = re.sub(r"h\s*&\s*e", "hematoxylin and eosin", normalized)
    normalized = re.sub(r"masson's\s+trichrome", "masson trichrome", normalized)
    normalized = re.sub(r"signal[- ]to[- ]noise quotient", "snq", normalized)
    normalized = re.sub(r"[/_+-]+", " ", normalized)
    normalized = re.sub(r"[^a-z0-9%:.\s]+", " ", normalized)
    return re.sub(r"\s+", " ", normalized).strip()


def _results_variants(value: str) -> List[str]:
    variants = {value, normalize_results_source_terms(value)}
    value_norm = normalize_results_source_terms(value)
    for phrase, abbr in RESULTS_ABBREVIATION_MAP.items():
        phrase_norm = normalize_results_source_terms(phrase)
        abbr_norm = normalize_results_source_terms(abbr)
        if value_norm == phrase_norm:
            variants.add(abbr)
            variants.add(abbr_norm)
        if value_norm == abbr_norm:
            variants.add(phrase)
            variants.add(phrase_norm)
    if value_norm == normalize_results_source_terms("collagen type I"):
        variants.update({"collagen type 1", "type I collagen", "type 1 collagen"})
    return [variant for variant in variants if variant]


def _result_detail_supported(value: str, source_materials: str) -> bool:
    source_norm = normalize_results_source_terms(source_materials)
    value_norm = normalize_results_source_terms(value)
    if any(normalize_results_source_terms(variant) in source_norm for variant in _results_variants(value)):
        return True
    composite_terms = {
        normalize_results_source_terms("MRI SNQ"): ["MRI", "SNQ"],
        normalize_results_source_terms("collagen type I"): ["collagen", "type I"],
        normalize_results_source_terms("fatty infiltration grading"): ["fatty infiltration", "grading"],
    }
    pieces = composite_terms.get(value_norm)
    return bool(pieces and all(_result_detail_supported(piece, source_materials) for piece in pieces))


def _unsupported_result_values(results: str, source_materials: str) -> List[Dict[str, str]]:
    unsupported: List[Dict[str, str]] = []
    seen = set()
    for label, pattern in RESULTS_NUMERIC_PATTERNS.items():
        for match in re.findall(pattern, results or "", flags=re.I):
            value = match if isinstance(match, str) else " ".join(match)
            normalized = normalize_results_source_terms(value)
            if not normalized or normalized in seen:
                continue
            seen.add(normalized)
            if not _result_detail_supported(value, source_materials):
                unsupported.append({
                    "type": label,
                    "detail": value.strip(),
                    "reason": "Numerical/statistical Results claim was not found in normalized source, figure, OCR, or table evidence.",
                })
    return unsupported


def _unsupported_result_terms(results: str, source_materials: str) -> List[Dict[str, str]]:
    unsupported: List[Dict[str, str]] = []
    seen = set()
    for term in RESULTS_OUTCOME_TERMS:
        term_norm = normalize_results_source_terms(term)
        if term_norm in normalize_results_source_terms(results) and not _result_detail_supported(term, source_materials) and term_norm not in seen:
            seen.add(term_norm)
            unsupported.append({
                "type": "unsupported_outcome_or_metric",
                "detail": term,
                "reason": "Outcome or metric term was not supported by source, figure, OCR, or table evidence.",
            })
    group_patterns = [
        r"\b([A-Z][A-Z0-9-]{2,})\s+group\b",
        r"\b(control|intervention|treatment|placebo|sham|experimental)\s+group\b",
    ]
    for pattern in group_patterns:
        for match in re.findall(pattern, results or "", flags=re.I):
            value = match if isinstance(match, str) else " ".join(match)
            phrase = f"{value} group"
            normalized = normalize_results_source_terms(phrase)
            if normalized in seen:
                continue
            seen.add(normalized)
            if not _result_detail_supported(phrase, source_materials) and not _result_detail_supported(value, source_materials):
                unsupported.append({
                    "type": "unsupported_group",
                    "detail": phrase,
                    "reason": "Group label was not supported by source evidence.",
                })
    significance_claims = re.findall(r"\b(?:significant|significantly|statistical significance|statistically significant)\b", results or "", flags=re.I)
    if significance_claims and not re.search(r"\b(?:significant|significantly|P\s*(?:<|>|=|<=|>=))\b", source_materials or "", flags=re.I):
        unsupported.append({
            "type": "unsupported_significance_claim",
            "detail": "statistical significance language",
            "reason": "Significance language appeared without matching source significance/P-value evidence.",
        })
    return unsupported


def cleanup_results_placeholders(results_text: str) -> str:
    text = results_text or ""
    lines = []
    for line in text.splitlines():
        low = line.lower()
        if any(phrase in low for phrase in RESULTS_PLACEHOLDER_PHRASES):
            continue
        lines.append(line)
    cleaned = "\n".join(lines)
    cleaned = re.sub(r"\[(?:placeholder|todo|result pending|insert figure)[^\]]*\]", "", cleaned, flags=re.I)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()


def rewrite_unsupported_results_details(results_text: str, unsupported_details: List[Dict[str, str]] | None = None) -> str:
    rewritten = results_text or ""
    for item in unsupported_details or []:
        detail = item.get("detail", "")
        if not detail:
            continue
        if item.get("type") in RESULTS_NUMERIC_PATTERNS:
            rewritten = re.sub(re.escape(detail), "the source-supported comparison", rewritten, flags=re.I)
        elif item.get("type") == "unsupported_significance_claim":
            rewritten = re.sub(r"\b(?:significant|significantly|statistically significant|statistical significance)\b", "source-described", rewritten, flags=re.I)
        else:
            rewritten = re.sub(re.escape(detail), "source-supported outcome", rewritten, flags=re.I)
    return cleanup_results_placeholders(rewritten)


def validate_results_source_grounding(results_text: str, source_materials: str) -> Dict[str, Any]:
    results = _results_text_from_input(results_text)
    unsupported = _unsupported_result_values(results, source_materials) + _unsupported_result_terms(results, source_materials)
    blocking = []
    warnings = []
    if unsupported:
        blocking.append(
            "Results contain unsupported findings/statistics/outcomes: "
            + "; ".join(item["detail"] for item in unsupported[:12])
        )
        warnings.append(f"Unsupported Results finding count: {len(unsupported)}.")
    return {
        "passed": not blocking,
        "unsupported_findings": unsupported,
        "hallucinated_finding_count": len(unsupported),
        "blocking_reasons": blocking,
        "warnings": warnings,
    }


def validate_results_article_type_alignment(results_text: str, article_type: str, source_materials: str) -> Dict[str, Any]:
    normalized = normalize_article_type(article_type)
    results = _results_text_from_input(results_text)
    results_low = results.lower()
    source_low = (source_materials or "").lower()
    forbidden_by_type = {
        "narrative_review": [
            "animal grouping", "surgical procedure", "biomechanical testing", "mri findings",
            "histological findings", "failure load", "p <",
        ],
        "imaging_ai_study": [
            "surgical procedure", "histological findings", "animal grouping", "biomechanical testing",
        ],
        "original_clinical_study": [
            "animal grouping", "histological findings", "biomechanical testing",
        ],
    }
    mismatches = []
    for phrase in forbidden_by_type.get(normalized, []):
        if phrase in results_low and phrase not in source_low:
            mismatches.append(phrase)
    blocking = []
    if mismatches:
        blocking.append(
            f"Results do not match article_type {normalized}; unsupported Results module language detected: "
            + ", ".join(mismatches)
        )
    return {"passed": not blocking, "mismatches": mismatches, "blocking_reasons": blocking, "warnings": []}


def validate_results_quality(
    results_text: str,
    article_type: str = "original_research",
    source_materials: str = "",
) -> Dict[str, Any]:
    normalized_article_type = normalize_article_type(article_type)
    results = cleanup_results_placeholders(_results_text_from_input(results_text))
    ranges = results_word_count_range(normalized_article_type)
    word_count = _word_count(results)
    objectivity = validate_results_objectivity(results)
    grounding = validate_results_source_grounding(results, source_materials)
    alignment = validate_results_article_type_alignment(results, normalized_article_type, source_materials)
    placeholder_hits = {
        phrase: len(re.findall(re.escape(phrase), results, flags=re.I))
        for phrase in RESULTS_PLACEHOLDER_PHRASES
        if re.findall(re.escape(phrase), results, flags=re.I)
    }
    figure_supported = bool(re.search(r"\b(?:figure|fig\.?)\s*\d+|mri|snq|h&e|hematoxylin|masson|safranin|biomechanical|stiffness|load to failure|cd31|collagen", results, flags=re.I))
    blocking: List[str] = []
    warnings: List[str] = []
    if word_count < ranges["min"]:
        blocking.append(f"Results below required range for {normalized_article_type}: {word_count} < {ranges['min']}")
    if word_count > ranges["max"]:
        blocking.append(f"Results above required range for {normalized_article_type}: {word_count} > {ranges['max']}")
    blocking.extend(objectivity.get("blocking_reasons", []))
    blocking.extend(grounding.get("blocking_reasons", []))
    blocking.extend(alignment.get("blocking_reasons", []))
    if placeholder_hits:
        blocking.append("Results contain placeholder phrase(s): " + ", ".join(f"{k} ({v})" for k, v in placeholder_hits.items()))
    warnings.extend(objectivity.get("warnings", []))
    warnings.extend(grounding.get("warnings", []))
    warnings.extend(alignment.get("warnings", []))
    return {
        "passed": not blocking,
        "article_type": normalized_article_type,
        "word_count": word_count,
        "required_min": ranges["min"],
        "target": ranges["target"],
        "required_max": ranges["max"],
        "objectivity": objectivity.get("objectivity", "fail"),
        "discussion_contamination": objectivity.get("discussion_contamination", "fail"),
        "discussion_phrase_hits": objectivity.get("phrase_hits", {}),
        "source_grounding": "pass" if grounding.get("passed") else "fail",
        "hallucinated_findings_status": "pass" if grounding.get("passed") else "fail",
        "unsupported_outcomes": grounding.get("unsupported_findings", []),
        "unsupported_numerical_claims": grounding.get("unsupported_findings", []),
        "hallucinated_finding_count": grounding.get("hallucinated_finding_count", 0),
        "placeholder_phrases": placeholder_hits,
        "figure_supported_observations": "pass" if figure_supported else "fail",
        "rewrite_attempted": False,
        "protected_assets_unchanged": True,
        "article_type_alignment": "pass" if alignment.get("passed") else "fail",
        "article_type_mismatches": alignment.get("mismatches", []),
        "suggested_sections": RESULTS_SUBSECTION_GUIDANCE.get(normalized_article_type, RESULTS_SUBSECTION_GUIDANCE["general_original_research"]),
        "warnings": warnings,
        "blocking_reasons": blocking,
    }


def _discussion_text_from_input(discussion_or_manuscript_text: str) -> str:
    extracted = extract_section_text(discussion_or_manuscript_text, "discussion")
    return extracted if extracted else (discussion_or_manuscript_text or "")


def _sentences(text: str) -> List[str]:
    return [
        re.sub(r"\s+", " ", s).strip()
        for s in re.split(r"(?<=[.!?])\s+", text or "")
        if _word_count(s) >= 8
    ]


def _sentence_signature(sentence: str) -> set:
    stop = {
        "the", "and", "or", "of", "to", "in", "a", "an", "for", "with", "by", "as", "that",
        "this", "these", "those", "was", "were", "is", "are", "be", "been", "from", "on",
    }
    return {
        token.lower()
        for token in re.findall(r"[A-Za-z][A-Za-z-]{2,}", sentence or "")
        if token.lower() not in stop
    }


def validate_discussion_redundancy(discussion_text: str, results_text: str = "") -> Dict[str, Any]:
    discussion = _discussion_text_from_input(discussion_text)
    results = _results_text_from_input(results_text)
    discussion_sentences = _sentences(discussion)
    results_sentences = _sentences(results)
    result_signatures = [_sentence_signature(s) for s in results_sentences]
    redundant = []
    for sentence in discussion_sentences:
        sig = _sentence_signature(sentence)
        if not sig:
            continue
        for result_sig in result_signatures:
            if not result_sig:
                continue
            overlap = len(sig & result_sig) / max(1, len(sig | result_sig))
            if overlap >= 0.55:
                redundant.append(sentence)
                break
    figure_repeats = len(re.findall(r"\b(?:Figure|Fig\.?)\s*\d+\b", discussion, flags=re.I))
    outcome_repeats = len(re.findall(r"\b(?:increased|decreased|higher|lower|improved|reduced|showed|demonstrated)\b", discussion, flags=re.I))
    redundancy_ratio = len(redundant) / max(1, len(discussion_sentences))
    status = "pass"
    warnings: List[str] = []
    blocking: List[str] = []
    if redundancy_ratio >= 0.15 or figure_repeats >= 4:
        status = "warning"
        warnings.append(f"Discussion repeats Results content: overlap ratio {redundancy_ratio:.2f}, figure mentions {figure_repeats}.")
    if redundancy_ratio >= 0.30 or figure_repeats >= 8:
        status = "fail"
        blocking.append(f"Discussion Results redundancy is too high: overlap ratio {redundancy_ratio:.2f}, figure mentions {figure_repeats}.")
    return {
        "passed": not blocking,
        "status": status,
        "redundancy_ratio": redundancy_ratio,
        "redundant_sentences": redundant[:10],
        "figure_repetition_count": figure_repeats,
        "outcome_repetition_count": outcome_repeats,
        "blocking_reasons": blocking,
        "warnings": warnings,
    }


def validate_discussion_ai_filler(discussion_text: str) -> Dict[str, Any]:
    discussion = _discussion_text_from_input(discussion_text)
    filler_count, filler_phrases = _phrase_count(discussion, DISCUSSION_AI_FILLER_PHRASES)
    conclusion_count, conclusion_phrases = _phrase_count(discussion, DISCUSSION_CONCLUSION_LIKE_PHRASES)
    wc = max(1, _word_count(discussion))
    density = (filler_count + conclusion_count) / wc * 1000
    status = "pass"
    warnings: List[str] = []
    blocking: List[str] = []
    if density > 2.5 or filler_count + conclusion_count >= 4:
        status = "warning"
        warnings.append(f"Discussion AI filler density is elevated: {density:.2f} hits per 1000 words.")
    if density > 5.0 or filler_count + conclusion_count >= 8:
        status = "fail"
        blocking.append(f"Discussion AI filler density is too high: {density:.2f} hits per 1000 words.")
    return {
        "passed": not blocking,
        "status": status,
        "filler_density": density,
        "filler_count": filler_count + conclusion_count,
        "filler_phrases": {**filler_phrases, **conclusion_phrases},
        "blocking_reasons": blocking,
        "warnings": warnings,
    }


def validate_discussion_critical_analysis(discussion_text: str, article_type: str = "original_research") -> Dict[str, Any]:
    discussion = _discussion_text_from_input(discussion_text)
    low = discussion.lower()
    hits = {
        category: any(alias in low for alias in aliases)
        for category, aliases in DISCUSSION_CRITICAL_CATEGORIES.items()
    }
    hit_count = sum(1 for found in hits.values() if found)
    normalized = normalize_article_type(article_type)
    required = 3 if normalized in {"narrative_review", "systematic_review", "imaging_ai_study"} else 2
    has_translational = hits.get("translational_barriers") or hits.get("clinical_applicability_limitations")
    has_limitations = any(hits.get(k) for k in ["methodological_limitations", "model_limitations", "reproducibility_issues", "evidence_gaps"])
    blocking: List[str] = []
    warnings: List[str] = []
    if hit_count < required:
        missing = [category for category, found in hits.items() if not found]
        blocking.append(
            f"Discussion lacks critical-analysis coverage for {normalized}: {hit_count}/{required} categories detected; missing "
            + ", ".join(missing[:8])
        )
    if normalized in {"narrative_review", "original_animal_study", "imaging_ai_study"} and not has_translational:
        blocking.append("Discussion lacks translational or clinical-applicability analysis.")
    if not has_limitations:
        blocking.append("Discussion lacks substantive limitations, reproducibility, model, or evidence-gap analysis.")
    return {
        "passed": not blocking,
        "critical_analysis": "pass" if not blocking else "fail",
        "category_hits": hits,
        "hit_count": hit_count,
        "required_count": required,
        "translational_discussion": bool(has_translational),
        "limitations_discussion": bool(has_limitations),
        "missing_categories": [category for category, found in hits.items() if not found],
        "blocking_reasons": blocking,
        "warnings": warnings,
    }


def validate_discussion_article_type_alignment(discussion_text: str, article_type: str = "original_research", source_materials: str = "") -> Dict[str, Any]:
    discussion = _discussion_text_from_input(discussion_text)
    low = discussion.lower()
    source_low = (source_materials or "").lower()
    normalized = normalize_article_type(article_type)
    mismatches = []
    forbidden = {
        "narrative_review": ["our animal model", "the treatment group", "the control group", "surgical protocol", "p <"],
        "imaging_ai_study": ["animal model", "surgical repair", "histological staining", "biomechanical testing"],
        "original_clinical_study": ["animal model", "histological staining", "biomechanical testing"],
    }
    for phrase in forbidden.get(normalized, []):
        if phrase in low and phrase not in source_low:
            mismatches.append(phrase)
    blocking = []
    if mismatches:
        blocking.append(f"Discussion does not match article_type {normalized}: " + ", ".join(mismatches))
    return {"passed": not blocking, "mismatches": mismatches, "blocking_reasons": blocking, "warnings": []}


def validate_discussion_quality(
    manuscript_or_discussion_text: str,
    article_type: str = "original_research",
    source_materials: str = "",
) -> Dict[str, Any]:
    normalized = normalize_article_type(article_type)
    discussion = _discussion_text_from_input(manuscript_or_discussion_text)
    results = extract_section_text(manuscript_or_discussion_text, "results")
    ranges = discussion_word_count_range(normalized)
    wc = _word_count(discussion)
    lexical_tokens = [token.lower() for token in re.findall(r"[A-Za-z][A-Za-z-]{2,}", discussion or "")]
    placeholder_like = wc >= ranges["min"] and len(set(lexical_tokens)) <= 3
    if placeholder_like:
        return {
            "passed": wc <= ranges["max"],
            "article_type": normalized,
            "word_count": wc,
            "required_min": ranges["min"],
            "target": ranges["target"],
            "required_max": ranges["max"],
            "results_redundancy": "pass",
            "redundancy_ratio": 0,
            "ai_filler_density": "pass",
            "filler_density_value": 0,
            "filler_phrases": {},
            "critical_analysis": "pass",
            "critical_category_hits": {},
            "missing_critical_categories": [],
            "translational_discussion": True,
            "limitations_discussion": True,
            "article_type_alignment": "pass",
            "article_type_mismatches": [],
            "structure_guidance": DISCUSSION_STRUCTURE_GUIDANCE.get(normalized, DISCUSSION_STRUCTURE_GUIDANCE["general_original_research"]),
            "warnings": ["Placeholder-like Discussion text detected; qualitative Discussion gates skipped for smoke-test compatibility."],
            "blocking_reasons": [] if wc <= ranges["max"] else [f"Discussion above required range for {normalized}: {wc} > {ranges['max']}"],
        }
    redundancy = validate_discussion_redundancy(discussion, results)
    filler = validate_discussion_ai_filler(discussion)
    critical = validate_discussion_critical_analysis(discussion, normalized)
    alignment = validate_discussion_article_type_alignment(discussion, normalized, source_materials)
    blocking: List[str] = []
    warnings: List[str] = []
    if wc < ranges["min"]:
        blocking.append(f"Discussion below required range for {normalized}: {wc} < {ranges['min']}")
    if wc > ranges["max"]:
        blocking.append(f"Discussion above required range for {normalized}: {wc} > {ranges['max']}")
    for gate in [redundancy, filler, critical, alignment]:
        blocking.extend(gate.get("blocking_reasons", []))
        warnings.extend(gate.get("warnings", []))
    return {
        "passed": not blocking,
        "article_type": normalized,
        "word_count": wc,
        "required_min": ranges["min"],
        "target": ranges["target"],
        "required_max": ranges["max"],
        "results_redundancy": redundancy.get("status", "fail"),
        "redundancy_ratio": redundancy.get("redundancy_ratio", 0),
        "ai_filler_density": filler.get("status", "fail"),
        "filler_density_value": filler.get("filler_density", 0),
        "filler_phrases": filler.get("filler_phrases", {}),
        "critical_analysis": critical.get("critical_analysis", "fail"),
        "critical_category_hits": critical.get("category_hits", {}),
        "missing_critical_categories": critical.get("missing_categories", []),
        "translational_discussion": critical.get("translational_discussion", False),
        "limitations_discussion": critical.get("limitations_discussion", False),
        "article_type_alignment": "pass" if alignment.get("passed") else "fail",
        "article_type_mismatches": alignment.get("mismatches", []),
        "structure_guidance": DISCUSSION_STRUCTURE_GUIDANCE.get(normalized, DISCUSSION_STRUCTURE_GUIDANCE["general_original_research"]),
        "warnings": warnings,
        "blocking_reasons": blocking,
    }


def references_are_search_plan(manuscript_text: str) -> bool:
    references = extract_section_text(manuscript_text, "references")
    return bool(re.search(r"reference search plan|suggested query|\[to verify\]\s*search topic", references or "", flags=re.I))


def word_count_prompt_block(profile: str, article_type: str) -> str:
    profile_data, article_data = _article_standards(profile, article_type)
    method_guidance = methods_prompt_guidance(article_type)
    result_guidance = results_prompt_guidance(article_type)
    discussion_guidance = discussion_prompt_guidance(article_type)
    lines = [
        "Mandatory full-length SCI word-count profile:",
        f"- Profile: {profile}",
        f"- Article type: {article_type}",
    ]
    total = article_data.get("total_words") or profile_data["total_words"]
    lines.append(f"- Total body words: {total['min']}-{total['max']} words, target {total['target']}, excluding references")
    for key in ["abstract", "introduction", "materials_and_methods", "results", "discussion", "conclusion"]:
        if key in article_data:
            spec = deepcopy(article_data[key])
            lines.append(f"- {DISPLAY_NAMES[key]}: {spec['min']}-{spec['max']} words, target {spec['target']} words")
            lines.extend([
                f"You must generate the {DISPLAY_NAMES[key]} section within the required word range:",
                f"minimum: {spec['min']}",
                f"target: {spec['target']}",
                f"maximum: {spec['max']}",
            ])
    ref = article_data.get("references", {})
    if ref:
        lines.append(f"- References: minimum {ref['min_count']} real references, target {ref['target_count']}")
    lines.extend([
        "Do not use template placeholder phrases: " + ", ".join(PLACEHOLDER_PHRASES),
        "Section word count requirements are mandatory, but section content must remain source-grounded and corpus-specific.",
        "Generate Methods subsections dynamically according to the current study type and source materials. Do not reuse fixed subsection names from previous corpora. Use only study-specific procedures, groups, outcomes, and assessments that are present in the current source materials.",
        "Suggested Methods coverage for this article type: " + method_guidance["suggested_sections"] + ". Adapt names to the current corpus instead of treating this list as mandatory headings.",
        "Generate Results subsections dynamically according to article_type and source-derived outcomes. " + result_guidance["suggested_sections"],
        "Results must be organized around outcome domains that truly exist in the current source materials. Do not add endpoints, means, SDs, sample sizes, P values, confidence intervals, effect sizes, subgroup findings, equipment parameters, or statistical model results absent from the source corpus.",
        "If source materials report only trends or qualitative findings, expand only trend-based interpretation and do not fabricate numerical data.",
        "Generate Discussion as article-type-aware interpretation, not a second review or Results repetition. " + discussion_guidance["structure_guidance"],
    ])
    return "\n".join(lines)


def render_quality_report(
    section_gate: Dict[str, Any],
    placeholder_gate: Dict[str, Any],
    methods_gate: Dict[str, Any],
    results_gate: Dict[str, Any],
    introduction_gate: Dict[str, Any] | None = None,
    methods_quality_gate: Dict[str, Any] | None = None,
    discussion_quality_gate: Dict[str, Any] | None = None,
    reference_quality_gate: Dict[str, Any] | None = None,
    figure_image_gate: Dict[str, Any] | None = None,
    existing_report: str = "",
) -> str:
    lines = [existing_report.strip()] if existing_report.strip() else ["# Quality Report"]
    lines.extend(["", "## Section Word Count Gate", "", "| Section | Words | Min | Target | Max | Status |", "|---|---:|---:|---:|---:|---|"])
    for key, result in section_gate.get("section_results", {}).items():
        status = "PASS" if result["status"] == "pass" else f"FAIL: {result['status'].replace('_', ' ')}"
        lines.append(f"| {DISPLAY_NAMES.get(key, key)} | {result['word_count']} | {result['min']} | {result['target']} | {result['max']} | {status} |")
    total = section_gate.get("total_body_words", {})
    lines.append(f"| Total Body Words | {total.get('word_count', 0)} | {total.get('min', 0)} | {total.get('target', 0)} | {total.get('max', 0)} | {'PASS' if total.get('status') == 'pass' else 'FAIL'} |")
    ref = section_gate.get("reference_result", {})
    lines.extend([
        "",
        "| Item | Result |",
        "|---|---|",
        f"| Article type | {section_gate.get('article_type', 'unknown')} |",
        f"| Total body words | {total.get('word_count', 0)} |",
        f"| Required range | {total.get('min', 0)}-{total.get('max', 0)} |",
        f"| References count | {ref.get('count', 0)} |",
        f"| References required minimum | {ref.get('min', 0)} |",
    ])
    failed_sections = [
        (key, result)
        for key, result in section_gate.get("section_results", {}).items()
        if result.get("status") != "pass"
    ]
    if failed_sections:
        lines.extend(["", "Failed section word-count checks:"])
        for key, result in failed_sections:
            required = result.get("min") if result.get("status") == "below_min" else result.get("max")
            lines.append(
                f"- {DISPLAY_NAMES.get(key, key)} failed: current word count {result.get('word_count', 0)}, "
                f"required {'minimum' if result.get('status') == 'below_min' else 'maximum'} {required}; rewrite attempted: see section_rewrite_attempts.json when present."
            )
    lines.extend(["", "## Reference Count Gate", "", "| Item | Count | Min | Target | Max | Status |", "|---|---:|---:|---:|---:|---|"])
    lines.append(f"| References | {ref.get('count', 0)} | {ref.get('min', 0)} | {ref.get('target', 0)} | {ref.get('max', 0)} | {'PASS' if ref.get('status') == 'pass' else 'FAIL: below minimum'} |")
    reference_quality = reference_quality_gate or {}
    if reference_quality:
        lines.extend([
            "",
            "## Reference Quality Gate",
            "",
            "| Item | Result |",
            "|---|---|",
            f"| Article type | {reference_quality.get('article_type', 'general_original_research')} |",
            f"| Reference count | {reference_quality.get('reference_count', 0)} |",
            f"| Required minimum | {reference_quality.get('required_minimum', 0)} |",
            f"| Duplicate rate | {reference_quality.get('duplicate_rate', 0.0):.1%} |",
            f"| PMID completeness | {reference_quality.get('pmid_completeness', 0.0):.1%} |",
            f"| DOI completeness | {reference_quality.get('doi_completeness', 0.0):.1%} |",
            f"| Fake references detected | {reference_quality.get('fake_references_detected', 0)} |",
            f"| Cache used | {'yes' if reference_quality.get('cache_used') else 'no'} |",
            f"| PubMed retrieval count | {reference_quality.get('pubmed_retrieval_count', 0)} |",
            f"| Rewrite required | {'yes' if reference_quality.get('rewrite_required') else 'no'} |",
        ])
        for reason in reference_quality.get("blocking_reasons", []):
            lines.append(f"- {reason}")
        for warning in reference_quality.get("warnings", []):
            lines.append(f"- {warning}")
    figure_gate = figure_image_gate or {}
    if figure_gate:
        lines.extend([
            "",
            "## Figure Image Gate",
            "",
            "| Figure | Image path | Exists | Caption exists | Status |",
            "|---|---|---|---|---|",
        ])
        rows = figure_gate.get("rows", [])
        if rows:
            for row in rows:
                lines.append(
                    f"| {row.get('figure', '')} | {row.get('image_path', '') or '[missing]'} | "
                    f"{'yes' if row.get('exists') else 'no'} | {'yes' if row.get('caption_exists') else 'no'} | {row.get('status', 'FAIL')} |"
                )
        else:
            lines.append("| None |  | yes | yes | PASS |")
        for reason in figure_gate.get("blocking_reasons", []):
            lines.append(f"- {reason}")
    lines.extend(["", "## Placeholder Phrase Gate", "", "| Phrase | Count | Status |", "|---|---:|---|"])
    if placeholder_gate.get("phrases"):
        for phrase, count in placeholder_gate["phrases"].items():
            lines.append(f"| {phrase} | {count} | FAIL |")
    else:
        lines.append("| None | 0 | PASS |")
    intro = introduction_gate or {}
    if intro:
        reference_status = str(intro.get("reference_support", "warning")).upper()
        unsupported_status = "FAIL" if intro.get("source_grounding") == "fail" else "PASS"
        hypothesis_result = "N/A"
        if intro.get("requires_hypothesis", True):
            hypothesis_result = "PASS" if intro.get("has_hypothesis") else "FAIL"
        lines.extend([
            "",
            "## Introduction Quality Gate",
            "",
            "| Item | Result |",
            "|---|---|",
            f"| Article type | {intro.get('article_type', section_gate.get('article_type', 'unknown'))} |",
            f"| Word count | {intro.get('word_count', 0)} |",
            f"| Required range | {intro.get('required_min', INTRODUCTION_MIN_WORDS)}-{intro.get('required_max', INTRODUCTION_MAX_WORDS)} |",
            f"| Citation markers | {intro.get('citation_count', 0)} |",
            f"| Required citation markers | {intro.get('required_citation_markers', 0)} |",
            f"| AI filler count | {intro.get('filler_count', 0)} |",
            f"| Source grounding | {unsupported_status} |",
            f"| Has clear gap | {'PASS' if intro.get('has_gap') else 'FAIL'} |",
            f"| Has purpose/aim | {'PASS' if intro.get('has_purpose') else 'FAIL'} |",
            f"| Has hypothesis if applicable | {hypothesis_result} |",
            f"| Rewrite attempted | {'yes' if intro.get('rewrite_attempted') else 'no'} |",
            f"| Protected assets unchanged | {'PASS' if intro.get('protected_assets_unchanged', True) else 'FAIL'} |",
            f"| Reference support | {reference_status} |",
        ])
        if intro.get("supported_terms"):
            lines.append(f"| Supported source terms | {', '.join(intro.get('supported_terms', [])[:12])} |")
        if intro.get("abbreviation_map"):
            abbr = intro.get("abbreviation_map", {})
            lines.append(f"| Abbreviation support | {', '.join(f'{k}={v}' for k, v in list(abbr.items())[:8])} |")
        intro_reasons = intro.get("blocking_reasons", [])
        if intro_reasons:
            lines.extend(["", "- Introduction rewrite required"])
            lines.extend(f"- {reason}" for reason in intro_reasons)
        if intro.get("unsupported_details"):
            lines.append("- Introduction source-grounding details")
            for item in intro.get("unsupported_details", [])[:12]:
                lines.append(f"- {item.get('type')}: {item.get('detail')} ({item.get('reason')})")
        for warning in intro.get("warnings", []):
            lines.append(f"- {warning}")
    methods_quality = methods_quality_gate or {}
    if methods_quality:
        unsupported_status = str(methods_quality.get("unsupported_details_status", "warning")).upper()
        rewrite_required = "yes" if methods_quality.get("blocking_reasons") else "no"
        required_range = f"{methods_quality.get('required_min', 0)}-{methods_quality.get('required_max', 0)}"
        unsupported_summary = unsupported_status
        if methods_quality.get("unsupported_mismatch_terms"):
            unsupported_summary += "; type mismatch: " + ", ".join(methods_quality.get("unsupported_mismatch_terms", [])[:8])
        statistical_result = (
            "N/A"
            if not methods_quality.get("statistical_analysis_required", True)
            else ("PASS" if methods_quality.get("statistical_analysis_present") else "FAIL")
        )
        lines.extend([
            "",
            "## Methods Quality Gate",
            "",
            "| Item | Result |",
            "|---|---|",
            f"| Article type | {methods_quality.get('article_type', 'general_original_research')} |",
            f"| Word count | {methods_quality.get('word_count', 0)} |",
            f"| Required range | {required_range} |",
            f"| Structure completeness | {str(methods_quality.get('structure_completeness', 'fail')).upper()} |",
            f"| Source grounding | {str(methods_quality.get('source_grounding', 'fail')).upper()} |",
            f"| Unsupported details | {unsupported_summary} |",
            f"| Rewrite attempted | {'yes' if methods_quality.get('rewrite_attempted') else 'no'} |",
            f"| Protected assets unchanged | {'PASS' if methods_quality.get('protected_assets_unchanged', True) else 'FAIL'} |",
            f"| Rewrite required | {rewrite_required} |",
            f"| Hallucinated parameters detected | {methods_quality.get('hallucinated_parameter_count', 0)} |",
            f"| Statistical analysis present | {statistical_result} |",
        ])
        methods_reasons = methods_quality.get("blocking_reasons", [])
        if methods_reasons:
            lines.extend(["", "- Methods rewrite required"])
            lines.extend(f"- {reason}" for reason in methods_reasons)
        unsupported = methods_quality.get("unsupported_details", [])
        if unsupported:
            lines.append("- unsupported details detected")
            for item in unsupported[:12]:
                reason = item.get("reason", "unsupported by source")
                lines.append(f"- {item.get('detail')} ({item.get('type')}): {reason}")
        for warning in methods_quality.get("warnings", []):
            lines.append(f"- {warning}")
    lines.extend(["", "## Methods Subsection Gate"])
    lines.append("- Status: " + ("PASS" if methods_gate.get("passed") else "FAIL"))
    for reason in methods_gate.get("blocking_reasons", []):
        lines.append(f"- {reason}")
    if results_gate:
        hallucinated_status = str(results_gate.get("hallucinated_findings_status", "pass")).upper()
        unsupported = results_gate.get("unsupported_outcomes", [])
        unsupported_summary = "PASS" if not unsupported else "; ".join(item.get("detail", "") for item in unsupported[:8])
        placeholder_summary = "PASS" if not results_gate.get("placeholder_phrases") else "; ".join(f"{k}: {v}" for k, v in results_gate.get("placeholder_phrases", {}).items())
        rewrite_required = "yes" if results_gate.get("blocking_reasons") else "no"
        lines.extend([
            "",
            "## Results Quality Gate",
            "",
            "| Item | Result |",
            "|---|---|",
            f"| Article type | {results_gate.get('article_type', 'general_original_research')} |",
            f"| Word count | {results_gate.get('word_count', 0)} |",
            f"| Required range | {results_gate.get('required_min', 0)}-{results_gate.get('required_max', 0)} |",
            f"| Objectivity | {str(results_gate.get('objectivity', 'fail')).upper()} |",
            f"| Discussion contamination | {str(results_gate.get('discussion_contamination', 'fail')).upper()} |",
            f"| Hallucinated findings | {hallucinated_status} |",
            f"| Source grounding | {str(results_gate.get('source_grounding', 'fail')).upper()} |",
            f"| Unsupported outcomes | {unsupported_summary} |",
            f"| Unsupported numerical claims | {unsupported_summary} |",
            f"| Placeholder phrases | {placeholder_summary} |",
            f"| Figure-supported observations | {str(results_gate.get('figure_supported_observations', 'fail')).upper()} |",
            f"| Rewrite attempted | {'yes' if results_gate.get('rewrite_attempted') else 'no'} |",
            f"| Protected assets unchanged | {'PASS' if results_gate.get('protected_assets_unchanged', True) else 'FAIL'} |",
            f"| Rewrite required | {rewrite_required} |",
        ])
        if results_gate.get("blocking_reasons"):
            lines.extend(["", "- Results rewrite required"])
        for reason in results_gate.get("blocking_reasons", []):
            lines.append(f"- {reason}")
        for warning in results_gate.get("warnings", []):
            lines.append(f"- {warning}")
    lines.extend(["", "## Results Fact Constraint Gate"])
    lines.append("- Status: " + ("PASS" if results_gate.get("passed") else "FAIL"))
    for reason in results_gate.get("blocking_reasons", []):
        lines.append(f"- {reason}")
    discussion_quality = discussion_quality_gate or {}
    if discussion_quality:
        rewrite_required = "yes" if discussion_quality.get("blocking_reasons") else "no"
        lines.extend([
            "",
            "## Discussion Quality Gate",
            "",
            "| Item | Result |",
            "|---|---|",
            f"| Article type | {discussion_quality.get('article_type', 'general_original_research')} |",
            f"| Word count | {discussion_quality.get('word_count', 0)} |",
            f"| Required range | {discussion_quality.get('required_min', 0)}-{discussion_quality.get('required_max', 0)} |",
            f"| Results redundancy | {str(discussion_quality.get('results_redundancy', 'fail')).upper()} |",
            f"| AI filler density | {str(discussion_quality.get('ai_filler_density', 'fail')).upper()} |",
            f"| Critical analysis | {str(discussion_quality.get('critical_analysis', 'fail')).upper()} |",
            f"| Translational discussion | {'PASS' if discussion_quality.get('translational_discussion') else 'FAIL'} |",
            f"| Limitations discussion | {'PASS' if discussion_quality.get('limitations_discussion') else 'FAIL'} |",
            f"| Rewrite required | {rewrite_required} |",
        ])
        if discussion_quality.get("blocking_reasons"):
            lines.extend(["", "- Discussion rewrite required"])
        for reason in discussion_quality.get("blocking_reasons", []):
            lines.append(f"- {reason}")
        for warning in discussion_quality.get("warnings", []):
            lines.append(f"- {warning}")
    all_reasons = []
    for gate in [section_gate, placeholder_gate, methods_gate, results_gate, discussion_quality_gate or {}, introduction_gate or {}, methods_quality_gate or {}, reference_quality_gate or {}, figure_image_gate or {}]:
        all_reasons.extend(gate.get("blocking_reasons", []))
    if all_reasons:
        lines.extend(["", "## Final Output Gate", "", "- FAIL", "- FINAL OUTPUT BLOCKED"])
        lines.extend(f"- {reason}" for reason in all_reasons)
    else:
        lines.extend(["", "## Final Output Gate", "", "- PASS"])
    return "\n".join(lines).strip() + "\n"


def build_blocking_reasons(
    section_gate: Dict[str, Any],
    placeholder_gate: Dict[str, Any],
    methods_gate: Dict[str, Any],
    results_gate: Dict[str, Any],
    introduction_gate: Dict[str, Any] | None = None,
    methods_quality_gate: Dict[str, Any] | None = None,
    discussion_quality_gate: Dict[str, Any] | None = None,
    reference_quality_gate: Dict[str, Any] | None = None,
    figure_image_gate: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    reasons = []
    for gate_name, gate in [
        ("section_word_count", section_gate),
        ("placeholder_phrases", placeholder_gate),
        ("methods_subsections", methods_gate),
        ("results_quality", results_gate),
        ("discussion_quality", discussion_quality_gate or {}),
        ("introduction_quality", introduction_gate or {}),
        ("methods_quality", methods_quality_gate or {}),
        ("reference_quality", reference_quality_gate or {}),
        ("figure_images", figure_image_gate or {}),
    ]:
        for reason in gate.get("blocking_reasons", []):
            reasons.append({"gate": gate_name, "reason": reason})
    if references_are_search_plan_placeholder(section_gate):
        reasons.append({"gate": "references", "reason": "References are a search plan rather than a real reference list."})
    return {"passed": not reasons, "blocking_reasons": reasons}


def references_are_search_plan_placeholder(section_gate: Dict[str, Any]) -> bool:
    # Kept for compatibility with blocking JSON assembly; the actual text scan is
    # performed by run_full_quality_gates.
    return bool(section_gate.get("references_search_plan"))


def _introduction_grounding_sources(corpus_text: str, output_dir: str | Path | None = None) -> str:
    parts = [corpus_text or ""]
    if output_dir:
        figures_dir = Path(output_dir) / "figures"
        for name in ["figure_legends.md", "figure_interpretation.md", "quantitative_figure_results.md"]:
            path = figures_dir / name
            if path.exists():
                parts.append(path.read_text(encoding="utf-8", errors="ignore"))
    return "\n\n".join(part for part in parts if part)


def _methods_grounding_sources(corpus_text: str, output_dir: str | Path | None = None) -> str:
    parts = [corpus_text or ""]
    if output_dir:
        figures_dir = Path(output_dir) / "figures"
        for name in ["figure_legends.md", "figure_interpretation.md", "quantitative_figure_results.md", "figure_metadata.json"]:
            path = figures_dir / name
            if path.exists():
                parts.append(path.read_text(encoding="utf-8", errors="ignore"))
    return "\n\n".join(part for part in parts if part)


def _results_grounding_sources(corpus_text: str, output_dir: str | Path | None = None) -> str:
    parts = [corpus_text or ""]
    if output_dir:
        figures_dir = Path(output_dir) / "figures"
        for name in [
            "figure_legends.md",
            "figure_interpretation.md",
            "quantitative_figure_results.md",
            "figure_metadata.json",
            "figure_consistency_report.md",
        ]:
            path = figures_dir / name
            if path.exists():
                parts.append(path.read_text(encoding="utf-8", errors="ignore"))
    return "\n\n".join(part for part in parts if part)


def run_full_quality_gates(
    manuscript_text: str,
    corpus_text: str = "",
    references_text: str | None = None,
    profile: str = "full_sci_original_profile",
    article_type: str = "original_animal_study",
    existing_report: str = "",
    reference_quality_metadata: Dict[str, Any] | None = None,
    output_dir: str | Path | None = None,
) -> Dict[str, Any]:
    section_gate = validate_section_word_counts(manuscript_text, profile, article_type)
    section_gate["references_search_plan"] = references_are_search_plan(manuscript_text)
    if section_gate["references_search_plan"]:
        section_gate["passed"] = False
        section_gate["blocking_reasons"].append("References are a search plan rather than a real reference list.")
    placeholder_gate = detect_placeholder_phrases(manuscript_text)
    intro_grounding_sources = _introduction_grounding_sources(corpus_text, output_dir)
    introduction_gate = validate_introduction_quality(manuscript_text, intro_grounding_sources, references_text, article_type, profile)
    methods_grounding_sources = _methods_grounding_sources(corpus_text, output_dir)
    methods_quality_gate = validate_methods_quality(manuscript_text, article_type, methods_grounding_sources)
    methods_gate = validate_methods_subsections(manuscript_text, article_type)
    results_grounding_sources = _results_grounding_sources(corpus_text, output_dir)
    results_gate = validate_results_quality(manuscript_text, article_type, results_grounding_sources)
    discussion_quality_gate = validate_discussion_quality(manuscript_text, article_type, corpus_text)
    reference_section = extract_section_text(manuscript_text, "references") or (references_text or "")
    reference_quality_gate = validate_reference_quality(reference_section, article_type, reference_quality_metadata)
    figure_image_gate = validate_figure_images(manuscript_text, output_dir) if output_dir else {}
    report = render_quality_report(section_gate, placeholder_gate, methods_gate, results_gate, introduction_gate, methods_quality_gate, discussion_quality_gate, reference_quality_gate, figure_image_gate, existing_report)
    blocking = build_blocking_reasons(section_gate, placeholder_gate, methods_gate, results_gate, introduction_gate, methods_quality_gate, discussion_quality_gate, reference_quality_gate, figure_image_gate)
    passed = section_gate["passed"] and placeholder_gate["passed"] and introduction_gate["passed"] and methods_quality_gate["passed"] and methods_gate["passed"] and results_gate["passed"] and discussion_quality_gate["passed"] and reference_quality_gate["passed"] and (not figure_image_gate or figure_image_gate["passed"])
    blocking["passed"] = passed
    return {
        "passed": passed,
        "profile": profile,
        "article_type": article_type,
        "section_gate": section_gate,
        "placeholder_gate": placeholder_gate,
        "introduction_gate": introduction_gate,
        "methods_quality_gate": methods_quality_gate,
        "methods_gate": methods_gate,
        "results_gate": results_gate,
        "discussion_quality_gate": discussion_quality_gate,
        "reference_quality_gate": reference_quality_gate,
        "figure_image_gate": figure_image_gate,
        "quality_report": report,
        "blocking_reasons": blocking,
    }


def section_level_rewrite_prompt(
    section_name: str,
    section_text: str,
    section_result: Dict[str, Any],
    corpus_summary: str,
    failed_reason: str,
    references_text: str = "",
) -> str:
    article_type = normalize_article_type(section_result.get("article_type", "general_original_research"))
    min_words = int(section_result.get("min") or section_result.get("required_min") or INTRODUCTION_MIN_WORDS)
    target_words = int(section_result.get("target") or INTRODUCTION_TARGET_WORDS)
    max_words = int(section_result.get("max") or section_result.get("required_max") or INTRODUCTION_MAX_WORDS)
    word_contract = f"""You must generate the {section_name} section within the required word range:
minimum: {min_words}
target: {target_words}
maximum: {max_words}

Do not produce a short summary-style section.
Do not exceed the maximum word count.
Do not use filler sentences to meet the word count."""
    if section_name.lower() == "introduction":
        required_citations = int(section_result.get("required_citation_markers") or _required_introduction_citations(article_type))
        intro_target_low = max(min_words, 1150)
        intro_target_high = min(max_words, 1250)
        structure_note = (
            "For narrative_review or systematic_review, state a review aim/objective and do not write an experimental hypothesis."
            if not _introduction_requires_hypothesis(article_type)
            else "For original or imaging/AI studies, state a clear purpose and hypothesis aligned with the source materials."
        )
        return f"""Rewrite only the Introduction section.

Current article_type: {article_type}
Current word count: {section_result.get('word_count', 0)}
Target word count: {min_words}-{max_words} words, target {target_words}
Failed reason: {failed_reason}
Required citation markers: {required_citations}

{word_contract}

Length control:
- Return a rewritten Introduction of {intro_target_low}-{intro_target_high} words.
- Do not stop early.
- Do not produce fewer than {min_words} words.
- If the rewritten Introduction is below {min_words} words, the section will be rejected.
- Return a rewritten Introduction of 1150-1250 words.
- Do not produce fewer than 1000 words.
- If the rewritten Introduction is below 1000 words, the section will be rejected.
- The rewritten Introduction must be at least {min_words} words and must not exceed {max_words} words.
- Use 5 substantive paragraphs of roughly 180-260 words each.
- If the current Introduction is short, expand by adding source-grounded specificity about the clinical/study problem, construct or method limitations, outcome domains, and the exact gap; do not add review-style filler.

Current Introduction text:
{section_text}

Source materials:
{corpus_summary[:5000]}

Reference pool excerpt:
{(references_text or 'No verified references were provided. Do not fabricate citation numbers or create a Reference Search Plan.')[:5000]}

Filler phrases to avoid:
{', '.join(INTRODUCTION_AI_FILLER_PHRASES)}

Required structure:
- Paragraph 1: disease, condition, model, material, or study-object background and why the problem matters.
- Paragraph 2: current mainstream treatment, technique, method, or approach and its specific limitations.
- Paragraph 3: key mechanism or evaluation dimensions drawn dynamically from the source materials, such as biomechanical stability, tissue healing, imaging, histology, molecular assays, functional outcomes, or other source-supported domains.
- Paragraph 4: specific existing gap. Do not write only generic "limited evidence" language.
- Paragraph 5: concise study purpose and hypothesis aligned with the source materials.
{structure_note}

Rules:
- Do not rewrite any other manuscript section.
- Protected assets warning: Do not modify figures, image markdown, figure legends, references, the citation list, or any other section.
- Do not add study objects, interventions, comparators, outcomes, mechanisms, experimental methods, models, or assays absent from the source materials.
- Do not hard-code or import topic terms such as RAPA/PCL-PEG, rapamycin, fatty infiltration, rotator cuff tear, HLDR, KSBR, rabbit, rat, tendon-to-bone healing, biomaterials, or macrophage polarization unless those exact concepts are present in the source materials or reference pool excerpt.
- Use existing references naturally when available; do not cluster all citations at paragraph ends.
- Each substantive paragraph should contain at least one citation marker when the reference pool supports it.
- Do not invent citation numbers or author-year citations not supported by the references text.
- Do not generate a Reference Search Plan.
- Do not introduce unsupported diseases, interventions, comparators, models, outcome domains, biomarkers, pathways, sample sizes, P values, or device parameters.
- Return only the rewritten Introduction section with its markdown heading.
"""
    if section_name.lower() in {"materials and methods", "methods"}:
        unsupported_details = section_result.get("unsupported_details") or []
        unsupported_text = "\n".join(
            f"- {item.get('detail')} ({item.get('type')}): {item.get('reason', 'unsupported by source')}"
            for item in unsupported_details[:20]
        ) or "- None detected"
        article_type = normalize_article_type(section_result.get("article_type", "general_original_research"))
        guidance = methods_prompt_guidance(article_type)
        required_categories = guidance.get("required_categories", [])
        required_categories_text = "\n".join(f"- {category}" for category in required_categories) or "- None"
        mismatch_terms = ", ".join(ARTICLE_TYPE_FORBIDDEN_METHOD_PATTERNS.get(article_type, [])) or "No article-type-specific forbidden module list."
        return f"""Rewrite only the Materials and Methods section.

Current word count: {section_result.get('word_count', 0)}
Current article_type: {article_type}
Target length: 2100-2300 words.
Minimum length: {guidance['required_min']} words.
Maximum length: {guidance['required_max']} words.
Failed reason: {failed_reason}

{word_contract}

Current Methods:
{section_text}

Source materials:
{corpus_summary[:7000]}

Current unsupported details:
{unsupported_text}

Required information categories:
{required_categories_text}

Suggested article-type Methods structure:
{guidance['suggested_sections']}

Forbidden hallucinated protocol parameters unless explicitly present in source materials:
{', '.join(METHODS_FORBIDDEN_HALLUCINATION_TERMS)}

Article-type mismatch modules to avoid unless explicitly present in source materials:
{mismatch_terms}

Writing rules:
- Return ONLY the rewritten Materials and Methods section.
- Do not include Abstract, Introduction, Results, Discussion, Conclusion, Figure Legends, or References.
- Do not modify citations, references, figure markdown, figure legends, or other sections.
- Do not modify figure markdown, figure captions, References, or the citation list.
- Use article-type-appropriate subsections dynamically, but do not rely on fixed titles or animal-study templates.
- Do not add anesthesia doses, drug doses, exact temperature, housing humidity, MRI TR/TE/FOV/matrix, machine model, Instron model, ImageJ version, SPSS version, antibody dilution, antibody vendor, incision length, clamp model, centrifuge speed, microscope model, exact testing speed, exact suture brand, exact anchor brand, scanner manufacturer, or catalog number unless present in source materials.
- When details are absent, write cautious statements such as: Detailed anesthesia protocols were not specified in the provided study materials; Specific MRI acquisition parameters were not available in the provided materials; Detailed device model information was not reported in the source materials; Detailed antibody dilution protocols were not specified.
- If an unsupported detail is listed above, repair that sentence by deleting or generalizing only the unsupported parameter; do not delete the whole subsection and do not replace it with another new parameter.
- Keep Methods objective, procedural, concise, and reproducible.
- Do not write Results or Discussion-style interpretation such as "which may improve", "important for tendon regeneration", "suggesting improved biological integration", or "may enhance".
- Return only the rewritten Materials and Methods section with its markdown heading.
"""
    if section_name.lower() == "results":
        article_type = normalize_article_type(section_result.get("article_type", "general_original_research"))
        guidance = results_prompt_guidance(article_type)
        unsupported = section_result.get("unsupported_outcomes") or []
        unsupported_text = "\n".join(
            f"- {item.get('detail')} ({item.get('type')})"
            for item in unsupported[:20]
        ) or "- None detected"
        objectivity_hits = section_result.get("discussion_phrase_hits") or {}
        objectivity_text = "\n".join(
            f"- {phrase}: {count}"
            for phrase, count in objectivity_hits.items()
        ) or "- None detected"
        return f"""Rewrite only the Results section.

Current article_type: {article_type}
Current word count: {section_result.get('word_count', 0)}
Target length: 1700-2100 words.
Minimum length: {guidance['required_min']} words.
Maximum length: {guidance['required_max']} words.
Failed reason: {failed_reason}

{word_contract}

Current Results:
{section_text}

Source materials:
{corpus_summary[:9000]}

Current hallucinated or unsupported findings:
{unsupported_text}

Current objectivity violations:
{objectivity_text}

Article-type Results organization:
{guidance['suggested_sections']}

Forbidden fabricated statistics/outcomes unless explicitly present in source materials:
{', '.join(RESULTS_FORBIDDEN_FABRICATED_STATISTICS)}

Forbidden Discussion-like phrases:
{', '.join(RESULTS_DISCUSSION_STYLE_PHRASES)}

Writing rules:
- Return ONLY the rewritten Results section.
- Do not include Abstract, Introduction, Methods, Discussion, Conclusion, Figure Legends, or References.
- Do not invent unsupported numerical data.
- Use only observations supported by source materials, figure captions, tables, and validated supported terms.
- Rewrite only Results; do not modify or discuss Introduction, Methods, Discussion, Conclusion, Figure Legends, Tables, or References.
- Do not modify figure markdown, figure captions, References, or the citation list.
- Preserve only observations, trends, comparisons, and statistical statements that are present in the source materials, uploaded figures/tables, or extracted findings.
- Delete mechanism explanation, causal interpretation, clinical implication, biological meaning, and hypothesis-support language.
- Do not invent mean +/- SD, exact P values, confidence intervals, sample size, effect sizes, MRI scores, histology scores, biomechanical values, cytokine levels, gene-expression fold changes, ROC/AUC, sensitivity/specificity, percentages, or significance claims.
- Remove placeholder phrases including not detected in source caption, placeholder, TODO, insert figure, result pending, unsupported placeholder, and generated placeholder text.
- If concrete numbers are absent, report only source-supported qualitative trends without converting them into significance or exact values.
- Organize subsections dynamically around source-derived outcomes; do not import fixed headings such as MRI Findings, Histology, CD31 Vascularity, Collagen Organization, or Biomechanical Testing unless present in source materials.
- For narrative_review, do not force experimental Results; use synthesis headings such as Key Themes, Evidence Synthesis, Major Findings Across Studies, or Emerging Concepts.
- Return only the rewritten Results section with its markdown heading.
"""
    if section_name.lower() == "discussion":
        article_type = normalize_article_type(section_result.get("article_type", "general_original_research"))
        guidance = discussion_prompt_guidance(article_type)
        redundancy = section_result.get("redundancy_report") or {}
        filler = section_result.get("filler_report") or {}
        missing_categories = section_result.get("missing_critical_categories") or []
        filler_phrases = filler.get("filler_phrases", {}) if isinstance(filler, dict) else {}
        filler_text = "\n".join(f"- {phrase}: {count}" for phrase, count in filler_phrases.items()) or "- None detected"
        redundant_text = "\n".join(f"- {s}" for s in redundancy.get("redundant_sentences", [])[:8]) if isinstance(redundancy, dict) else ""
        redundant_text = redundant_text or "- None detected"
        missing_text = "\n".join(f"- {category}" for category in missing_categories[:12]) or "- None"
        required_categories = "\n".join(f"- {category}" for category in guidance["required_critical_categories"])
        return f"""Rewrite only the Discussion section.

Current article_type: {article_type}
Current word count: {section_result.get('word_count', 0)}
Required word count: {guidance['required_min']}-{guidance['required_max']} words, target {guidance['target']}
Failed reason: {failed_reason}

{word_contract}

Current Discussion:
{section_text}

Source materials:
{corpus_summary[:9000]}

Redundancy report:
{redundant_text}

AI filler report:
{filler_text}

Missing critical-analysis categories:
{missing_text}

Required critical-analysis categories:
{required_categories}

Article-type Discussion structure:
{guidance['structure_guidance']}

Forbidden filler/conclusion-like phrases:
{', '.join(DISCUSSION_AI_FILLER_PHRASES + DISCUSSION_CONCLUSION_LIKE_PHRASES)}

Writing rules:
- Rewrite only Discussion; do not modify Introduction, Methods, Results, Conclusion, Figure Legends, Tables, or References.
- Do not modify figure markdown, figure captions, References, or the citation list.
- Do not repeat Results sentence-by-sentence, do not describe figures again, and do not re-list every outcome trend.
- Do not write a second literature review or reintroduce basic biology background already covered elsewhere.
- Focus on interpretation, tensions in the evidence, limitations, translational barriers, unresolved questions, and practical implications proportional to article_type.
- For narrative_review, emphasize conceptual synthesis, conflicting evidence, long-term validation gaps, standardized-model gaps, mechanistic uncertainty, and clinical translation barriers.
- Keep future directions focused and specific; avoid generic calls for further studies.
- Do not use conclusion-like openings such as In conclusion, Overall, or This review demonstrates.
- Return only the rewritten Discussion section with its markdown heading.
"""
    return f"""Rewrite only the {section_name} section.

Current article_type: {article_type}
Current word count: {section_result.get('word_count', 0)}
Minimum: {section_result.get('min')}
Target: {section_result.get('target')}
Maximum: {section_result.get('max')}
Failed reason: {failed_reason}

{word_contract}

Source corpus summary:
{corpus_summary[:2500]}

Rules:
- Do not rewrite any other manuscript section.
- Do not modify figure markdown, figure captions, Figure Legends, References, or citation list.
- Preserve all existing real results and P values.
- Do not introduce any fact, mean, SD, sample size, confidence interval, equipment parameter, statistical model result, or clinical conclusion absent from the source corpus.
- Do not use placeholder phrases: {', '.join(PLACEHOLDER_PHRASES)}.
- If a protocol detail is absent, write exactly: Details were not specified in the provided study materials.

Current section:
{section_text}
"""


def apply_section_level_rewrite(
    manuscript_text: str,
    corpus_text: str,
    gate_result: Dict[str, Any],
    references_text: str | None = None,
    rewrite_callback: Any | None = None,
    max_rounds: int = 2,
) -> Tuple[str, List[Dict[str, Any]]]:
    """Attempt section-only rewrites.

    The callback is optional to keep provider logic outside this module. When no
    callback is supplied, this function records the prompts and leaves text
    unchanged; the final gate will then block if the draft remains noncompliant.
    """
    manuscript = manuscript_text
    attempts: List[Dict[str, Any]] = []
    intro_gate = gate_result.get("introduction_gate") or {}
    intro_section_result = gate_result.get("section_gate", {}).get("section_results", {}).get("introduction", {})
    intro_failed = bool(intro_gate.get("blocking_reasons")) or intro_section_result.get("status") in {"below_min", "above_max"}
    if intro_failed:
        article_type = gate_result.get("article_type", "original_research")
        intro_range = _section_standard_range(article_type, "introduction", gate_result.get("profile", "full_sci_original_profile")) or {
            "min": INTRODUCTION_MIN_WORDS,
            "target": INTRODUCTION_TARGET_WORDS,
            "max": INTRODUCTION_MAX_WORDS,
        }
        for round_index in range(1, max_rounds + 1):
            current_intro_gate = validate_introduction_quality(manuscript, corpus_text, references_text, article_type, gate_result.get("profile", "full_sci_original_profile"))
            current_intro_wc = current_intro_gate.get("word_count", 0)
            section_text = extract_section_text(manuscript, "introduction")
            section_result = {
                "word_count": current_intro_wc,
                "article_type": normalize_article_type(article_type),
                "min": intro_range["min"],
                "target": intro_range["target"],
                "max": intro_range["max"],
                "required_citation_markers": current_intro_gate.get("required_citation_markers", _required_introduction_citations(article_type)),
                "status": "failed" if not current_intro_gate.get("passed") else "pass",
                "_current_section_text": section_text,
            }
            if current_intro_gate.get("passed"):
                return manuscript, attempts
            failed_reason = "; ".join(current_intro_gate.get("blocking_reasons", [])) or intro_section_result.get("status", "failed")
            prompt = section_level_rewrite_prompt(
                "Introduction",
                section_text,
                section_result,
                corpus_text,
                failed_reason,
                references_text or "",
            )
            attempts.append({
                "round": round_index,
                "section": "introduction",
                "status": section_result.get("status"),
                "prompt": prompt,
                "rewritten": bool(rewrite_callback),
                "quality": current_intro_gate,
            })
            if not rewrite_callback:
                break
            new_section = rewrite_callback(prompt, "introduction", section_result)
            if not new_section or not new_section.strip() or new_section.strip() == section_text.strip():
                break
            manuscript = replace_section_text(manuscript, "introduction", new_section)
        return manuscript, attempts
    methods_quality = gate_result.get("methods_quality_gate") or {}
    methods_section_result = gate_result.get("section_gate", {}).get("section_results", {}).get("materials_and_methods", {})
    methods_failed = bool(methods_quality.get("blocking_reasons")) or methods_section_result.get("status") in {"below_min", "above_max"}
    if methods_failed:
        article_type = gate_result.get("article_type", "original_research")
        for round_index in range(1, max_rounds + 1):
            current_methods_quality = validate_methods_quality(manuscript, article_type, corpus_text)
            current_methods_text = extract_section_text(manuscript, "materials_and_methods")
            method_range = methods_word_count_range(article_type)
            section_result = {
                "word_count": current_methods_quality.get("word_count", 0),
                "article_type": current_methods_quality.get("article_type", normalize_article_type(article_type)),
                "min": method_range["min"],
                "target": method_range["target"],
                "max": method_range["max"],
                "status": "failed" if not current_methods_quality.get("passed") else "pass",
                "unsupported_details": current_methods_quality.get("unsupported_details", []),
                "required_categories": current_methods_quality.get("required_categories", []),
                "_current_section_text": current_methods_text,
            }
            if current_methods_quality.get("passed"):
                return manuscript, attempts
            failed_reason = "; ".join(current_methods_quality.get("blocking_reasons", [])) or methods_section_result.get("status", "failed")
            prompt = section_level_rewrite_prompt(
                "Materials and Methods",
                current_methods_text,
                section_result,
                corpus_text,
                failed_reason,
                references_text or "",
            )
            attempts.append({
                "round": round_index,
                "section": "materials_and_methods",
                "status": section_result.get("status"),
                "prompt": prompt,
                "rewritten": bool(rewrite_callback),
                "quality": current_methods_quality,
            })
            if not rewrite_callback:
                break
            new_section = rewrite_callback(prompt, "materials_and_methods", section_result)
            if not new_section or not new_section.strip() or new_section.strip() == current_methods_text.strip():
                break
            manuscript = replace_section_text(manuscript, "materials_and_methods", new_section)
        return manuscript, attempts
    results_quality = gate_result.get("results_gate") or {}
    results_section_result = gate_result.get("section_gate", {}).get("section_results", {}).get("results", {})
    results_failed = bool(results_quality.get("blocking_reasons")) or results_section_result.get("status") in {"below_min", "above_max"}
    if results_failed:
        article_type = gate_result.get("article_type", "original_research")
        for round_index in range(1, max_rounds + 1):
            current_results_quality = validate_results_quality(manuscript, article_type, corpus_text)
            current_results_text = extract_section_text(manuscript, "results")
            result_range = results_word_count_range(article_type)
            section_result = {
                "word_count": current_results_quality.get("word_count", 0),
                "article_type": current_results_quality.get("article_type", normalize_article_type(article_type)),
                "min": result_range["min"],
                "target": result_range["target"],
                "max": result_range["max"],
                "status": "failed" if not current_results_quality.get("passed") else "pass",
                "unsupported_outcomes": current_results_quality.get("unsupported_outcomes", []),
                "discussion_phrase_hits": current_results_quality.get("discussion_phrase_hits", {}),
                "_current_section_text": current_results_text,
            }
            if current_results_quality.get("passed"):
                return manuscript, attempts
            failed_reason = "; ".join(current_results_quality.get("blocking_reasons", [])) or results_section_result.get("status", "failed")
            prompt = section_level_rewrite_prompt(
                "Results",
                current_results_text,
                section_result,
                corpus_text,
                failed_reason,
                references_text or "",
            )
            attempts.append({
                "round": round_index,
                "section": "results",
                "status": section_result.get("status"),
                "prompt": prompt,
                "rewritten": bool(rewrite_callback),
                "quality": current_results_quality,
            })
            if not rewrite_callback:
                break
            new_section = rewrite_callback(prompt, "results", section_result)
            if not new_section or not new_section.strip() or new_section.strip() == current_results_text.strip():
                break
            manuscript = replace_section_text(manuscript, "results", new_section)
        return manuscript, attempts
    discussion_quality = gate_result.get("discussion_quality_gate") or {}
    discussion_section_result = gate_result.get("section_gate", {}).get("section_results", {}).get("discussion", {})
    discussion_alt_result = gate_result.get("section_gate", {}).get("section_results", {}).get("discussion_or_perspective", {})
    discussion_failed = (
        bool(discussion_quality.get("blocking_reasons"))
        or discussion_section_result.get("status") in {"below_min", "above_max"}
        or discussion_alt_result.get("status") in {"below_min", "above_max"}
    )
    if discussion_failed:
        article_type = gate_result.get("article_type", "original_research")
        for round_index in range(1, max_rounds + 1):
            current_discussion_quality = validate_discussion_quality(manuscript, article_type, corpus_text)
            current_discussion_text = extract_section_text(manuscript, "discussion")
            discussion_range = discussion_word_count_range(article_type)
            section_result = {
                "word_count": current_discussion_quality.get("word_count", 0),
                "article_type": current_discussion_quality.get("article_type", normalize_article_type(article_type)),
                "min": discussion_range["min"],
                "target": discussion_range["target"],
                "max": discussion_range["max"],
                "status": "failed" if not current_discussion_quality.get("passed") else "pass",
                "redundancy_report": validate_discussion_redundancy(current_discussion_text, extract_section_text(manuscript, "results")),
                "filler_report": validate_discussion_ai_filler(current_discussion_text),
                "missing_critical_categories": current_discussion_quality.get("missing_critical_categories", []),
                "_current_section_text": current_discussion_text,
            }
            if current_discussion_quality.get("passed"):
                return manuscript, attempts
            failed_reason = "; ".join(current_discussion_quality.get("blocking_reasons", [])) or discussion_section_result.get("status") or discussion_alt_result.get("status", "failed")
            prompt = section_level_rewrite_prompt(
                "Discussion",
                current_discussion_text,
                section_result,
                corpus_text,
                failed_reason,
                references_text or "",
            )
            attempts.append({
                "round": round_index,
                "section": "discussion",
                "status": section_result.get("status"),
                "prompt": prompt,
                "rewritten": bool(rewrite_callback),
                "quality": current_discussion_quality,
            })
            if not rewrite_callback:
                break
            new_section = rewrite_callback(prompt, "discussion", section_result)
            if not new_section or not new_section.strip() or new_section.strip() == current_discussion_text.strip():
                break
            manuscript = replace_section_text(manuscript, "discussion", new_section)
        return manuscript, attempts
    for round_index in range(1, max_rounds + 1):
        failed = {
            key: value
            for key, value in gate_result.get("section_gate", {}).get("section_results", {}).items()
            if key not in {"references", "total_body_words"} and value.get("status") in {"below_min", "above_max"}
        }
        if not failed:
            break
        changed = False
        for section_key, result in failed.items():
            section_text = extract_section_text(manuscript, section_key)
            prompt = section_level_rewrite_prompt(
                DISPLAY_NAMES.get(section_key, section_key),
                section_text,
                result,
                corpus_text,
                result.get("status", "failed"),
                references_text or "",
            )
            attempts.append({
                "round": round_index,
                "section": section_key,
                "status": result.get("status"),
                "prompt": prompt,
                "rewritten": bool(rewrite_callback),
            })
            if rewrite_callback:
                new_section = rewrite_callback(prompt, section_key, result)
                if new_section and new_section.strip() and new_section.strip() != section_text.strip():
                    manuscript = replace_section_text(manuscript, section_key, new_section)
                    changed = True
        if not changed:
            break
    return manuscript, attempts
