from openai import OpenAI
import json
import re
import streamlit as st
from docx import Document
import os

# 配置OpenAI API，优先读取环境变量 OPENAI_API_KEY
api_key = os.environ.get('OPENAI_API_KEY')
if not api_key:
    raise RuntimeError(
        'OPENAI_API_KEY 未设置。请在运行前设置环境变量，例如：\n'
        'PowerShell: $env:OPENAI_API_KEY="你的_api_key"\n'
        'cmd: set OPENAI_API_KEY=你的_api_key\n'
        '或在系统环境变量中添加该键。'
    )
client = OpenAI(api_key=api_key)

def extract_docx_data(file_path):
    """
    从DOCX文件中提取文本数据。
    输入: file_path (字符串, DOCX文件路径)
    输出: 提取的文本字符串
    """
    try:
        doc = Document(file_path)
        full_text = []
        for para in doc.paragraphs:
            full_text.append(para.text)
        return '\n'.join(full_text)
    except Exception as e:
        return f"Error extracting data: {str(e)}"


def detect_sensitive_info(text):
    patterns = [
        (r"姓名", "姓名字段"),
        (r"身份证|身份证号|身份证号码", "身份证号"),
        (r"病历号|病例号|住院号", "病历号"),
        (r"电话|手机|手机号|联系方式", "联系方式"),
        (r"邮箱|电子邮箱", "邮箱地址"),
        (r"\b\d{11}\b", "11位手机号"),
        (r"\b[1-9]\d{16}[0-9Xx]\b", "中国身份证号"),
        (r"\b\d{3}-\d{2}-\d{4}\b", "美国SSN格式"),
        (r"\b\d{4}-\d{2}-\d{2}\b", "日期格式"),
    ]
    warnings = []
    for pattern, label in patterns:
        matches = re.findall(pattern, text)
        if matches:
            formatted = ', '.join(matches[:3])
            if len(matches) > 3:
                formatted += '...'
            warnings.append(f"检测到{label}：{formatted}")
    keyword_alerts = [
        ("患者", "可能包含患者敏感信息"),
        ("受试者", "可能包含受试者敏感信息"),
        ("病人", "可能包含患者敏感信息"),
        ("住院", "可能包含住院相关敏感信息"),
        ("家庭住址", "可能包含地址敏感信息"),
    ]
    for keyword, label in keyword_alerts:
        if keyword in text:
            warnings.append(label)
    return list(dict.fromkeys(warnings))


def analyze_corpus_text(text):
    lower = text.lower()
    analysis = {
        'study_type': '研究类型待确认',
        'readiness': 'Level 0: 信息不足',
        'gaps': [],
        'notes': []
    }

    if any(k in lower for k in ['animal', 'rat', 'mouse', 'rabbit', 'in vivo', '动物实验', '大鼠', '小鼠']):
        analysis['study_type'] = '动物实验 / 转化医学'
    elif any(k in lower for k in ['in vitro', 'cell', '细胞', '体外']):
        analysis['study_type'] = '体外细胞实验'
    elif any(k in lower for k in ['clinical', '患者', '临床']):
        analysis['study_type'] = '临床研究'
    elif any(k in lower for k in ['review', '综述', 'meta']):
        analysis['study_type'] = '综述类研究'

    has_journal = '目标期刊' in text or 'Advanced Healthcare Materials' in text or 'journal' in lower
    has_methods = any(k in text for k in ['方法', '实验', '制备', '表征', '动物模型', '细胞', 'in vitro', 'in vivo'])
    has_results = any(k in text for k in ['结果', '结论', '显著', 'p <', 'p<', 'P <', 'P<', '±', '%', 'n='])
    has_ethics = any(k in text for k in ['伦理', '审批', 'IRB', 'IACUC', 'consent', 'approval', '知情同意'])
    has_references = '参考文献' in text or re.search(r'\[\d+\]', text) or 'doi' in lower or 'pubmed' in lower
    has_data_values = bool(re.search(r'\d+\s*±\s*\d+|\d+%|n\s*=\s*\d+', text))

    if not has_journal:
        analysis['gaps'].append('缺少明确目标期刊或投稿要求说明。')
    if not has_methods:
        analysis['gaps'].append('缺少详细实验方法和流程说明。')
    if not has_results and not has_data_values:
        analysis['gaps'].append('缺少实际结果数据或统计指标。')
    if not has_ethics:
        analysis['gaps'].append('缺少伦理审批或伦理声明信息。')
    if not has_references:
        analysis['gaps'].append('缺少参考文献或文献引用标记。')

    if has_methods and (has_results or has_data_values):
        analysis['readiness'] = 'Level 1: 可生成方法/结果框架，尚不具备发表草稿条件'
    if has_methods and (has_results or has_data_values) and has_ethics and has_references:
        analysis['readiness'] = 'Level 2: 可生成部分草稿，但仍需验证和补全'
    if has_methods and has_results and has_ethics and has_references and has_journal:
        analysis['readiness'] = 'Level 3: 语料较完整，可进入完整草稿撰写前审查'

    if '目标期刊' in text and 'Advanced Healthcare Materials' in text:
        analysis['notes'].append('已给出目标期刊名称，但需核实该期刊投稿具体要求。')
    if '雷帕霉素' in text or 'rapamycin' in lower:
        analysis['notes'].append('研究内容涉及药物递送与转化医学，需注意药物毒性与伦理声明。')
    if '脂肪浸润' in text or 'fatty infiltration' in lower:
        analysis['notes'].append('已包含疾病背景和研究目标，有利于撰写Introduction。')

    return analysis


