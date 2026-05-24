# Revision Suggestions

- Reviewer score: 80/100
- Gate status: REVISION_REQUIRED

## Score Breakdown
- Topic Consistency: 100/100
- Translational Biomaterial Structure: 88/100
- Biomaterial Mechanism Reasoning: 100/100
- Drug Delivery Logic: 100/100
- Methods completeness: 100/100
- Discussion depth: 100/100
- Results data support: 100/100
- Human Writing Score: 100/100
- AI repetition risk: 100/100
- Figure Completeness Score: 70/100
- DOCX Figure Extraction Score: 70/100
- Figure Mapping Validation: 70/100
- Markdown Image Integrity Check: 70/100
- Figure Rendering Score: 70/100
- Renderer Validation: 70/100
- Prompt Leakage Detection: 100/100
- References completeness: 80/100
- Reference Completeness Check: 80/100
- Reference Candidate Count: 0/100
- Reference Relevance Check: 0/100
- Fake Citation Detection: 100/100
- Forbidden Keyword Check: 100/100

## Issues
- Missing translational biomaterial sections: Figure Legends
- Reference PubMed Count is below 10 (0 detected).
- Markdown Image Integrity Check failed; figure files may exist without retained markdown image tags.
- Discussion failed evidence guard; forbidden terms: adipogenesis
- Figure Legends failed evidence guard; no input-derived evidence anchor found
- Figure Completeness Score is below 90 (70/100); final_paper generation is blocked.
- Markdown Image Integrity Check or Renderer Validation is below 90; final_paper generation is blocked.
- Reference Candidate Count is below 10 (0/100); final_paper generation is blocked.
- Reference Relevance Check, Fake Citation Detection, or Forbidden Keyword Check failed; final_paper generation is blocked.
- Citation density outside configured range.
- In-text citations do not all have matching references.
- Main Body too short.
- Reference count insufficient.
- Review article has too few major subsections.
- Review subsection too short: Future Directions.
- Review subsection too short: Materials and Methods.
- Review subsection too short: Results.
- Total word count is below requirement.

## Revision Suggestions
- Regenerate using the translational_biomaterial_workflow section map.
- Retrieve at least 10 topic-matched real PubMed references before marking the manuscript final-ready.
- Revise title, abstract, Methods, Results, and Figure Legends so every claim is grounded in the source corpus or evidence_map.
- Regenerate after supplying complete quantitative Results evidence, Figure 1-8 image files, and verified references.
- References require manual verification or PubMed integration.
- Regenerate or repair only the failed sections listed in quality_report.md before final output is released.
