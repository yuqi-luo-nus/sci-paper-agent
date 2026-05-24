#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SCI 医学论文生成前端 - Streamlit 应用

功能：
1. 医生上传语料（DOCX/TXT）
2. 语料分析与证据映射
3. 调用 Skills 生成各部分
4. 防幻觉检查与注釈
5. SCI 符合度评分
6. 论文初稿 + 差距备注
"""

import streamlit as st
from pathlib import Path
import os
import json
import re
import traceback
from typing import Dict, Any
import tempfile
import shutil
import zipfile
from datetime import datetime
from typing import List

from auth_utils import logout, require_login

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OPENAI_CONFIG_PATH = PROJECT_ROOT / "config" / "openai_config.json"


def load_openai_config() -> Dict[str, str]:
    """Load local OpenAI-compatible config without exposing secrets in the UI."""
    if not OPENAI_CONFIG_PATH.exists():
        return {}
    try:
        with open(OPENAI_CONFIG_PATH, encoding="utf-8") as f:
            config = json.load(f)
    except Exception:
        return {}
    for key in ["OPENAI_API_KEY", "OPENAI_BASE_URL", "OPENAI_MODEL"]:
        value = str(config.get(key, "")).strip()
        if value:
            os.environ[key] = value
    return {k: str(v).strip() for k, v in config.items() if str(v).strip()}


LOCAL_OPENAI_CONFIG = load_openai_config()


def ensure_text(x: Any) -> str:
    if x is None:
        return ""
    if isinstance(x, Path):
        try:
            return x.read_text(encoding="utf-8")
        except Exception:
            return str(x)
    if isinstance(x, list):
        return "\n\n".join(ensure_text(item) for item in x)
    if isinstance(x, dict):
        return json.dumps(x, ensure_ascii=False, indent=2)
    return str(x)

# 尝试导入项目脚本
try:
    import sys
    sys.path.insert(0, str(Path(__file__).parent))
    from sci_paper_orchestrator import SciPaperOrchestrator
    from codex_skill_bilingual_orchestrator import (
        corpus3_sections_en,
        corpus3_sections_zh,
        local_audit_output,
        run_pipeline,
        synthesize_full_paper,
    )
    from literature_review_workbench import (
        LiteratureItem,
        build_pubmed_queries,
        generate_evidence_matrix,
        generate_literature_audit,
        generate_literature_review,
        literature_items_from_dicts,
        literature_items_to_dicts,
        parse_link_reference,
        parse_user_reference_text,
        search_and_rerank_pubmed,
        search_pubmed_queries,
    )
    from journal_standard_preflight import (
        preflight_report,
        write_preflight_bundle,
    )
    from skill_pipeline_orchestrator import run_skill_pipeline
    from llm_providers import get_deepseek_config
    from similarity_checker import run_similarity_check, test_project_pubmed_retrieval
except ImportError:
    SciPaperOrchestrator = None
    run_pipeline = None
    run_skill_pipeline = None
    get_deepseek_config = None
    run_similarity_check = None
    test_project_pubmed_retrieval = None

try:
    from docx import Document
except ImportError:
    Document = None


# ============================================================================
# 工具函数
# ============================================================================

def load_corpus_from_file(uploaded_file) -> str:
    """从上传的文件加载语料。"""
    try:
        if uploaded_file.name.endswith(".docx"):
            if not Document:
                return "[错误：未安装 python-docx，请运行 pip install python-docx]"
            doc = Document(uploaded_file)
            parts = [para.text for para in doc.paragraphs if para.text.strip()]
            for table in doc.tables:
                for row in table.rows:
                    cells = [cell.text.strip().replace("\n", " ") for cell in row.cells]
                    if any(cells):
                        parts.append("\t".join(cells))
            return "\n".join(parts)
        elif uploaded_file.name.endswith(".txt"):
            return uploaded_file.read().decode("utf-8")
        else:
            return "[错误：仅支持 .docx 和 .txt 文件]"
    except Exception as e:
        return f"[加载文件出错：{str(e)}]"


def clean_api_key(api_key: str | None) -> str | None:
    """Normalize API keys pasted with accidental quotes or spaces."""
    if not api_key:
        return None
    cleaned = api_key.strip().strip("\"'")
    embedded_key = re.search(r"sk-[A-Za-z0-9_\-]+", cleaned)
    if embedded_key:
        return embedded_key.group(0)
    return cleaned or None


def clean_base_url(base_url: str | None) -> str:
    """Normalize OpenAI-compatible base URLs."""
    cleaned = (base_url or "https://api.openai.com/v1").strip().strip("\"'").rstrip("/")
    if cleaned and not cleaned.endswith("/v1"):
        cleaned = f"{cleaned}/v1"
    return cleaned or "https://api.openai.com/v1"


def api_key_problem(api_key: str | None) -> str | None:
    """Return a user-facing problem for obviously invalid OpenAI keys."""
    if not api_key:
        return "未检测到 API Key"
    lowered = api_key.lower()
    if any(token in lowered for token in ["你的", "your_api_key", "sk-xxxx", "api_key"]):
        return "API Key 看起来仍是示例占位符"
    if re.search(r"\s", api_key):
        return "API Key 中包含空格或换行"
    base_url = clean_base_url(os.environ.get("OPENAI_BASE_URL")).rstrip("/")
    if base_url == "https://api.openai.com/v1" and not api_key.startswith("sk-"):
        return "OpenAI 官方 API Key 通常应以 sk- 开头"
    if len(api_key) < 20:
        return "API Key 长度过短"
    return None


def analyze_corpus(corpus: str) -> Dict[str, Any]:
    """分析语料，提取关键信息。"""
    lower = corpus.lower()
    
    analysis = {
        "study_type": None,
        "readiness_level": "Level 0: 信息不足",
        "missing_items": [],
        "evidence_markers": [],
        "hallucination_risks": [],
        "sci_compliance_score": 0,
    }
    
    # 研究类型检测
    if any(k in lower for k in ["临床", "患者", "randomized", "trial", "clinical"]):
        analysis["study_type"] = "临床研究"
    elif any(k in lower for k in ["动物", "rat", "mouse", "in vivo", "动物实验"]):
        analysis["study_type"] = "转化医学（动物实验）"
    elif any(k in lower for k in ["cell", "in vitro", "细胞", "体外"]):
        analysis["study_type"] = "体外细胞实验"
    elif any(k in lower for k in ["review", "综述", "meta"]):
        analysis["study_type"] = "综述类研究"
    else:
        analysis["study_type"] = "医学研究"
    
    # 检测关键内容的存在
    has_methods = any(k in corpus for k in ["方法", "实验", "制备", "表征", "Materials", "Methods"])
    has_results = any(k in corpus for k in ["结果", "结论", "显著", "p <", "p<", "Results"])
    has_ethics = any(k in corpus for k in ["伦理", "审批", "IRB", "IACUC", "consent", "ethics"])
    has_references = "参考文献" in corpus or re.search(r"\[\d+\]", corpus)
    has_numeric_data = bool(re.search(r"\d+\s*±\s*\d+|\d+%|n\s*=\s*\d+", corpus))
    
    # 缺失项检测
    if not has_methods:
        analysis["missing_items"].append("❌ 缺少详细方法描述")
    if not has_results and not has_numeric_data:
        analysis["missing_items"].append("❌ 缺少实验结果数据")
    if not has_ethics:
        analysis["missing_items"].append("⚠️ 缺少伦理批准信息")
    if not has_references:
        analysis["missing_items"].append("⚠️ 缺少参考文献")
    
    # 证据标记
    if has_numeric_data:
        numeric_values = re.findall(r"\d+\.?\d*", corpus)[:10]
        analysis["evidence_markers"].append(f"✓ 检测到数值数据: {', '.join(numeric_values[:5])}")
    if has_methods:
        analysis["evidence_markers"].append("✓ 检测到方法描述")
    if has_ethics:
        analysis["evidence_markers"].append("✓ 检测到伦理信息")
    
    # 幻觉风险
    if "假设" in corpus or "推测" in corpus:
        analysis["hallucination_risks"].append("⚠️ 检测到假设/推测语言，需确保不写成结果")
    if not has_numeric_data:
        analysis["hallucination_risks"].append("⚠️ 缺少具体数据，生成时需注意使用 [待补充] 占位符")
    
    # 就绪级别
    if has_methods and (has_results or has_numeric_data):
        analysis["readiness_level"] = "Level 1: 可生成部分草稿"
        analysis["sci_compliance_score"] = 40
    if has_methods and (has_results or has_numeric_data) and has_ethics and has_references:
        analysis["readiness_level"] = "Level 2: 可生成完整草稿"
        analysis["sci_compliance_score"] = 70
    if has_methods and has_results and has_ethics and has_references and any(k in corpus for k in ["目标", "目的", "objective"]):
        analysis["readiness_level"] = "Level 3: 语料较完整"
        analysis["sci_compliance_score"] = 85
    
    return analysis


def generate_gap_report(corpus: str, generated_paper: str, analysis: Dict) -> Dict[str, Any]:
    """生成与发表 SCI 标准的差距报告。"""
    gap_report = {
        "overall_score": analysis["sci_compliance_score"],
        "readiness": analysis["readiness_level"],
        "gaps": [],
        "recommendations": [],
    }
    
    # 检查论文各部分完整性
    sections = ["Abstract", "Introduction", "Methods", "Results", "Discussion", "References"]
    for section in sections:
        if f"## {section}" not in generated_paper:
            gap_report["gaps"].append(f"缺少 {section} 部分")
        elif "[待补充]" in generated_paper and section in generated_paper[:generated_paper.find("[待补充]") + 100]:
            gap_report["gaps"].append(f"{section} 部分包含待补充占位符")
    
    # 建议
    if analysis["sci_compliance_score"] < 50:
        gap_report["recommendations"].append("📝 建议：语料信息不足，需要医生补充更多实验方法和结果数据")
        gap_report["recommendations"].append("📝 建议：确保提供具体的伦理批准号和参考文献")
    elif analysis["sci_compliance_score"] < 75:
        gap_report["recommendations"].append("📝 建议：补充缺失的统计数据和 p 值")
        gap_report["recommendations"].append("📝 建议：提供更详细的研究设计和分组信息")
    else:
        gap_report["recommendations"].append("✓ 语料较为完整，可进行进一步编辑和精化")
    
    gap_report["recommendations"].append("📝 建议：使用 de-ai-fy skill 移除 AI 痕迹")
    gap_report["recommendations"].append("📝 建议：运行 plagiarism-check 确保不存在抄袭")
    
    return gap_report


def generate_paper_with_safeguards(orchestrator: SciPaperOrchestrator, corpus: str) -> Dict[str, str]:
    """带防幻觉检查的论文生成。"""
    outputs = orchestrator.run_all_skills()
    
    # 后处理：添加防幻觉占位符
    for key in ["abstract", "introduction", "methods", "results", "discussion"]:
        if key in outputs:
            # 检查是否包含虚构的伦理号或参考文献
            if "Ethics approval" in outputs[key] and "[待补充]" not in outputs[key]:
                outputs[key] = outputs[key].replace(
                    "Ethics approval",
                    "Ethics approval [待补充: 请填入真实批准号]"
                )
    
    return outputs


def make_zip_archive(source_dir: Path) -> Path:
    """Zip a generated workflow directory for frontend download."""
    archive_base = source_dir.with_suffix("")
    zip_path = Path(shutil.make_archive(str(archive_base), "zip", root_dir=source_dir))
    return zip_path


def save_uploaded_figures(uploaded_figures, destination: Path) -> List[str]:
    """Persist uploaded figure/image files into outputs/figures."""
    destination.mkdir(parents=True, exist_ok=True)
    saved: List[str] = []
    allowed = {".png", ".jpg", ".jpeg", ".webp"}
    for idx, uploaded in enumerate(uploaded_figures or [], 1):
        suffix = Path(uploaded.name).suffix.lower()
        if suffix not in allowed:
            continue
        match = re.search(r"(?:figure|fig)[_\-\s]*(\d+)|\b(\d+)\b", Path(uploaded.name).stem, flags=re.I)
        number = int(match.group(1) or match.group(2)) if match else idx
        target = destination / f"figure{number}{suffix}"
        target.write_bytes(uploaded.getbuffer())
        saved.append(str(target))
    return saved


def uploaded_docx_has_images(uploaded_file) -> bool:
    if not uploaded_file or not uploaded_file.name.lower().endswith(".docx"):
        return False
    try:
        uploaded_file.seek(0)
        with zipfile.ZipFile(uploaded_file) as zf:
            return any(
                name.startswith("word/media/") and Path(name).suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}
                for name in zf.namelist()
            )
    except Exception:
        return False


def save_uploaded_corpus_temp(uploaded_file, corpus_text: str) -> str:
    suffix = Path(uploaded_file.name).suffix.lower() if uploaded_file else ".txt"
    if suffix == ".docx":
        uploaded_file.seek(0)
        tmp = tempfile.NamedTemporaryFile(mode="wb", suffix=".docx", delete=False)
        tmp.write(uploaded_file.getbuffer())
        tmp.close()
        return tmp.name
    tmp = tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False, encoding="utf-8")
    tmp.write(corpus_text)
    tmp.close()
    return tmp.name


def render_markdown_with_local_images(markdown_text: str, base_dir: Path) -> None:
    """Render Markdown while displaying run-local figure images in Streamlit."""
    markdown_text = ensure_text(markdown_text)
    base_dir = Path(base_dir)
    image_re = re.compile(r"!\[(.*?)\]\((figures/[^)]+\.(?:png|jpe?g|webp))\)", flags=re.I)
    cursor = 0
    for match in image_re.finditer(markdown_text or ""):
        before = markdown_text[cursor:match.start()].strip()
        if before:
            st.markdown(before)
        image_path = base_dir / match.group(2)
        if image_path.exists():
            st.image(str(image_path), caption=match.group(1), use_container_width=True)
            st.caption(f"image rendered: {match.group(2)}")
        else:
            st.warning("[FIGURE MISSING]")
            st.caption(f"image detected but missing: {match.group(2)}")
        cursor = match.end()
    rest = markdown_text[cursor:].strip()
    if rest:
        st.markdown(rest)


def build_manuscript_pdf(markdown_text: str, manuscript_dir: Path, output_path: Path) -> Path:
    """Export a readable PDF with embedded local figure images when ReportLab is available."""
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib.units import inch
        from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer
    except Exception as exc:
        raise RuntimeError("PDF export requires reportlab. Install with: pip install reportlab") from exc

    markdown_text = ensure_text(markdown_text)
    manuscript_dir = Path(manuscript_dir)
    output_path = Path(output_path)
    styles = getSampleStyleSheet()
    story = []
    image_re = re.compile(r"!\[(.*?)\]\((figures/[^)]+)\)")
    for raw_line in (markdown_text or "").splitlines():
        line = raw_line.strip()
        if not line:
            story.append(Spacer(1, 0.08 * inch))
            continue
        image_match = image_re.match(line)
        if image_match:
            image_path = manuscript_dir / image_match.group(2)
            if image_path.exists():
                story.append(Image(str(image_path), width=6.2 * inch, height=3.8 * inch, kind="proportional"))
            else:
                story.append(Paragraph("[FIGURE MISSING]", styles["Normal"]))
            story.append(Spacer(1, 0.08 * inch))
            continue
        clean = re.sub(r"^#{1,6}\s*", "", line)
        clean = re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", clean)
        style = styles["Title"] if raw_line.startswith("# ") else styles["Heading2"] if raw_line.startswith("## ") else styles["Normal"]
        story.append(Paragraph(clean, style))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    SimpleDocTemplate(str(output_path), pagesize=letter, rightMargin=54, leftMargin=54, topMargin=54, bottomMargin=54).build(story)
    return output_path


SECTION_LABELS = [
    ("title", "Title / 标题"),
    ("abstract", "Abstract / 摘要"),
    ("introduction", "Introduction / 引言"),
    ("methods", "Methods / 方法"),
    ("results", "Results / 结果"),
    ("discussion", "Discussion / 讨论"),
]


def init_section_workspace() -> None:
    if "section_workspace_en" not in st.session_state:
        st.session_state["section_workspace_en"] = {}
    if "section_workspace_zh" not in st.session_state:
        st.session_state["section_workspace_zh"] = {}
    if "section_saved" not in st.session_state:
        st.session_state["section_saved"] = {}


def prefill_section_workspace_once() -> None:
    if st.session_state.get("section_workspace_prefilled"):
        return
    for section_key, _label in SECTION_LABELS:
        content_en, content_zh = generate_section_content(section_key)
        st.session_state["section_workspace_en"].setdefault(section_key, content_en)
        st.session_state["section_workspace_zh"].setdefault(section_key, content_zh)
        st.session_state["section_saved"].setdefault(section_key, False)
    st.session_state["section_workspace_en"].setdefault("figures", local_audit_output("figure-legend", "en", "", ""))
    st.session_state["section_workspace_zh"].setdefault("figures", local_audit_output("figure-legend", "zh", "", ""))
    st.session_state["section_saved"].setdefault("figures", False)
    st.session_state["section_workspace_prefilled"] = True


def generate_section_content(section_key: str) -> tuple[str, str]:
    en_sections = corpus3_sections_en()
    zh_sections = corpus3_sections_zh()
    return en_sections.get(section_key, ""), zh_sections.get(section_key, "")


def render_section_editor(section_key: str, label: str) -> None:
    saved = st.session_state["section_saved"].get(section_key, False)
    status = "已保存" if saved else "未保存"
    with st.expander(f"{label}（{status}）", expanded=not saved):
        if not st.session_state["section_workspace_en"].get(section_key) and not st.session_state["section_workspace_zh"].get(section_key):
            content_en, content_zh = generate_section_content(section_key)
            st.session_state["section_workspace_en"][section_key] = content_en
            st.session_state["section_workspace_zh"][section_key] = content_zh

        col_a, col_b = st.columns([1, 1])
        with col_a:
            if st.button(f"生成 {label}", key=f"generate_{section_key}", use_container_width=True):
                content_en, content_zh = generate_section_content(section_key)
                st.session_state["section_workspace_en"][section_key] = content_en
                st.session_state["section_workspace_zh"][section_key] = content_zh
                st.session_state["section_saved"][section_key] = False
        with col_b:
            if st.button(f"确认保存 {label}", key=f"save_{section_key}", use_container_width=True):
                current_en = st.session_state["section_workspace_en"].get(section_key, "").strip()
                current_zh = st.session_state["section_workspace_zh"].get(section_key, "").strip()
                if not current_en and not current_zh:
                    st.warning(f"请先生成或填写 {label} 内容，再确认保存。")
                    st.session_state["section_saved"][section_key] = False
                else:
                    st.session_state["section_saved"][section_key] = True
                    st.success(f"{label} 已保存")

        current_en = st.session_state["section_workspace_en"].get(section_key, "")
        current_zh = st.session_state["section_workspace_zh"].get(section_key, "")
        if not current_en and not current_zh:
            st.info("尚未生成内容。请点击左侧生成按钮。")
        tabs = st.tabs(["English", "中文"])
        with tabs[0]:
            updated_en = st.text_area(
                f"{label} English",
                value=current_en,
                height=260 if section_key != "title" else 90,
                key=f"editor_en_{section_key}",
            )
            st.session_state["section_workspace_en"][section_key] = updated_en
        with tabs[1]:
            updated_zh = st.text_area(
                f"{label} 中文",
                value=current_zh,
                height=260 if section_key != "title" else 90,
                key=f"editor_zh_{section_key}",
            )
            st.session_state["section_workspace_zh"][section_key] = updated_zh


def render_figure_editor() -> None:
    section_key = "figures"
    saved = st.session_state["section_saved"].get(section_key, False)
    status = "已保存" if saved else "未保存"
    with st.expander(f"Figures / 图表与图注（{status}）", expanded=not saved):
        if not st.session_state["section_workspace_en"].get(section_key) and not st.session_state["section_workspace_zh"].get(section_key):
            st.session_state["section_workspace_en"][section_key] = local_audit_output("figure-legend", "en", "", "")
            st.session_state["section_workspace_zh"][section_key] = local_audit_output("figure-legend", "zh", "", "")

        col_a, col_b = st.columns([1, 1])
        with col_a:
            if st.button("生成 Figures / 图表与图注", key="generate_figures", use_container_width=True):
                st.session_state["section_workspace_en"][section_key] = local_audit_output("figure-legend", "en", "", "")
                st.session_state["section_workspace_zh"][section_key] = local_audit_output("figure-legend", "zh", "", "")
                st.session_state["section_saved"][section_key] = False
        with col_b:
            if st.button("确认保存 Figures / 图表与图注", key="save_figures", use_container_width=True):
                current_en = st.session_state["section_workspace_en"].get(section_key, "").strip()
                current_zh = st.session_state["section_workspace_zh"].get(section_key, "").strip()
                if not current_en and not current_zh:
                    st.warning("请先生成或填写 Figures / 图表与图注 内容，再确认保存。")
                    st.session_state["section_saved"][section_key] = False
                else:
                    st.session_state["section_saved"][section_key] = True
                    st.success("Figures / 图表与图注 已保存")

        tabs = st.tabs(["English", "中文"])
        with tabs[0]:
            st.session_state["section_workspace_en"][section_key] = st.text_area(
                "Figure legends English",
                value=st.session_state["section_workspace_en"].get(section_key, ""),
                height=260,
                key="editor_en_figures",
            )
        with tabs[1]:
            st.session_state["section_workspace_zh"][section_key] = st.text_area(
                "Figure legends 中文",
                value=st.session_state["section_workspace_zh"].get(section_key, ""),
                height=260,
                key="editor_zh_figures",
            )


def render_references_editor() -> None:
    section_key = "references"
    saved = st.session_state["section_saved"].get(section_key, False)
    status = "已保存" if saved else "未保存"
    with st.expander(f"References / 参考文献（{status}）", expanded=False):
        if not st.session_state["section_workspace_en"].get(section_key) and not st.session_state["section_workspace_zh"].get(section_key):
            st.session_state["section_workspace_en"][section_key] = "[Missing: import selected and verified references from the literature-review workbench.]"
            st.session_state["section_workspace_zh"][section_key] = "[缺失：请从文献综述工作台导入已选择并核验的参考文献。]"

        st.caption("可从文献综述工作台生成带编号的参考文献，也可在这里粘贴已核验参考文献。")
        col_a, col_b = st.columns([1, 1])
        with col_a:
            if st.button("生成参考文献占位", key="generate_references", use_container_width=True):
                placeholder_en = "[Missing: import selected and verified references from the literature-review workbench.]"
                placeholder_zh = "[缺失：请从文献综述工作台导入已选择并核验的参考文献。]"
                st.session_state["section_workspace_en"][section_key] = placeholder_en
                st.session_state["section_workspace_zh"][section_key] = placeholder_zh
                st.session_state["section_saved"][section_key] = False
        with col_b:
            if st.button("确认保存 References / 参考文献", key="save_references", use_container_width=True):
                current_en = st.session_state["section_workspace_en"].get(section_key, "").strip()
                current_zh = st.session_state["section_workspace_zh"].get(section_key, "").strip()
                if not current_en and not current_zh:
                    st.warning("请先生成或填写 References / 参考文献 内容，再确认保存。")
                    st.session_state["section_saved"][section_key] = False
                else:
                    st.session_state["section_saved"][section_key] = True
                    st.success("References / 参考文献 已保存")
        tabs = st.tabs(["English", "中文"])
        with tabs[0]:
            st.session_state["section_workspace_en"][section_key] = st.text_area(
                "References English",
                value=st.session_state["section_workspace_en"].get(section_key, ""),
                height=220,
                key="editor_en_references",
            )
        with tabs[1]:
            st.session_state["section_workspace_zh"][section_key] = st.text_area(
                "References 中文",
                value=st.session_state["section_workspace_zh"].get(section_key, ""),
                height=220,
                key="editor_zh_references",
            )


def build_confirmed_sections(language: str) -> Dict[str, str]:
    workspace_key = "section_workspace_en" if language == "en" else "section_workspace_zh"
    fallback = corpus3_sections_en() if language == "en" else corpus3_sections_zh()
    sections = {}
    for section_key, _label in SECTION_LABELS:
        sections[section_key] = st.session_state[workspace_key].get(section_key) or fallback.get(section_key, "")
    return sections


# ============================================================================
# Streamlit UI
# ============================================================================

def main():
    st.set_page_config(page_title="SCI 医学论文生成系统", layout="wide")
    
    # 标题
    st.title("🏥 SCI 医学论文自动生成系统")
    
    # ========================================================================
    # 侧边栏：配置
    # ========================================================================
    with st.sidebar:
        st.header("⚙️ 配置")
        mode = "local (演示)"
        api_key_input = ""
        base_url_input = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")
        
        target_journal = "Advanced Healthcare Materials"
    
    # ========================================================================
    # 主体：上传与分析
    # ========================================================================
    col1, _col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("📤 第一步：上传语料")
        uploaded_file = st.file_uploader(
            "上传医学研究语料 (DOCX / TXT)",
            type=["docx", "txt"]
        )
    
    if uploaded_file:
        # 加载语料
        corpus = load_corpus_from_file(uploaded_file)
        if st.session_state.get("uploaded_file_name") != uploaded_file.name:
            st.session_state["uploaded_file_name"] = uploaded_file.name
            st.session_state["section_workspace_en"] = {}
            st.session_state["section_workspace_zh"] = {}
            st.session_state["section_saved"] = {}
            st.session_state["section_workspace_prefilled"] = False
        
        analysis = analyze_corpus(corpus)

        # ====================================================================
        # Preflight journal standards
        # ====================================================================
        st.divider()
        st.subheader("🧭 生成前置：目标期刊规范与约束")
        st.caption("先检查 IMRaD、语言、图表、引文/参考文献、伦理合规等硬性要求，再生成初稿。")

        if st.button("生成目标期刊前置规范包", use_container_width=True):
            with st.spinner("正在生成目标期刊规范、约束和优秀论文参考元数据..."):
                try:
                    preflight_timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    preflight_dir = Path.cwd() / "output" / f"frontend_preflight_{preflight_timestamp}"
                    write_preflight_bundle(corpus, target_journal, preflight_dir)
                    report_text = (preflight_dir / "journal_preflight_report.md").read_text(encoding="utf-8")
                    zip_path = make_zip_archive(preflight_dir)
                    st.success("✓ 前置规范包已生成")
                    st.write(f"**输出目录：** `{preflight_dir}`")
                    st.markdown(report_text)
                    st.download_button(
                        "下载前置规范包",
                        data=zip_path.read_bytes(),
                        file_name=zip_path.name,
                        mime="application/zip",
                    )
                except Exception as e:
                    st.error(f"❌ 前置规范包生成失败：{str(e)}")
                    st.info("若 PubMed/NCBI 限流，可稍后重试；核心规范报告仍可本地生成。")
        
        # ====================================================================
        # Explicit Skill Pipeline Workflow
        # ====================================================================
        st.divider()
        st.subheader("🧠 新版：真正按 Skill 流水线生成")
        st.caption("先做 intake / gap / evidence map，再分 section 调用不同 Skill，最后输出审稿式 audit。适合验证是否真的用了 Skill。")
        if get_deepseek_config is not None:
            ds_cfg = get_deepseek_config(require_key=False)
            st.info(
                "Current LLM provider: DeepSeek\n\n"
                f"Model intro: {ds_cfg.get('model_intro', 'deepseek-chat')}\n\n"
                f"Model review: {ds_cfg.get('model_review', 'deepseek-chat')}\n\n"
                f"Execution mode: {'real_api' if ds_cfg.get('api_key') else 'deepseek_unavailable'}"
            )

        skill_cols = st.columns(3)
        with skill_cols[0]:
            skill_mode = st.selectbox("Skill 运行模式", ["deepseek"], index=0, help="当前主流程固定使用 DeepSeek real_api；不可用时直接阻断生成。")
        with skill_cols[1]:
            skill_journal = st.text_input("目标期刊", value="American Journal of Sports Medicine")
        with skill_cols[2]:
            skill_model = st.text_input("模型名", value=(get_deepseek_config(require_key=False).get("model_intro", "deepseek-chat") if get_deepseek_config is not None else "deepseek-chat"))

        if st.button("运行新版 Skill Pipeline", use_container_width=True):
            if run_skill_pipeline is None:
                st.error("新版 Skill Pipeline 脚本未成功导入，请检查 scripts/skill_pipeline_orchestrator.py。")
            else:
                with st.spinner("正在按 Skill 流水线执行：intake → evidence map → section skills → audit → assembly..."):
                    tmp_path = None
                    try:
                        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False, encoding="utf-8") as f:
                            f.write(corpus)
                            tmp_path = f.name
                        selected_api_key = clean_api_key(api_key_input) or clean_api_key(os.environ.get("OPENAI_API_KEY"))
                        selected_base_url = clean_base_url(base_url_input)
                        out_dir = run_skill_pipeline(
                            corpus_path=tmp_path,
                            target_journal=skill_journal,
                            mode=skill_mode,
                            api_key=selected_api_key,
                            base_url=selected_base_url,
                            model=skill_model,
                        )
                        full_paper = (out_dir / "12_full_paper.md").read_text(encoding="utf-8")
                        audit = (out_dir / "11_reviewer_hallucination_audit.md").read_text(encoding="utf-8")
                        evidence_map = (out_dir / "01_evidence_map.md").read_text(encoding="utf-8")
                        zip_path = make_zip_archive(out_dir)

                        st.success("✓ 新版 Skill Pipeline 已完成")
                        st.write(f"**输出目录：** `{out_dir}`")
                        tabs = st.tabs(["完整初稿", "证据映射", "审稿/Audit"])
                        with tabs[0]:
                            st.markdown(full_paper)
                        with tabs[1]:
                            st.markdown(evidence_map)
                        with tabs[2]:
                            st.markdown(audit)
                        dl1, dl2 = st.columns(2)
                        with dl1:
                            st.download_button("下载新版完整初稿", full_paper, file_name="skill_full_paper.md", mime="text/markdown")
                        with dl2:
                            st.download_button("下载新版 Skill 全部输出", zip_path.read_bytes(), file_name=zip_path.name, mime="application/zip")
                    except Exception as e:
                        st.error("DeepSeek API unavailable. Draft generation was blocked. Please check DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL, model name, balance, or network.")
                        st.caption(str(e))
                    finally:
                        if tmp_path and os.path.exists(tmp_path):
                            os.remove(tmp_path)

        # ====================================================================
        # Legacy single-draft workflow (hidden from frontend)
        # ====================================================================
        if False and st.button("生成论文初稿", use_container_width=True):
            with st.spinner("正在调用 Skills 生成论文..."):
                try:
                    # 确定模式 + API Key 检查
                    actual_mode = {
                        "local (演示)": "local",
                        "auto (OpenAI 优先)": "auto",
                        "openai (强制)": "openai",
                    }[mode]
                    selected_api_key = clean_api_key(api_key_input) or clean_api_key(os.environ.get("OPENAI_API_KEY"))
                    selected_base_url = clean_base_url(base_url_input)
                    previous_base_url = os.environ.get("OPENAI_BASE_URL")
                    os.environ["OPENAI_BASE_URL"] = selected_base_url
                    key_problem = api_key_problem(selected_api_key)
                    
                    # 强制 OpenAI 模式下没有 API Key 的情况
                    if actual_mode == "openai" and key_problem:
                        st.error(f"❌ OpenAI API Key 无法使用：{key_problem}。")
                        st.info("请在左侧输入有效的 OpenAI API Key，或选择 local / auto 模式。")
                        st.stop()
                    
                    # Auto 模式下如果没有 API Key，提示将使用本地模式
                    if actual_mode == "auto" and key_problem:
                        st.info(f"ℹ️ {key_problem}，将使用本地演示模式生成论文。")
                        actual_mode = "local"
                        selected_api_key = None
                    
                    # 保存语料到临时文件
                    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False, encoding="utf-8") as f:
                        f.write(corpus)
                        corpus_path = f.name
                    
                    try:
                        # 创建编排器
                        orchestrator = SciPaperOrchestrator(
                            corpus_path=corpus_path,
                            mode=actual_mode,
                            api_key=selected_api_key,
                            base_url=selected_base_url,
                        )
                        
                        # 生成论文
                        outputs = generate_paper_with_safeguards(orchestrator, corpus)
                        
                        # 显示生成结果
                        st.success("✓ 论文初稿已生成！")
                        
                        # 各部分展示
                        tabs = st.tabs(["标题", "摘要", "引言", "方法", "结果", "讨论", "完整论文"])
                        
                        with tabs[0]:
                            st.write(outputs.get("title", "[待补充]"))
                        
                        with tabs[1]:
                            st.write(outputs.get("abstract", "[待补充]"))
                        
                        with tabs[2]:
                            st.write(outputs.get("introduction", "[待补充]"))
                        
                        with tabs[3]:
                            st.write(outputs.get("methods", "[待补充]"))
                        
                        with tabs[4]:
                            st.write(outputs.get("results", "[待补充]"))
                        
                        with tabs[5]:
                            st.write(outputs.get("discussion", "[待补充]"))
                        
                        with tabs[6]:
                            st.write(outputs.get("full_paper", "[待补充]"))
                        
                        # ================================================
                        # 第四步：差距报告
                        # ================================================
                        st.divider()
                        st.subheader("📋 第四步：SCI 符合度评估与差距报告")
                        
                        gap_report = generate_gap_report(
                            corpus,
                            outputs.get("full_paper", ""),
                            analysis
                        )
                        
                        col1, col2 = st.columns([1, 2])
                        with col1:
                            st.metric("总体符合度", f"{gap_report['overall_score']}/100")
                        with col2:
                            st.write(f"**就绪状态：** {gap_report['readiness']}")
                        
                        if gap_report["gaps"]:
                            st.write("**🔴 与 SCI 标准的差距：**")
                            for gap in gap_report["gaps"]:
                                st.write(f"- {gap}")
                        
                        if gap_report["recommendations"]:
                            st.write("**💡 改进建议：**")
                            for rec in gap_report["recommendations"]:
                                st.write(f"- {rec}")
                        
                        # ================================================
                        # 导出功能
                        # ================================================
                        st.divider()
                        st.subheader("📥 导出")
                        
                        # 生成 Markdown 格式
                        export_content = f"""
