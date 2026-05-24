# Quality Report

- article_type: original_research
- total word count: 2519
- required total words: [5000, 9000]
- section word count:
  - abstract: 231
  - introduction: 238
  - methods: 169
  - results: 438
  - discussion: 703
  - conclusion: 26
- reference count: 0
- citation density: None
- code completeness: PASS
- placeholder check: PASS
- paragraph uniqueness: 0.0
- repeated ratio: 0.0074
- filler check: PASS
- AI filler count: 0
- repeated opening ratio: 0.0411
- repeated sentence ratio: 0.0274
- duplicate figure legends: PASS
- reviewer score: 84
- pass / fail: FAIL
- repair rounds: 0

## Failed Reasons
- Abstract too short.
- Conclusion too short.
- Discussion too short.
- Introduction too short.
- Methods too short.
- No in-text citations detected.
- Reference count insufficient.
- Repeated n-gram ratio exceeds configured anti-filler threshold.
- Results too short.
- Total word count is below hospital acceptance threshold (5000).
- Total word count is below requirement.

## Anti-Filler Details

- matched filler patterns:
  - None
- affected sections:
  - None
- repetition metrics:
  - repeated_sentence_ratio: 0.0274
  - repeated_paragraph_ratio: 0.0
  - repeated_opening_phrase_ratio: 0.0411
  - repeated_ngram_ratio: 0.0934
- figure legend duplication:
  - {'passed': True, 'duplicate_numbers': {}, 'repeated_legend_text': [], 'figure_count': 8}

## Final Sanitizer Report

- Instruction leakage count: 0
- AI filler count: 0
- Placeholder count: 0
- Empty subsection count: 0
- Duplicate figure legend count: 0
- Removed paragraphs: 0
- Removed sentences: 7
- Sections affected: Discussion, Materials and Methods
- Final output blocked: yes
- Block reason: Abstract too short.; Conclusion too short.; Discussion too short.; Introduction too short.; Methods too short.; No in-text citations detected.; Reference count insufficient.; Repeated n-gram ratio exceeds configured anti-filler threshold.; Results too short.; Total word count is below hospital acceptance threshold (5000).; Total word count is below requirement.; abstract too short after sanitizer.; conclusion too short after sanitizer.; discussion too short after sanitizer.; introduction too short after sanitizer.; methods too short after sanitizer.; results too short after sanitizer.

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
