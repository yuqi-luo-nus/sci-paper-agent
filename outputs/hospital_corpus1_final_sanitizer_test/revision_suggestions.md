# Revision Suggestions

- Reviewer score: 91/100
- Gate status: REVISION_REQUIRED

## Score Breakdown
- Topic Consistency: 100/100
- Human Writing Score: 95/100
- Scientific Narrative Score: 100/100
- Literature Reasoning Score: 100/100
- IMRaD completeness: 100/100
- AJSM style: 100/100
- AI repetition risk: 10/100
- Methods completeness: 88/100
- Results data support: 100/100
- Figure Completeness Score: 100/100
- DOCX Figure Extraction Score: 100/100
- Figure Mapping Validation: 100/100
- Markdown Image Integrity Check: 100/100
- Figure Rendering Score: 100/100
- Renderer Validation: 100/100
- Prompt Leakage Detection: 100/100
- Discussion depth: 100/100
- References completeness: 100/100
- Reference Completeness Check: 100/100
- Reference Candidate Count: 100/100
- Reference Relevance Check: 100/100
- Fake Citation Detection: 0/100
- Forbidden Keyword Check: 100/100

## Issues
- Methods missing required subsections: Animal Model
- Fake Citation Detection failed; citation-like template fields remain in References.
- Draft still contains generic/meta drafting language.
- Reference Relevance Check, Fake Citation Detection, or Forbidden Keyword Check failed; final_paper generation is blocked.
- AI filler, meta-writing, prompt leakage, or can-link template detected.
- Citation density outside configured range.
- Conclusion too short.
- Discussion too short.
- Instruction leakage, writing guidance, or reviewer-style comment detected.
- Introduction too short.
- Methods too short.
- Repeated n-gram ratio exceeds configured anti-filler threshold.
- Results too short.

## Revision Suggestions
- Complete the Methods subsections with protocol details, marking unknown items as [TO VERIFY].
- Remove template citation fields and rerun PubMed reference retrieval.
- Rewrite meta-language into manuscript prose or move it to audit files.
- Regenerate after supplying complete quantitative Results evidence, Figure 1-8 image files, and verified references.
- References require manual verification or PubMed integration.
- Regenerate or repair only the failed sections listed in quality_report.md before final output is released.
