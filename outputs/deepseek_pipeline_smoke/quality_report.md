## LLM Provider

- LLM provider: deepseek
- Model intro: deepseek-chat
- Model review: deepseek-chat
- Execution mode: real_api
- DEEPSEEK_API_KEY loaded: yes

# Quality Gate Report

- Status: FAIL
- Manuscript type: Translational Biomaterial
- Reviewer score: 78/100

## Failures
- Translational biomaterial manuscript is missing required sections: Figure Legends
- Drug delivery mechanism chain is incomplete.
- Markdown Image Integrity Check failed; figure files may exist without retained markdown image tags.
- Chinese manuscript contains obvious English mixing (score=23).
- Reviewer gate did not pass (score 78/100; see reviewer_score.json for failed subchecks).

## Warnings
- None

## Translational Biomaterial Gate
- Original Article structure is allowed only when Methods/Results support formulation, mechanism, delivery, and multilevel repair logic.
- Evaluation focuses on drug mechanism, sustained-release carrier design, local safety, biomaterial reasoning, reference integrity, and translational barriers.

## Section Word Count Gate

| Section | Words | Min | Target | Max | Status |
|---|---:|---:|---:|---:|---|
| Abstract | 7288 | 300 | 350 | 400 | FAIL: above max |
| Introduction | 0 | 1200 | 1500 | 1800 | FAIL: below min |
| Materials and Methods | 0 | 2200 | 2800 | 3500 | FAIL: below min |
| Results | 0 | 1800 | 2300 | 3000 | FAIL: below min |
| Discussion | 0 | 2200 | 2800 | 3500 | FAIL: below min |
| Conclusion | 192 | 150 | 250 | 400 | PASS |
| Total Body Words | 7480 | 8000 | 10000 | 12000 | FAIL |

## Reference Count Gate

| Item | Count | Min | Target | Max | Status |
|---|---:|---:|---:|---:|---|
| References | 12 | 40 | 55 | 80 | FAIL: below minimum |

## Placeholder Phrase Gate

| Phrase | Count | Status |
|---|---:|---|
| None | 0 | PASS |

## Methods Subsection Gate
- Status: FAIL
- Methods missing general structure categories: study_design, study_object, grouping_or_exposure, procedure_or_collection, outcome_measures, statistical_analysis (0/6 detected)
- Methods missing general structure category: statistical_analysis

## Results Fact Constraint Gate
- Status: PASS

## Final Output Gate

- FAIL
- FINAL OUTPUT BLOCKED
- Abstract above maximum word count: 7288 > 400
- Introduction below minimum word count: 0 < 1200
- Materials and Methods below minimum word count: 0 < 2200
- Results below minimum word count: 0 < 1800
- Discussion below minimum word count: 0 < 2200
- References below minimum count: 12 < 40
- Total body words below minimum: 7480 < 8000
- Methods missing general structure categories: study_design, study_object, grouping_or_exposure, procedure_or_collection, outcome_measures, statistical_analysis (0/6 detected)
- Methods missing general structure category: statistical_analysis
