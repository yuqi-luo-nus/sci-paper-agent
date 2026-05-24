# Quality Report

- article_type: original_research
- total word count: 5453
- required total words: [5000, 9000]
- section word count:
  - abstract: 707
  - introduction: 719
  - methods: 485
  - results: 450
  - discussion: 484
  - conclusion: 124
- reference count: 50
- citation density: 143.5
- code completeness: PASS
- placeholder check: PASS
- paragraph uniqueness: 1.0
- repeated ratio: 0.0022
- filler check: PASS
- AI filler count: 0
- repeated opening ratio: 0.007
- repeated sentence ratio: 0.0
- duplicate figure legends: PASS
- reviewer score: 95
- pass / fail: FAIL
- repair rounds: 3

## Failed Reasons
- Citation density outside configured range.
- Conclusion too short.
- Discussion too short.
- Introduction too short.
- Methods too short.
- Results too short.

## Anti-Filler Details

- matched filler patterns:
  - None
- affected sections:
  - None
- repetition metrics:
  - repeated_sentence_ratio: 0.0
  - repeated_paragraph_ratio: 0.0
  - repeated_opening_phrase_ratio: 0.007
  - repeated_ngram_ratio: 0.0472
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