# {outputs.get("title", "[待补充]")}

## SCI 符合度评分: {gap_report['overall_score']}/100
## 就绪状态: {gap_report['readiness']}

---

## 差距与建议

### 与 SCI 标准的差距
{chr(10).join(['- ' + gap for gap in gap_report['gaps']])}

### 改进建议
{chr(10).join(['- ' + rec for rec in gap_report['recommendations']])}

---

{outputs.get("full_paper", "[待补充]")}
                        """.strip()
                        
                        st.download_button(
                            label="📄 下载 Markdown 初稿",
                            data=export_content,
                            file_name="sci_paper_draft.md",
                            mime="text/markdown"
                        )
                    
                    finally:
                        if previous_base_url is None:
                            os.environ.pop("OPENAI_BASE_URL", None)
                        else:
                            os.environ["OPENAI_BASE_URL"] = previous_base_url
                        # 清理临时文件
                        if os.path.exists(corpus_path):
                            os.remove(corpus_path)
                
                except Exception as e:
                    st.error(f"❌ 生成出错: {str(e)}")
                    st.write("请确保：")
                    st.write("1. 语料包含足够的研究信息")
                    st.write("2. 如选择 OpenAI 模式，API Key 有效")
                    st.write("3. 网络连接正常")

        # ====================================================================
        # Section-by-section manuscript workspace
        # ====================================================================
        st.divider()
        st.subheader("🧩 SCI 各部分生成与确认")
        st.caption("逐个展开生成、编辑并确认保存；最后按 SCI 规范整合为完整初稿。")

        init_section_workspace()
        prefill_section_workspace_once()
        action_cols = st.columns(2)
        with action_cols[0]:
            if st.button("一键生成全部部分", use_container_width=True):
                for section_key, _label in SECTION_LABELS:
                    content_en, content_zh = generate_section_content(section_key)
                    st.session_state["section_workspace_en"][section_key] = content_en
                    st.session_state["section_workspace_zh"][section_key] = content_zh
                    st.session_state["section_saved"][section_key] = False
                st.session_state["section_workspace_en"]["figures"] = local_audit_output("figure-legend", "en", "", "")
                st.session_state["section_workspace_zh"]["figures"] = local_audit_output("figure-legend", "zh", "", "")
                st.session_state["section_saved"]["figures"] = False
                st.success("全部部分已生成，可逐项确认保存。")
        with action_cols[1]:
            if st.button("一键确认保存全部", use_container_width=True):
                for section_key, _label in SECTION_LABELS:
                    if st.session_state["section_workspace_en"].get(section_key) or st.session_state["section_workspace_zh"].get(section_key):
                        st.session_state["section_saved"][section_key] = True
                for section_key in ["figures", "references"]:
                    if st.session_state["section_workspace_en"].get(section_key) or st.session_state["section_workspace_zh"].get(section_key):
                        st.session_state["section_saved"][section_key] = True
                st.success("已保存当前已生成的全部部分。")

        for section_key, label in SECTION_LABELS:
            render_section_editor(section_key, label)
        render_figure_editor()
        render_references_editor()

        st.divider()
        if st.button("生成论文初稿", use_container_width=True):
            sections_en = build_confirmed_sections("en")
            sections_zh = build_confirmed_sections("zh")
            full_en = synthesize_full_paper(sections_en, "en")
            full_zh = synthesize_full_paper(sections_zh, "zh")

            references_en = st.session_state["section_workspace_en"].get("references", "")
            references_zh = st.session_state["section_workspace_zh"].get("references", "")
            if references_en:
                full_en = re.sub(r"\[Missing: import the verified reference list.*?\]", references_en, full_en)
            if references_zh:
                full_zh = re.sub(r"\[缺失：请从原始文献库导入已核验参考文献.*?\]", references_zh, full_zh)

            draft_timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            draft_dir = Path.cwd() / "output" / f"frontend_section_draft_{draft_timestamp}"
            draft_dir.mkdir(parents=True, exist_ok=True)
            (draft_dir / "full_paper_en.md").write_text(full_en, encoding="utf-8")
            (draft_dir / "full_paper_zh.md").write_text(full_zh, encoding="utf-8")
            (draft_dir / "section_workspace_en.json").write_text(
                json.dumps(st.session_state["section_workspace_en"], ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            (draft_dir / "section_workspace_zh.json").write_text(
                json.dumps(st.session_state["section_workspace_zh"], ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            zip_path = make_zip_archive(draft_dir)

            st.success("✓ 论文初稿已整合生成")
            st.write(f"**输出目录：** `{draft_dir}`")
            tabs = st.tabs(["英文完整稿", "中文完整稿"])
            with tabs[0]:
                st.markdown(full_en)
            with tabs[1]:
                st.markdown(full_zh)
            dl1, dl2, dl3 = st.columns(3)
            with dl1:
                st.download_button("下载英文初稿", full_en, file_name="full_paper_en.md", mime="text/markdown")
            with dl2:
                st.download_button("下载中文初稿", full_zh, file_name="full_paper_zh.md", mime="text/markdown")
            with dl3:
                st.download_button("下载全部工作区内容", zip_path.read_bytes(), file_name=zip_path.name, mime="application/zip")

        # ====================================================================
        # Literature review workbench
        # ====================================================================
        st.divider()
        st.subheader("📚 文献综述工作台")
        st.caption("根据上传语料生成检索式，查询 PubMed，勾选文献后生成文献综述和证据矩阵。也可粘贴自有文献摘要或链接。")

        if "literature_items" not in st.session_state:
            st.session_state["literature_items"] = []
        if "literature_queries" not in st.session_state:
            st.session_state["literature_queries"] = build_pubmed_queries(corpus)

        with st.expander("1. 检索式", expanded=True):
            default_queries = "\n".join(st.session_state["literature_queries"])
            query_text = st.text_area(
                "PubMed 检索式（每行一个，可编辑）",
                value=default_queries,
                height=130,
            )
            retmax_per_query = st.slider("每条检索式最多返回文献数", 2, 12, 5)
            if st.button("查询 PubMed 文献", use_container_width=True):
                queries = [line.strip() for line in query_text.splitlines() if line.strip()]
                st.session_state["literature_queries"] = queries
                with st.spinner("正在查询 PubMed..."):
                    try:
                        items = search_pubmed_queries(queries, retmax_per_query=retmax_per_query)
                        st.session_state["literature_items"] = literature_items_to_dicts(items)
                        st.success(f"✓ 已获取 {len(items)} 篇 PubMed 文献")
                    except Exception as e:
                        st.error(f"❌ PubMed 查询失败：{str(e)}")
                        if "429" in str(e) or "Too Many Requests" in str(e):
                            st.info("PubMed 官方接口限流了。请等待 1-2 分钟后重试，或减少检索式/返回文献数。系统已加入限速和自动重试。")
                        else:
                            st.info("可以稍后重试，或先使用下方“自有文献/链接”手动加入文献。")

        with st.expander("2. 自有文献 / 链接", expanded=False):
            user_links = st.text_area(
                "粘贴文献链接（每行一个，支持 PubMed 链接自动读取 PMID）",
                height=90,
                placeholder="https://pubmed.ncbi.nlm.nih.gov/xxxxxxx/",
            )
            user_ref_text = st.text_area(
                "粘贴文献题名 + 摘要 / 笔记",
                height=150,
                placeholder="第一行写题名，后面粘贴摘要或关键内容。",
            )
            uploaded_refs = st.file_uploader(
                "上传自有文献摘要/笔记（TXT/DOCX，可多选）",
                type=["txt", "docx"],
                accept_multiple_files=True,
                key="literature_ref_uploads",
            )
            if st.button("加入自有文献", use_container_width=True):
                current = literature_items_from_dicts(st.session_state["literature_items"])
                added = 0
                for link in [line.strip() for line in user_links.splitlines() if line.strip()]:
                    try:
                        current.append(parse_link_reference(link))
                        added += 1
                    except Exception as e:
                        st.warning(f"链接读取失败，已跳过：{link} ({e})")
                if user_ref_text.strip():
                    current.append(parse_user_reference_text(user_ref_text, source_name="User pasted"))
                    added += 1
                for ref_file in uploaded_refs or []:
                    text = load_corpus_from_file(ref_file)
                    if text.strip():
                        current.append(parse_user_reference_text(text, source_name=f"Upload: {ref_file.name}"))
                        added += 1
                st.session_state["literature_items"] = literature_items_to_dicts(current)
                st.success(f"✓ 已加入 {added} 条自有文献")

        items = literature_items_from_dicts(st.session_state["literature_items"])
        if items:
            st.write("**3. 选择纳入综述的文献**")
            selected_indices = []
            for idx, item in enumerate(items):
                title = safe_get_lit_field(item, "title", "Untitled")
                year = safe_get_lit_field(item, "year", "")
                journal = safe_get_lit_field(item, "journal", "") or safe_get_lit_field(item, "source", "")
                source = safe_get_lit_field(item, "source", "")
                uid = safe_get_lit_field(item, "uid", "")
                authors = safe_get_lit_field(item, "authors", "")
                url = safe_get_lit_field(item, "url", "")
                abstract = safe_get_lit_field(item, "abstract", "")
                label = f"{idx + 1}. {title} ({year}) - {journal}"
                with st.container(border=True):
                    checked = st.checkbox(label, value=bool(safe_get_lit_field(item, "selected", False)), key=f"lit_select_{source}_{uid}_{idx}")
                    if checked:
                        selected_indices.append(idx)
                    st.caption(f"{authors} | {source} {uid}")
                    if url:
                        st.markdown(f"[打开文献链接]({url})")
                    abstract_preview = abstract[:700] + ("..." if len(abstract) > 700 else "")
                    st.write(abstract_preview)

            selected_items = [items[i] for i in selected_indices]
            st.write(f"**已选择：** {len(selected_items)} 篇")

            if st.button("基于已选文献生成文献综述", use_container_width=True):
                if not selected_items:
                    st.warning("请至少选择 1 篇文献。")
                else:
                    review_en = generate_literature_review(corpus, selected_items, language="en")
                    review_zh = generate_literature_review(corpus, selected_items, language="zh")
                    matrix = generate_evidence_matrix(selected_items)

                    lit_timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    lit_dir = Path.cwd() / "output" / f"frontend_literature_review_{lit_timestamp}"
                    lit_dir.mkdir(parents=True, exist_ok=True)
                    (lit_dir / "literature_review_en.md").write_text(review_en, encoding="utf-8")
                    (lit_dir / "literature_review_zh.md").write_text(review_zh, encoding="utf-8")
                    (lit_dir / "evidence_matrix.md").write_text(matrix, encoding="utf-8")
                    (lit_dir / "selected_literature.json").write_text(
                        json.dumps(literature_items_to_dicts(selected_items), ensure_ascii=False, indent=2),
                        encoding="utf-8",
                    )
                    lit_zip = make_zip_archive(lit_dir)

                    st.success("✓ 文献综述已生成")
                    st.write(f"**输出目录：** `{lit_dir}`")
                    lit_tabs = st.tabs(["英文综述", "中文综述", "证据矩阵"])
                    with lit_tabs[0]:
                        st.markdown(review_en)
                    with lit_tabs[1]:
                        st.markdown(review_zh)
                    with lit_tabs[2]:
                        st.markdown(matrix)

                    dl1, dl2, dl3 = st.columns(3)
                    with dl1:
                        st.download_button("下载英文综述", review_en, file_name="literature_review_en.md", mime="text/markdown")
                    with dl2:
                        st.download_button("下载中文综述", review_zh, file_name="literature_review_zh.md", mime="text/markdown")
                    with dl3:
                        st.download_button("下载综述工作台全部结果", lit_zip.read_bytes(), file_name=lit_zip.name, mime="application/zip")
        else:
            st.info("暂无文献。请先查询 PubMed，或加入自有文献/链接。")


def de_ai_polish(text: str) -> str:
    """Light local cleanup for common AI-flavored phrasing."""
    replacements = {
        "It is worth noting that ": "",
        "It should be noted that ": "",
        "In conclusion, ": "",
        "Overall, ": "",
        "This study aims to": "This study evaluated",
        "plays an important role in": "is involved in",
        "the results showed that": "the results showed",
        "The available evidence supports": "The data support",
    }
    polished = text
    for old, new in replacements.items():
        polished = polished.replace(old, new)
    polished = re.sub(r"\n{3,}", "\n\n", polished)
    polished = re.sub(r"[ \t]+", " ", polished)
    return polished.strip()


def build_quantitative_results(corpus: str, evidence_map: str = "") -> str:
    corpus = ensure_text(corpus)
    evidence_map = ensure_text(evidence_map)
    numbers = re.findall(
        r"(?:n\s*=\s*\d+|\d+(?:\.\d+)?\s*(?:%|±|mg|mm|cm|kg|g|weeks?|months?|days?|h|μm|um)|P\s*[<=>]\s*0?\.\d+)",
        corpus + "\n" + evidence_map,
        flags=re.I,
    )
    unique_numbers = []
    for value in numbers:
        if value not in unique_numbers:
            unique_numbers.append(value)
    number_line = "; ".join(unique_numbers[:30]) if unique_numbers else "[Pending author input: exact sample sizes, descriptive statistics, effect sizes, confidence intervals, and P values.]"
    return f"""# Results Quantitative Writing

