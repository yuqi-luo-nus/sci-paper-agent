# Workflow and Readiness

## Contents
- End-to-end workflow
- PDF/source completeness check
- Readiness levels
- Gap output template
- Compact first-response template

## End-to-end workflow
1. Intake doctor request.
2. Classify study type.
3. Check input completeness.
4. If the source is a PDF, check whether text extraction is complete or whether figure/table/image evidence must be inspected separately.
5. Assign readiness level.
6. Ask for missing critical inputs or downgrade output.
7. Fetch or use target journal guidelines.
8. Map evidence to manuscript sections.
9. Draft manuscript.
10. Track doctor revisions.
11. Run pre-submission audit.
12. Obtain doctor confirmation.
13. Assemble submission package.

## PDF/source completeness check
When the input is a PDF, do not assume text extraction is complete.

If local Poppler tools are available, first build a multimodal intake bundle:

```bash
scripts/pdf_intake_bundle.py path/to/manuscript.pdf --out path/to/pdf-intake/manuscript --dpi 180
```

The bundle contains:
- `text/full.txt` for text-layer screening
- `pages/page-XXX.png` for full-page visual inspection
- `embedded-images/` for extracted image objects
- `image-list.txt` for image inventory
- `manifest.json` for counts and completeness classification
- `report.md` for agent-facing reading guidance

Check and report:
- text layer present or scanned/image-only
- page count
- embedded images/figures count, when detectable
- tables that may be rendered as images
- figure legends/captions captured by text extraction
- supplemental files referenced but not provided
- whether image panels, labels, scale bars, curves, and statistical markers require visual inspection

Rules:
- `pdftotext` or OCR text is acceptable for title/abstract/body screening only.
- If the PDF contains figures, charts, microscopy images, radiology images, diagrams, graphical abstracts, or tables as images, mark text-only extraction as incomplete.
- Do not produce final figure legends, results interpretation, or figure-to-text consistency audit from text-only extraction.
- If visual extraction is unavailable, downgrade readiness or mark figure-dependent claims as `[需图像核验]`.
- Ask the doctor for original figures/tables/statistical outputs when PDF images are insufficient or compressed.

## Readiness levels

### Level 0: cannot draft
Use when:
- research question is unclear
- no core data/results exist
- conclusion has no evidence
- user asks to fabricate data, p-values, references, ethics, or trial registration
- ethics/privacy risk is unresolved

Output:
- refuse full draft
- give missing-input list
- offer outline or data collection template only if safe

### Level 1: outline only
Use when:
- research direction exists
- study design or data are incomplete

Output:
- title directions
- IMRaD outline
- data collection checklist
- figure/table plan

### Level 2: partial draft
Use when:
- methods are mostly clear but results are incomplete
- figures exist but statistics are missing
- target-journal requirements are unknown

Output:
- Introduction
- Methods
- Results skeleton
- Figure legend draft
- Discussion with explicit verification marks

### Level 3: full draft
Use when:
- study type, sample, methods, data, major results, figures, and target journal are clear
- ethics/declarations can be stated or marked

Output:
- full IMRaD manuscript draft
- abstract/keywords
- figure legends/tables
- declarations
- verification checklist

### Level 4: near-submission
Use when:
- journal guidelines are checked
- references, figures, declarations, privacy, and doctor confirmations are mostly closed

Output:
- submission-ready manuscript package
- cover letter
- checklist
- audit report
- doctor confirmation checklist

## Gap output template
```markdown
当前判断：Level X

不能直接生成完整论文的原因：
- ...

请补充以下信息：
1. ...

当前可以先交付：
- ...
```

## Compact first-response template
Use this shorter pattern when the doctor gives an initial intake casually or asks whether the manuscript can be written:

```markdown
我先按投稿准备度判断：目前是 Level X。可以做：[当前可交付]；暂不能做：[被阻断输出]。

优先补：[3-6 个关键缺口]。

如果确认，我先输出：[下一步安全交付物]。
```

Keep the first response short unless the doctor asks for a full gap analysis.
