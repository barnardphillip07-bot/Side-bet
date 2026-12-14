# EIS-002 — Verification, Compounding Leverage and Incentive Governance
**Revision:** 0.1  
**Status:** PROPOSED IMPLEMENTATION SPECIFICATION — NOT OWNER-RATIFIED  
**Branch:** `dingoos/eis-002-verification-mastery-dag-001`  
**Scope:** Public-safe Side-bet implementation; no protected BIF or private canonical source material.

## 1. Purpose

EIS-002 evolves EIS-001 from a static reward schedule into an evidence-linked contribution and reuse system. It connects research claims, mathematical derivations, software, experiments, teaching assets and engineering outcomes through typed provenance and dependency edges.

The objective is compounding *verification capability*: a validated proof template, test harness, dataset, calibration method or teaching resource should reduce the time or cost of later verification when independently reused. Exponential growth is a hypothesis to measure, not an assumed outcome.

## 2. Core principles

1. Preserve source artifacts byte-for-byte; create derived records rather than rewriting originals.
2. Distinguish ORIGINAL, ESTABLISHED, DERIVED, PROPOSED, ASSUMED, SIMULATED, OBSERVED, REPRODUCED and EXPERIMENTALLY_SUPPORTED.
3. A hash proves byte integrity relative to a known digest; it does not authenticate authorship or scientific truth.
4. Automated gates verify bounded properties, not unrestricted truth.
5. Human review and authorised owner decisions remain required for scientific interpretation and release.
6. Missing, stale, contradictory or unverified evidence is INDETERMINATE/BLOCKED, never silently converted to PASS.
7. Incentives reward useful, reproducible work and honest correction; no reward buys authority or suppresses dissent.
8. One canonical contribution identity and append-only ledger; filtered views do not create duplicate records.

## 3. Contribution lifecycle

DRAFT → SOURCE_LINKED → AUTOMATED_CHECKS → INDEPENDENT_CHALLENGE → HUMAN_REVIEW → ACCEPTED_IN_SCOPE → REUSED → REASSESSED.

A contribution can be REJECTED, SUPERSEDED, WITHDRAWN or FALSIFIED without deleting its history. A falsified claim remains in the graph as a negative result with its evidence and scope.

## 4. Contribution record

Required fields:
- contribution_id: stable unique identifier.
- title, domain, contributor identity or pseudonymous principal.
- claim_type and evidence_class.
- source_artifact_refs and content hashes.
- parent_claims, dependencies and supersedes links.
- declared assumptions, validity domain and falsification conditions.
- verification_gate_refs and immutable results.
- reviewer decisions, conflicts and timestamps.
- downstream_reuse_refs, each pointing to a distinct accepted dependent contribution.
- status, revision and audit history.

Dependency types are typed. The verification dependency graph must be acyclic. Non-blocking lineage and contextual relationships must not be mistaken for blocking dependencies.

## 5. Objective score and compounding leverage

Base score:
`B = 0.20D + 0.20M + 0.20E + 0.15R + 0.15U + 0.10C`

Each component is 0–100, independently evidenced and rubric-defined. Missing components remain UNMEASURED; no imputation is allowed. If a component is not applicable, the rubric must define a pre-approved renormalisation rather than silently setting it to zero.

Let `n` be the number of unique downstream contributions that:
(a) cite this contribution as a material dependency; (b) have passed their own in-scope acceptance gates; (c) are independently identifiable; and (d) are not duplicates, self-reuse, or cyclic references.

`lambda = min(lambda_max, 1 + k * ln(1 + n))`

Initial pilot parameters: `lambda_max = 2.0`, `k = 0.10`. These are provisional design constants to be calibrated against observed reuse and gaming risk, not scientific constants.

`I_total = min(100, B * lambda)`

Rules:
- lambda is applied only after base evidence acceptance; it cannot turn a failed gate into a pass.
- Reuse must be verified, distinct and material; mere citation or dependency declaration is insufficient.
- Reuse credit is recalculated from the ledger snapshot and carries a timestamp/version.
- No recursive multiplier-on-multiplier: downstream contributions count once each.
- Report B, n, lambda and I_total separately; never hide the underlying score.
- The multiplier affects recognition ranking, not release authority or truth status.

Measure compounding empirically using median verification time, reviewer effort, defect escape rate, reuse success and cost per accepted contribution against a versioned baseline.

## 6. Verification gates

Each gate result contains gate_id, subject_id, domain, method, tool/version, environment digest, input hashes, output hashes, timestamp, result, limitations and reviewer/automation identity.

Allowed statuses: PASS, FAIL, INDETERMINATE, NOT_RUN, NOT_APPLICABLE.

### Mathematics
- Machine-checkable proof (Lean/Coq/Isabelle) where formal proof is appropriate.
- Symbolic/numeric tools (e.g. SymPy) may verify specified identities, simplifications, dimensions or bounded numerical properties; they do not replace a proof assistant for general theorem claims.
- Record axioms, definitions, hypotheses, tolerances and proof kernel/toolchain.
- A proof validates the encoded proposition under encoded assumptions, not the physical adequacy of the model.

### Software and computational technology
- Execute tests in isolated, resource-limited environments.
- Record dependency lock, runtime, OS/container digest, test data hashes and deterministic seeds.
- Benchmark against a versioned baseline using repeated runs and declared statistics.
- Separate correctness, performance, resource consumption, security and reliability gates.
- No network access or secrets by default. No production credentials in test containers.

