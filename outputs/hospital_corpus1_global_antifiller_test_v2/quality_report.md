# Quality Report

- article_type: original_research
- total word count: 6199
- required total words: [5000, 9000]
- section word count:
  - abstract: 933
  - introduction: 811
  - methods: 466
  - results: 560
  - discussion: 713
  - conclusion: 94
- reference count: 50
- citation density: 151.2
- code completeness: PASS
- placeholder check: PASS
- paragraph uniqueness: 1.0
- repeated ratio: 0.0244
- filler check: PASS
- AI filler count: 0
- repeated opening ratio: 0.1538
- repeated sentence ratio: 0.1154
- duplicate figure legends: PASS
- reviewer score: 91
- pass / fail: FAIL
- repair rounds: 3

## Failed Reasons
- Conclusion too short.
- Discussion too short.
- Methods too short.
- Repeated n-gram ratio exceeds configured anti-filler threshold.
- Repeated opening phrase ratio exceeds configured anti-filler threshold.
- Repeated sentence ratio exceeds configured anti-filler threshold.
- Results too short.

## Anti-Filler Details

- matched filler patterns:
  - None
- affected sections:
  - None
- repetition metrics:
  - repeated_sentence_ratio: 0.1154
  - repeated_paragraph_ratio: 0.0
  - repeated_opening_phrase_ratio: 0.1538
  - repeated_ngram_ratio: 0.2078
- figure legend duplication:
  - {'passed': True, 'duplicate_numbers': {}, 'repeated_legend_text': [], 'figure_count': 8}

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
