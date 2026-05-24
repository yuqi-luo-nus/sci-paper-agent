# Quality Report

- article_type: original_research
- total word count: 6035
- required total words: [5000, 9000]
- section word count:
  - abstract: 944
  - introduction: 939
  - methods: 554
  - results: 450
  - discussion: 531
  - conclusion: 124
- reference count: 50
- citation density: 150.9
- code completeness: PASS
- placeholder check: PASS
- paragraph uniqueness: 1.0
- repeated ratio: 0.0229
- filler check: FAIL
- AI filler count: 1
- repeated opening ratio: 0.1437
- repeated sentence ratio: 0.1138
- duplicate figure legends: PASS
- reviewer score: 95
- pass / fail: FAIL
- repair rounds: 3

## Failed Reasons
- AI filler template text detected.
- AI filler, meta-writing, prompt leakage, or can-link template detected.
- Conclusion too short.
- Discussion too short.
- Methods too short.
- Repeated n-gram ratio exceeds configured anti-filler threshold.
- Repeated opening phrase ratio exceeds configured anti-filler threshold.
- Repeated sentence ratio exceeds configured anti-filler threshold.
- Results too short.

## Anti-Filler Details

- matched filler patterns:
  - future\ studies\ should
- affected sections:
  - Discussion: 1
- repetition metrics:
  - repeated_sentence_ratio: 0.1138
  - repeated_paragraph_ratio: 0.0
  - repeated_opening_phrase_ratio: 0.1437
  - repeated_ngram_ratio: 0.1805
- figure legend duplication:
  - {'passed': True, 'duplicate_numbers': {}, 'repeated_legend_text': [], 'figure_count': 7}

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
