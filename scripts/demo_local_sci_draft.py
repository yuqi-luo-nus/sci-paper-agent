#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Demo version for SCI manuscript drafting without paid APIs.

This script uses simple heuristic extraction and templated synthesis
from input text, so it can run offline without OpenAI or other paid APIs.
"""

import argparse
import os
import re
import textwrap

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None


def load_text(path: str) -> str:
    if path == "-":
        return os.sys.stdin.read().strip()
    with open(path, encoding="utf-8") as f:
        return f.read().strip()


def find_section_keywords(text: str) -> dict:
    lower = text.lower()
    return {
        "title": extract_title(text),
        "study_type": "临床研究" if any(k in lower for k in ["临床", "患者", "randomized", "trial"]) else
                       "转化医学研究" if any(k in lower for k in ["动物", "rat", "mouse", "in vivo", "动物实验"]) else
                       "体外实验" if any(k in lower for k in ["cell", "in vitro", "细胞", "体外"]) else
                       "综述" if any(k in lower for k in ["review", "综述", "meta"]) else
                       "医学研究",
        "objective": extract_objective(text),
        "methods": extract_methods(text),
        "results": extract_results(text),
        "conclusion": extract_conclusion(text),
        "references": extract_references(text),
    }


def extract_title(text: str) -> str:
    sentences = re.split(r'[。.!?]\s*', text)
    for s in sentences:
        if len(s) > 20 and any(k in s for k in ["研究", "评估", "治疗", "开发", "分析"]):
            return s.strip()[:120]
    return sentences[0].strip() if sentences else "SCI Manuscript Draft"


def extract_objective(text: str) -> str:
    match = re.search(r"目[的的].{5,120}(?:。|$)", text)
    if match:
        return match.group(0).strip().rstrip("。")
    match = re.search(r"(?:aim|objective|purpose|goal|目标).{5,120}(?:\.|$)", text, re.I)
    if match:
        return match.group(0).strip().rstrip(".")
    return "本研究旨在基于现有证据，提出一个可行的实验方案或临床策略。"


def extract_methods(text: str) -> str:
    methods = []
    if re.search(r"n=\d+|\d+ rats|\d+ mice|animal|in vitro|cell", text, re.I):
        methods.append("基于实验或动物模型开展研究，涵盖材料制备、体外验证和/或体内评估。")
    if re.search(r"polymer|nanoparticle|纳米|PCL|PEG|载药", text, re.I):
        methods.append("使用纳米材料或递送系统制备药物载体，并进行表征与释药研究。")
    if re.search(r"PCR|qPCR|Western|免疫|histology|组织学", text, re.I):
        methods.append("采用分子生物学和组织学方法评估生物学效应。")
    if not methods:
        methods.append("根据研究目标设计实验方法，包括材料制备、指标检测和统计分析。")
    return " ".join(methods)


def extract_results(text: str) -> str:
    numeric = re.findall(r"\d+\.?\d*\s*(?:%|nm|mg|g|n=|±)", text)
    if numeric:
        sample = numeric[:5]
        return f"初步结果显示存在可量化的变化，示例数据包括：{', '.join(sample)}。"
    if re.search(r"显著|increase|decrease|抑制|促进|改善", text, re.I):
        return "结果表明所提出的方案具有显著效应，可有效改善关键指标。"
    return "结果尚未完全明确，需补充实验数据以验证研究假设。"


def extract_conclusion(text: str) -> str:
    if re.search(r"结论|conclusion|suggests|indicates", text, re.I):
        return "基于现有证据，本研究提出了一种潜在可行的策略，值得进一步验证。"
    return "本研究为后续探索该问题提供了初步思路，需通过更完整的数据和验证来确认。"


def extract_references(text: str) -> str:
    dois = re.findall(r"10\.\d{4,9}/[-._;()/:A-Za-z0-9]+", text)
    pmids = re.findall(r"PMID[:\s]*\d+", text, re.I)
    if dois or pmids:
        return "\n".join([f"- {item}" for item in (dois + pmids)])
    return "[待补充参考文献]"


def get_openai_client(api_key: str):
    if OpenAI is None:
        raise RuntimeError(
            "OpenAI SDK 未安装。请运行 `pip install openai` 或使用本地模式。"
        )
    if not api_key:
        raise RuntimeError(
            "未检测到 OPENAI_API_KEY。请设置环境变量或使用本地模式。"
        )
    base_url = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")
    return OpenAI(api_key=api_key, base_url=base_url)


def generate_openai_draft(text: str) -> str:
    api_key = os.environ.get("OPENAI_API_KEY")
    client = get_openai_client(api_key)
    prompt = f"""
