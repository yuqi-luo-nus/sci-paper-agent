# Input Schema for SCI Manuscript Project

## 1. Purpose

定义研究输入的标准结构，确保所有数据、方法、结果和背书信息可追溯、可验证、可用于生成和审计。

## 2. Required Sections

### 2.1 Study Information

- `study_title`：研究标题或工作名称
- `study_type`：研究类型，例如 `translational biomaterials`、`animal study`、`cell experiment`
- `target_journal`：目标期刊名称
- `reporting_guideline`：推荐规范，例如 `ARRIVE`、`CONSORT`、`STROBE`

### 2.2 Research Question and Hypothesis

- `research_question`：核心研究问题
- `study_objective`：主要目标或假设
- `primary_endpoints`：主要终点
- `secondary_endpoints`：次要终点（如果有）

### 2.3 Methods and Protocol

- `experimental_design`：设计类型，例如随机对照、对照组、体外实验、动物模型
- `materials`：试剂/材料列表（包括制备方法、来源、规格）
- `animals` / `cells`：样本类型、物种、数量、年龄、性别、来源
- `interventions`：处理方式、剂量、给药途径、给药频率、时间点
- `measurements`：测量指标和方法
- `statistical_methods`：统计方法、显著性阈值、软件

### 2.4 Results and Evidence

- `raw_data_files`：数据表格路径或文件名
- `statistical_output`：具体统计结果、模型、p 值、置信区间
- `figures`：图表文件路径及说明
- `tables`：表格数据与来源说明
- `key_findings`：由医生确认的主要发现

### 2.5 Ethics and Disclosure

- `ethics_approval`：伦理批号、机构、批准日期
- `informed_consent`：是否有知情同意
- `trial_registration`：注册号（如适用）
- `funding_sources`：资金来源
- `conflicts_of_interest`：利益冲突声明
- `ai_usage`：AI 参与说明

### 2.6 References

- `reference_list`：已验证参考文献列表
- `reference_source`：每条引用的来源说明（PubMed ID / DOI / PDF）
- `citation_map`：claim 对应引用关系

## 3. Output Requirements

- 所有字段必须注明来源或标记为 `待补充`
- 不允许在 schema 内提供虚构数据
- 提供数据时优先给出原始文件路径和统计输出

## 4. Example/Demo Schema Snippet

The snippet below is only a demo case. It must not be used as the default topic for new manuscripts.

```yaml
study_title: "Rapamycin-loaded PCL-PEG nanoparticles for rotator cuff repair"
study_type: "translational biomaterials / animal study"
target_journal: "Advanced Healthcare Materials"
reporting_guideline: "ARRIVE"
research_question: "Can local sustained-release RAPA NPs inhibit fatty infiltration while reducing tendon cell toxicity?"

methods:
  experimental_design: "Delayed repair rat rotator cuff tear model with weekly nanoparticle injection vs daily free RAPA"
  animals:
    species: "Sprague-Dawley rat"
    n_total: 60
    groups:
      - Con
      - Transection
      - Free RAPA
      - RAPA/PCL-PEG NPs
  interventions:
    - name: "RAPA/PCL-PEG NPs"
      dose: "[待补充]"
      frequency: "weekly"

results:
  nanoparticle_characterization:
    size: "78.33±0.13 nm"
    PDI: "0.017±0.01"
    zeta_potential: "-5.71±0.21 mV"

ethics_approval:
  committee: "[待补充]"
  approval_number: "[待补充]"
```