def extract_references(text):
    doi_pattern = r"10\.\d{4,9}/[-._;()/:A-Za-z0-9]+"
    pmid_pattern = r"PMID[:\s]*\d+"
    citation_pattern = r"\[\d+\]"
    refs = set()
    refs.update(re.findall(doi_pattern, text))
    refs.update(re.findall(pmid_pattern, text))
    refs.update(re.findall(citation_pattern, text))
    return list(refs)


def generate_sci_draft_from_corpus(extracted_data, target_journal):
    """
    基于上传的语料生成SCI初稿。
    使用已有skill约束和证据审计，生成缺失项标记和补充要点。
    """
    references = extract_references(extracted_data)
    analysis = analyze_corpus_text(extracted_data)

    prompt = f"""
You are a scientific manuscript drafting assistant.
Generate an initial SCI-style paper draft using ONLY the provided evidence below.
Do NOT hallucinate data, results, methods, ethics approvals, references, or author information.
If information is missing, insert '[待补充]' and create a separate 'Missing Items' section listing the missing data.
Do not invent references; if no real references are provided, write '[待补充参考文献]'.
Respect the target journal formatting requirements where possible.
If the journal format is not known, include '[期刊格式待核查]'.

=== Provided Evidence ===
{extracted_data}

=== Evidence Analysis ===
Study type: {analysis['study_type']}
Readiness: {analysis['readiness']}
Notes:
"""
    for note in analysis['notes']:
        prompt += f"- {note}\n"
    prompt += "\n"
    if references:
        prompt += "References found in the text:\n"
        for ref in references:
            prompt += f"- {ref}\n"
        prompt += "\n"
    else:
        prompt += "References found in the text: [待补充参考文献]\n\n"

    prompt += f"Target journal: {target_journal if target_journal else '[待补充]'}\n"
    prompt += "\n"
    prompt += "Use the following structure:\n"
    prompt += "Title\nAbstract\nIntroduction\nMethods\nResults\nDiscussion\nConclusion\nReferences\nMissing Items\nSupplementary Points\n"

    prompt += "\nDraft the manuscript in formal scientific English. Wherever content is missing, use clearly visible placeholders."

    response = client.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=3200
    )
    draft = response['choices'][0]['message']['content']
    return draft


def generate_literature_review(user_input):
    """
    模拟literature-review SKILL的步骤，生成结构化文献综述。
    输入: 用户的论文核心思路（字符串）
    输出: 结构化的文献综述文本
    """
    # Step 1: Generate search queries
    search_prompt = f"Extract keywords from: {user_input}. Generate PubMed/Google Scholar search queries."
    search_response = client.chat.completions.create(
        model="gpt-4",  # 或使用Codex模型如code-davinci-002
        messages=[{"role": "user", "content": search_prompt}],
        max_tokens=200
    )
    search_queries = search_response['choices'][0]['message']['content']

    # Step 2: Retrieve candidate papers (模拟检索，实际中可集成PubMed API)
    papers_prompt = f"Based on queries: {search_queries}. Suggest 8-15 relevant papers for medical research on {user_input}. Include title, authors, year, journal."
    papers_response = client.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "user", "content": papers_prompt}],
        max_tokens=500
    )
    paper_list = papers_response['choices'][0]['message']['content']

    # Step 3: Extract information (模拟提取)
    extract_prompt = f"For each paper in: {paper_list}. Extract: research question, method, data type, key findings, limitations."
    extract_response = client.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "user", "content": extract_prompt}],
        max_tokens=800
    )
    extracted_info = extract_response['choices'][0]['message']['content']

    # Step 4: Build literature matrix
    matrix_prompt = f"Create a table (Paper, Theory, Method, Data, Findings, Limitations) from: {extracted_info}."
    matrix_response = client.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "user", "content": matrix_prompt}],
        max_tokens=600
    )
    literature_matrix = matrix_response['choices'][0]['message']['content']

    # Step 5: Synthesize
    synthesis_prompt = f"Synthesize consensus, controversy, method evolution, research gaps from: {extracted_info}."
    synthesis_response = client.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "user", "content": synthesis_prompt}],
        max_tokens=400
    )
    synthesis = synthesis_response['choices'][0]['message']['content']

    # 组合输出
    output = f"""
## 1. Search Queries
{search_queries}

## 2. Paper List
{paper_list}

## 3. Extracted Information from Papers
{extracted_info}

## 4. Literature Matrix
{literature_matrix}

## 5. Synthesis
{synthesis}
"""
    return output

