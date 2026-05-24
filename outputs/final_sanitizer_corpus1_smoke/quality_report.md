# Quality Report

- article_type: original_research
- total word count: 5493
- required total words: [5000, 9000]
- section word count:
  - abstract: 731
  - introduction: 567
  - methods: 329
  - results: 519
  - discussion: 703
  - conclusion: 70
- reference count: 50
- citation density: 161.6
- code completeness: PASS
- placeholder check: PASS
- paragraph uniqueness: 1.0
- repeated ratio: 0.0053
- filler check: PASS
- AI filler count: 0
- repeated opening ratio: 0.0159
- repeated sentence ratio: 0.0159
- duplicate figure legends: PASS
- reviewer score: 93
- pass / fail: FAIL
- repair rounds: 3

## Failed Reasons
- Conclusion too short.
- Discussion too short.
- Introduction too short.
- Methods too short.
- Repeated n-gram ratio exceeds configured anti-filler threshold.
- Results too short.
- Too many references are not cited in the manuscript body.

## Anti-Filler Details

- matched filler patterns:
  - None
- affected sections:
  - None
- repetition metrics:
  - repeated_sentence_ratio: 0.0159
  - repeated_paragraph_ratio: 0.0
  - repeated_opening_phrase_ratio: 0.0159
  - repeated_ngram_ratio: 0.0925
- figure legend duplication:
  - {'passed': True, 'duplicate_numbers': {}, 'repeated_legend_text': [], 'figure_count': 8}

## Final Sanitizer Report

- Instruction leakage count: 0
- AI filler count: 0
- Placeholder count: 0
- Empty subsection count: 0
- Duplicate figure legend count: 0
- Removed paragraphs: 0
- Removed sentences: 6
- Sections affected: Discussion, Materials and Methods
- Final output blocked: yes
- Block reason: Conclusion too short.; Discussion too short.; Introduction too short.; Methods too short.; Repeated n-gram ratio exceeds configured anti-filler threshold.; Results too short.; Too many references are not cited in the manuscript body.; conclusion too short after sanitizer.; discussion too short after sanitizer.; introduction too short after sanitizer.; methods too short after sanitizer.; results too short after sanitizer.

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
