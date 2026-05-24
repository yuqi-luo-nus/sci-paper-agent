# SCI Manuscript Project

## 目标

本项目致力于构建一个面向医学 SCI 论文的草稿生成和审计平台。原则是：

- 以**真实证据为基础**生成内容
- **绝不幻觉**、绝不虚构数据或参考文献
- 提供可审计的证据映射和质量检查
- 适配目标期刊要求并体现伦理合规

## 已建立的核心文档

- `PROJECT_PRINCIPLES.md`：项目约束原则和质量门禁
- `input_schema.md`：研究输入字段与数据结构规范
- `evidence_map_template.md`：生成前证据映射模板
- `submission_checklist.md`：期刊投稿前核查清单
- `audit_report_template.md`：审计报告模板
- `journal_guidelines/Advanced_Healthcare_Materials.md`：目标期刊指南模板

## 主要目录

- `scripts/`：生成、提取、审计脚本
- `.agents/`：skill 定义和 prompt 模板
- `references/`：守则、证据映射、工作流、审计规则
- `data/`：源语料、DOCX、输入数据
- `output/`：生成的论文稿件和审计报告

## 使用流程

1. **准备输入**：按照 `input_schema.md` 提供研究设计、数据、图表、伦理、参考文献。
2. **构建证据映射**：使用 `evidence_map_template.md` 标注每个 claim 的证据来源。
3. **执行生成**：运行已有脚本或 agent 生成草稿。
   - 语料分析前端：`streamlit run scripts/sci_corpus_analysis.py`
   - SCI 初稿生成前端：`streamlit run scripts/sci_paper_assistant.py`
4. **审计检查**：使用 `audit_report_template.md` 评估输出，确保无幻觉并符合发表标准。
5. **投稿准备**：根据 `submission_checklist.md` 和目标期刊指南完成最终校验。

## 当前建议

- 目前项目应定位为“SCI 论文草稿与审计平台”，而非“直接生成即可投稿论文”。
- 首先收集真实数据与参考文献，再进行生成。
- 关键能力是“验证真实性”而不是“写作漂亮”。

## 进一步扩展

- 补充更多期刊指南至 `journal_guidelines/`
- 将 `input_schema.md` 转化为结构化日志或 JSON schema
- 将审计逻辑嵌入脚本，自动识别 `[待医生补充]`、虚构引用、缺失数据
- 支持更多 study type 的报告标准

---

如需，我可以继续为你生成 `journal_guidelines/` 中更多期刊模板，或者把 `PROJECT_PRINCIPLES.md` 转成代码可读的规则配置。
## 新版 Skill Pipeline（已加入）

为避免“一次性大 Prompt 总结”导致输出像语料摘要，项目新增了显式 Skill 调度脚本：

```bash
python scripts/skill_pipeline_orchestrator.py --corpus "data/#U8bed#U65991.docx" --journal "American Journal of Sports Medicine" --mode local
```

输出目录示例：

```text
output/skill_pipeline_<语料名>_<时间>/
├── 00_intake_and_readiness.md
├── 01_evidence_map.md
├── 02_title.md
├── 03_abstract.md
├── 04_introduction.md
├── 05_methods.md
├── 06_results.md
├── 07_discussion.md
├── 08_conclusion.md
├── 09_figure_legends.md
├── 10_references.md
├── 11_reviewer_hallucination_audit.md
├── 12_full_paper.md
├── pipeline_metadata.json
└── skill_run_log.json
```

运行前端：

```bash
streamlit run scripts/sci_paper_frontend.py
```

## Similarity Check / 论文反查重（投稿前风险自检）

本项目新增独立的 `Similarity Check / 论文反查重` 模块，用于在论文初稿生成后进行投稿前相似度风险自检。该模块只做本地启发式文本匹配风险提示，并可辅助解析用户上传的 iThenticate / Turnitin / Crossref Similarity Check 导出报告中的重复百分比、来源线索和相关段落。

重要边界：

- Similarity Report 只能说明文本匹配风险，不等于直接判定抄袭或学术不端。
- 正式查重仍建议使用 iThenticate、Turnitin 或 Crossref Similarity Check。
- 本模块不覆盖原论文正文，只输出风险报告和降重建议。
- 降重建议必须保留原意、医学结论、统计数据和真实引用，不新增虚假数据或虚假参考文献。

前端使用：

1. 运行 `streamlit run scripts/sci_paper_frontend.py`。
2. 在 Step 4 生成论文初稿，或在 Step 7 上传待自检的 MD / DOCX / TXT / HTML 初稿。
3. 可选上传 iThenticate / Turnitin / Crossref Similarity Check 导出的 TXT / HTML / DOCX / MD 报告。
4. 点击 `论文反查重`、`查看高风险重复段落` 或 `生成降重建议`。

输出文件：

```text
output/similarity_check_report.md
output/similarity_rewrite_suggestions.md
```

上传语料后，使用页面里的“新版：真正按 Skill 流水线生成”模块。`local` 模式不需要 API；`auto/openai` 模式会按 section 分别调用模型，而不是把所有 prompt 拼成一次请求。
