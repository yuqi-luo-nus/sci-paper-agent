# Quality Report

- article_type: review_article
- total word count: 6122
- required total words: [8000, 15000]
- section word count:
  - abstract: 833
  - introduction: 375
  - main_body: 1389
  - discussion: 144
  - future_directions: 204
  - conclusion: 138
- reference count: 80
- citation density: 102.0
- code completeness: PASS
- placeholder check: PASS
- paragraph uniqueness: 1.0
- repeated ratio: 0.0002
- filler check: PASS
- AI filler count: 0
- repeated opening ratio: 0.0
- repeated sentence ratio: 0.0
- duplicate figure legends: PASS
- reviewer score: 100
- pass / fail: FAIL
- repair rounds: 3

## Failed Reasons
- Citation density outside configured range.
- Conclusion too short.
- Discussion too short.
- Future Directions too short.
- Introduction too short.
- Main Body too short.
- Review article total word count is below hospital acceptance threshold (9000).
- Review subsection too short: Biochemical Cue and Cell Delivery Strategies.
- Review subsection too short: Biological Phases of Tendon Healing.
- Review subsection too short: Biomaterial Strategies for Tendon Regeneration.
- Review subsection too short: Fibroblast–Macrophage Interaction in Tendon Repair.
- Review subsection too short: Inflammation and Macrophage Polarization.
- Review subsection too short: Integrative Evidence Synthesis.
- Review subsection too short: Scaffold Design and Mechanical Cues.
- Review subsection too short: Tendon Structure and Extracellular Matrix Organization.
- Total word count is below requirement.

## Anti-Filler Details

- matched filler patterns:
  - None
- affected sections:
  - None
- repetition metrics:
  - repeated_sentence_ratio: 0.0
  - repeated_paragraph_ratio: 0.0
  - repeated_opening_phrase_ratio: 0.0
  - repeated_ngram_ratio: 0.0145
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
