# PETE REPEATS — DingoOS-Wide Integration Map

- Identifier: PETE-REPEATS-SYSTEM-INTEGRATION-001
- Revision: 0.1
- Parent architecture: #91
- Platform integration authority: #93
- Failure-management authority: #101
- Supporting authorities: #1, #43, #45, #56
- Implementation reference: PR #102
- Status: PORTFOLIO INTEGRATION BASELINE RECORDED; DOMAIN RUNTIME ADOPTION NOT VERIFIED

## 1. System-wide requirement

Pete Repeats is a shared cross-platform response-quality and continuity control. It must be invoked at the common response/artefact release boundary and at domain-specific generation boundaries where the output can repeat prior work or regress an accepted decision. It is not a standalone agent, user/login account, memory store, conversation archive, incident database, project board, evaluator or orchestration service.

The same protocol identity, severity vocabulary, report contract and source-linking rules apply across DingoOS. Domain-specific policies may add checks but must not silently fork the protocol.

## 2. Shared processing contract

Each integration point supplies references (not copied authoritative state) to:
- current task/project/workstream and scope contract;
- relevant prior delivered responses, decisions, requirements, artefacts and completed work;
- authoritative status/revision and source lineage;
- explicit user request to repeat, explain, quote or correct;
- correction intent and whether prior content is known to be wrong/incomplete;
- current candidate output.

The integration returns R0–R4, evidence-linked matches, decision (ALLOW / REVIEW / REVISE / CONTINUE), coverage limitations and the next authorised action. The caller remains responsible for retrieving authoritative state and executing the decision.

## 3. Cross-platform integration matrix

| DingoOS surface | Required behaviour | Existing authority to reuse | Adoption evidence |
|---|---|---|---|
| DingoOS UI / Horizon | Check repeated explanations, summaries, notices and surfaced artefacts before display; preserve user-requested recall | UI/API contracts, C2PO and Knowledge Snowflake | UI flow tests, source refs, accessibility and explicit-repeat tests |
| C2PO / DDEP | Shared pre-release gate; route R2–R4 to correction/re-anchor; no second dispatcher | Existing coordinator, DDEP and #1 write-boundary recovery | Actual call-site trace, permission/idempotency tests, bypass tests |
| C3PO synthesis | Detect repeated cross-workstream summaries and already-settled recommendations | Existing synthesis inputs and provenance references | Multi-source overlap tests and retained novelty |
| C4PO reasoning / research | Check prior hypotheses, derivations, research findings and already-completed reasoning before presenting them as new | Existing C4PO retrieval/evaluation contracts | Golden tasks, semantic retrieval review, source/version correctness |
| C5PO / SEARM | Independently challenge whether a reported duplicate is real, material, current and correctly sourced | Existing independent verification authority | Blind review samples, false-positive/negative and override records |
| Study Buddy | Avoid repeating lessons, feedback and explanations without learner need; repetition requested for pedagogy remains allowed | Study Buddy learner state and privacy/safeguarding controls | Learner-flow regression, pedagogical repeat and privacy tests |
| Mathematics / Physics | Detect duplicate derivations, equations, proofs, model assumptions and prior negative results; never suppress a necessary derivation or independent reproduction | Existing equation/source registry, Physics Lab, C5PO/SEARM | Equation lineage, dimensional/proof tests, explicit reproduction override |
| Engineering / design / PDS | Prevent resubmission of completed designs, requirements, CAD decisions, build steps and accepted reviews as new work | #43 ENG lifecycle, #45 EV lifecycle, PDS contracts | Requirement-to-design trace, revision-aware duplicate and change-impact tests |
| Labs / experiments / simulation | Detect repeat runs and repeated interpretations while retaining deliberate replicates, controls, calibration and independent reproduction | Existing run IDs, raw-data objects, metrology and lab acceptance | Run identity, replicate intent, raw data and analysis provenance tests |
| Knowledge Snowflake / Encyclopaedia | Use canonical versioned objects and derived indexes to find prior exposures; record only through existing object/provenance interfaces | Knowledge Snowflake and #1 recovered write-boundary contracts | Retrieval coverage, version/conflict tests, object lineage and restart tests |
| ResearchLedger / EvidenceGraph / EPC | Link match evidence and recurrence to existing decision/dependency/receipt structures | Existing ownership/interfaces to be recovered under #1 | Authenticated source-boundary map and durable receipt tests |
| GitHub issues / PRs / Projects | Avoid reopening completed work or creating duplicate issues; link existing records and resume open acceptance criteria | Existing boards, #22/#41/#93 and #101 | Duplicate work-item test and current-state reconciliation; board configuration verified separately |
| Security / governance / privacy | Protect sensitive prior content, enforce tenant/role access, retention and least privilege; avoid exposing prior private text in a report | #42, #45, DDEP/security contracts | Access-control, redaction, retention, injection and audit tests |
| Analytics / observability | Measure repeat exposure and recurrence with coverage and denominator; telemetry is not a second ledger | Existing observability/analytics contracts and #93 | Trace IDs, measured baseline, false-positive/negative and recurrence reporting |

