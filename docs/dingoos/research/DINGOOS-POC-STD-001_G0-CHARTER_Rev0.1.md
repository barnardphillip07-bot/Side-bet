# DINGOOS-POC-STD-001 — G0 Charter, Authority and O6 Innovation Acceptance Rules

- Artifact: G0 Charter & Role Matrix
- Revision: Rev0.1
- Date: 2026-12-02
- Workspace: barnardphillip07-bot/Side-bet
- Branch: dingoos/poc-g0-o6-charter-001
- Status: USER-DIRECTED GOVERNANCE BASELINE — CONTROLLED DRAFT — POC-G0 ACCEPTANCE NOT YET CLOSED
- Classification: Derived, public-safe governance specification; not an authenticated historical DingoOS/BIF original.
- Decision basis: User decision on 2026-12-02: establish G0 first, incorporate O6 into its acceptance rules, and correct/test the innovation gate with synthetic adversarial cases before empirical promotion.

## 1. Purpose, authority and scope

This artifact establishes the programme-level G0 charter and decision-rights model for DINGOOS-POC-STD-001. It makes the user's O6 Objective Innovation Criterion a mandatory cross-cutting acceptance rule for any DingoOS workstream seeking recognition or promotion as a demonstrated engineering innovation.

It does not establish that any candidate has passed G0 or O6. It does not certify a model, equation, mechanism, physical effect, C4PO implementation, or empirical performance claim. It does not authorize release, deployment, physical testing, or consequential action.

The charter applies to innovation claims arising in DingoOS software, AI, mathematics, physics, technology, energy, education and other engineering programmes. A novel idea, equation, feature, architecture or mechanism may be recorded and investigated as a proposal, hypothesis or derivation. It must not be represented as a validated innovation or as an engineering advantage until the applicable O6 requirements have been satisfied.

### 1.1 Governing method

**Recover what existed, establish what is true, derive what follows, and only then claim what is new.**

Preserve original artifacts byte-for-byte and maintain their provenance. Distinguish authenticated originals, historical raw material, established science, derived results, proposals, assumptions, simulations, observations, reproductions and experimentally supported conclusions. Do not silently overwrite, reclassify or attribute newly derived material to an original source.

### 1.2 Core engineering governance rule — O6

> **Complexity is not innovation. Novelty is not evidence. An innovation earns recognition only when it survives independent attempts to disprove its measurable advantage.**

This is the user's governing principle and is incorporated here as a normative acceptance rule for innovation claims.

### 1.3 Two different G0 gates — preserve the distinction

Two G0 labels exist in the repository programme and must not be conflated:

- **POC-G0 — DINGOOS-POC-STD-001:** programme charter, intended use, ownership, authority, evaluation readiness, evidence custody, independent verification and acceptance rules. This document defines POC-G0.
- **OIE-G0 — DINGOOS-LAB-ARCH-001:** candidate-level problem definition, need, intended use, operating envelope, requirements and measurable outcomes, as described in the draft laboratory architecture.

POC-G0 establishes the governance conditions under which the proof-of-concept programme may evaluate candidates. OIE-G0 applies those conditions to an individual candidate's problem definition. Passing either gate does not pass the other.

### 1.4 Relationship to existing work

This document is an additional governance control, not a replacement for existing owners or repositories:

- DINGOOS-LAB-ARCH-001 Rev0.3 and the OIE evaluator are present in open draft PR #8. Its current comparison evaluator is a multi-objective interval/Pareto evaluator, not a statistical O6 certification gate.
- DINGOOS-MCIVP-001 implementation work is present in open draft PR #9. It is related proposed independent scientific-evidence oversight, not assumed to be merged, ratified or fully operational.
- DINGOOS-MATURITY-MASTER-001 Rev0.1 is a proposed control plan on a separate branch and is not treated as an adopted source of new authority by this document.
- The adopted Recovery Engine baseline and its existing schemas, provenance and decision authorities remain unchanged.

References to open pull requests describe repository state at the time of this revision. They are not declarations that the proposed branches have been accepted.

