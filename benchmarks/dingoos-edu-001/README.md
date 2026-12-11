# DINGOOS-EDU-001 — Independent Study Buddy learning evaluation

**Version:** 1.0.0  
**Baseline application:** corrected CommonGround / Study Buddy bundle and solver benchmark commit `934efaa6f78f4b2054fbe7b10c231f919dcfb08c`.  
**Purpose:** test whether Study Buddy use improves understanding, delayed retention and transfer/reasoning relative to an active comparison condition.

## Research question

Among learners studying introductory linear equations, does access to the Study Buddy instructional experience, compared with a time-matched active-control learning activity, improve independently assessed understanding, delayed retention and mathematical reasoning?

This is a protocol and reproducible scoring/analysis harness. It is **not** evidence that learning gains have occurred. No learner data are included. The only automated execution in CI uses explicitly synthetic records to test software correctness.

## Design

- Randomized, two-arm, active-control pilot.
- Arm 1: Study Buddy lesson, fixed 20-minute study window, standard lesson on linear equations.
- Arm 2: time-matched conventional worked-example / practice material covering the same objectives, with no Study Buddy feedback.
- Both arms receive the same assessment conditions, time limits, allowed aids and accommodations.
- Assess at baseline (pre), immediately after study (post), 7 days (retention primary endpoint), and 28 days (exploratory durability).
- Use forms A/B/C in a counterbalanced sequence across timepoints and arms. Do not repeat the same form for the same learner where feasible.
- Randomize learners 1:1, stratified by baseline score band and relevant prior attainment where lawfully available. Keep allocation concealed until baseline is complete.
- Assessors score constructed responses without knowing arm or timepoint. Remove names and arm labels from scripts. Two independent raters score a pre-specified subset; report agreement and resolve disagreements under a documented rule.
- Pre-register outcomes, exclusions, missing-data rules, analysis and stopping rules before recruiting.

## Outcomes

1. **Understanding (co-primary candidate):** conceptual explanation and equivalence reasoning items (rubric items 4 and 5) plus mathematical representation item 8.
2. **Delayed retention (primary):** total score at day 7, adjusted for baseline score; day 28 is exploratory.
3. **Mathematical reasoning / transfer:** error diagnosis, equation modelling and unfamiliar structural transfer items (5, 6 and 8).
4. **Secondary:** immediate post-test score, completion, hint use, learner-reported confidence (not a substitute for performance), and subgroup fairness checks where sample size and consent permit.

Do not collapse the three constructs into one headline score without also publishing each separately. Report score distributions, item-level results, missingness, attrition and confidence intervals.

## Assessment bank

`assessment-forms.v1.json` contains three 8-item parallel-form candidates:
- numeric solving,
- conceptual multiple-choice,
- explanation and error diagnosis,
- transfer to bracketed equations and word-problem modelling.

The forms have not been empirically equated. They must be piloted and item difficulty checked before interpreting small between-form differences. Constructed responses require human rubric scoring; do not use the Study Buddy system or a language model as the sole scorer.

## Participant safety and independence

- Obtain institutional ethics review / determination before recruitment where required.
- For minors, obtain appropriate parent/guardian permission and learner assent; participation must be voluntary and unrelated to access to ordinary education or services.
- Do not recruit from a position of authority without safeguards against coercion.
- Collect only a random participant code, arm, timepoint, form, item score, assessor code and minimal pre-registered covariates. Do not collect names, contact details, exact birth dates, free-text personal disclosures or sensitive personal information in the benchmark dataset.
- Keep the re-identification key outside the benchmark repository under the study custodian's control. Do not commit participant-level data or credentials to GitHub.
- Provide withdrawal and deletion procedures, retention periods and an accessible explanation. The product's normal progress persistence is not automatically research consent.
- No learner should be denied needed support. Provide an appropriate alternative after the study if the control group requests Study Buddy access.

## Minimum viable pilot and power

Begin with a feasibility pilot to test recruitment, timing, form equivalence, scoring reliability and follow-up completion. Do not label a small convenience pilot as proof of efficacy. Calculate the confirmatory sample size from a pre-specified smallest educationally meaningful effect, expected baseline/post correlation, attrition and clustering (if classes are randomized). Have an independent statistician review the calculation. Do not choose sample size after inspecting treatment effects.

## Data format

One JSON object per learner/timepoint/item in JSONL:
`participant_code, arm (study_buddy|active_control), timepoint (pre|post|day7|day28), form (A|B|C), item_id, score, max_score, assessor_code, blinded_score (boolean), synthetic (boolean)`.

Participant codes must be random and non-identifying. Every timepoint should contain exactly the items for its assigned form. Scores must be in [0, max_score]. Constructed response scores are entered by blinded human assessors according to the published rubric. The analysis script validates input and computes learner-level percentages and between-arm differences in change from baseline for post/day7/day28. It reports approximate 95% confidence intervals using Welch standard errors; use a pre-registered, independently reviewed model for confirmatory inference.

## Run the software checks

Requires Node.js 22+, no third-party dependencies:
```bash
node --test benchmarks/dingoos-edu-001/analyze.test.mjs
node benchmarks/dingoos-edu-001/analyze.mjs benchmarks/dingoos-edu-001/synthetic-example.jsonl
```

The included synthetic example exists only to verify parsing and calculations. It must never be represented as a real learner result.

## Interpretation rules

- Software tests passing means the benchmark tooling behaves as specified; it does not mean Study Buddy improves learning.
- A positive immediate post-test difference alone is not evidence of retention.
- A day-7 difference without baseline adjustment, attrition reporting and uncertainty is insufficient.
- Reasoning gains require performance on transfer and error-analysis items, not only repeated practice items.
- Any superiority claim requires independent replication or a pre-registered confirmatory study with adequate power.
