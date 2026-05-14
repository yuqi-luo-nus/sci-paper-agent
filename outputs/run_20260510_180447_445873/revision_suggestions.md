# Revision Suggestions

- Reviewer score: 76/100
- Gate status: REVISION_REQUIRED

## Score Breakdown
- Topic Consistency: 30/100
- Human Writing Score: 95/100
- Scientific Narrative Score: 100/100
- Literature Reasoning Score: 100/100
- IMRaD completeness: 100/100
- AJSM style: 100/100
- AI repetition risk: 100/100
- Methods completeness: 100/100
- Results data support: 100/100
- Figure Completeness Score: 0/100
- Figure Mapping Validation: 0/100
- Markdown Image Integrity Check: 70/100
- Renderer Validation: 70/100
- Prompt Leakage Detection: 100/100
- Discussion depth: 100/100
- References completeness: 100/100
- Reference Completeness Check: 100/100
- Reference Candidate Count: 0/100

## Issues
- Figure Completeness Score is below 90 (0/100); missing image files: Figure 1, Figure 2, Figure 3, Figure 4, Figure 5, Figure 6, Figure 7, Figure 8.
- Figure captions exist without matching figure files: Figure 1, Figure 2, Figure 3, Figure 4, Figure 5, Figure 6, Figure 7, Figure 8
- Markdown Image Integrity Check failed; missing markdown image tags: path mismatch
- Reference Candidate Count is below 10 (0 detected).
- References contain DOI/PMID-like identifiers that are not marked [TO VERIFY].
- Topic Consistency is below 90 (30/100).
- Figure Completeness Score is below 90 (0/100); final_paper generation is blocked.
- Markdown Image Integrity Check or Renderer Validation is below 90; final_paper generation is blocked.
- Reference Candidate Count is below 10 (0/100); final_paper generation is blocked.

## Revision Suggestions
- Upload each referenced figure image so every Figure legend has a matching Markdown image and embedded PDF asset.
- Resolve caption-image mismatches before final output; caption-only figures are penalized automatically.
- Run render_fix pipeline so every present figure keeps a ![Figure X](figures/figureX.ext) markdown tag.
- Add at least 10 topic-matched [TO VERIFY] reference candidates for demonstration drafts.
- Remove unverified DOI/PMID values or replace them with DOI/PMID: [TO VERIFY].
- Remove off-topic content and ensure the manuscript remains locked to HLDR vs KSBR in a rabbit acute rotator cuff tear model.
- Regenerate after supplying complete quantitative Results evidence, Figure 1-8 image files, and verified references.
- References require manual verification or PubMed integration.
