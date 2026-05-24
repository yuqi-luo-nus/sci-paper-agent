# Quality Report

- article_type: original_research
- total word count: 5303
- required total words: [5000, 9000]
- section word count:
  - abstract: 516
  - introduction: 124
  - methods: 137
  - results: 0
  - discussion: 925
  - conclusion: 77
- reference count: 50
- citation density: 139.6
- code completeness: PASS
- placeholder check: PASS
- paragraph uniqueness: 1.0
- repeated ratio: 0.0049
- filler check: FAIL
- AI filler count: 1
- repeated opening ratio: 0.0169
- repeated sentence ratio: 0.0169
- duplicate figure legends: PASS
- reviewer score: 91
- pass / fail: FAIL
- repair rounds: 3

## Failed Reasons
- AI filler, meta-writing, prompt leakage, or can-link template detected.
- Citation density outside configured range.
- Conclusion too short.
- Discussion too short.
- Instruction leakage, writing guidance, or reviewer-style comment detected.
- Introduction too short.
- Methods too short.
- Repeated n-gram ratio exceeds configured anti-filler threshold.
- Results too short.

## Anti-Filler Details

- matched filler patterns:
  - should\ be\ included\ only\ if\ explicitly\ provided
- affected sections:
  - Structured Abstract: 1
- repetition metrics:
  - repeated_sentence_ratio: 0.0169
  - repeated_paragraph_ratio: 0.0
  - repeated_opening_phrase_ratio: 0.0169
  - repeated_ngram_ratio: 0.0844
- figure legend duplication:
  - {'passed': True, 'duplicate_numbers': {}, 'repeated_legend_text': [], 'figure_count': 8}

## Final Sanitizer Report

- Instruction leakage count: 2
- AI filler count: 1
- Placeholder count: 0
- Empty subsection count: 0
- Duplicate figure legend count: 0
- Removed paragraphs: 0
- Removed sentences: 7
- Sections affected: Discussion, Structured Abstract
- Final output blocked: yes
- Block reason: AI filler remains after sanitizer.; AI filler, meta-writing, prompt leakage, or can-link template detected.; Citation density outside configured range.; Conclusion too short.; Discussion too short.; Instruction leakage remains after sanitizer.; Instruction leakage, writing guidance, or reviewer-style comment detected.; Introduction too short.; Methods too short.; Repeated n-gram ratio exceeds configured anti-filler threshold.; Results too short.

## External LLM Usage

- DeepSeek configured: no
- DeepSeek sections:
  - None
- Model used:
  - deepseek-chat
- Fallback used: yes
- DeepSeek anti-filler check: N/A
- DeepSeek repetition check: N/A
- DeepSeek citation validation: N/A
- Note: DeepSeek API not configured, fallback used.

## Final Recommendation
Block final outputs and provide this quality_report.md for targeted regeneration or author-supplied missing evidence.