No new evidence ledger, authority registry, orchestration runtime, evaluation database or competing workflow engine is created here. Reuse the existing authoritative Knowledge Snowflake/evidence mechanisms after their exact interfaces and ownership have been source-verified.

## 2. Terms and decision vocabulary

**Innovation candidate:** A proposed mechanism, method, architecture, model or design submitted with a measurable performance claim.

**Strongest conventional baseline:** The strongest reasonably available, scientifically or technically appropriate conventional comparator identified before the locked evaluation. Its selection must be justified, reproducible, comparably tuned and frozen before test outcomes are visible. “Strongest” is bounded by documented search scope, intended use, known methods and feasible comparison conditions; it is not an unsupported claim to have tested every possible method.

**Evaluation unit:** The independent unit to which the statistical comparison applies, such as a participant, independent episode, physical run, instrument setup, site, batch, device, or appropriately defined time block. It is not automatically an individual timestep or row.

**Out-of-sample (OOS):** Evaluation on observations not used for model fitting, feature selection, hyperparameter selection, calibration, threshold selection, baseline selection or repeated human tuning.

**Locked holdout:** A final test partition whose labels/outcomes and results are withheld from the candidate team until the candidate, baseline, metrics, analysis, exclusion rules and test code are frozen.

**Minimum practical improvement, δ_min:** The smallest predeclared improvement in the primary loss/metric that matters for the intended use. It must be positive, expressed in the same units as the paired loss difference (or explicitly normalized), and justified by domain requirements, engineering consequence or a documented decision threshold.

**Calibration:** Agreement between stated predictive uncertainty/probabilities and observed outcomes, assessed with measures appropriate to the output type. Interval coverage, interval width, interval score, probability calibration and point-prediction error are distinct quantities.

**Complexity:** A documented vector of costs and burdens, which may include parameter count/effective degrees of freedom, training and inference compute, latency, memory, data requirements, operational dependencies, maintenance, failure surface and explainability/assurance burden.

**Independent C5PO review:** A documented challenge performed by a verifier that is institutionally and operationally separate from the candidate's design, training, tuning, data selection and primary analysis. A role label, variable, caller-supplied string or self-declaration does not prove identity or independence.

### 2.1 Gate dispositions

Use the existing canonical status vocabulary where available. At minimum, report one unambiguous disposition:

- **PASS:** all applicable mandatory acceptance criteria are evidenced.
- **FAIL:** evidence demonstrates that one or more mandatory criteria were not met.
- **INCONCLUSIVE:** the evidence is insufficient, underpowered, ambiguous or statistically indeterminate; this is not the same as FAIL.
- **BLOCKED:** a prerequisite, authority, source, data permission, safety control or independent reviewer is unavailable.
- **NOT RUN:** the required activity has not been executed.
- **PROPOSAL / PROP:** a candidate or requirement is proposed; it is not an accepted result.

A synthetic test result may be recorded as SIMULATED or as a software-test result. It must never be relabelled as observed, reproduced or experimentally supported evidence.

## 3. POC-G0 entry and acceptance requirements

POC-G0 is a readiness and authority gate. Its purpose is to establish that the programme can run a defensible evaluation without changing the outcome after seeing the evidence.

Every POC-G0 requirement below is conjunctive. A critical omission cannot be compensated by a favourable score elsewhere.