def generate_full_paper(core_ideas, data_tables, target_journal):
    """
    生成完整SCI论文。
    输入: core_ideas (字符串), data_tables (字典或字符串), target_journal (字符串)
    输出: 完整论文文本
    """
    prompt = f"""
Generate a complete SCI medical English paper in IMRaD format for {target_journal}.
Core ideas: {core_ideas}
Key data/tables: {data_tables}
Include title, abstract, introduction, methods, results, discussion, references, tables/figures.
Ensure language is formal, citations in Vancouver style.
"""
    response = client.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=3000
    )
    full_paper = response['choices'][0]['message']['content']
    return full_paper

def generate_ethics_review(paper_draft):
    """
    模拟ethics-review SKILL，生成伦理审查报告。
    输入: paper_draft (字符串, 论文草稿)
    输出: 伦理审查报告
    """
    prompt = f"""
Review the ethical considerations in this SCI medical paper draft: {paper_draft}.
Assess compliance with standards like Declaration of Helsinki, ARRIVE guidelines.
Identify issues, suggest improvements.
Output as structured report.
"""
    response = client.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=500
    )
    ethics_report = response['choices'][0]['message']['content']
    return ethics_report

# Streamlit GUI
def main():
    st.title("SCI Paper Assistant - 医生论文写作工具")

    st.sidebar.header("功能选择")
    option = st.sidebar.selectbox("选择SKILL", ["SCI初稿", "文献综述", "完整论文", "伦理审查", "数据提取"])

    if option == "SCI初稿":
        st.header("基于语料生成SCI初稿")
        uploaded_file = st.file_uploader("上传DOCX文件（语料）", type="docx")
        target_journal = st.text_input("目标期刊", "Advanced Healthcare Materials")
        if uploaded_file is not None:
            with open("temp.docx", "wb") as f:
                f.write(uploaded_file.getvalue())
            extracted_data = extract_docx_data("temp.docx")
            os.remove("temp.docx")

            st.subheader("提取内容")
            st.text_area("提取的文本", extracted_data, height=300)

            if st.button("生成SCI初稿"):
                if extracted_data:
                    analysis = analyze_corpus_text(extracted_data)
                    sensitive = detect_sensitive_info(extracted_data)
                    st.subheader("SCI发表差距与补充要点")
                    st.markdown(f"**研究类型判断：** {analysis['study_type']}")
                    st.markdown(f"**当前就绪度：** {analysis['readiness']}")
                    if analysis['gaps']:
                        st.markdown("**主要差距:**")
                        for gap in analysis['gaps']:
                            st.write(f"- {gap}")
                    if analysis['notes']:
                        st.markdown("**补充说明:**")
                        for note in analysis['notes']:
                            st.write(f"- {note}")
                    if sensitive:
                        st.subheader("敏感数据提示")
                        st.warning("检测到可能的敏感信息，请进一步核查：")
                        for item in sensitive:
                            st.write(f"- {item}")
                    draft = generate_sci_draft_from_corpus(extracted_data, target_journal)
                    st.subheader("SCI初稿")
                    st.text_area("初稿输出", draft, height=500)
                    st.download_button("下载SCI初稿", draft, file_name="sci_initial_draft.md")

    elif option == "数据提取":
        st.header("从DOCX提取数据")
        uploaded_file = st.file_uploader("上传DOCX文件", type="docx")
        if uploaded_file is not None:
            # 保存临时文件
            with open("temp.docx", "wb") as f:
                f.write(uploaded_file.getvalue())
            extracted_data = extract_docx_data("temp.docx")
            st.text_area("提取的文本", extracted_data, height=300)
            os.remove("temp.docx")  # 清理临时文件

    elif option == "文献综述":
        st.header("生成文献综述")
        user_input = st.text_area("输入论文核心思路")
        if st.button("生成"):
            if user_input:
                review = generate_literature_review(user_input)
                st.markdown(review)
                st.download_button("下载", review, file_name="literature_review.md")

    elif option == "完整论文":
        st.header("生成完整论文")
        core_ideas = st.text_area("核心思路")
        data_tables = st.text_area("数据/表格")
        target_journal = st.text_input("目标期刊", "American Journal of Sports Medicine")
        if st.button("生成"):
            if core_ideas and data_tables:
                paper = generate_full_paper(core_ideas, data_tables, target_journal)
                st.markdown(paper)
                st.download_button("下载", paper, file_name="full_paper.md")

    elif option == "伦理审查":
        st.header("伦理审查")
        paper_draft = st.text_area("输入论文草稿")
        if st.button("审查"):
            if paper_draft:
                report = generate_ethics_review(paper_draft)
                st.markdown(report)
                st.download_button("下载", report, file_name="ethics_review.md")

if __name__ == "__main__":
    main()