You are a scientific manuscript drafting assistant. Generate a structured SCI-style draft from the following input. Use formal scientific English and keep all statements aligned with the provided content.

Input text:
{text}

Produce sections: Title, Abstract, Introduction, Methods, Results, Discussion, References, Missing Items.
If any required detail is missing, include a clear placeholder such as [待补充].
"""
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1600,
        temperature=0.6,
    )
    return response["choices"][0]["message"]["content"].strip()


def wrap_paragraph(text: str, width: int = 100) -> str:
    return "\n".join(textwrap.wrap(text, width=width))


def generate_demo_draft(text: str) -> str:
    sections = find_section_keywords(text)
    title = sections["title"]
    abstract = textwrap.dedent(f"""
    Background: {sections['study_type']} 背景与研究需求。
    Objective: {sections['objective']}
    Methods: {sections['methods']}
    Results: {sections['results']}
    Conclusion: {sections['conclusion']}
    """).strip()

    introduction = textwrap.dedent(f"""
    ## Introduction

    {wrap_paragraph('本研究属于' + sections['study_type'] + '，旨在解决当前领域中的关键问题。' + sections['objective'])}

    {wrap_paragraph('现有文献和实验背景提示，该方向具有较高的研究价值，尤其是在临床转化或材料性能方面。')}
    """).strip()

    methods = textwrap.dedent(f"""
    ## Methods

    {wrap_paragraph(sections['methods'])}

    {wrap_paragraph('本演示版本使用规则提取和模板生成，实际研究中应补充详细实验流程、材料、模型、数据收集和统计分析方法。')}
    """).strip()

    results = textwrap.dedent(f"""
    ## Results

    {wrap_paragraph(sections['results'])}

    {wrap_paragraph('若有具体实验数据，请在此补充结果对比、统计显著性和关键观察。')}
    """).strip()

    discussion = textwrap.dedent(f"""
    ## Discussion

    {wrap_paragraph('本研究提出的策略在理论上可改善目标指标，具有潜在的临床或工程应用价值。')}

    {wrap_paragraph('后续工作应验证方案的可重复性、机制解释和长期效果。')}
    """).strip()

    references = sections['references']
    missing = "[待补充]\n- 具体实验数据\n- 目标期刊要求\n- 真实参考文献"

    output = textwrap.dedent(f"""
    # {title}

    ## Abstract

    {abstract}

    ---

    {introduction}

    {methods}

    {results}

    {discussion}

    ---

    ## References
    {references}

    ## Missing Items
    {missing}
    """).strip()
    return output


def main() -> None:
    parser = argparse.ArgumentParser(
        description="SCI 论文草稿生成器：本地演示模式 + OpenAI 准备模式"
    )
    parser.add_argument("input", help="输入文本路径，或使用 '-' 从标准输入读取")
    parser.add_argument("-o", "--output", help="输出文件路径，默认打印到屏幕")
    parser.add_argument(
        "--mode",
        choices=["auto", "local", "openai"],
        default="auto",
        help="运行模式：auto=优先OpenAI（有API_KEY时），local=仅本地生成，openai=强制使用OpenAI",
    )
    args = parser.parse_args()

    text = load_text(args.input)
    if not text:
        raise ValueError("输入文本为空，请提供有效的研究描述或语料。")

    if args.mode == "openai":
        draft = generate_openai_draft(text)
    elif args.mode == "auto":
        api_key = os.environ.get("OPENAI_API_KEY")
        if api_key:
            try:
                draft = generate_openai_draft(text)
            except Exception as exc:
                print("警告：OpenAI 模式启动失败，退回到本地演示模式。", flush=True)
                print(f"原因：{exc}", flush=True)
                draft = generate_demo_draft(text)
        else:
            draft = generate_demo_draft(text)
    else:
        draft = generate_demo_draft(text)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(draft)
        print(f"演示稿已保存到: {args.output}")
    else:
        print(draft)


if __name__ == "__main__":
    main()