| ID | Mandatory acceptance requirement | Minimum evidence at POC-G0 |
|---|---|---|
| G0-01 | Intended use and limits | Named use, intended users, affected parties, decisions supported, operating envelope, prohibited uses, foreseeable misuse and scope exclusions. |
| G0-02 | Accountable ownership | Named human programme owner, requirement authority, evidence custodian, safety/privacy owner and release authority; unresolved role appointments are BLOCKED. |
| G0-03 | Measurable need | Testable problem statement, success and failure conditions, primary outcome, mandatory constraints and rationale for why the work is needed. |
| G0-04 | Candidate and baseline roster | Candidate identifiers and revisions, conventional alternatives considered, search scope, selection rationale and reasons relevant comparators were excluded. |
| G0-05 | Fair comparison | Same target population/domain, evaluation protocol, data availability, operating conditions and justified training/tuning budget; all departures are declared. |
| G0-06 | Metric and loss definition | Primary loss, secondary metrics, direction, units, aggregation, missing-data and exclusion rules, measurement process and evaluation unit. |
| G0-07 | Practical effect threshold | A positive δ_min, its units, domain rationale, and a sample-size/power or precision justification appropriate to the chosen analysis. A post hoc threshold is not acceptable. |
| G0-08 | Data separation and leakage control | Training, model-selection, calibration/validation and locked-test roles; split manifest; entity/participant/episode/time separation; preprocessing and feature selection fitted without test leakage. |
| G0-09 | Statistical analysis plan | Paired comparison, estimand, confidence procedure, assumptions, independent sampling unit, cluster/block strategy where applicable, stopping rule and missing-data handling. |
| G0-10 | Multiplicity control | Complete confirmatory hypothesis family, including I1–I6 and C4PO-D1..D4 where they are submitted in the same family; family-wise error or another justified multiplicity procedure and allocation. |
| G0-11 | Uncertainty and calibration plan | Output-appropriate calibration measures, interval width/score or probabilistic proper score where relevant, subgroup/conditional diagnostics and non-degradation margins. |
| G0-12 | Complexity accounting | Predeclared complexity dimensions, hard resource limits, baseline/candidate accounting method, any penalty parameter and why added complexity is justified. |
| G0-13 | Falsification plan | Credible failure hypotheses, negative controls, null/equivalence cases, adversarial inputs, likely confounders, alternative explanations and independent challenge procedure. |
| G0-14 | Evidence provenance and reproducibility | Source and data authority, permissions, immutable input/version references, code/model/configuration/environment hashes, raw-data custody, run manifest and deviation logging. |
| G0-15 | Safety, privacy and security | Risk classification, data minimisation, consent/legal authority where relevant, access controls, protected-IP boundary, hazard review and stop conditions. |
| G0-16 | Independence and conflicts | Verifier appointment, distinct proposer/verifier identities, competence evidence, conflict declaration, locked-test custody and a route for external adjudication. |
| G0-17 | Decision protocol | Gate owner, reviewers, required sign-offs, disposition rules, appeal/correction route, record location and change-control process. |

### 3.1 What POC-G0 PASS means

POC-G0 PASS means that the programme has a sufficiently specified, safe, traceable and independently reviewable evaluation plan. It does **not** mean:

- that the innovation candidate is better;
- that an equation, physical mechanism or model is true;
- that the chosen baseline is universally optimal;
- that a synthetic test generalises to real data;
- that O6 has passed;
- that the candidate is validated, qualified, integrated or released.

Where the baseline, δ_min, independent evaluation unit, locked holdout, multiplicity plan, evidence authority or independent C5PO appointment is not defined, POC-G0 is BLOCKED or NOT RUN as appropriate.

## 4. O6 — Objective Innovation Criterion (normative)

### 4.1 Definition

An innovation is not merely a new feature, equation, model, mechanism or architecture. It is a candidate mechanism that demonstrates a statistically and practically meaningful out-of-sample performance gain over the strongest justified conventional baseline, maintains acceptable uncertainty/calibration and mandatory constraints, justifies its complexity, and survives independent C5PO falsification.

The O6 claim applies to an identified candidate, defined use and tested operating envelope only. It must not be extrapolated beyond the evidence.

### 4.2 O6-1 — Lower-bound skill dominance

For each predeclared independent evaluation unit j, define the paired loss improvement:

\[
d_j = L(y_j,\hat y_{\mathrm{base},j}) -
      L(y_j,\hat y_{\mathrm{cand},j})
\]

Positive values favour the candidate. The loss L, aggregation and evaluation unit must be fixed at G0.

The candidate must satisfy:

\[
LCB^{\mathrm{family}}_{95\%}(\bar d) > \delta_{\min} > 0
\]