## 4. Shared severity and action semantics

- R0 — no material repetition or explicit repeat request: ALLOW.
- R1 — partial overlap or uncertain semantic candidate: REVIEW; preserve new content.
- R2 — exact/near-verbatim repeat: REVISE before release.
- R3 — repeat of completed/accepted work in the same task: CONTINUE from the authoritative next unfinished action.
- R4 — scope/task-state regression: reload authoritative state and re-anchor before release.

Correction, explanation, quotation, pedagogy, controlled replication and independent verification are valid reasons to repeat. A repetition control must never suppress them merely because similar text exists.

## 5. Shared report and provenance requirements

A report must bind protocol/version, response/run ID, candidate hash, matched exposure IDs and source refs, prior revision/status, task/workstream ID, score/match type, severity, decision, coverage, limitations, override/correction reason, caller and timestamp. Sensitive content should not be copied into the report where a protected source reference is sufficient.

Persist via existing canonical Snowflake/provenance/incident interfaces only after their actual contracts and write boundaries are recovered. Do not create a new table or parallel ledger as a shortcut.

## 6. Portfolio rollout gates

A. **Source reconciliation:** authenticate each domain's canonical retrieval, task-state and response-release interfaces. UNRETRIEVED is not MISSING.
B. **Shared contract:** agree report/schema/version and severity semantics against existing DingoOS contracts; no competing schema.
C. **Core implementation:** keep PR #102 as the deterministic lexical screening component; assess the current source against the canonical package/API and existing test conventions.
D. **Adapters:** implement small adapters at existing owned boundaries, one vertical slice at a time. Do not add domain code until its source contract is recovered.
E. **Verification:** run existing and new tests on exact commit; add real-path integration, failure/bypass, security, privacy, false-positive/negative and explicit-repeat/correction tests.
F. **Independent qualification:** C5PO/SEARM review and owner disposition. No generating component self-certifies.
G. **Rollout:** enable by domain behind existing configuration/feature controls; monitor coverage, recurrence, latency and user impact; preserve rollback.

## 7. Acceptance criteria

- One shared contract and implementation is reused; no domain forks or duplicate authorities.
- Every enabled domain retrieves relevant prior exposures from its authoritative source and reports retrieval coverage.
- R0–R4 behaviour is demonstrated on actual runtime paths, not only unit fixtures.
- Explicit repeat, correction, teaching, replication and independent reproduction are not blocked.
- Source refs and prior revisions are accurate; private content is not leaked across access boundaries.
- R2/R3/R4 result in revision or continuation, not merely a warning.
- Recurrence and false-positive/negative measures use defined denominators and reviewed samples.
- Independent C5PO/SEARM challenge and human/domain-owner acceptance are recorded.
- No existing domain HOLD, release, scientific or deployment gate is cleared by this integration.

## 8. Current verified status