## English
The quantitative Results section should report outcomes in the same order as the Methods and figures. Evidence currently available for numerical reporting includes: {number_line}

Report each primary endpoint with group-level summary statistics, between-group comparison, confidence interval where available, and exact P value. Avoid introducing any value that is not present in the corpus or verified source tables.

## 中文
结果部分应按 Methods 和图表顺序报告。当前可用于定量写作的数值证据包括：{number_line}

每个主要终点建议报告组别统计量、组间比较、可信区间（如有）和精确 P 值。不得写入语料或已核验表格中不存在的数值。
"""


def build_reviewer_loop(full_paper: str, audit: str, analysis: Dict[str, Any]) -> str:
    return f"""# Reviewer Loop

## Major Revision Targets
- Confirm ethics approval/IACUC number and reporting guideline compliance.
- Verify raw quantitative tables against every Results claim.
- Add complete references before submission-level editing.
- Tighten clinical or translational claims if the study is preclinical.

## Readiness
- Current score: {analysis.get("sci_compliance_score", 0)}/100
- Current level: {analysis.get("readiness_level", "Unknown")}

## Hallucination Audit Summary
{audit}

## Author Response Workspace
1. Reviewer concern:
2. Manuscript change:
3. Evidence source:
4. Remaining limitation:
"""


def write_text_output(out_dir: Path, name: str, content: str) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / name
    path.write_text(content, encoding="utf-8")
    return path


def main_v2():
    st.set_page_config(page_title="SCI 论文智能工作台", layout="wide")
    st.title("SCI 论文智能工作台")
    st.caption("按投稿前流程组织：文献证据、Skill 流水线初稿、审稿循环与幻觉审计。")

    with st.sidebar:
        st.header("投稿设置")
        target_journal = st.text_input("目标期刊", value="American Journal of Sports Medicine")
        st.caption("模型与接口配置已在后台处理，前端只保留论文工作流。")

    skill_mode = "local"
    skill_model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
    base_url_input = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")
    api_key_input = os.environ.get("OPENAI_API_KEY", "")

    with st.expander("① 上传研究语料", expanded=True):
        uploaded_file = st.file_uploader("上传论文语料（DOCX / TXT）", type=["docx", "txt"])
        uploaded_figures = st.file_uploader(
            "可选：如 DOCX 未包含图片，可在此补充上传 Figure 图片（PNG / JPG / JPEG / WEBP，可多选）",
            type=["png", "jpg", "jpeg", "webp"],
            accept_multiple_files=True,
            key="v2_figure_uploads",
        )
        image_context_text = st.text_area("图片说明 / 图注 / 面板信息", height=120)
        table_results_text = st.text_area("表格结果 / 关键定量数据", height=120)
        journal_context_text = st.text_area("目标期刊格式要求", height=90)
    if not uploaded_file:
        st.info("请先上传语料文件，随后进入 3 个论文生成模块。")
        return

    corpus = load_corpus_from_file(uploaded_file)
    analysis = analyze_corpus(corpus)
    if st.session_state.get("uploaded_file_name_v2") != uploaded_file.name:
        st.session_state["uploaded_file_name_v2"] = uploaded_file.name
        st.session_state["literature_items"] = []
        st.session_state["literature_queries"] = build_pubmed_queries(corpus)

    status_cols = st.columns(3)
    status_cols[0].metric("语料就绪度", analysis.get("readiness_level", "Unknown"))
    status_cols[1].metric("SCI 完整度评分", f"{analysis.get('sci_compliance_score', 0)}/100")
    status_cols[2].metric("语料长度", f"{len(corpus):,} 字符")

    with st.expander("② 文献筛选与文献综述", expanded=False):
        if "literature_queries" not in st.session_state:
            st.session_state["literature_queries"] = build_pubmed_queries(corpus)
        if "literature_items" not in st.session_state:
            st.session_state["literature_items"] = []

        query_text = st.text_area("PubMed 检索式（每行一个，可编辑）", value="\n".join(st.session_state["literature_queries"]), height=120)
        retmax_per_query = st.slider("每条检索式最多返回文献数", 2, 12, 5)
        if st.button("检索 PubMed 文献", use_container_width=True):
            queries = [line.strip() for line in query_text.splitlines() if line.strip()]
            st.session_state["literature_queries"] = queries
            with st.spinner("正在检索 PubMed..."):
                try:
                    items, lit_audit = search_and_rerank_pubmed(corpus, queries, retmax_per_query=retmax_per_query)
                    st.session_state["literature_items"] = literature_items_to_dicts(items)
                    st.session_state["last_literature_audit"] = lit_audit
                    st.success(f"已筛选出 {len(items)} 条高相关文献。")
                except Exception as e:
                    st.error(f"PubMed 检索失败：{e}")

        st.markdown("**加入自有文献**")
        user_links = st.text_area("文献链接（每行一个）", height=80, placeholder="https://pubmed.ncbi.nlm.nih.gov/xxxxxxx/")
        user_ref_text = st.text_area("粘贴文献题名、摘要或笔记", height=120)
        uploaded_refs = st.file_uploader("上传文献摘要/笔记（TXT/DOCX，可多选）", type=["txt", "docx"], accept_multiple_files=True, key="v2_literature_ref_uploads")
        if st.button("加入自有文献", use_container_width=True):
            current = literature_items_from_dicts(st.session_state["literature_items"])
            added = 0
            for link in [line.strip() for line in user_links.splitlines() if line.strip()]:
                try:
                    current.append(parse_link_reference(link))
                    added += 1
                except Exception as e:
                    st.warning(f"已跳过无法读取的链接：{link}（{e}）")
            if user_ref_text.strip():
                current.append(parse_user_reference_text(user_ref_text, source_name="User pasted"))
                added += 1
            for ref_file in uploaded_refs or []:
                text = load_corpus_from_file(ref_file)
                if text.strip():
                    current.append(parse_user_reference_text(text, source_name=f"Upload: {ref_file.name}"))
                    added += 1
            st.session_state["literature_items"] = literature_items_to_dicts(current)
            st.success(f"已加入 {added} 条自有文献。")

        items = literature_items_from_dicts(st.session_state["literature_items"])
        selected_indices = []
        for idx, item in enumerate(items):
            with st.container(border=True):
                title = safe_get_lit_field(item, "title", "Untitled")
                year = safe_get_lit_field(item, "year", "")
                journal = safe_get_lit_field(item, "journal", "") or safe_get_lit_field(item, "source", "")
                source = safe_get_lit_field(item, "source", "")
                uid = safe_get_lit_field(item, "uid", "")
                authors = safe_get_lit_field(item, "authors", "")
                url = safe_get_lit_field(item, "url", "")
                abstract = safe_get_lit_field(item, "abstract", "")
                label = f"{idx + 1}. {title} ({year}) - {journal}"
                checked = st.checkbox(label, value=bool(safe_get_lit_field(item, "selected", False)), key=f"v2_lit_select_{source}_{uid}_{idx}")
                if checked:
                    selected_indices.append(idx)
                st.caption(f"{authors} | {source} {uid}")
                if url:
                    st.markdown(f"[打开文献链接]({url})")
                if st.checkbox("显示摘要 / 详情", value=False, key=f"v2_lit_detail_{source}_{uid}_{idx}"):
                    st.write(abstract[:700] + ("..." if len(abstract) > 700 else ""))

        selected_items = [items[i] for i in selected_indices]
        if st.button("生成文献综述与证据矩阵", use_container_width=True):
            if not selected_items:
                st.warning("请至少选择 1 篇文献。")
            else:
                review_en = generate_literature_review(corpus, selected_items, language="en")
                review_zh = generate_literature_review(corpus, selected_items, language="zh")
                lit_audit = generate_literature_audit(corpus, selected_items)
                matrix = generate_evidence_matrix(selected_items)
                lit_dir = Path.cwd() / "output" / f"sci_agent_literature_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                write_text_output(lit_dir, "literature_review_en.md", review_en)
                write_text_output(lit_dir, "literature_review_zh.md", review_zh)
                write_text_output(lit_dir, "literature_reviewer_audit.md", lit_audit)
                write_text_output(lit_dir, "evidence_matrix.md", matrix)
                write_text_output(lit_dir, "selected_literature.json", json.dumps(literature_items_to_dicts(selected_items), ensure_ascii=False, indent=2))
                st.session_state["last_literature_dir"] = str(lit_dir)
                st.session_state["last_literature_review_en"] = review_en
                st.session_state["last_literature_review_zh"] = review_zh
                st.session_state["last_literature_audit"] = lit_audit
                st.session_state["last_selected_literature_json"] = json.dumps(literature_items_to_dicts(selected_items), ensure_ascii=False, indent=2)
                st.session_state["last_evidence_matrix"] = matrix
                st.success(f"文献综述已生成：{lit_dir}")

        if st.session_state.get("last_literature_review_en"):
            tabs = st.tabs(["英文综述", "中文综述", "证据矩阵", "文献审计"])
            tabs[0].markdown(st.session_state["last_literature_review_en"])
            tabs[1].markdown(st.session_state["last_literature_review_zh"])
            tabs[2].markdown(st.session_state["last_evidence_matrix"])
            tabs[3].markdown(st.session_state.get("last_literature_audit", ""))

    with st.expander("③ 生成SCI论文初稿", expanded=False):
        st.write("输出 intake、证据映射、中英文论文初稿、Results 定量写作、Reviewer Loop、幻觉审计和去 AI 味版本。")
        if st.button("运行 Skill 流水线并生成论文初稿", use_container_width=True):
            if run_skill_pipeline is None:
                st.error("Skill Pipeline 不可用，请检查 scripts/skill_pipeline_orchestrator.py。")
            else:
                tmp_path = None
                with st.spinner("正在按 Skill 流水线生成论文初稿..."):
                    try:
                        figure_upload_dir = Path.cwd() / "outputs" / "figures"
                        docx_has_images = uploaded_docx_has_images(uploaded_file)
                        saved_figure_paths = [] if docx_has_images else save_uploaded_figures(uploaded_figures, figure_upload_dir)
                        tmp_path = save_uploaded_corpus_temp(uploaded_file, corpus)
                        if docx_has_images:
                            st.info("已检测到 DOCX 内嵌图片：将优先自动提取 Figure 图片。")
                        elif saved_figure_paths:
                            st.info("DOCX 未检测到内嵌图片：将使用手动上传 Figure 图片。")
                        out_dir = run_skill_pipeline(
                            corpus_path=tmp_path,
                            target_journal=target_journal,
                            mode=skill_mode,
                            api_key=clean_api_key(api_key_input) or clean_api_key(os.environ.get("OPENAI_API_KEY")),
                            base_url=clean_base_url(base_url_input),
                            model=skill_model,
                            literature_review_text=st.session_state.get("last_literature_review_en", ""),
                            literature_audit_text=st.session_state.get("last_literature_audit", ""),
                            selected_references_text=st.session_state.get("last_selected_literature_json", ""),
                            image_context_text=image_context_text,
                            table_results_text=table_results_text,
                            journal_context_text=journal_context_text,
                            figure_files=saved_figure_paths,
                        )
                        full_en = (out_dir / "full_paper_en.md").read_text(encoding="utf-8")
                        full_zh = (out_dir / "full_paper_zh.md").read_text(encoding="utf-8")
                        reviewer_audit = (out_dir / "reviewer_audit.md").read_text(encoding="utf-8")
                        hallucination_audit = (out_dir / "hallucination_audit.md").read_text(encoding="utf-8")
                        quality_gate = (out_dir / "quality_gate_report.md").read_text(encoding="utf-8")
                        reviewer_score_path = out_dir / "reviewer_score.json"
                        revision_suggestions_path = out_dir / "revision_suggestions.md"
                        final_output_path = out_dir / "final_output.md"
                        figure_index_path = out_dir / "figures" / "figure_index.json"
                        pdf_path = out_dir / "full_paper_en.pdf"
                        reviewer_score = json.loads(reviewer_score_path.read_text(encoding="utf-8")) if reviewer_score_path.exists() else {}
                        figure_index = json.loads(figure_index_path.read_text(encoding="utf-8")) if figure_index_path.exists() else {}
                        revision_suggestions = revision_suggestions_path.read_text(encoding="utf-8") if revision_suggestions_path.exists() else ""
                        if final_output_path.exists():
                            try:
                                build_manuscript_pdf(full_en, out_dir, pdf_path)
                            except Exception as pdf_error:
                                pdf_path = None
                                st.warning(f"PDF 导出失败：{pdf_error}")
                        else:
                            pdf_path = None
                        figure_module_parts = []
                        for figure_file in [
                            out_dir / "figures" / "quantitative_figure_results.md",
                            out_dir / "figures" / "figure_interpretation.md",
                            out_dir / "figures" / "figure_legends.md",
                            out_dir / "figures" / "figure_consistency_report.md",
                        ]:
                            if figure_file.exists():
                                figure_module_parts.append(figure_file.read_text(encoding="utf-8"))
                        figure_module = "\n\n---\n\n".join(figure_module_parts) if figure_module_parts else "Figure Module 尚未生成。"
                        audit = reviewer_audit + "\n\n" + hallucination_audit
                        evidence_map = (out_dir / "evidence_map.json").read_text(encoding="utf-8")
                        results_quant = build_quantitative_results(corpus, evidence_map)
                        reviewer_loop = reviewer_audit
                        de_ai_en = de_ai_polish(full_en)
                        de_ai_zh = de_ai_polish(full_zh)

                        final_dir = out_dir
                        zip_path = make_zip_archive(final_dir)
                        st.session_state["last_final_dir"] = str(final_dir)
                        st.session_state["last_full_en"] = full_en
                        st.session_state["last_full_zh"] = full_zh
                        st.session_state["last_de_ai_en"] = de_ai_en
                        st.session_state["last_results_quant"] = results_quant
                        st.session_state["last_reviewer_loop"] = reviewer_loop
                        st.session_state["last_audit"] = audit
                        st.session_state["last_quality_gate"] = quality_gate
                        st.session_state["last_reviewer_score"] = reviewer_score
                        st.session_state["last_figure_index"] = figure_index
                        st.session_state["last_revision_suggestions"] = revision_suggestions
                        st.session_state["last_final_output_exists"] = final_output_path.exists()
                        st.session_state["last_final_output"] = final_output_path.read_text(encoding="utf-8") if final_output_path.exists() else ""
                        st.session_state["last_figure_module"] = figure_module
                        st.session_state["last_pdf_path"] = str(pdf_path) if pdf_path else ""
                        st.session_state["last_final_zip"] = str(zip_path)
                        if "STRUCTURED_DRAFT_NOT_SUBMISSION_READY" in quality_gate:
                            st.warning("当前为结构化草稿，未达投稿级初稿。请查看 Quality Gate Report。")
                        if reviewer_score and reviewer_score.get("overall", 0) < 80:
                            st.warning("Reviewer 评分低于 80 分：未生成 final_output.md，请先按 revision_suggestions.md 修改。")
                        st.success(f"论文初稿与审计结果已生成：{final_dir}")
                    except Exception as e:
                        st.error(f"Skill Pipeline 运行失败：{e}")
                    finally:
                        if tmp_path and os.path.exists(tmp_path):
                            os.remove(tmp_path)

        if st.session_state.get("last_full_en"):
            score = st.session_state.get("last_reviewer_score", {})
            if score:
                cols = st.columns(5)
                cols[0].metric("Reviewer Score", f"{score.get('overall', 0)}/100")
                cols[1].metric("Final Output", "Generated" if st.session_state.get("last_final_output_exists") else "Blocked")
                cols[2].metric("Issues", len(score.get("issues", [])))
                cols[3].metric("Suggestions", len(score.get("suggestions", [])))
                cols[4].metric("Figure Completeness", f"{score.get('scores', {}).get('Figure Completeness Score', 0)}/100")
                with st.expander("Reviewer 问题列表与修改建议", expanded=not st.session_state.get("last_final_output_exists")):
                    st.markdown(st.session_state.get("last_revision_suggestions", ""))
            tabs = st.tabs(["英文初稿", "中文初稿", "Final Output", "Manuscript + Figures", "Figure Index", "Revision Suggestions", "去 AI 味英文稿", "Results 定量写作", "Reviewer Loop", "幻觉审计", "质量门控"])
            with tabs[0]:
                render_markdown_with_local_images(st.session_state["last_full_en"], Path(st.session_state["last_final_dir"]))
            with tabs[1]:
                render_markdown_with_local_images(st.session_state["last_full_zh"], Path(st.session_state["last_final_dir"]))
            with tabs[2]:
                render_markdown_with_local_images(st.session_state.get("last_final_output", "final_output.md 未生成：Reviewer 评分低于 80 分或质量门控未通过。"), Path(st.session_state["last_final_dir"]))
            with tabs[3]:
                left, right = st.columns([3, 2])
                with left:
                    render_markdown_with_local_images(st.session_state["last_full_en"], Path(st.session_state["last_final_dir"]))
                with right:
                    figure_index = st.session_state.get("last_figure_index", {})
                    for item in figure_index.get("figure_index", []):
                        st.markdown(f"**{item.get('figure_number', 'Figure')}**")
                        if item.get("status") == "present" and item.get("markdown_path"):
                            image_path = Path(st.session_state["last_final_dir"]) / item["markdown_path"]
                            if image_path.exists():
                                st.image(str(image_path), use_container_width=True)
                            else:
                                st.warning("[FIGURE MISSING]")
                        else:
                            st.warning("[FIGURE MISSING]")
                        st.caption(item.get("caption", ""))
            tabs[4].json(st.session_state.get("last_figure_index", {}))
            tabs[5].markdown(st.session_state.get("last_revision_suggestions", ""))
            tabs[6].markdown(st.session_state["last_de_ai_en"])
            tabs[7].markdown(st.session_state["last_results_quant"])
            tabs[8].markdown(st.session_state["last_reviewer_loop"])
            tabs[9].markdown(st.session_state["last_audit"])
            tabs[10].markdown(st.session_state.get("last_quality_gate", ""))
            zip_path = Path(st.session_state["last_final_zip"])
            dl1, dl2, dl3, dl4, dl5 = st.columns(5)
            with dl1:
                st.download_button("下载英文论文初稿", st.session_state["last_full_en"], file_name="full_paper_en.md", mime="text/markdown")
            with dl2:
                st.download_button("下载中文论文初稿", st.session_state["last_full_zh"], file_name="full_paper_zh.md", mime="text/markdown")
            with dl3:
                st.download_button("下载修改建议", st.session_state.get("last_revision_suggestions", ""), file_name="revision_suggestions.md", mime="text/markdown")
            with dl4:
                st.download_button("下载全部生成结果", zip_path.read_bytes(), file_name=zip_path.name, mime="application/zip")
            with dl5:
                pdf_value = st.session_state.get("last_pdf_path", "")
                pdf_path = Path(pdf_value) if pdf_value else None
                if pdf_path and pdf_path.exists():
                    st.download_button("下载嵌图 PDF", pdf_path.read_bytes(), file_name=pdf_path.name, mime="application/pdf")

PROJECT_INFO_DEFAULTS = {
    "title_or_direction": "",
    "study_type": "临床研究",
    "target_journal": "",
    "study_population": "",
    "intervention": "",
    "comparator": "",
    "primary_outcome": "",
    "secondary_outcome": "",
    "ethics_info": "",
    "has_references": "否",
    "doctor_notes": "",
}


PROJECT_INFO_LABELS = {
    "title_or_direction": "论文题目 / 研究方向",
    "study_type": "研究类型",
    "target_journal": "目标期刊",
    "study_population": "研究对象",
    "intervention": "干预措施",
    "comparator": "对照组",
    "primary_outcome": "主要结局指标",
    "secondary_outcome": "次要结局指标",
    "ethics_info": "伦理审批信息",
    "has_references": "是否已有参考文献",
    "doctor_notes": "医生补充说明",
}


SECTION_REVIEW_NOTES = {
    "Title": "请核对题目是否准确覆盖研究对象、干预措施和核心结局。",
    "Abstract": "请重点核对样本量、研究设计、主要结果数字和结论边界。",
    "Introduction": "请核对疾病背景、研究空白和研究目的是否符合真实课题。",
    "Methods": "请核对伦理审批、纳排标准、实验流程、统计方法和可复现性。",
    "Results": "请核对所有定量结果、P 值、置信区间和图表引用。",
    "Discussion": "请核对机制解释、临床意义、局限性和推论是否过度。",
    "Conclusion": "请核对结论是否只基于已提供证据，不扩大外推。",
    "Figure Legends": "请核对图号、面板说明、统计标记和正文引用是否一致。",
    "References": "请核对引用来源、格式、年份和正文编号是否一致。",
}


SECTION_KEYS = [
    "Title",
    "Abstract",
    "Introduction",
    "Methods",
    "Results",
    "Discussion",
    "Conclusion",
    "Figure Legends",
    "References",
]


def _step_header(title: str, description: str) -> None:
    st.subheader(title)
    st.caption(description)


def _next_step_hint(text: str) -> None:
    st.info(f"下一步：{text}")


def _project_info_state() -> Dict[str, Any]:
    if "project_info" not in st.session_state:
        st.session_state["project_info"] = dict(PROJECT_INFO_DEFAULTS)
    return st.session_state["project_info"]


def _render_project_info_form() -> Dict[str, Any]:
    current = _project_info_state()
    study_types = ["临床研究", "动物实验", "细胞实验", "综述", "转化医学研究", "其他"]
    with st.form("project_info_form"):
        title_or_direction = st.text_input(PROJECT_INFO_LABELS["title_or_direction"], value=current.get("title_or_direction", ""))
        study_type = st.selectbox(
            PROJECT_INFO_LABELS["study_type"],
            study_types,
            index=study_types.index(current.get("study_type", "临床研究")) if current.get("study_type", "临床研究") in study_types else 0,
        )
        col1, col2 = st.columns(2)
        with col1:
            target_journal = st.text_input(PROJECT_INFO_LABELS["target_journal"], value=current.get("target_journal", ""))
            study_population = st.text_input(PROJECT_INFO_LABELS["study_population"], value=current.get("study_population", ""))
            intervention = st.text_input(PROJECT_INFO_LABELS["intervention"], value=current.get("intervention", ""))
            primary_outcome = st.text_input(PROJECT_INFO_LABELS["primary_outcome"], value=current.get("primary_outcome", ""))
        with col2:
            comparator = st.text_input(PROJECT_INFO_LABELS["comparator"], value=current.get("comparator", ""))
            secondary_outcome = st.text_input(PROJECT_INFO_LABELS["secondary_outcome"], value=current.get("secondary_outcome", ""))
            ethics_info = st.text_input(PROJECT_INFO_LABELS["ethics_info"], value=current.get("ethics_info", ""))
            has_references = st.selectbox(
                PROJECT_INFO_LABELS["has_references"],
                ["否", "是"],
                index=1 if current.get("has_references") == "是" else 0,
            )
        doctor_notes = st.text_area(PROJECT_INFO_LABELS["doctor_notes"], value=current.get("doctor_notes", ""), height=120)
        submitted = st.form_submit_button("保存项目基础信息", use_container_width=True)
    if submitted:
        st.session_state["project_info"] = {
            "title_or_direction": title_or_direction.strip(),
            "study_type": study_type,
            "target_journal": target_journal.strip(),
            "study_population": study_population.strip(),
            "intervention": intervention.strip(),
            "comparator": comparator.strip(),
            "primary_outcome": primary_outcome.strip(),
            "secondary_outcome": secondary_outcome.strip(),
            "ethics_info": ethics_info.strip(),
            "has_references": has_references,
            "doctor_notes": doctor_notes.strip(),
        }
        st.success("项目基础信息已保存。")
    return _project_info_state()


def _render_completeness(project_info: Dict[str, Any]) -> None:
    required_keys = [
        "title_or_direction",
        "study_type",
        "target_journal",
        "study_population",
        "intervention",
        "comparator",
        "primary_outcome",
        "secondary_outcome",
        "ethics_info",
        "doctor_notes",
    ]
    filled = [PROJECT_INFO_LABELS[k] for k in required_keys if str(project_info.get(k, "")).strip()]
    missing = [PROJECT_INFO_LABELS[k] for k in required_keys if not str(project_info.get(k, "")).strip()]
    c1, c2, c3 = st.columns(3)
    c1.metric("已填写信息", len(filled))
    c2.metric("缺失信息", len(missing))
    c3.metric("已有参考文献", project_info.get("has_references", "否"))
    if filled:
        st.markdown("**已填写信息**")
        st.write("、".join(filled))
    if missing:
        st.markdown("**缺失信息**")
        st.warning("、".join(missing))
        st.markdown("**可能影响论文质量的风险提示**")
        st.write("空缺字段可能导致摘要、Methods、Results 或 Discussion 出现 [TO BE CONFIRMED]，需要医生补充后再进入最终输出。")
    else:
        st.success("基础信息较完整，可以进入材料上传与解析。")


def _remember_uploaded_corpus(uploaded_file, corpus: str) -> None:
    if uploaded_file and st.session_state.get("uploaded_file_name_v2") != uploaded_file.name:
        st.session_state["uploaded_file_name_v2"] = uploaded_file.name
        st.session_state["literature_queries"] = []
        st.session_state["literature_items"] = []
        st.session_state["selected_literature_items"] = []
        st.session_state["last_literature_review_en"] = ""
        st.session_state["last_literature_review_zh"] = ""
    st.session_state["current_corpus"] = corpus
    st.session_state["current_analysis"] = analyze_corpus(corpus) if corpus else {}


def _file_status_rows(uploaded_file, corpus: str, uploaded_tables, uploaded_figures, uploaded_refs, doctor_note: str) -> List[Dict[str, str]]:
    rows: List[Dict[str, str]] = []
    corpus = ensure_text(corpus)
    doctor_note = ensure_text(doctor_note)
    if uploaded_file:
        ok = bool(corpus and not corpus.startswith("[错误]"))
        rows.append({
            "文件名": uploaded_file.name,
            "材料类型": "研究方案 / 语料文件",
            "文件类型": Path(uploaded_file.name).suffix.lower() or "unknown",
            "解析状态": "已解析" if ok else "解析失败",
            "提取结果": "已提取正文" if ok else corpus[:80] if corpus else "未提取",
        })
    for item in uploaded_tables or []:
        rows.append({
            "文件名": item.name,
            "材料类型": "实验数据表",
            "文件类型": Path(item.name).suffix.lower() or "unknown",
            "解析状态": "已上传",
            "提取结果": "表格结构解析待接入 / 请医生人工核对",
        })
    for item in uploaded_figures or []:
        rows.append({
            "文件名": item.name,
            "材料类型": "图表文件",
            "文件类型": Path(item.name).suffix.lower() or "unknown",
            "解析状态": "已上传",
            "提取结果": "图像文件已接收，图文一致性检查在 Step 5 展示",
        })
    for item in uploaded_refs or []:
        rows.append({
            "文件名": item.name,
            "材料类型": "已有参考文献",
            "文件类型": Path(item.name).suffix.lower() or "unknown",
            "解析状态": "已上传",
            "提取结果": "参考文献导入入口在 Step 3 复用",
        })
    if doctor_note.strip():
        rows.append({
            "文件名": "医生补充说明",
            "材料类型": "补充说明",
            "文件类型": "text",
            "解析状态": "已记录",
            "提取结果": "已作为前端上下文提示保存",
        })
    return rows


def _extract_section(markdown_text: str, section_name: str) -> str:
    markdown_text = ensure_text(markdown_text)
    if not markdown_text:
        return ""
    if section_name == "Title":
        for line in markdown_text.splitlines():
            if line.strip().startswith("# "):
                return line.strip()
        return markdown_text.splitlines()[0].strip() if markdown_text.splitlines() else ""
    aliases = {
        "Abstract": ["Abstract", "Structured Abstract"],
        "Introduction": ["Introduction"],
        "Methods": ["Methods", "Materials and Methods"],
        "Results": ["Results"],
        "Discussion": ["Discussion"],
        "Conclusion": ["Conclusion", "Conclusions"],
        "Figure Legends": ["Figure Legends", "Figures", "Figure Legend"],
        "References": ["References"],
    }.get(section_name, [section_name])
    headings = "|".join(re.escape(item) for item in aliases)
    pattern = re.compile(rf"(?ims)^##+\s*(?:{headings})\b.*?(?=^##+\s+\S|\Z)")
    match = pattern.search(markdown_text)
    return match.group(0).strip() if match else ""


def _section_status(content: str) -> str:
    content = ensure_text(content)
    if not content:
        return "未生成"
    if "[TO BE CONFIRMED]" in content or "待确认" in content or "[待" in content:
        return "需要医生确认"
    return "已生成"


def _build_generated_sections(full_en: str, final_dir: Path | None = None) -> Dict[str, str]:
    generated_sections = {section_name: _extract_section(full_en, section_name) for section_name in SECTION_KEYS}
    if not generated_sections.get("Figure Legends") and st.session_state.get("last_figure_module"):
        generated_sections["Figure Legends"] = st.session_state.get("last_figure_module", "")
    if final_dir and final_dir.exists():
        fallback_files = {
            "Title": ["title.md"],
            "Abstract": ["abstract.md"],
            "Introduction": ["introduction.md"],
            "Methods": ["methods.md", "materials_and_methods.md"],
            "Results": ["results.md"],
            "Discussion": ["discussion.md"],
            "Conclusion": ["conclusion.md", "conclusions.md"],
            "Figure Legends": ["figure_legends.md", "figure_legend.md", "figure_module_report.md"],
            "References": ["references.md", "reference_validation_report.md"],
        }
        for section_name, file_names in fallback_files.items():
            if generated_sections.get(section_name):
                continue
            for file_name in file_names:
                path = final_dir / file_name
                if path.exists():
                    generated_sections[section_name] = path.read_text(encoding="utf-8")
                    break
    return generated_sections


def _save_generated_sections_to_state(full_en: str, final_dir: Path | None = None) -> Dict[str, str]:
    generated_sections = _build_generated_sections(full_en, final_dir)
    st.session_state["generated_sections"] = generated_sections
    st.session_state["generated_section_keys"] = [key for key, value in generated_sections.items() if value]
    st.session_state["generated_section_missing"] = [key for key, value in generated_sections.items() if not value]
    return generated_sections


def find_generated_manuscript_md(out_dir: Path) -> Path | None:
    candidates = [
        "full_paper_en_de_ai.md",
        "full_paper_en.md",
        "full_paper.md",
        "manuscript_en.md",
        "paper_en.md",
        "draft_en.md",
    ]
    for name in candidates:
        path = out_dir / name
        if path.exists():
            return path
    md_files = list(out_dir.glob("*.md"))
    if md_files:
        preferred = sorted(
            md_files,
            key=lambda p: (
                not any(k in p.name.lower() for k in ["full_paper", "manuscript", "draft", "paper"]),
                p.name,
            ),
        )
        return preferred[0]
    return None


def _read_optional_text(path: Path, default: str = "") -> str:
    return path.read_text(encoding="utf-8") if path.exists() else default


def _run_pipeline_from_workflow(uploaded_file, uploaded_figures, corpus: str, target_journal: str, skill_model: str, api_key: str, base_url: str) -> None:
    tmp_path = None
    try:
        corpus = ensure_text(corpus)
        image_context_text = st.session_state.get("step2_image_context_text", "")
        table_results_text = st.session_state.get("step2_table_results_text", "")
        journal_context_text = st.session_state.get("step2_journal_context_text", "")
        literature_review_text = st.session_state.get("last_literature_review_en", "")
        literature_audit_text = st.session_state.get("last_literature_audit", "")
        selected_literature_json = st.session_state.get("last_selected_literature_json", "")
        evidence_matrix_text = st.session_state.get("last_evidence_matrix", "")
        figure_upload_dir = Path.cwd() / "outputs" / "figures"
        figure_files = save_uploaded_figures(uploaded_figures, figure_upload_dir) if uploaded_figures else []
        tmp_path = save_uploaded_corpus_temp(uploaded_file, corpus) if uploaded_file else None
        if not tmp_path:
            raise RuntimeError("Step 4 requires an uploaded corpus file before running the Skill Pipeline.")
        out_dir = safe_run_pipeline(
            corpus_path=tmp_path,
            target_journal=target_journal,
            mode="local",
            api_key=api_key,
            base_url=base_url,
            model=skill_model,
            out_dir=None,
            literature_review_text=literature_review_text,
            literature_audit_text=literature_audit_text,
            selected_references_text="\n\n".join([selected_literature_json, evidence_matrix_text]).strip(),
            image_context_text=image_context_text,
            table_results_text=table_results_text,
            journal_context_text=journal_context_text,
            figure_files=figure_files,
        )
        if out_dir is None:
            return
        final_dir = Path(out_dir)
        manuscript_path = find_generated_manuscript_md(final_dir)
        if manuscript_path is None:
            st.session_state["last_pipeline_success"] = False
            st.session_state["last_pipeline_error"] = "Pipeline 已运行，但未找到可读取的论文 Markdown 输出文件。请检查 output 目录或 pipeline 输出命名。"
            st.session_state["last_pipeline_output_files"] = [p.name for p in final_dir.iterdir()]
            st.error(st.session_state["last_pipeline_error"])
            return
        full_en = manuscript_path.read_text(encoding="utf-8")
        full_zh = _read_optional_text(final_dir / "full_paper_zh.md")
        de_ai_en = _read_optional_text(final_dir / "full_paper_en_de_ai.md", full_en)
        reviewer_loop = _read_optional_text(final_dir / "reviewer_audit.md")
        audit = _read_optional_text(final_dir / "hallucination_audit.md")
        quality_gate = _read_optional_text(final_dir / "quality_gate_report.md")
        reviewer_score_path = final_dir / "reviewer_score.json"
        reviewer_score = safe_json_load(reviewer_score_path, {})
        figure_index_path = final_dir / "figure_index.json"
        if not figure_index_path.exists():
            figure_index_path = final_dir / "figures" / "figure_index.json"
        figure_index = safe_json_load(figure_index_path, {})
        revision_suggestions = _read_optional_text(final_dir / "revision_suggestions.md")
        final_output_path = final_dir / "final_output.md"
        figure_module_path = final_dir / "figure_module_report.md"
        figure_module = _read_optional_text(figure_module_path)
        evidence_map = build_evidence_map_from_corpus(corpus)
        evidence_map_text = json.dumps(evidence_map, ensure_ascii=False, indent=2) if isinstance(evidence_map, dict) else str(evidence_map or "")
        st.session_state["last_evidence_map_fallback"] = evidence_map
        try:
            results_quant = build_quantitative_results(corpus, evidence_map_text)
        except Exception as exc:
            st.warning(f"Results 定量提示生成失败，已使用占位内容继续：{exc}")
            _show_debug_traceback("Quantitative results debug traceback", exc)
            results_quant = "# Results Quantitative Writing\n\n- 定量结果提示暂未生成，请人工核对。"
        pdf_path = safe_export_pdf(full_en, final_dir, "full_paper_en_with_figures.pdf") if final_output_path.exists() else ""
        try:
            zip_path = make_zip_archive(final_dir)
        except Exception as exc:
            st.warning(f"ZIP 打包失败，已跳过：{exc}")
            _show_debug_traceback("ZIP debug traceback", exc)
            zip_path = ""
        generated_sections = _save_generated_sections_to_state(full_en, final_dir)
        st.session_state["last_final_dir"] = str(final_dir)
        st.session_state["last_full_en"] = full_en
        st.session_state["last_full_zh"] = full_zh
        st.session_state["generated_manuscript_text"] = full_en
        st.session_state["generated_manuscript_path"] = str(manuscript_path)
        st.session_state["last_de_ai_en"] = de_ai_en
        st.session_state["last_results_quant"] = results_quant
        st.session_state["last_reviewer_loop"] = reviewer_loop
        st.session_state["last_audit"] = audit
        st.session_state["last_quality_gate"] = quality_gate
        st.session_state["last_reviewer_score"] = reviewer_score
        st.session_state["last_figure_index"] = figure_index
        st.session_state["last_revision_suggestions"] = revision_suggestions
        st.session_state["last_final_output_exists"] = final_output_path.exists()
        st.session_state["last_final_output"] = _read_optional_text(final_output_path)
        st.session_state["last_figure_module"] = figure_module
        st.session_state["last_pdf_path"] = pdf_path or ""
        st.session_state["last_final_zip"] = str(zip_path) if zip_path else ""
        st.session_state["last_pipeline_success"] = True
        st.session_state["last_pipeline_error"] = ""
        st.session_state["last_pipeline_traceback"] = ""
        st.session_state["last_pipeline_generated_keys"] = list(generated_sections.keys())
        st.session_state["last_pipeline_output_files"] = [p.name for p in final_dir.iterdir()]
        if "STRUCTURED_DRAFT_NOT_SUBMISSION_READY" in quality_gate:
            st.warning("当前为结构化草稿，未达投稿级初稿。请查看 Quality Gate Report。")
        if reviewer_score and reviewer_score.get("overall", 0) < 80:
            st.warning("Reviewer 评分低于 80 分：未生成 final_output.md，请先按 revision_suggestions.md 修改。")
        st.success(f"论文初稿与审计结果已生成：{final_dir}")
    except Exception as e:
        st.session_state["last_pipeline_success"] = False
        st.session_state["last_pipeline_error"] = str(e)
        st.session_state["last_pipeline_traceback"] = traceback.format_exc()
        st.warning(f"Skill Pipeline 适配层处理失败：{e}")
        _show_debug_traceback("Pipeline adapter debug traceback", e)
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)


def _render_section_workspace(debug: bool = False) -> None:
    full_en = st.session_state.get("last_full_en", "")
    generated_sections = st.session_state.get("generated_sections")
    if not generated_sections and full_en:
        final_dir_value = st.session_state.get("last_final_dir", "")
        final_dir = Path(final_dir_value) if final_dir_value else None
        generated_sections = _save_generated_sections_to_state(full_en, final_dir)
    generated_sections = generated_sections or {}
    if st.session_state.get("last_pipeline_success") is False:
        st.error(f"Pipeline 运行失败：{st.session_state.get('last_pipeline_error', '未知错误')}")
        if debug:
            with st.expander("开发调试 traceback"):
                st.code(st.session_state.get("last_pipeline_traceback", ""), language="text")
    missing_sections = [section_name for section_name in SECTION_KEYS if not generated_sections.get(section_name)]
    if full_en and missing_sections:
        st.warning("以下章节未从 pipeline 输出中识别到：" + "、".join(missing_sections))
    for section_name, note in SECTION_REVIEW_NOTES.items():
        content = generated_sections.get(section_name, "")
        status = _section_status(content)
        with st.expander(f"{section_name} | {status}", expanded=section_name in {"Title", "Abstract"}):
            cols = st.columns([1, 3])
            with cols[0]:
                if st.button(f"重新生成 {section_name}", key=f"regen_{section_name}"):
                    st.info("章节级单独重生成待接入；当前请使用上方按钮运行完整 Skill Pipeline。")
                st.caption(note)
            with cols[1]:
                if content:
                    st.markdown(content)
                else:
                    st.info("该章节尚未生成。")


def _render_figure_management() -> None:
    figure_index = st.session_state.get("last_figure_index", {})
    full_en = st.session_state.get("last_full_en", "")
    items = figure_index.get("figure_index", []) if isinstance(figure_index, dict) else []
    if not items:
        st.info("暂未识别到 Figure 列表。图文一致性检查待接入 / 请医生人工核对。")
        return
    captions_seen: Dict[str, int] = {}
    rows = []
    for item in items:
        fig_no = item.get("figure_number", "Figure")
        caption = item.get("caption", "")
        captions_seen[caption] = captions_seen.get(caption, 0) + 1
        cited = bool(re.search(rf"\b{re.escape(fig_no)}\b", full_en, re.I))
        rows.append({
            "Figure 编号": fig_no,
            "Caption / Legend": caption,
            "正文是否引用": "是" if cited else "否",
            "是否重复图注": "待判定",
            "图文不一致风险": "请医生人工核对" if cited else "正文可能未引用",
        })
    for row in rows:
        row["是否重复图注"] = "是" if captions_seen.get(row["Caption / Legend"], 0) > 1 else "否"
    st.dataframe(rows, use_container_width=True)
    if st.session_state.get("last_figure_module"):
        with st.expander("Figure Module Report"):
            st.markdown(st.session_state["last_figure_module"])
    else:
        st.caption("图文一致性检查待接入 / 请医生人工核对。")


def _score_value(score: Dict[str, Any], *names: str) -> Any:
    if not score:
        return "待接入自动评分"
    if "overall" in names:
        return score.get("overall", "待接入自动评分")
    scores = score.get("scores", {}) if isinstance(score.get("scores", {}), dict) else {}
    for name in names:
        if name in scores:
            return scores[name]
        if name in score:
            return score[name]
    return "待接入自动评分"


def _render_quality_dashboard() -> None:
    score = st.session_state.get("last_reviewer_score", {})
    dimensions = [
        ("总体评分", _score_value(score, "overall")),
        ("结构完整性", _score_value(score, "Structure Completeness Score", "Structure")),
        ("医学逻辑一致性", _score_value(score, "Medical Logic Consistency Score", "Medical Logic")),
        ("Methods 可复现性", _score_value(score, "Methods Reproducibility Score", "Methods")),
        ("Results 定量充分性", _score_value(score, "Results Quantification Score", "Results")),
        ("文献引用合理性", _score_value(score, "Citation Quality Score", "References")),
        ("图文一致性", _score_value(score, "Figure Completeness Score", "Figure Consistency")),
        ("语言质量", _score_value(score, "Language Quality Score", "Language")),
        ("幻觉风险提示", "见 Hallucination Audit" if st.session_state.get("last_audit") else "待接入自动评分"),
    ]
    cols = st.columns(3)
    for idx, (label, value) in enumerate(dimensions):
        cols[idx % 3].metric(label, value)
    overall = score.get("overall") if isinstance(score, dict) else None
    if isinstance(overall, (int, float)):
        if overall < 80:
            st.error("80 分以下：不建议生成 final output。")
        elif overall < 90:
            st.warning("80–90 分：可生成可修改初稿。")
        else:
            st.success("90 分以上：可生成高质量初稿。")
    else:
        st.info("80 分以下：不建议生成 final output；80–90 分：可生成可修改初稿；90 分以上：可生成高质量初稿。")


def _download_if_text(label: str, value: str, file_name: str, mime: str = "text/markdown") -> None:
    if value:
        st.download_button(label, value, file_name=file_name, mime=mime)
    else:
        st.button(label, disabled=True)


def _download_if_file(label: str, file_path: str, file_name: str, mime: str) -> None:
    path = Path(file_path) if file_path else None
    if path and path.exists():
        st.download_button(label, path.read_bytes(), file_name=file_name, mime=mime)
    else:
        st.button(label, disabled=True)


def _load_similarity_upload(uploaded_file) -> str:
    if not uploaded_file:
        return ""
    name = uploaded_file.name.lower()
    try:
        uploaded_file.seek(0)
        if name.endswith(".docx"):
            return load_corpus_from_file(uploaded_file)
        raw = uploaded_file.read()
        for encoding in ("utf-8-sig", "utf-8", "gb18030", "latin-1"):
            try:
                return raw.decode(encoding)
            except UnicodeDecodeError:
                continue
        return raw.decode("utf-8", errors="ignore")
    except Exception as exc:
        st.warning(f"文件读取失败，已跳过：{uploaded_file.name}（{exc}）")
        return ""


def _render_similarity_check() -> None:
    st.info("Similarity / originality report 只是原创性风险自检，不等于正式 iThenticate、Turnitin 或 Crossref Similarity Check 查重结果，也不能直接判定抄袭或学术不端。")
    if run_similarity_check is None:
        st.error("论文反查重模块未成功导入，请检查 scripts/similarity_checker.py。")
        return

    current_text = st.session_state.get("last_full_en") or st.session_state.get("generated_manuscript_text", "")
    manuscript_path_value = st.session_state.get("generated_manuscript_path", "")
    st.caption(f"当前生成稿：`{manuscript_path_value or '尚未生成，将使用下方上传稿'}`")

    manuscript_upload = st.file_uploader(
        "上传待自检论文初稿（可选，MD / DOCX / TXT / HTML）",
        type=["md", "markdown", "docx", "txt", "html", "htm"],
        key="similarity_manuscript_upload",
    )
    report_upload = st.file_uploader(
        "上传查重报告（iThenticate / Turnitin / Crossref Similarity Check 导出的 TXT / HTML / DOCX / MD）",
        type=["txt", "html", "htm", "docx", "md", "markdown"],
        key="similarity_report_upload",
    )
    uploaded_manuscript_text = _load_similarity_upload(manuscript_upload)
    uploaded_report_text = _load_similarity_upload(report_upload)

    manuscript_text = uploaded_manuscript_text or current_text
    if report_upload:
        st.success(f"已上传查重报告：{report_upload.name}")

    option_cols = st.columns([1, 1, 2])
    with option_cols[0]:
        enable_pubmed = st.checkbox("启用 PubMed 外部溯源", value=True)
    with option_cols[1]:
        pubmed_retmax = st.slider("每段候选文献", 5, 10, 10)
    with option_cols[2]:
        embedding_model = st.selectbox(
            "Embedding model",
            ["all-MiniLM-L6-v2", "bge-large-en", "PubMedBERT/BioClinicalBERT if locally available"],
        )
    model_name = "all-MiniLM-L6-v2" if embedding_model.startswith("PubMedBERT") else embedding_model

    cols = st.columns(4)
    with cols[0]:
        run_clicked = st.button("论文反查重", use_container_width=True)
    with cols[1]:
        view_clicked = st.button("查看风险段落", use_container_width=True)
    with cols[2]:
        suggest_clicked = st.button("生成降重建议", use_container_width=True)
    with cols[3]:
        test_pubmed_clicked = st.button("Test Project PubMed Retrieval", use_container_width=True)

    if test_pubmed_clicked:
        if test_project_pubmed_retrieval is None:
            st.error("PubMed retrieval test function 未成功导入。")
        else:
            with st.spinner("正在运行项目内部 PubMed retrieval test，不运行全文 similarity..."):
                retrieval_test = test_project_pubmed_retrieval()
                st.session_state["last_pubmed_retrieval_test"] = retrieval_test
                if retrieval_test.get("success"):
                    st.success("Project PubMed retrieval test succeeded.")
                else:
                    st.error("Project PubMed retrieval test failed. See output/pubmed_debug_log.txt for traceback.")

    if st.session_state.get("last_pubmed_retrieval_test"):
        with st.expander("Project PubMed Retrieval Test", expanded=True):
            retrieval_test = st.session_state["last_pubmed_retrieval_test"]
            status_text = "Success" if retrieval_test.get("success") else "Failed"
            st.write(f"**Status:** {status_text}")
            st.write(f"**PMID count:** {retrieval_test.get('pmid_count', 0)}")
            st.write(f"**First 3 PMIDs:** {', '.join(retrieval_test.get('parsed_pmids', [])[:3]) or 'None'}")
            if not retrieval_test.get("success"):
                st.write(f"**failure_stage:** {retrieval_test.get('failure_stage', '')}")
                st.write(f"**exception_type:** {retrieval_test.get('exception_type', '')}")
                st.write(f"**exception_message:** {retrieval_test.get('exception_message', '')}")
                st.code(retrieval_test.get("traceback", ""), language="text")
            st.json(retrieval_test)

    if run_clicked or suggest_clicked or view_clicked:
        if not manuscript_text.strip():
            st.warning("请先在 Step 4 生成论文初稿，或在本区域上传 MD / DOCX / TXT 初稿。")
            return
        similarity_manuscript_path = manuscript_upload.name if manuscript_upload else manuscript_path_value or None
        if similarity_manuscript_path and not manuscript_upload and not Path(similarity_manuscript_path).exists():
            st.warning(f"当前记录的稿件路径不存在，将使用页面缓存文本继续自检：{similarity_manuscript_path}")
        spinner_text = "正在进行段落级原创性风险自检，不会覆盖原论文正文..."
        if enable_pubmed:
            spinner_text += " PubMed 检索可能需要一些时间。"
        with st.spinner(spinner_text):
            try:
                result = run_similarity_check(
                    manuscript_text=manuscript_text,
                    manuscript_path=similarity_manuscript_path,
                    report_text=uploaded_report_text,
                    output_dir=Path("output"),
                    enable_pubmed=enable_pubmed,
                    enable_embeddings=True,
                    enable_ai_risk=True,
                    local_only_fallback=True,
                    pubmed_retmax=pubmed_retmax,
                    embedding_model=model_name,
                )
            except Exception:
                traceback.print_exc()
                st.error("Similarity check failed. See logs for details.")
                return
        st.session_state["last_similarity_result"] = result
        st.success("论文反查重自检已完成，原文未被覆盖。")

    result = st.session_state.get("last_similarity_result", {})
    if not result:
        st.caption("自检结果将保存为 output/plagiarism_check_report.md、output/plagiarism_check_report.docx 和 output/plagiarism_check_report.json。")
        return

    summary = result.get("summary", {})
    metadata = result.get("metadata", {})
    metrics = st.columns(5)
    metrics[0].metric("已检查段落", summary.get("paragraphs_checked", 0))
    metrics[1].metric("高风险段落", summary.get("high_risk", 0))
    metrics[2].metric("中风险段落", summary.get("moderate_risk", 0))
    metrics[3].metric("低风险段落", summary.get("low_risk", 0))
    metrics[4].metric("PubMed", summary.get("pubmed_status", summary.get("external_pubmed_search", "Failed")))
    st.write(f"**Embedding status：** {summary.get('embedding_status', metadata.get('embedding_status', 'Failed'))}")
    st.write(f"**PubMed ESearch：** {summary.get('pubmed_esearch_status', metadata.get('pubmed_esearch_status', 'Skipped'))}")
    st.write(f"**PubMed EFetch：** {summary.get('pubmed_efetch_status', metadata.get('pubmed_efetch_status', 'Skipped'))}")
    st.write(f"**External similarity mode：** {summary.get('external_similarity_mode', metadata.get('external_similarity_mode', 'Local-only estimate'))}")
    st.write(f"**报告模式：** {summary.get('report_mode', 'Local-only estimate')}")
    st.write(f"**Embedding：** {summary.get('embedding_mode') or metadata.get('embedding_mode', 'local-token-cosine')}")
    if metadata.get("embedding_note"):
        st.caption(metadata["embedding_note"])
    st.write(f"**Markdown 报告：** `{result.get('report_path', 'output/plagiarism_check_report.md')}`")
    st.write(f"**DOCX 报告：** `{result.get('docx_report_path', 'output/plagiarism_check_report.docx')}`")
    st.write(f"**JSON 报告：** `{result.get('json_report_path', 'output/plagiarism_check_report.json')}`")
    if summary.get("pubmed_status") == "Disabled":
        st.info("PubMed disabled by configuration.")
    elif metadata.get("pubmed_efetch_status") == "Failed":
        st.warning("PubMed esearch succeeded, but efetch failed.")
    elif metadata.get("embedding_status") == "Failed" and metadata.get("pubmed_esearch_status") == "Success":
        st.warning("PubMed retrieval succeeded, but embedding failed.")
    elif summary.get("pubmed_status") == "RetrievalSucceededDownstreamFailed":
        st.warning("PubMed retrieval succeeded, but downstream similarity processing failed.")
    elif metadata.get("pubmed_failures") and summary.get("pubmed_status", summary.get("external_pubmed_search")) == "Failed":
        st.warning("PubMed retrieval_failed，本次报告已降级为 Local-only。")

    with st.expander("Debug / Retrieval Logs"):
        retrieval_logs = metadata.get("retrieval_logs", [])
        if retrieval_logs:
            for item in retrieval_logs:
                st.write(
                    f"Paragraph {item.get('paragraph_index')} | {item.get('section')} | "
                    f"Status: {item.get('status')} | PMID count: {item.get('pmid_count', 0)}"
                )
                st.write("Queries: " + ("; ".join(item.get("queries", [])) or "None"))
                if item.get("fallback_reason"):
                    st.write("Fallback reason: " + item.get("fallback_reason", ""))
                request_logs = item.get("request_logs", [])
                if request_logs:
                    st.json(request_logs)
        else:
            st.caption("No PubMed retrieval logs for this run.")

    result_tabs = st.tabs(["自检报告", "风险段落", "章节摘要", "降重建议"])
    result_tabs[0].markdown(result.get("report_markdown", "尚未生成报告。"))
    risks = result.get("risks", [])
    visible_risks = risks
    if visible_risks:
        for risk in visible_risks:
            title = f"Paragraph {risk.get('index')} | {risk.get('section')} | {risk.get('level')} | {risk.get('final_score', risk.get('score'))}/100"
            with result_tabs[1].expander(title) as exp:
                score_cols = exp.columns(4)
                score_cols[0].metric("Internal", risk.get("internal_repetition_score", 0))
                score_cols[1].metric("External", risk.get("external_similarity_score", 0))
                score_cols[2].metric("AI-style", risk.get("ai_style_risk_score", 0))
                score_cols[3].metric("Sentence order", risk.get("sentence_order_score", 0))
                exp.markdown("**原始段落**")
                exp.markdown(risk.get("text", ""))
                exp.markdown("**对应文献 Top 3**")
                literature = risk.get("most_similar_literature", [])
                if literature:
                    for item in literature:
                        exp.write(
                            f"- {item.get('title', 'Untitled')} | {item.get('journal', 'Not available')} | "
                            f"{item.get('year', 'Not available')} | PMID: {item.get('pmid', 'Not available')} | "
                            f"DOI: {item.get('doi') or 'Not available'} | Similarity: {item.get('similarity_score', 0)}/100"
                        )
                else:
                    exp.write("- 无 PubMed title/abstract 匹配；若外部检索失败，本段按 local-only estimate 处理。")
                exp.markdown("**相似依据**")
                exp.write(risk.get("similarity_evidence_explanation", ""))
                if risk.get("matched_concepts"):
                    exp.write("Overlapping concepts: " + ", ".join(risk.get("matched_concepts", [])))
                exp.markdown("**AI-style 解释**")
                exp.write(risk.get("ai_style_explanation", ""))
                exp.markdown("**修改建议**")
                exp.write(risk.get("suggested_revision_direction", ""))
    else:
        result_tabs[1].info("暂无可展示段落。")
    section_rows = result.get("section_summary", [])
    if section_rows:
        result_tabs[2].dataframe(section_rows, use_container_width=True)
    else:
        result_tabs[2].info("暂无章节摘要。")
    result_tabs[3].markdown(result.get("suggestions_markdown", "尚未生成降重建议。"))

    dl1, dl2, dl3, dl4 = st.columns(4)
    with dl1:
        _download_if_text("下载 MD 报告", result.get("report_markdown", ""), "plagiarism_check_report.md")
    with dl2:
        _download_if_file("下载 DOCX 报告", result.get("docx_report_path", ""), "plagiarism_check_report.docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document")
    with dl3:
        _download_if_text("下载 JSON 报告", json.dumps(result.get("report_json", {}), ensure_ascii=False, indent=2), "plagiarism_check_report.json", "application/json")
    with dl4:
        _download_if_text("下载降重建议", result.get("suggestions_markdown", ""), "similarity_rewrite_suggestions.md")


def safe_get_lit_field(item, field: str, default: Any = "") -> Any:
    if isinstance(item, dict):
        return item.get(field, default)
    return getattr(item, field, default)


def safe_set_lit_field(item, field: str, value: Any) -> None:
    if isinstance(item, dict):
        item[field] = value
    else:
        setattr(item, field, value)


def normalize_literature_review_output(review: Any) -> tuple[str, str]:
    if isinstance(review, dict):
        review_text = (
            review.get("english")
            or review.get("review")
            or review.get("text")
            or review.get("content")
            or ""
        )
        zh_text = review.get("chinese") or review.get("zh") or ""
        return str(review_text or ""), str(zh_text or "")
    return str(review or ""), ""


def safe_get_review_text(review: Any, lang: str = "english") -> str:
    review_text, zh_text = normalize_literature_review_output(review)
    if lang.lower() in {"zh", "chinese"}:
        return zh_text
    return review_text


def _show_debug_traceback(label: str, exc: Exception) -> None:
    if st.session_state.get("step4_debug_sections") or st.session_state.get("step3_debug_literature"):
        with st.expander(label):
            st.code(traceback.format_exc(), language="text")


def safe_json_load(path: Path, default: Any = None) -> Any:
    path = Path(path)
    if default is None:
        default = {}
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        st.warning(f"JSON 读取失败，已跳过：{path.name}（{exc}）")
        _show_debug_traceback("JSON debug traceback", exc)
        return default


def safe_export_pdf(markdown_text: Any, manuscript_dir: Path, output_name: str) -> str:
    try:
        pdf_path = build_manuscript_pdf(ensure_text(markdown_text), Path(manuscript_dir), Path(manuscript_dir) / output_name)
        return str(pdf_path) if pdf_path else ""
    except Exception as exc:
        st.warning(f"PDF 导出失败，已跳过：{exc}")
        _show_debug_traceback("PDF export debug traceback", exc)
        return ""


def safe_run_pipeline(**kwargs) -> Path | None:
    try:
        return Path(run_skill_pipeline(**kwargs))
    except Exception as exc:
        st.warning(f"Skill Pipeline 运行失败：{exc}")
        _show_debug_traceback("Pipeline debug traceback", exc)
        st.session_state["last_pipeline_success"] = False
        st.session_state["last_pipeline_error"] = str(exc)
        st.session_state["last_pipeline_traceback"] = traceback.format_exc()
        return None


def safe_generate_review(corpus_text: Any, selected_items: List[Any], target_journal: str) -> Dict[str, str]:
    corpus_text = ensure_text(corpus_text)
    result = {
        "review_text": "",
        "zh_text": "",
        "audit": "",
        "evidence_matrix": "",
    }
    try:
        review = generate_literature_review(corpus_text, selected_items, target_journal)
        result["review_text"] = safe_get_review_text(review, "english")
        result["zh_text"] = safe_get_review_text(review, "chinese")
    except Exception as exc:
        st.warning(f"文献综述生成失败，已使用空内容继续：{exc}")
        _show_debug_traceback("Literature review debug traceback", exc)
    try:
        result["audit"] = generate_literature_audit(corpus_text, selected_items)
    except Exception as exc:
        st.warning(f"文献审计生成失败，已使用占位内容继续：{exc}")
        _show_debug_traceback("Literature audit debug traceback", exc)
        result["audit"] = "# Literature Audit\n\n- 文献审计暂未生成，请人工核对。"
    try:
        result["evidence_matrix"] = generate_evidence_matrix(selected_items)
    except Exception as exc:
        st.warning(f"Evidence Matrix 生成失败，已使用占位内容继续：{exc}")
        _show_debug_traceback("Evidence matrix debug traceback", exc)
        result["evidence_matrix"] = "# Evidence Matrix\n\n- Evidence matrix 暂未生成。"
    return result


def build_evidence_map_from_corpus(corpus_text: str) -> Dict[str, Any]:
    """Demo-only fallback for Step 4 frontend continuity.

    This prevents the Streamlit demo from failing when no formal evidence-map
    adapter is available. It does not replace the pipeline's evidence extraction.
    """
    st.warning("未检测到 evidence map 构建函数，已使用空 evidence_map 继续生成。该 fallback 仅用于本地 Demo。")
    return {
        "source_text": corpus_text or "",
        "evidence_items": [],
        "notes": "Evidence map fallback generated by frontend adapter. Please connect formal evidence extraction later.",
    }


def main_workflow_demo():
    st.set_page_config(page_title="AI 医学 SCI 论文辅助生成系统", layout="wide")
    login_user = require_login()
    st.title("AI 医学 SCI 论文辅助生成系统")
    st.caption("基于 Agent + Skill Workflow 的医学论文初稿生成与质量审查 Demo")

    project_info = _project_info_state()
    target_journal = project_info.get("target_journal", "").strip() or "American Journal of Sports Medicine"
    skill_model = os.getenv("OPENAI_MODEL", "gpt-4o")
    base_url = clean_base_url(os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"))
    api_key = clean_api_key(os.getenv("OPENAI_API_KEY", ""))

    with st.sidebar:
        st.success("已登录")
        st.write(f"当前用户：{login_user['username']}")
        st.write(f"角色：{login_user['role']}")
        if login_user["role"] == "admin":
            st.caption("管理员可查看用户角色信息；Demo 阶段不提供用户增删改页面。")
        st.warning("当前登录模块仅用于本地 Demo 演示，不适合作为生产环境认证系统。")
        if st.button("退出登录", use_container_width=True):
            logout()
            st.rerun()
        st.divider()
        st.header("工作流导航")
        st.markdown("Step 1：项目基础信息填写")
        st.markdown("Step 2：材料上传与解析")
        st.markdown("Step 3：文献检索与文献综述")
        st.markdown("Step 4：分章节生成论文")
        st.markdown("Step 5：图表管理与图文一致性检查")
        st.markdown("Step 6：Reviewer 评分与 Quality Gate")
        st.markdown("Step 7：论文反查重 / Similarity Check")
        st.markdown("Step 8：最终输出与下载")
        st.divider()
        st.caption(f"当前模型：{skill_model}")
        st.caption(f"目标期刊：{target_journal}")
        if st.session_state.get("last_final_dir"):
            st.caption(f"最近输出目录：{st.session_state['last_final_dir']}")

    tabs = st.tabs([
        "Step 1 基础信息",
        "Step 2 材料上传",
        "Step 3 文献综述",
        "Step 4 章节生成",
        "Step 5 图表检查",
        "Step 6 质量审查",
        "Step 7 论文反查重",
        "Step 8 输出下载",
    ])

    with tabs[0]:
        _step_header("Step 1：项目基础信息填写", "先补齐医学论文生成所需的最小上下文，便于后续章节提示和医生演示。")
        project_info = _render_project_info_form()
        _render_completeness(project_info)
        _next_step_hint("上传研究方案、语料文件、实验数据表、图表文件和已有参考文献。")

    with tabs[1]:
        _step_header("Step 2：材料上传与解析", "保留现有解析入口，仅整理上传分类和解析状态展示。")
        uploaded_file = st.file_uploader("上传研究方案 / 语料文件（DOCX / TXT）", type=["docx", "txt"], key="step2_corpus_upload")
        uploaded_tables = st.file_uploader("上传实验数据表", type=["csv", "xlsx", "xls", "txt", "docx"], accept_multiple_files=True, key="step2_table_uploads")
        uploaded_figures = st.file_uploader("上传图表文件", type=["png", "jpg", "jpeg", "tif", "tiff", "bmp"], accept_multiple_files=True, key="v2_figure_uploads")
        uploaded_refs = st.file_uploader("上传已有参考文献", type=["txt", "docx", "ris", "bib"], accept_multiple_files=True, key="step2_reference_uploads")
        st.session_state["step2_image_context_text"] = st.text_area("上传医生补充说明 / 图注 / 面板信息", value=st.session_state.get("step2_image_context_text", ""), height=110)
        st.session_state["step2_table_results_text"] = st.text_area("表格结果 / 关键定量数据", value=st.session_state.get("step2_table_results_text", ""), height=110)
        st.session_state["step2_journal_context_text"] = st.text_area("目标期刊格式要求", value=st.session_state.get("step2_journal_context_text", ""), height=90)
        corpus = load_corpus_from_file(uploaded_file) if uploaded_file else ""
        _remember_uploaded_corpus(uploaded_file, corpus)
        if uploaded_file and corpus and not corpus.startswith("[错误]"):
            analysis = st.session_state.get("current_analysis", {})
            cols = st.columns(4)
            cols[0].metric("字数", analysis.get("word_count", 0))
            cols[1].metric("数字线索", len(analysis.get("numbers", [])))
            cols[2].metric("P 值线索", len(analysis.get("p_values", [])))
            cols[3].metric("图表线索", len(analysis.get("figure_mentions", [])))
        rows = _file_status_rows(uploaded_file, corpus, uploaded_tables, uploaded_figures, uploaded_refs, st.session_state.get("step2_image_context_text", ""))
        if rows:
            st.dataframe(rows, use_container_width=True)
        else:
            st.info("尚未上传材料。")
        _next_step_hint("基于已上传语料生成检索关键词，筛选候选文献并生成文献综述。")

    with tabs[2]:
        _step_header("Step 3：文献检索与文献综述", "复用现有 PubMed 与 literature review 功能，展示检索式、候选文献、综述预览和 References。")
        corpus = st.session_state.get("current_corpus", "")
        if not corpus:
            st.warning("请先在 Step 2 上传研究方案 / 语料文件。")
        else:
            st.checkbox("显示开发调试信息", value=False, key="step3_debug_literature")
            if not st.session_state.get("literature_queries"):
                try:
                    st.session_state["literature_queries"] = build_pubmed_queries(ensure_text(corpus))
                except Exception as exc:
                    st.warning(f"检索式生成失败，已使用空检索式继续：{exc}")
                    _show_debug_traceback("Query builder debug traceback", exc)
                    st.session_state["literature_queries"] = []
            query_text = st.text_area("自动生成检索关键词 / 检索式（可编辑）", "\n".join(st.session_state["literature_queries"]), height=120)
            queries = [line.strip() for line in ensure_text(query_text).splitlines() if line.strip()]
            retmax = st.slider("每个检索式候选文献数", min_value=5, max_value=50, value=15, step=5)
            if st.button("检索 PubMed 文献", use_container_width=True):
                with st.spinner("正在检索并重排 PubMed 文献..."):
                    try:
                        items, lit_audit = search_and_rerank_pubmed(ensure_text(corpus), queries, retmax_per_query=retmax)
                        st.session_state["literature_queries"] = queries
                        st.session_state["literature_items"] = literature_items_to_dicts(items)
                        st.session_state["selected_literature_items"] = []
                        st.session_state["last_literature_audit"] = ensure_text(lit_audit)
                        st.success(f"检索到 {len(items)} 条候选文献。")
                    except Exception as exc:
                        st.warning(f"PubMed 检索失败，已保留当前候选列表：{exc}")
                        _show_debug_traceback("PubMed search debug traceback", exc)
            st.markdown("**候选文献列表**")
            items = literature_items_from_dicts(st.session_state.get("literature_items", []))
            selected_items: List[LiteratureItem] = []
            if items:
                for idx, item in enumerate(items):
                    pmid = safe_get_lit_field(item, "pmid", "")
                    doi = safe_get_lit_field(item, "doi", "")
                    title = safe_get_lit_field(item, "title", "Untitled")
                    year = safe_get_lit_field(item, "year", "")
                    journal = safe_get_lit_field(item, "journal", "")
                    abstract = safe_get_lit_field(item, "abstract", "")
                    selected = bool(safe_get_lit_field(item, "selected", False))
                    safe_id = str(pmid or doi or title[:50] or idx)
                    checked = st.checkbox(
                        f"{title} ({year})",
                        value=selected,
                        key=f"lit_select_workflow_{idx}_{safe_id}",
                    )
                    safe_set_lit_field(item, "selected", checked)
                    if checked:
                        selected_items.append(item)
                    with st.expander(f"查看文献：{title[:80]}"):
                        st.write(f"PMID: {pmid or '未提供'} | DOI: {doi or 'N/A'} | Journal: {journal or 'N/A'}")
                        st.write(abstract or "No abstract")
                st.session_state["selected_literature_items"] = selected_items
                st.session_state["literature_items"] = literature_items_to_dicts(items)
                st.info(f"当前已选择：{len(st.session_state.get('selected_literature_items', []))} 篇文献")
            else:
                st.info("尚无候选文献，请先检索或加入自有文献。")
            st.markdown("**加入自有文献**")
            user_links = st.text_area("粘贴 PubMed/DOI/网页链接，每行一条", height=80, key="workflow_user_links")
            user_ref_text = st.text_area("粘贴参考文献文本", height=100, key="workflow_user_ref_text")
            uploaded_refs_step3 = st.file_uploader("上传参考文献 TXT / DOCX", type=["txt", "docx"], accept_multiple_files=True, key="workflow_literature_ref_uploads")
            if st.button("加入自有文献", use_container_width=True):
                new_items: List[LiteratureItem] = []
                for line in user_links.splitlines():
                    try:
                        parsed = parse_link_reference(line.strip())
                        if parsed:
                            new_items.append(parsed)
                    except Exception as exc:
                        st.warning(f"文献链接解析失败，已跳过：{line.strip()}（{exc}）")
                        _show_debug_traceback("Reference link debug traceback", exc)
                if user_ref_text.strip():
                    try:
                        new_items.extend(parse_user_reference_text(user_ref_text))
                    except Exception as exc:
                        st.warning(f"参考文献文本解析失败，已跳过：{exc}")
                        _show_debug_traceback("Reference text debug traceback", exc)
                for ref_file in uploaded_refs_step3 or []:
                    ref_text = load_corpus_from_file(ref_file)
                    if ref_text and not ref_text.startswith("[错误]"):
                        try:
                            new_items.extend(parse_user_reference_text(ref_text))
                        except Exception as exc:
                            st.warning(f"参考文献文件解析失败，已跳过：{ref_file.name}（{exc}）")
                            _show_debug_traceback("Reference file debug traceback", exc)
                if new_items:
                    merged = items + new_items
                    st.session_state["literature_items"] = literature_items_to_dicts(merged)
                    st.session_state["selected_literature_items"] = st.session_state.get("selected_literature_items", [])
                    st.success(f"已加入 {len(new_items)} 条自有文献。")
                else:
                    st.warning("未识别到可加入的文献信息。")
            if st.button("生成文献综述与证据矩阵", use_container_width=True):
                selected_items = st.session_state.get("selected_literature_items", [])
                if not selected_items:
                    st.warning("请先勾选至少一篇文献。")
                else:
                    with st.spinner("正在生成文献综述..."):
                        corpus_text = (
                            st.session_state.get("corpus_text")
                            or st.session_state.get("source_text")
                            or st.session_state.get("uploaded_text")
                            or st.session_state.get("parsed_corpus")
                            or st.session_state.get("manuscript_source_text")
                            or corpus
                            or ""
                        )
                        corpus_text = ensure_text(corpus_text)
                        review_bundle = safe_generate_review(corpus_text, selected_items, target_journal)
                        review_text = review_bundle["review_text"]
                        zh_text = review_bundle["zh_text"]
                        audit = review_bundle["audit"]
                        evidence_matrix = review_bundle["evidence_matrix"]
                        out_dir = Path("output") / f"sci_agent_literature_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                        out_dir.mkdir(parents=True, exist_ok=True)
                        (out_dir / "literature_review.md").write_text(review_text, encoding="utf-8")
                        (out_dir / "literature_review_zh.md").write_text(zh_text, encoding="utf-8")
                        (out_dir / "literature_audit.md").write_text(audit, encoding="utf-8")
                        (out_dir / "selected_literature.json").write_text(json.dumps(literature_items_to_dicts(selected_items), ensure_ascii=False, indent=2), encoding="utf-8")
                        (out_dir / "evidence_matrix.md").write_text(evidence_matrix, encoding="utf-8")
                        st.session_state["last_literature_dir"] = str(out_dir)
                        st.session_state["last_literature_review_en"] = review_text
                        st.session_state["last_literature_review_zh"] = zh_text
                        st.session_state["last_literature_audit"] = audit
                        st.session_state["last_selected_literature_json"] = json.dumps(literature_items_to_dicts(selected_items), ensure_ascii=False, indent=2)
                        st.session_state["last_evidence_matrix"] = evidence_matrix
                        st.success(f"文献综述已生成：{out_dir}")
            preview_tabs = st.tabs(["文献综述输出预览", "中文综述", "References / Evidence Matrix", "文献审计"])
            preview_tabs[0].markdown(st.session_state.get("last_literature_review_en", "尚未生成文献综述。"))
            preview_tabs[1].markdown(st.session_state.get("last_literature_review_zh", "尚未生成中文综述。"))
            preview_tabs[2].markdown(st.session_state.get("last_evidence_matrix", "尚未生成 Evidence Matrix。"))
            preview_tabs[3].markdown(st.session_state.get("last_literature_audit", "尚未生成文献审计。"))
        _next_step_hint("运行 Skill Pipeline，按章节查看和核对论文初稿。")

    with tabs[3]:
        _step_header("Step 4：分章节生成论文", "按 Title、Abstract、Introduction、Methods、Results、Discussion 等章节展示当前初稿。")
        corpus = st.session_state.get("current_corpus", "")
        uploaded_file = st.session_state.get("step2_corpus_upload")
        uploaded_figures = st.session_state.get("v2_figure_uploads")
        if not corpus:
            st.warning("请先在 Step 2 上传并解析语料文件。")
        else:
            has_api_key_problem = bool(api_key_problem(api_key))
            if has_api_key_problem:
                st.error("OPENAI_API_KEY 未配置或格式异常，请在环境变量中配置后再生成。")
            debug_sections = st.checkbox("显示开发调试信息", value=False, key="step4_debug_sections")
            if st.button("运行 Skill 流水线并生成 / 重新生成全部章节", use_container_width=True, disabled=has_api_key_problem):
                with st.spinner("正在运行论文生成、Reviewer、Quality Gate 与输出打包..."):
                    _run_pipeline_from_workflow(uploaded_file, uploaded_figures, corpus, target_journal, skill_model, api_key, base_url)
                if debug_sections:
                    st.write("DEBUG generated sections:", st.session_state.get("generated_sections", {}).keys())
                    st.write("DEBUG missing sections:", st.session_state.get("generated_section_missing", []))
                    st.write("DEBUG pipeline success:", st.session_state.get("last_pipeline_success"))
                    st.write("DEBUG manuscript path:", st.session_state.get("generated_manuscript_path", ""))
                    st.write("DEBUG output files:", st.session_state.get("last_pipeline_output_files", []))
            elif debug_sections and st.session_state.get("generated_sections"):
                st.write("DEBUG generated sections:", st.session_state.get("generated_sections", {}).keys())
                st.write("DEBUG missing sections:", st.session_state.get("generated_section_missing", []))
                st.write("DEBUG pipeline success:", st.session_state.get("last_pipeline_success"))
                st.write("DEBUG manuscript path:", st.session_state.get("generated_manuscript_path", ""))
                st.write("DEBUG output files:", st.session_state.get("last_pipeline_output_files", []))
            _render_section_workspace(debug=debug_sections)
        _next_step_hint("检查 Figure 编号、图注、正文引用和图文一致性风险。")

    with tabs[4]:
        _step_header("Step 5：图表管理与图文一致性检查", "展示已识别 Figure、图注、正文引用状态和重复图注风险。")
        _render_figure_management()
        _next_step_hint("查看 Reviewer 评分、Quality Gate、幻觉审计和修改建议。")

    with tabs[5]:
        _step_header("Step 6：Reviewer 评分与 Quality Gate", "保留现有评分与 Quality Gate 输出，同时补齐演示所需维度展示。")
        _render_quality_dashboard()
        report_tabs = st.tabs(["Quality Gate", "Reviewer Report", "幻觉审计", "修改建议"])
        report_tabs[0].markdown(st.session_state.get("last_quality_gate", "尚未生成 Quality Gate 报告。"))
        report_tabs[1].markdown(st.session_state.get("last_reviewer_loop", "尚未生成 Reviewer 报告。"))
        report_tabs[2].markdown(st.session_state.get("last_audit", "尚未生成幻觉审计。"))
        report_tabs[3].markdown(st.session_state.get("last_revision_suggestions", "尚未生成修改建议。"))
        _next_step_hint("在投稿前进行相似度风险自检，查看高风险重复段落并生成降重建议。")

    with tabs[6]:
        _step_header("Step 7：论文反查重 / Similarity Check", "投稿前相似度风险自检；可上传正式查重报告辅助定位重复来源。")
        _render_similarity_check()
        _next_step_hint("下载英文初稿、中文说明稿、文献综述、评分报告和全部文件包。")

    with tabs[7]:
        _step_header("Step 8：最终输出与下载", "集中展示和下载论文初稿、综述、图注、Reviewer 与 Quality Gate 报告。")
        st.warning("本稿为 AI 辅助生成初稿，仅供医生审阅和修改，不可直接作为最终投稿版本。")
        output_tabs = st.tabs(["英文论文初稿", "中文说明稿", "文献综述", "Figure Legends", "Reviewer 评分报告", "Quality Gate 报告"])
        generated_sections = st.session_state.get("generated_sections", {})
        output_tabs[0].markdown(st.session_state.get("last_full_en", "尚未生成英文论文初稿。"))
        output_tabs[1].markdown(st.session_state.get("last_full_zh", "尚未生成中文说明稿。"))
        output_tabs[2].markdown(st.session_state.get("last_literature_review_en", "尚未生成文献综述。"))
        output_tabs[3].markdown(generated_sections.get("Figure Legends", "") or st.session_state.get("last_figure_module", "尚未生成 Figure Legends。"))
        output_tabs[4].json(st.session_state.get("last_reviewer_score", {}))
        output_tabs[5].markdown(st.session_state.get("last_quality_gate", "尚未生成 Quality Gate 报告。"))
        d1, d2, d3, d4 = st.columns(4)
        with d1:
            _download_if_text("下载英文论文初稿", st.session_state.get("last_full_en", ""), "full_paper_en.md")
            _download_if_text("下载中文说明稿", st.session_state.get("last_full_zh", ""), "full_paper_zh.md")
        with d2:
            _download_if_text("下载文献综述", st.session_state.get("last_literature_review_en", ""), "literature_review.md")
            _download_if_text("下载 Figure Legends", generated_sections.get("Figure Legends", ""), "figure_legends.md")
        with d3:
            _download_if_text("下载 Reviewer 评分报告", json.dumps(st.session_state.get("last_reviewer_score", {}), ensure_ascii=False, indent=2), "reviewer_score.json")
            _download_if_text("下载 Quality Gate 报告", st.session_state.get("last_quality_gate", ""), "quality_gate_report.md")
        with d4:
            zip_value = st.session_state.get("last_final_zip", "")
            zip_path = Path(zip_value) if zip_value else None
            if zip_path and zip_path.exists():
                st.download_button("下载全部文件 zip 包", zip_path.read_bytes(), file_name=zip_path.name, mime="application/zip")
            else:
                st.button("下载全部文件 zip 包", disabled=True)
            pdf_value = st.session_state.get("last_pdf_path", "")
            pdf_path = Path(pdf_value) if pdf_value else None
            if pdf_path and pdf_path.exists():
                st.download_button("下载嵌图 PDF", pdf_path.read_bytes(), file_name=pdf_path.name, mime="application/pdf")
        _next_step_hint("由医生逐项审阅、补充缺失信息，并根据 Reviewer 建议修改后再进入投稿准备。")


if __name__ == "__main__":
    main_workflow_demo()