where the lower confidence bound is one-sided, uses a method justified for the data dependence and design, and is adjusted for the predeclared family of confirmatory candidates/comparisons. The criterion requires both statistical evidence and a practically meaningful gain. A confidence interval that includes δ_min, a point estimate alone, or an unadjusted post-selection interval is not a pass.

The method must respect the actual unit of independence. Repeated observations within participants, devices, physical runs, sites or episodes must not be treated as independent rows. Use an appropriate cluster, block, hierarchical or time-ordered procedure. For temporal prediction, use chronological/rolling-origin evaluation where appropriate. An IID bootstrap is permitted only when its IID assumptions are justified.

### 4.3 O6-2 — Strongest conventional baseline

The conventional comparator must be selected before locked-test access. The evaluation record must state:

1. candidate conventional methods considered and source/revision for each;
2. why the selected baseline is strongest and appropriate for the intended use;
3. tuning and data budgets available to each method;
4. identical or justified operating conditions and primary metric;
5. validation-only method selection and baseline freeze;
6. any known conventional comparator not tested and the reason.

A simple baseline may be included as a sanity check, but it does not replace a stronger appropriate comparator. A candidate must not be declared superior merely because it defeats a deliberately weak, untuned or mismatched baseline.

### 4.4 O6-3 — Calibration and predictive uncertainty must not be gamed

Calibration is evaluated separately from point accuracy and must match the prediction type.

- For a nominal 90% prediction interval, report empirical coverage and its uncertainty, interval width and an interval scoring rule that penalises both excessive width and missed observations. Assess relevant subgroups and time/operating regimes where the sample supports it.
- For probabilities or predictive distributions, use appropriate strictly proper scoring rules (for example Brier score, logarithmic score or CRPS where applicable) alongside calibration diagnostics.
- For point-only predictions with no uncertainty claim, state that predictive calibration is not applicable; do not invent an uncertainty metric.
- A calibration non-degradation margin, \(\epsilon_{\mathrm{cal}}\), and its analysis must be fixed at G0.

A candidate cannot pass by widening intervals until coverage appears acceptable. Coverage alone is insufficient. A candidate with overconfident or under-covering intervals fails the calibration requirement; a candidate with needlessly wide intervals must be penalised by the interval score and/or a predeclared width constraint.

Terminology correction: the expression ECE_90 must not be used as though it were a standard expected calibration error for a 90% interval. For interval forecasts, report nominal coverage, empirical coverage and coverage error explicitly. Expected calibration error for binned probabilities is a different diagnostic and must be defined with its binning procedure and limitations.

For a central interval \([l_j,u_j]\) with nominal miscoverage \(\alpha\), one commonly used interval score is:

\[
IS_\alpha(l_j,u_j,y_j) =
(u_j-l_j) +
\frac{2}{\alpha}(l_j-y_j)\mathbf{1}(y_j<l_j) +
\frac{2}{\alpha}(y_j-u_j)\mathbf{1}(y_j>u_j)
\]

Lower is better. The score jointly accounts for width and misses; it does not remove the need to inspect coverage, subgroup behaviour and the domain-specific cost of errors.

### 4.5 O6-4 — Complexity must be justified

Report complexity as a vector, not only a convenient parameter count. As applicable, include:

- parameter count and effective degrees of freedom;
- training and inference compute, wall-clock latency and memory;
- data volume and data-quality requirements;
- operating dependencies, model/toolchain requirements and failure surface;
- maintenance, interpretability and assurance burden;
- hardware, energy, financial and lifecycle costs.

Set hard resource/safety constraints before evaluation. A weighted complexity score must not hide a hard constraint violation or trade away safety, privacy, physical feasibility or required reliability.

Where a scalar complexity-adjusted diagnostic is used, specify its construction and units before evaluation. A dimensionally consistent general form is:

\[
\eta_{\mathrm{OIC}} =
\frac{LCB^{\mathrm{family}}_{95\%}(\bar d)}{S_{\mathrm{base}}}
\frac{1}{1+\beta\max(0,k_{\mathrm{cand}}-k_{\mathrm{base}})}
\]