- PR #102 contains a deterministic lexical screening component, 11 authored tests and a Recovery Engine integration profile.
- PR #102 is open and draft.
- The component does not yet retrieve live history, call C2PO/DDEP, persist reports, or execute at a response-release boundary.
- The 11 tests have not been executed in this workflow.
- No domain adapter, production deployment, Supabase migration, live UI change or GitHub Projects configuration has been made.
- Therefore the system-wide requirement is now specified and linked; operational adoption remains NOT VERIFIED for every listed surface.


## 9. Execution evidence and implementation boundary (2026-12-12)

- Deterministic module and tests are in PR #102.
- The Recovery Engine GitHub Actions workflow was adjusted so the feature branch executes the existing contract suite.
- CI run [48901219009](https://github.com/barnardphillip07-bot/Side-bet/actions/runs/48901219009), commit `cb2fa8c7403eceea87dfb63c82c6b2ce78b96768`, completed with conclusion SUCCESS. The job installed `requirements-dev.txt` and ran `python -m pytest -q tests/recovery_engine` successfully.
- Six additional Pete Repeats tests cover: delivered exposure is not automatically completed task state; punctuation-only candidate rejection; correction override with source reference; mandatory correction reference; R4 scope mismatch priority; threshold ordering.
- The accessible Horizon repo explicitly describes its UI as a standalone GitHub Pages frontend POC with local mock data. Its available root is a large README plus docs; this is not authenticated evidence of a production C2PO/DDEP response service.
- The canonical private DingoOS source repository is inaccessible to the current connected GitHub identity. The writable Side-bet Recovery Engine package contains no authenticated live C2PO/DDEP response-generation or SF-01 response-release call site.
- Consequently, CI proves the Recovery Engine component, not end-to-end DingoOS enforcement. Domain adapters, live prior-exposure retrieval, canonical report persistence, independent C5PO/SEARM acceptance and deployment remain NOT VERIFIED. No existing HOLD/release/scientific gate has been altered.


## 10. Executable release-gate increment (2026-12-14)

The Recovery Engine now contains a shared pre-release adapter at `src/dingoos_recovery/release_gate.py`, alongside the original deterministic screen. It reuses existing authorities through explicit interfaces: CC-01/SC-01/DW-01 context retrieval, RE-001 receipt verification, and DR-01/RE-005 audit writing. It adds no separate archive, database, coordinator, task registry or incident ledger.

**Release rule:** only R0/ALLOW with a durable audit reference can pass. R1–R4 are blocked and must be reviewed, revised, or re-anchored. Context, verifier or audit-writer failures fail closed. Semantic retrieval is advisory. Audit reports bind response ID, candidate hash, task/scope and source references; raw response content is not copied into the event.

### Existing-service reconciliation

- The connected Supabase projects include a CommonGround/DingoOS research schema with an existing append-only `dingoos_research.audit_events` object and a separate CommonGround private audit path. The database metadata exposes no verified PETE-specific DR-01/RE-005 writer or deployed release hook.
- The current `taap-user-gateway` is an authenticated governance/API gateway, not an identified C2PO/DDEP response-generation service. It is not repurposed for answer release.
- No PETE table, new Supabase project, migration, RPC, Edge Function or client grant was created. The Python adapter requires the existing approved audit writer to be injected; it does not call a generic security-definer function directly.
- Supermetrics account connectivity was verified, but the platform has no role in this execution gate. No campaign, audience, marketing dataset or dashboard was read or modified.

### Current qualification

- Code and regression tests are added to the existing Recovery Engine branch.
- The Recovery Engine Actions workflow is configured to exercise this feature branch.
- Unit/CI success is necessary, not sufficient. Live DDEP/SF-01 invocation, authenticated history retrieval, durable writer binding, bypass/adversarial tests, C5PO/SEARM review and owner acceptance remain NOT VERIFIED.
- The private `-cell` canonical runtime and GitHub Project V2 settings remain inaccessible to this connector; no claim is made that those sources or boards have been updated.