### Engineering and physical science
- Simulation, bench measurement and field measurement are distinct evidence classes.
- Require instrument identity, calibration status, uncertainty, operating envelope, raw data and reproducible analysis.
- A simulation pass cannot satisfy a physical validation gate.
- Physical release requires authorised engineering and safety review.

### Research and C4PO
- Every material factual claim maps to a source passage, dataset, paper or raw record.
- Check source availability, identity, date/version, quoted span and claim-source entailment.
- Link checking is not grounding; semantic support checks are advisory until independently reviewed.
- Contradictory sources and alternative explanations must be retained.
- AI-generated synthesis is not an independent reviewer.

### Education / Study Buddy
- Assess skill-specific posterior mastery, transfer to novel items and retention over time.
- Separate learner state estimates from item difficulty, teaching quality and system confidence.
- No high-stakes decision solely from an automated mastery estimate.

## 7. Adversarial review and falsification bounty

High-impact accepted claims enter a time-boxed challenge queue. C4PO may generate candidate counterexamples, dimensional checks, adversarial tests and replication plans, but it cannot be its own independent reviewer.

A successful challenge requires:
1. a reproducible counterexample or evidence packet;
2. independent review of method and scope;
3. an explicit disposition: falsified, narrowed, corrected, or unresolved;
4. preservation of the original record and full change history.

Provisional reward: challenger recognition up to 30 internal credits, scaled to significance and reproducibility. No automatic penalty applies to the original contributor for an honest, disclosed error.

Optional discovery-credit escrow: hold 30% for a defined challenge window. Escrow is an internal recognition mechanism only, not money or a financial instrument. Transfer requires independent adjudication; otherwise it is released to the original recipient. No automated accusation or forfeiture.

## 8. Frontier generation

The graph may identify:
- high-value claims with missing proofs;
- physical models without measurements;
- datasets lacking independent reproduction;
- conflicting evidence;
- bottleneck skills with poor learning transfer;
- verification tools with high repeat cost;
- dependencies with repeated failure or stale evidence.

A generated bounty must include problem statement, graph references, acceptance criteria, evidence required, safety constraints, expected cost and a human sponsor. Autonomous publication or spending is disabled by default; an authorised human approves external publication and resource allocation.

## 9. Study Buddy Bayesian Mastery DAG

Each skill is a node with:
- skill_id, description, domain and curriculum version;
- prerequisite skill IDs;
- BKT parameters: initial mastery P(L0), learn P(T), guess P(G), slip P(S);
- assessment item bank/version and difficulty metadata;
- learner-specific posterior state and attempt history;
- transfer evidence and retention review schedule.

Unlock rule (pilot default): posterior mastery >= 0.95 AND at least two correct transfer attempts on distinct novel items AND all prerequisite nodes satisfy the same rule. These are configurable pilot thresholds, not universal educational standards.

For a correct response:
`P(L|correct) = P(L)(1-S) / [P(L)(1-S) + (1-P(L))G]`

For an incorrect response:
`P(L|incorrect) = P(L)S / [P(L)S + (1-P(L))(1-G)]`

Then apply learning transition:
`P(L)' = P(L|response) + [1-P(L|response)]T`

Time-based retention is an optional extension, not canonical BKT. The pilot may use a separately declared half-life approximation to schedule retrieval, but must label it as an additional model and validate calibration against learner data. Never interpret decay as proof that knowledge has vanished.

Teaching Quality Bounty triggers when a cohort-level stall signal exceeds a predeclared threshold with adequate sample size, comparable item versions and privacy safeguards. Do not expose identifiable learner data.

## 10. Credit ledger

Append-only events:
- CREDIT_PENDING
- CREDIT_RELEASED
- CREDIT_ESCROWED
- CREDIT_TRANSFERRED
- CREDIT_REVERSED
- CREDIT_EXPIRED
- ADJUSTMENT_REVIEWED

Every event references a contribution and adjudication record. The ledger uses deterministic serialization and a hash chain for tamper evidence. Hash chaining is not identity authentication, access control or a guarantee against privileged rewriting; protect it with repository permissions, signed releases and independent backups.

## 11. Whole-system integration

EIS-002 is a cross-cutting governance and incentive layer, not a replacement for domain authority:

- Mathematics: equation inventory, dimensional analysis, proof obligations and symbolic checks.
- Physics: theory-to-measurement lineage, calibration, uncertainty and falsification.
- Physics Lab: experimental validity and reproducibility.
- Technology Lab: design comparison, engineering benchmarks and qualification.
- C4PO: source-grounded synthesis, graph navigation and adversarial test proposals.
- C5PO / independent reviewers: verification review; AI cannot self-certify.
- Study Buddy: Bayesian skill mastery, transfer, retention and teaching-quality feedback.
- NGH-001: optical design assumptions, material characterization and prototype gates.
- SW-ZPE-01 and other ZPE programmes: simulation/physical evidence separation, raw-data lineage and hardware release gates.
- Research environments: public-source catalogues, retrieval benchmarks and reproducible research dossiers.
- Project boards: one canonical work item with independent delivery, evidence and release states.

## 12. Acceptance gates

EIS-002 remains PROPOSED until:
1. schemas validate against positive and negative fixtures;
2. unit tests cover score, leverage, escrow, graph cycles and ledger integrity;
3. BKT equations are independently checked against hand-calculated fixtures;
4. privacy and anti-gaming review is complete;
5. CI passes on the exact reviewed commit;
6. owner review approves the scope and policy;
7. a small opt-in Study Buddy pilot demonstrates calibrated mastery estimates and measurable learning outcomes.

No production automation, financial reward, autonomous publication, scientific certification or hardware release is authorised by this specification.