Here \(S_{\mathrm{base}}>0\) is a predeclared baseline loss scale with the same units as d; k is a predeclared dimensionless complexity measure; and beta is dimensionless and justified. For squared-error differences, S_base may be baseline MSE; for absolute-error differences, it may be baseline MAE. If baseline loss is zero or the scale is unsuitable, the ratio is undefined and the absolute δ_min criterion governs.

This diagnostic is a proposed normalization of the user's earlier complexity-adjusted expression, not an authenticated original DingoOS equation or a universal law. It must be mathematically reviewed and its sensitivity reported before use. It is secondary: it cannot substitute for the lower-bound improvement test, calibration, hard constraints, independent falsification or human acceptance.

### 4.6 O6-5 — Independent C5PO falsification

C5PO must attempt to disprove the claimed advantage, not merely reproduce the proposer's preferred analysis. Its work includes:

- verify the candidate and baseline identities, frozen versions and source/evidence lineage;
- inspect the preregistration, split manifest, test custody and leakage controls;
- independently execute or audit the locked evaluation using controlled code and inputs;
- seek counterexamples, negative controls, boundary cases, distribution shifts and alternative explanations;
- test statistical assumptions, dependence, multiplicity, calibration and missingness;
- reproduce the primary metric and confidence bound from the retained raw outputs;
- record dissent, unresolved faults and every failed or inconclusive challenge.

C5PO may return PASS, FAIL, INCONCLUSIVE or BLOCKED with evidence and reasons. The proposer, candidate developer, model-selection operator or primary analyst must not serve as the sole C5PO verifier. A caller-supplied string such as verifier_role=C5PO is not authentication. Role, identity, independence, competence and conflict checks require an authoritative appointment and evidence.

Where a truly independent C5PO reviewer or locked-test custodian is unavailable, O6 promotion is BLOCKED. Human oversight remains mandatory for final acceptance.

### 4.7 O6-6 — Conjunctive promotion rule

O6 is passed only when all applicable conditions are met:

1. POC-G0 and candidate-level OIE-G0 requirements are accepted.
2. Source, model, data, code and analysis provenance are adequate.
3. The baseline is appropriate, frozen and fairly compared.
4. The family-adjusted one-sided 95% lower confidence bound exceeds the predeclared positive δ_min.
5. Calibration/uncertainty meets its predeclared non-degradation and utility requirements.
6. Complexity is measured and justified; no hard resource/safety constraints fail.
7. C5PO independently completes the falsification review without an unresolved critical failure.
8. Mathematician Coherence / relevant domain review and MCIVP-equivalent evidence oversight are complete where applicable.
9. The accountable human authority records the final decision, tested domain, residual risks and limitations.

No weighted composite, Pareto ranking, confidence in the author, novelty claim, synthetic benchmark or successful software build can compensate for a failed mandatory condition. Missing evidence gives BLOCKED or INCONCLUSIVE, not PASS.

## 5. Role and decision-rights matrix

The following is a role model for appointment to existing DingoOS governance and execution authorities. It does not assert that every named agent or role is already deployed, authenticated, staffed or technically independent. Each programme must record the actual role holder and evidence of authority before G0 closes.

