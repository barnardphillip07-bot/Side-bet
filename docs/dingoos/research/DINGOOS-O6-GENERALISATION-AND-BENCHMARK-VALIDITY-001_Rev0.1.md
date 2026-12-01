# DINGOOS O6 Generalisation and Benchmark-Validity Note

- **Record:** DINGOOS-O6-GEN-001
- **Revision:** Rev0.1
- **Date:** 2026-12-02
- **Repository:** barnardphillip07-bot/Side-bet
- **Branch:** dingoos/poc-requirements-evidence-matrix-002
- **Related:** DINGOOS-POC-STD-001 Requirements and Evidence Matrix Rev0.2; DINGOOS O6 Gate PR #35
- **Status:** Derived engineering note — proposed requirements clarification — not ratified
- **Evidence class:** Research-backed proposal; not empirical DingoOS performance evidence

## 1. Decision

DingoOS O6 and Study Buddy evaluations must distinguish:

1. **Fixed-benchmark performance:** performance conditional on a named, versioned and fixed assessment set.
2. **Target-population generalisation:** performance expected over a defined population of learners, tasks/items, settings or future episodes beyond the fixed benchmark.

These are different estimands. Passing a fixed benchmark does not establish population generalisation. A system can perform well on a fixed question bank and still fail on new items, learners, teachers, settings or time periods.

This distinction is supported by NIST's 2026 technical report *Expanding the AI Evaluation Toolbox with Statistical Models* (NIST AI 800-3, published 17 February 2026). It explicitly separates benchmark accuracy (conditioned on a fixed benchmark) from generalized accuracy over potential test items similar to those in the benchmark. The report studies generalized linear mixed models to estimate generalized accuracy and quantify uncertainty while decomposing variation and item difficulty. This is a methodological reference, not a requirement to use GLMMs in every DingoOS evaluation.

## 2. Added proposed DingoOS requirements

These requirements extend the Rev0.2 matrix; they do not change the G0 charter or existing source baselines.

| ID | Proposed requirement | Acceptance evidence | Gate |
|---|---|---|---|
| C4PO-015 | Every O6 claim shall state whether the estimand is fixed-benchmark performance or target-population generalisation. A target-population claim shall define its population, sampling frame, sampling unit, relevant clustering/crossing and limits. | Frozen protocol; exact benchmark/population definition; sampling-frame reference; justified statistical method; external review | G0/G5 |
| SB-015 | Study Buddy educational evaluation shall distinguish performance on fixed quiz/question sets from generalisation across new learners and new tasks. Where both are claimed, learner and task generalisation shall be evaluated separately or with a justified design that covers both. | Learner-grouped and task/item-grouped holdouts or a justified crossed design; item/learner sampling records; independent transfer tasks; report states the tested population and limits | G0/G4/G5 |
| O6-008 | The O6 machine-readable protocol and result shall carry the same `generalisation_scope`, `target_population` and `sampling_frame_ref` values. | Input validation rejects missing or mismatched scope/population/frame values; the output preserves them | G3/G5 |

### 2.1 Scope values

The O6 gate uses:

- `FIXED_BENCHMARK`: claims are explicitly limited to the named frozen assessment/benchmark set. The system must not describe the result as generalised performance over unseen items or people.
- `TARGET_POPULATION`: the protocol names a target population and sampling frame. The statistical-method evidence must justify inference to that population, considering the actual sampling and dependence structure.

Both modes require a named `target_population` field. For `FIXED_BENCHMARK`, this field identifies the benchmark population/set and its exact version. For `TARGET_POPULATION`, it states the population to which the claim is intended to generalise. Both require a `sampling_frame_ref` to identify the underlying dataset/benchmark manifest or the sampling frame for population inference.

The `generalisation_scope` control must have its own evidence reference and reviewer disposition. It is not sufficient for a submitter to select a scope string.

## 3. Study Buddy evaluation design implications

A Study Buddy study can contain several layers of variability:

- learner-level differences;
- question/item difficulty and topic coverage;
- lesson/teacher/parent or instructional-context differences;
- class, school, cohort or site effects;
- repeated sessions and longitudinal learning;
- transfer to novel tasks and delayed retention.

The design must identify which sources of variation matter for its claim. Examples:

| Claim | Minimum appropriate design principle |
|---|---|
| Works on this question bank | Freeze/version the bank; report benchmark-conditional performance and uncertainty |
| Generalises to new questions | Hold out items/tasks or sample representative new items; do not reuse the item bank for all tuning and final evaluation |
| Generalises to new learners | Hold out learners/participants as groups; do not split repeated rows from the same learner across train/test |
| Generalises to new learners and new items | Evaluate both axes, or justify a design that samples learners and tasks so both sources of uncertainty are represented |
| Improves retention | Predefine delayed-retention timing and scoring; assess independently of tutoring hints |
| Improves transferable learning | Use novel, aligned tasks not used in instruction, model selection or calibration |

