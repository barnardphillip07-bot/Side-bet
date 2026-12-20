# PETE REPEATS — Pre-response Repetition Reporting Protocol

- Identifier: `PETE-REPEATS`
- Revision: 0.1.0
- Parent: DingoOS Recovery Engine / RE-005 integration
- Governing controls: CC-01, SC-01, DW-01, NA-01, SF-01, DR-01; DINGOOS-AI-FAILURE-MANAGEMENT-001 (#101)
- Status: **DETERMINISTIC SCREENING + EXECUTABLE FAIL-CLOSED RELEASE ADAPTER IMPLEMENTED; LIVE DINGOOS RUNTIME INTEGRATION NOT VERIFIED**
- Classification: Derived integration component. It does not supersede or replace any original DingoOS architecture.

## 1. Purpose

Prevent unnecessary repeated exposure to answers, explanations, proposals and completed deliverables. The gate operates before response release and uses existing DingoOS task state, retrieval, provenance and failure-management authorities.

"Never repeat" is not a safe absolute: a user may explicitly request a restatement, a previous answer may be wrong, or repetition may be necessary to correct a dangerous misunderstanding. The protocol therefore suppresses unnecessary duplicates, not user-requested repetition or evidence-backed corrections.

## 2. Existing architecture integration

This is not a new memory, history database, task registry, evidence ledger, incident store, coordinator or agent authority.

- **CC-01:** supplies project, task, stopping point, completed work and next unfinished action.
- **SC-01:** supplies authoritative scope lock and detects task/scope mismatch.
- **DW-01 / RE-001–RE-003:** retrieve existing artifacts and their source identity/lineage; the gate consumes references, not copied source-of-truth records.
- **NA-01:** when a repeat is detected, select the already-authorised unfinished action rather than regenerate the previous deliverable.
- **SF-01:** execute the repetition check as part of the existing response-release check.
- **DR-01 / RE-005:** record recurrence and correction through existing provenance/governance mechanisms.
- **#101:** manage confirmed incidents, corrective actions, regression tests and effectiveness review.

The Python module accepts caller-supplied exposures and task-state findings. It does not itself connect to DDEP, Knowledge Snowflake, conversation history, GitHub, Supabase, C4PO or C5PO. Those call sites and canonical persistence interfaces must be recovered before claiming operational integration.

## 3. Reporting levels

| Level | Meaning | Default action |
|---|---|---|
| R0 | No material repetition, or explicit repeat request | ALLOW |
| R1 | Partial lexical overlap or advisory semantic candidate | REVIEW; retain new information |
| R2 | Exact or near-verbatim prior exposure | REVISE before release |
| R3 | Repeats a completed/accepted deliverable in the same task | CONTINUE from the next unfinished action |
| R4 | Proposed response conflicts with authoritative task/scope state | CONTINUE only after reloading CC-01/SC-01 state |

R-levels describe response-control findings, not user blame or model intent.

## 4. Detection and safeguards

1. Deterministically normalize text for comparison; original text is never changed.
2. Detect exact content by SHA-256 of normalized text.
3. Detect near-verbatim and substantial lexical overlap using token-trigram Jaccard similarity.
4. Accept semantic retrieval candidates only as advisory signals. They cannot be auto-blocked by this lexical component.
5. Bind a match to the prior exposure ID and source reference supplied by the caller.
6. Give explicit user requests to repeat priority over suppression.
7. Prefer correction over suppression when the earlier answer was wrong or incomplete; caller must mark the correction intent explicitly in its integration policy.
8. Never treat an incomplete exposure set as proof that no repetition exists.
9. Keep similarity separate from confidence; it is not a probability or semantic-equivalence proof.

## 5. Required runtime sequence

1. Resolve CC-01 task contract and SC-01 scope lock.
2. Retrieve relevant prior exposures through the existing authorised retrieval path.
3. Build the candidate response.
4. Call `evaluate_response` with the candidate, prior exposure references and authoritative task-state findings.
5. For R2, revise the candidate to remove redundant material while preserving genuinely new information.
6. For R3/R4, discard the repeated/off-scope draft, reload task state and resume the next authorised unfinished action.
7. For R1, inspect the cited prior exposure and retain only new content; do not suppress based solely on a semantic score.
8. Apply the existing SF-01 claim/release gate.
9. Record R1–R4 events and corrective actions through DR-01/RE-005 and #101 using existing evidence/provenance storage.
10. C5PO/SEARM independently challenge consequential cases; the generating component cannot certify its own correction.

If retrieval is unavailable or coverage is incomplete, report that the repetition check is incomplete. Do not claim "no repetition detected" globally. For consequential outputs, fail closed according to the existing SF-01/EV/ENG gate; for ordinary low-risk conversation, qualify the limitation rather than inventing a block.

## 6. Acceptance tests

The module tests cover:
- new content;
- exact duplicate;
- near-verbatim duplicate;
- repeated completed work in the same task;
- task/scope mismatch;
- explicit user repeat request;
- advisory semantic retrieval match;
- invalid/incomplete exposure records;
- threshold validation;
- machine-readable reporting and source references.

These are unit tests only. GitHub Actions run 48901219009 (commit cb2fa8c7403eceea87dfb63c82c6b2ce78b96768) completed successfully; the full `tests/recovery_engine` pytest step passed, including the Pete Repeats tests. Acceptance additionally requires integration tests on the real C2PO/DDEP response-generation and release path, verified retrieval coverage, persistent incident linkage through existing services, adversarial bypass tests, independent review and monitored recurrence measurements. Prompt-only or unit-test success does not prove runtime enforcement.

## 7. Required runtime integration evidence

Before marking operational, capture:
- exact call sites and source revisions for CC-01/SC-01/DW-01/NA-01/SF-01/DR-01;
- actual exposure retrieval implementation and declared coverage;
- actual pre-release invocation path and bypass analysis;
- persisted report reference and provenance binding;
- CI/acceptance run IDs for R0–R4 and explicit-repeat/correction cases;
- C5PO/SEARM independent review and owner acceptance;
- observed duplicate-exposure baseline and post-integration recurrence window.

No new persistent table or independent event store is introduced by this increment.


## 8.1 Verified increment and unresolved runtime boundary

- CI workflow: [run 48901219009](https://github.com/barnardphillip07-bot/Side-bet/actions/runs/48901219009), conclusion SUCCESS.
- Commit tested: `cb2fa8c7403eceea87dfb63c82c6b2ce78b96768`.
- Workflow job: `contract-tests`; install and `python -m pytest -q tests/recovery_engine` completed successfully.
- Additional cases cover delivered-vs-completed task status, punctuation-only normalized input, correction with mandatory source reference, correction-reference validation, scope mismatch priority over repeat/correction overrides, and threshold ordering.
- Repository inspection found the accessible Horizon repository describes itself as a standalone GitHub Pages frontend POC with local mock data; its root contains a large README and documentation, not an authenticated production response-service implementation.
- The canonical private DingoOS repository remains inaccessible to the connected GitHub identity. No authenticated C2PO/DDEP/SF-01 runtime response-release call site was recovered in the writable Side-bet package.
- Therefore no live response-path adapter, production history retrieval, canonical persistence writer, UI runtime change, or deployment is claimed. Those changes must be made in the authoritative runtime repository once its source and write access are available.


## 9. Executable release-gate increment (2026-12-14)

The existing Recovery Engine component is retained. The new `dingoos_recovery.release_gate` adapter composes it with injected interfaces to the existing DingoOS authorities; it does not introduce another history store, task registry, evidence ledger, coordinator or agent.

### 9.1 Required adapters

- `ContextLoader`: immutable `ReleaseContext` from the existing CC-01 / SC-01 / DW-01 path. The snapshot includes task/scope identity, relevant exposure records with source references, explicit-repeat and correction intent, and optional semantic retrieval candidates.
- `ReceiptVerifier`: trusted RE-001 verification for the exact scope. R0 no-match requires authenticated receipt identity, valid inventory digest, completed pagination, zero omitted or uninspected surfaces, and independent coverage validation. The adapter does not invent a signature scheme.
- `AuditEventWriter`: existing DR-01 / RE-005 evidence writer. Receives protocol/version, response ID, candidate SHA-256, task/scope/caller references, verified receipt reference, decision and redacted match report. Candidate response text is never copied into this audit payload.
- `assert_response_release_allowed`: the hard release assertion. Only an R0/ALLOW report with a non-empty persisted audit reference passes.

### 9.2 Deterministic decision and failure policy

- R0/ALLOW: valid explicit repeat; sourced correction; or lexical no-match with verified complete coverage.
- R1/REVIEW: partial overlap, semantic-only candidate, incomplete/unverified coverage. Block release pending review/revision.
- R2/REVISE: exact or near-verbatim prior exposure. Block release pending revision.
- R3/CONTINUE: same-task completed/accepted deliverable is repeated. Block the draft and resume from the authorised unfinished action.
- R4/CONTINUE: authoritative task/scope mismatch. Block the draft and re-anchor from current CC-01/SC-01 state.
- Missing context, malformed or unreferenced exposure, conflicting exposure identity, receipt-verifier failure, audit-writer failure, or missing audit reference raises `ReleaseGateUnavailable`; it never becomes a clean pass.
- Semantic similarity remains an advisory R1 signal. It cannot independently suppress a response or promote a no-match to R0.
- The adapter is side-effect free except for the injected, existing audit writer. Decision/report content is deterministic for stable inputs; the caller supplies a stable response ID.

### 9.3 Tests and evidence

The new release-gate suite covers verified and forged/incomplete coverage, wrong-scope receipts, exact duplicates, completed-task regression, scope mismatch priority, explicit repeat, sourced correction, semantic advisory behaviour, missing source references, conflicting exposure IDs, context/verifier/audit failures, stable results, and hard release assertion. CI must run the full existing `tests/recovery_engine` suite on the exact branch commit.

### 9.4 Deployment boundary

This is an executable and testable release-gate adapter, not proof that a live DingoOS response is intercepted. The current accessible repository does not expose an authenticated C2PO/DDEP/SF-01 response-release call site. The connected GitHub identity still cannot inspect the canonical private `-cell` DingoOS repository. No production UI, runtime hook, Supabase function, database migration, persistent writer, or deployment is claimed. The real DingoOS owner must bind the three adapters at the existing SF-01 release boundary and capture bypass/integration evidence before operational status can be raised.