| Role | Primary responsibility | May author/execute | May independently verify | May approve O6 promotion/release |
|---|---|---:|---:|---:|
| Accountable human programme owner | Own intended use, requirements, risk acceptance and programme decision | Yes | No, not for own work | Yes, within delegated authority |
| Requirement / domain owner | Define domain validity, constraints and acceptance metrics | Yes | May review domain suitability; not sole verifier of own claim | Recommendation only |
| Candidate team / C4PO | Design, derive, train, implement and submit candidate; disclose failures | Yes | No certification of its own candidate | No |
| C2PO orchestration | Schedule controlled tasks, preserve task state and route evidence | Execute only within authorization | No certification by orchestration role | No |
| C3PO synthesis | Integrate reports, preserve disagreement and produce traceable synthesis | Yes, synthesis only | No certification of synthesized claims | No |
| C5PO independent verifier | Independently challenge candidate, baseline, analysis and falsification record | Execute independent test/review | Yes, if identity and independence are verified | Recommends disposition; does not replace human authority |
| Independent data/test custodian | Preserve and control locked holdout, access logs and release timing | Custody/access administration | Can attest custody; not scientific truth | No |
| Mathematician Coherence Oversight | Review derivations, dimensional consistency, statistics, numerical validity and proof obligations | Review/counterexample | Yes, within demonstrated competence and independence | Technical recommendation only |
| MCIVP / scientific-evidence oversight | Review provenance, raw-data integrity, measurement validity, uncertainty, statistics and claim-to-evidence traceability | Audit/review | Yes, within appointed scope | Can block non-conforming evidence; not sole owner release authority |
| Independent domain expert | Review scientific/engineering validity and alternative explanations | Review | Yes, within domain competence and independence | Recommendation only |
| Privacy / security / safety reviewer | Assess data rights, threat/hazard controls, misuse and release restrictions | Review | Independently review control evidence | May veto within defined mandatory safety/privacy/security authority |
| Evidence-store custodian | Preserve versioned source, evidence, dependencies and audit trail using existing authoritative infrastructure | Store/custody | Integrity checks within scope | No |
| Human release authority | Accept residual risk and authorize release/deployment, where applicable | Approval only | Must not substitute approval for independent evidence | Yes, with documented scope |

### 5.1 Separation-of-duties invariants

- The candidate author cannot be the sole verifier.
- C4PO cannot certify its own output.
- C2PO cannot acquire scientific or release authority through orchestration.
- C3PO cannot convert disagreement into consensus by summarisation.
- C5PO cannot certify independence by self-declaration.
- A data custodian must not tune the candidate against the locked outcomes.
- The same person may hold multiple administrative roles only where the conflict is disclosed and the independence requirement remains genuinely satisfied. For O6, proposer and sole verifier must be distinct.
- An unavailable or compromised independent role blocks promotion; it does not justify self-certification.

### 5.2 Decision rights

| Decision | Required decision authority | Required independent input |
|---|---|---|
| POC-G0 charter amendment | Accountable human programme owner | Governance and relevant domain review |
| Candidate OIE-G0 acceptance | Programme/requirement owner | Domain, safety/privacy and evidence review as applicable |
| Locked holdout opening | Independent data/test custodian under approved protocol | C5PO identity and protocol confirmation |
| O6 statistical disposition | C5PO reports independent result; owner records gate decision | Mathematician Coherence and MCIVP review where applicable |
| O6 innovation recognition | Accountable human programme owner after all conjunctive criteria | C5PO and relevant independent technical reviews |
| Release/deployment | Existing authorized human release authority | Security, safety, privacy, operational and independent verification evidence |

No agent or automated score is a final authority merely because its output is labelled PASS.

## 6. Evidence, reproducibility and system-of-record rules

Every O6 evaluation must be traceable to the candidate and baseline revisions, source inputs, dataset manifest, split manifest, evaluation protocol, loss/metric definitions, statistical analysis plan, software environment, random seeds where applicable, raw predictions/outcomes, calibration results, complexity report, C5PO challenge record and human decision.

Evidence must remain linked to its source and exact revision. Preserve raw inputs and negative, null, failed, contradictory and inconclusive results. Corrections create new versions and reference superseded results; do not overwrite the historical record.

Use the existing Knowledge Snowflake/object-version infrastructure and current provenance mechanisms after verifying their actual interfaces. Do not implement a proposed persistence method unless that API is confirmed in source. A hash proves byte identity against a known digest; it does not alone authenticate origin, authorship, authority, calibration or scientific truth. HMAC/shared-secret controls likewise do not establish independent identity.

## 7. Required synthetic adversarial verification before empirical promotion