For crossed or nested learner/item data, an appropriate hierarchical/mixed-effects model or cluster/block resampling may be considered. The method must follow the design and assumptions. A generalised linear mixed model is not universally mandatory; simpler methods may be appropriate for other designs. If a valid independent sampling unit or adequate sample is unavailable, the result must remain INCONCLUSIVE or be limited to a fixed benchmark.

Causal language such as “Study Buddy improves learning” also requires a study design capable of supporting a causal comparison, with a comparator, allocation/confounding plan, outcome protocol and protections appropriate to research involving children. An observational benchmark alone does not prove causal learning benefit.

## 4. Statistical safeguards and reporting

Every evaluation report shall state:

1. the estimand and scope (`FIXED_BENCHMARK` or `TARGET_POPULATION`);
2. the exact benchmark/data version or target population and sampling frame;
3. the unit(s) sampled and which units are treated as independent;
4. learner/item/class/site/time clustering or crossed dependencies, where relevant;
5. model-selection, calibration and test data separation;
6. effect estimate, confidence interval, practical threshold and multiplicity approach;
7. whether uncertainty is conditional on the fixed benchmark or also includes sampling variation across the target population;
8. subgroup, item-difficulty, transfer and retention results where the claim requires them;
9. limits and prohibited extrapolations.

The O6 gate enforces protocol/evidence matching for the scope, population and sampling-frame identifiers. It does not itself compute the interval, validate sampling, verify an analysis model or authenticate source evidence. Those remain responsibilities of the analysis pipeline and independent review.

## 5. Evidence basis

- NIST AI 800-3 (2026-02-17) formally distinguishes benchmark accuracy from generalized accuracy and demonstrates statistical modelling (including generalized linear mixed models) to account for evaluation-item variation and uncertainty.
- Cawley and Talbot (2010) show that optimising model-selection criteria on finite samples can induce selection bias in final performance evaluation; locked evaluation data and nested/disjoint selection procedures remain important.
- The 2025 K–12 ITS systematic review analysed 28 studies and 4,597 students. Overall effects were generally positive but were mitigated compared with non-intelligent tutoring systems; the authors call for longer interventions, larger samples and greater diversity.
- The European Commission ENESET report (2026-09-23) concludes that ITS benefits are neither automatic nor uniform. Evidence is strongest for learning outcomes/skills, more heterogeneous for engagement, and less conclusive for wellbeing/socio-emotional outcomes; value depends on instructional support and embedding in teaching.

## 6. Current implementation link

The O6 gate implementation in PR #35 has added machine-readable `generalisation_scope`, `target_population` and `sampling_frame_ref` protocol/result fields, exact-match checks, and a mandatory `generalisation_scope` control. The corresponding synthetic tests cover:
- mismatched scope;
- mismatched target population;
- mismatched sampling frame;
- explicit fixed-benchmark output scope;
- missing generalisation-scope control.

The policy gate does not accept a bare identifier as proof that the sampling frame is representative. Evidence references and control status still require independent validation.

## 7. References

1. Keller, A., Kwegyir-Aggrey, K., Steed, R., Rao, A., Sharp, J. and Bergman, A. (2026). *Expanding the AI Evaluation Toolbox with Statistical Models*. NIST Trustworthy and Responsible AI, NIST AI 800-3. Published 17 February 2026. https://doi.org/10.6028/NIST.AI.800-3
2. Cawley, G.C. and Talbot, N.L.C. (2010). “On Over-fitting in Model Selection and Subsequent Selection Bias in Performance Evaluation.” *Journal of Machine Learning Research*, 11, 2079–2107. https://jmlr.org/papers/v11/cawley10a.html
3. Létourneau, A. et al. (2025). “A systematic review of AI-driven intelligent tutoring systems (ITS) in K-12 education.” *npj Science of Learning*, 10, Article 29. https://doi.org/10.1038/s41539-025-00320-7
4. European Commission, ENESET (2026-09-23). *The impact of intelligent tutoring systems in general education*. https://education-socioeconomic-experts.ec.europa.eu/publications/analytical-reports/impact-intelligent-tutoring-systems-general-education_en
5. NIST AI RMF 1.0, MEASURE function and subcategories. https://airc.nist.gov/airmf-resources/airmf/5-sec-core/

**Disposition: PROPOSED ADDENDUM — NO EMPIRICAL LEARNING BENEFIT OR POPULATION GENERALISATION CLAIM IS MADE.**
