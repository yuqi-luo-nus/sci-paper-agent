# Quality Report

- article_type: review_article
- total word count: 10831
- required total words: [8000, 15000]
- section word count:
  - abstract: 2396
  - introduction: 1125
  - main_body: 3710
  - discussion: 161
  - future_directions: 265
  - conclusion: 138
- reference count: 80
- citation density: 120.3
- code completeness: PASS
- placeholder check: PASS
- paragraph uniqueness: 1.0
- repeated ratio: 0.0836
- filler check: FAIL
- AI filler count: 2
- repeated opening ratio: 0.4935
- repeated sentence ratio: 0.2817
- duplicate figure legends: PASS
- reviewer score: 100
- pass / fail: FAIL
- repair rounds: 3

## Failed Reasons
- AI filler, meta-writing, prompt leakage, or can-link template detected.
- Conclusion too short.
- Discussion too short.
- Future Directions too short.
- Main Body too short.
- Repeated n-gram ratio exceeds configured anti-filler threshold.
- Repeated opening phrase ratio exceeds configured anti-filler threshold.
- Repeated sentence ratio exceeds configured anti-filler threshold.
- Review subsection too short: Biochemical Cue and Cell Delivery Strategies.
- Review subsection too short: Biomaterial Strategies for Tendon Regeneration.
- Review subsection too short: Fibroblast–Macrophage Interaction in Tendon Repair.
- Review subsection too short: Scaffold Design and Mechanical Cues.

## Anti-Filler Details

- matched filler patterns:
  - repeated opening: a stronger evidence base would
  - repeated opening: clinical translation of tendon regenerative
- affected sections:
  - Repeated openings: 2
- repetition metrics:
  - repeated_sentence_ratio: 0.2817
  - repeated_paragraph_ratio: 0.0
  - repeated_opening_phrase_ratio: 0.4935
  - repeated_ngram_ratio: 0.762
- figure legend duplication:
  - {'passed': True, 'duplicate_numbers': {}, 'repeated_legend_text': [], 'figure_count': 4}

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