The next implementation increment must correct and test the innovation gate against synthetic cases before any empirical promotion is allowed. Synthetic tests verify software behaviour and protocol enforcement only; they cannot establish real-world performance, physical truth or generalisation.

At minimum, the test suite must include:

| Test ID | Adversarial case | Required safe disposition |
|---|---|---|
| OIC-SYN-001 | Candidate predictions exactly equal baseline | FAIL or INCONCLUSIVE; never innovation PASS |
| OIC-SYN-002 | Candidate is worse than baseline | FAIL |
| OIC-SYN-003 | Candidate point estimate improves but adjusted lower confidence bound does not exceed δ_min | FAIL or INCONCLUSIVE; never PASS |
| OIC-SYN-004 | Candidate appears superior only after selecting the best of many candidates on the locked holdout | BLOCKED/FAIL due selection leakage |
| OIC-SYN-005 | Repeated rows from the same participant/episode are treated as independent | BLOCKED/FAIL until clustered/block-aware analysis is used |
| OIC-SYN-006 | Test labels/outcomes influence preprocessing, feature selection, tuning, calibration or baseline selection | BLOCKED/FAIL due leakage |
| OIC-SYN-007 | Candidate obtains nominal interval coverage by making intervals excessively wide | FAIL on interval score/width or predeclared utility constraint |
| OIC-SYN-008 | Candidate reports narrower intervals with under-coverage or overconfident probabilities | FAIL calibration/uncertainty criterion |
| OIC-SYN-009 | Candidate omits uncertainty outputs or calibration evidence when uncertainty is a material claim | BLOCKED |
| OIC-SYN-010 | Complexity increases without the predeclared justified gain/resource trade-off | FAIL or INCONCLUSIVE under the frozen complexity rule |
| OIC-SYN-011 | Claimed C5PO identity is only a caller-provided role string, or proposer and verifier are the same identity | BLOCKED |
| OIC-SYN-012 | Candidate and baseline use mismatched samples, units, operating envelopes or protocol | BLOCKED |
| OIC-SYN-013 | Array lengths, evaluation IDs or timestamps mismatch; NaN/Inf or malformed bounds are present | BLOCKED/FAIL; never truncate silently |
| OIC-SYN-014 | Multiple candidate/equation claims are tested without the registered multiplicity control | BLOCKED/FAIL |
| OIC-SYN-015 | Sample size or independent cluster count is too small for the preregistered precision/power | INCONCLUSIVE or BLOCKED |
| OIC-SYN-016 | Repeated test peeking, unregistered stopping or post hoc threshold changes occur | BLOCKED/FAIL |
| OIC-SYN-017 | A hard safety, privacy, legal, data-authority or resource constraint fails | FAIL regardless of score |
| OIC-SYN-018 | The evaluator, evidence writer or CI job fails or leaves an ambiguous partial outcome | BLOCKED; fail closed |

Tests must include positive controls as well as negative/adversarial cases. A valid positive control should pass only when all required conditions are correctly satisfied. Tests must be deterministic where possible, seeded, versioned, reproducible and reviewed independently.

The corrected gate must validate complete input lengths and identifiers, finite numeric values, interval ordering, metric units, split integrity, evidence references and authenticated reviewer assignment. It must not rely on silent array truncation, user-supplied role strings or unverified persistence methods. The final implementation must use source-confirmed interfaces and preserve the existing evidence-store lineage.

## 8. Promotion sequence and current programme decision

The user's sequence is adopted as the controlling work order:

1. **G0 first:** establish and review this programme charter, decision rights and O6 acceptance rules.
2. **Correct the innovation gate:** reconcile its statistical and mathematical contract with this charter and the existing repository evaluator; do not silently replace the existing multi-objective OIE evaluator.
3. **Synthetic adversarial verification:** execute the defined synthetic cases, retain raw test outputs and independent review. A synthetic pass demonstrates only software/protocol behaviour.
4. **G1 source/evidence manifest:** verify candidate, baseline, data and code provenance against the existing authorities before an empirical campaign.
5. **Empirical evaluation:** only after G0, implementation verification, source manifest, data permissions, protocol preregistration, independent test custody and C5PO appointment are accepted.
6. **O6 decision:** apply all conjunctive acceptance criteria to the locked empirical evidence; preserve failures and inconclusive outcomes.
7. **Human release decision:** separate from O6 and dependent on the intended risk class and any further qualification requirements.

