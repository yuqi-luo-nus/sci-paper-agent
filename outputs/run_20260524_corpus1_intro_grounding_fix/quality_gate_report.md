## LLM Provider

- LLM provider: deepseek
- Model intro: deepseek-chat
- Model review: deepseek-chat
- Execution mode: real_api
- DEEPSEEK_API_KEY loaded: yes

# Quality Report

## Section Word Count Gate

| Section | Words | Min | Target | Max | Status |
|---|---:|---:|---:|---:|---|
| Abstract | 295 | 300 | 350 | 400 | FAIL: below min |
| Introduction | 1105 | 1000 | 1200 | 1500 | PASS |
| Materials and Methods | 1299 | 1800 | 2300 | 2800 | FAIL: below min |
| Results | 266 | 1400 | 1900 | 2400 | FAIL: below min |
| Discussion | 2069 | 1800 | 2500 | 3200 | PASS |
| Conclusion | 232 | 150 | 250 | 400 | PASS |
| Total Body Words | 5266 | 7500 | 9500 | 12000 | FAIL |

| Item | Result |
|---|---|
| Article type | biomechanical_study |
| Total body words | 5266 |
| Required range | 7500-12000 |
| References count | 90 |
| References required minimum | 40 |

Failed section word-count checks:
- Abstract failed: current word count 295, required minimum 300; rewrite attempted: see section_rewrite_attempts.json when present.
- Materials and Methods failed: current word count 1299, required minimum 1800; rewrite attempted: see section_rewrite_attempts.json when present.
- Results failed: current word count 266, required minimum 1400; rewrite attempted: see section_rewrite_attempts.json when present.

## Reference Count Gate

| Item | Count | Min | Target | Max | Status |
|---|---:|---:|---:|---:|---|
| References | 90 | 40 | 55 | 100 | PASS |

## Reference Quality Gate

| Item | Result |
|---|---|
| Article type | biomechanical_study |
| Reference count | 90 |
| Required minimum | 40 |
| Duplicate rate | 0.0% |
| PMID completeness | 100.0% |
| DOI completeness | 100.0% |
| Fake references detected | 0 |
| Cache used | yes |
| PubMed retrieval count | 0 |
| Rewrite required | no |

## Figure Image Gate

| Figure | Image path | Exists | Caption exists | Status |
|---|---|---|---|---|
| Figure 1 | figures/figure1.png | yes | yes | PASS |
| Figure 2 | figures/figure2.png | yes | yes | PASS |
| Figure 3 | figures/figure3.png | yes | yes | PASS |
| Figure 4 | figures/figure4.png | yes | yes | PASS |
| Figure 5 | figures/figure5.png | yes | yes | PASS |
| Figure 6 | figures/figure6.png | yes | yes | PASS |
| Figure 7 | figures/figure7.png | yes | yes | PASS |
| Figure 8 | figures/figure8.png | yes | yes | PASS |

## Placeholder Phrase Gate

| Phrase | Count | Status |
|---|---:|---|
| the provided materials | 5 | FAIL |
| not detected in the source caption | 10 | FAIL |

## Introduction Quality Gate

| Item | Result |
|---|---|
| Article type | biomechanical_study |
| Word count | 1105 |
| Required range | 1000-1500 |
| Citation markers | 7 |
| Required citation markers | 6 |
| AI filler count | 1 |
| Source grounding | PASS |
| Has clear gap | PASS |
| Has purpose/aim | PASS |
| Has hypothesis if applicable | PASS |
| Rewrite attempted | yes |
| Protected assets unchanged | PASS |
| Reference support | PASS |
| Supported source terms | CD31, HLDR, KSBR, MRI SNQ, Safranin O, collagen type I, rabbit, rabbit model, rat, rotator cuff tear, tendon-to-bone healing |
| Abbreviation support | HLDR=h loop double row repair, KSBR=suture bridge repair, Safranin O=safranin o fast green |
- Introduction AI filler warning: 1 filler phrase(s) detected.
- Introduction paragraph citation support warning: 4/5 substantive paragraph(s) contain citation markers.

## Methods Quality Gate

| Item | Result |
|---|---|
| Article type | biomechanical_study |
| Word count | 1299 |
| Required range | 1800-2800 |
| Structure completeness | PASS |
| Source grounding | FAIL |
| Unsupported details | WARNING |
| Rewrite required | yes |
| Hallucinated parameters detected | 2 |
| Statistical analysis present | PASS |

- Methods rewrite required
- Methods below required range for biomechanical_study: 1299 < 1800
- Methods contain unsupported experimental detail(s): μm; dilution
- unsupported details detected
- μm (high_risk_term)
- dilution (high_risk_term)
- Unsupported experimental detail detected: 2 high-risk item(s).

## Methods Subsection Gate
- Status: PASS

## Results Quality Gate

| Item | Result |
|---|---|
| Article type | biomechanical_study |
| Word count | 266 |
| Required range | 1400-2400 |
| Objectivity | PASS |
| Discussion contamination | PASS |
| Hallucinated findings | FAIL |
| Source grounding | FAIL |
| Unsupported outcomes | collagen organization |
| Rewrite required | yes |

- Results rewrite required
- Results below required range for biomechanical_study: 266 < 1400
- Results contain unsupported findings/statistics/outcomes: collagen organization
- Unsupported Results finding count: 1.

## Results Fact Constraint Gate
- Status: FAIL
- Results below required range for biomechanical_study: 266 < 1400
- Results contain unsupported findings/statistics/outcomes: collagen organization

## Discussion Quality Gate

| Item | Result |
|---|---|
| Article type | biomechanical_study |
| Word count | 2069 |
| Required range | 1800-3200 |
| Results redundancy | PASS |
| AI filler density | PASS |
| Critical analysis | PASS |
| Translational discussion | PASS |
| Limitations discussion | PASS |
| Rewrite required | no |

## Final Output Gate

- FAIL
- FINAL OUTPUT BLOCKED
- Abstract below minimum word count: 295 < 300
- Materials and Methods below minimum word count: 1299 < 1800
- Results below minimum word count: 266 < 1400
- Total body words below minimum: 5266 < 7500
- Placeholder phrase detected: the provided materials (5)
- Placeholder phrase detected: not detected in the source caption (10)
- Results below required range for biomechanical_study: 266 < 1400
- Results contain unsupported findings/statistics/outcomes: collagen organization
- Methods below required range for biomechanical_study: 1299 < 1800
- Methods contain unsupported experimental detail(s): μm; dilution