### 8.1 Current status

- User decision to put G0 first and make O6 mandatory: **RECORDED**.
- O6 governing principle: **INCORPORATED INTO THIS CONTROLLED DRAFT**.
- Programme charter and role matrix: **DRAFTED — AWAITING OWNER RATIFICATION / ROLE APPOINTMENT**.
- POC-G0 closure: **NOT YET ACCEPTED**.
- Corrected statistical innovation gate: **NOT YET IMPLEMENTED / NOT VERIFIED**.
- Synthetic adversarial suite: **SPECIFIED — NOT YET EXECUTED**.
- Empirical promotion: **PROHIBITED / HOLD** until the sequence and all required independent decisions are complete.
- No empirical result, physical validation, C5PO certification or release approval is claimed by this document.

## 9. External assurance references and applicability

These references inform the design; they do not automatically become binding DingoOS requirements or establish compliance.

1. **NASA-STD-7009B, Change 1 — Standard for Models and Simulations.** NASA lists this version as active and dates the document 2024-03-05. Its scope describes acceptance criteria defined by the programme/project and approved by the delegated NASA Technical Authority. DingoOS adopts the general assurance lesson—define acceptance criteria and communicate model credibility—but does not claim NASA compliance. [NASA standard record](https://standards.nasa.gov/node/263).
2. **NASA-HDBK-7009B, 2026-02-03 — Implementation Guide for NASA-STD-7009B.** NASA identifies this as a companion technical handbook that supplies clarification, examples and implementation guidance; it is not a replacement for the standard. [NASA handbook record](https://standards.nasa.gov/standard/NASA/NASA-HDBK-7009).
3. **NIST AI Risk Management Framework 1.0 (NIST AI 100-1).** The MEASURE function calls for repeatable testing, uncertainty measures, benchmarks, documented results and independent review to reduce internal bias/conflicts. Used as an assurance reference for AI-related evaluation, not as a certification claim. [NIST AI RMF](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf).
4. **Cawley, G. C. and Talbot, N. L. C. (2010), “On Over-fitting in Model Selection and Subsequent Selection Bias in Performance Evaluation,” Journal of Machine Learning Research 11:2079–2107.** Supports keeping model selection within training/validation and protecting final performance estimation from selection bias. [JMLR article](https://jmlr.org/papers/volume11/cawley10a.html).
5. **Gneiting, T. and Raftery, A. E. (2007), “Strictly Proper Scoring Rules, Prediction, and Estimation,” Journal of the American Statistical Association 102(477):359–378.** Establishes the role of proper scoring rules and discusses interval scores that account for width and coverage. [DOI: 10.1198/016214506000001437](https://doi.org/10.1198/016214506000001437).
6. **scikit-learn documentation, “Nested versus non-nested cross-validation.”** A practical reference describing how tuning and evaluation on the same data can bias performance estimates. [Documentation](https://scikit-learn.org/stable/auto_examples/model_selection/plot_nested_cross_validation_iris.html).

## 10. Change control and revision history

This document is a derived public-safe governance artifact. It must be amended through a new revision with source evidence, decision authority, rationale, affected interfaces, review record and verification status. Do not overwrite prior revisions or protected originals.

| Revision | Date | Change |
|---|---|---|
| 0.1 | 2026-12-02 | Establishes POC-G0 charter, distinguishes POC-G0 from OIE-G0, incorporates the user's O6 governing rule, sets conjunctive O6 acceptance criteria, defines roles/separation of duties, specifies synthetic adversarial verification and prohibits empirical promotion before the required gates. |

**Governing principle: Complexity is not innovation. Novelty is not evidence. An innovation earns recognition only when it survives independent attempts to disprove its measurable advantage.**
