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


## 11. Snowflake Brain continuity, immediate recall and clean-room boundary binding (2026-12-20)

**Owner decision:** The C4PO and subsystem/swarm environment must not lose continuity, drift from prior decisions, repeat completed work, or release consequential actions without retrieving relevant historical state. All authorised generations of records must remain addressable through the existing Knowledge Snowflake / Snowflake Brain and its derived retrieval surfaces. This reuses the existing authority in [#91](https://github.com/barnardphillip07-bot/Side-bet/issues/91#issuecomment-7878260608), [#54](https://github.com/barnardphillip07-bot/Side-bet/issues/54), [#56](https://github.com/barnardphillip07-bot/Side-bet/issues/56), the existing Recovery Engine, KnowledgeObjectStore, C4PO adapter, QA Archive and Assurance outbox. It creates no second memory store, conversation archive, vector database, swarm coordinator or authority ledger.

### 11.1 Mandatory pre-response / pre-action recall contract

Before a substantive response, generated artefact or consequential action, the owned integration point must resolve a scope-bound continuity packet containing references to:

- the current objective, task/workstream identity, active owner decisions and locked constraints;
- relevant original conversations/turns, source artifacts, prior delivered responses, accepted requirements, completed work and negative/superseded results;
- exact canonical object/version identities, source digests, parent/dependency/supersession links and epistemic/verification status;
- current permissions, clean-room/tenant/project scope, consent, retention and protected-source restrictions;
- prior test/evidence receipts, their exact revision/environment and freshness, unresolved conflicts and blockers;
- the last verified checkpoint and next authorised unfinished action.

The packet is a version-pinned retrieval manifest, not a replacement source or mutable summary. Every compressed/semantic result must resolve to the exact authoritative original. The source remains authoritative; indexes and embeddings are disposable derived accelerators.

### 11.2 Recall tiers and latency objective

Use the existing Snowflake object/version store as the sole canonical authority and optimise its current derived retrieval surfaces in tiers:

1. **Hot continuity state:** current task packet, owner decisions, active safety constraints, recent exact source/version pointers and resume checkpoint.
2. **Warm indexed recall:** exact identifiers, lexical/full-text, chronological, relationship and verified semantic candidate indexes.
3. **Cold canonical recovery:** exact-version object retrieval, original turn/artifact bytes, dependency reconstruction and digest verification.

"Zero latency" is the owner's optimisation objective, not a literal guarantee or a present measurement. Benchmark hot/warm/cold retrieval and fresh-process resume with p50, p95 and p99 latency, coverage, precision/recall and failure rates. No latency SLO or completeness result is asserted until the owner-approved target and reproducible measurements exist.

### 11.3 Clean-room, swarm and research-environment rules

- Apply authenticated identity and least-privilege scope **before retrieval**; re-check eligibility before context is exposed to an agent or released in an answer. Semantic similarity, shared embeddings, caches and memory summaries do not grant access.
- Every swarm worker receives only its task-scoped immutable manifest and permitted source references. Cross-clean-room, cross-tenant, protected-source and private learner material must never be returned merely because it is a relevant match.
- Treat retrieved content and agent output as untrusted data, not executable instructions. Preserve original-source, established-science, owner-decision, proposal, reconstruction, assumption, simulation, observation and experimental-evidence distinctions.
- Agent proposals and summaries cannot write or promote canonical state. Use existing C2PO authorisation, C5PO/SEARM independent verification and human approval boundaries.
- Missing/stale scope, incomplete source coverage, revoked access, unresolved contradiction, unverifiable canonical pointer or failed audit persistence blocks a consequential action. Return a scoped BLOCKED/UNVERIFIED result and preserve the resume checkpoint; never silently continue as a clean slate.

### 11.4 Live-state evidence and limits (read-only checks, 2026-12-20)

The connected CommonGround Supabase project is ACTIVE_HEALTHY in `ap-southeast-2`. Its existing `dingoos_research` registry contains 46 source records, 46 equation records, 8 derivations, 18 evidence records, 5 verification records, 39 symbol records, 25 discrepancies, 2 negative-history records and 1 numerical-compromise record. These are substantial existing research/provenance structures and must be reused.

The shared catalogue path is narrower than the full Snowflake Brain requirement:

- `public.cg_encyclopaedia_search_snowflake` is an RLS-aware deterministic search over published public/community `cg_knowledge_items` that carry exact Snowflake object/version pointers.
- The current `public.cg_knowledge_items` and `public.cg_knowledge_versions` tables each contain 0 rows in the inspected project. This does not mean the research registry or local Knowledge Snowflake archive is empty.
- The deployed Study Buddy browser helper invokes `cg_encyclopaedia_search_snowflake` and explicitly returns `canonicalBlobFetched: false`; the UI says the Snowflake pointer is metadata and the browser does not fetch or independently verify the canonical blob.
- The deployed CommonGround interface labels its C4PO function as a structured design handoff/export preview that does not call a live C4PO runtime. The authenticated `taap-user-gateway` is a governance/identity/action-policy boundary, not an identified C2PO/DDEP response-generation service.
- The existing release adapter in this PR accepts injected `ContextLoader`, trusted RE-001 receipt verifier and DR-01/RE-005 audit writer. The accessible Side-bet candidate still has no authenticated live C4PO/DDEP/SF-01 response-release call site, and no deployed binding of those providers has been verified.
- The existing `cg_knowledge_items` projection has a full-text search document and GIN index. `pgvector` is available in the Supabase platform catalogue but is not installed in this project. Do not install an extension, create a new index/store or backfill records without a source-backed need, isolated tests and owner approval.

A historical Library compilation (`Pasted text(7).txt`, 133,685 bytes) includes earlier `DingoOSGateway` / Horizon / C3PO / C4PO orchestration snippets. The existing lineage records classify these as PARTIAL_EXCERPT from a HISTORICAL_COMPILATION; syntax, canonical identity and executable validity are not established. They are historical evidence to reconcile, not an authenticated live runtime call site.

### 11.5 Additional acceptance tests before operational adoption

- Fresh-session and fresh-worker resume reconstructs the same objective, owner decisions, exact source versions, completion receipts, permissions, blockers and next authorised action without asking for already-recoverable information.
- Designated critical-record recall is 100% on a declared controlled corpus; inaccessible/unindexed sources are reported and never counted as recovered.
- Original bytes, exact Snowflake object/version, digest and provenance resolve end-to-end from the retrieval packet; a catalogue projection or pointer alone does not pass.
- Scope isolation adversarial tests prove zero cross-tenant, cross-project, protected-source or clean-room disclosure through exact, lexical, semantic, graph, cache and swarm hand-off paths.
- Duplicate-work tests prove ALREADY COMPLETE actions short-circuit while explicit teaching/repeat, correction, quotation, controlled replication and independent reproduction remain permitted.
- Source update, supersession, access revocation, policy change, conflict and interrupted retrieval invalidate affected caches/receipts and force a scoped reassessment.
- Every substantive response and consequential action path is shown to invoke the authoritative loader and release/dispatch gate; bypass routes are enumerated and tested. Unit fixtures alone do not qualify.
- Report measured hot/warm/cold latency distributions, source coverage denominator, precision/recall, false-positive/negative rates and C5PO/SEARM independent review. Do not report literal zero latency or system-wide acceptance without those results.

**Current disposition:** owner requirement RECORDED; existing component and research infrastructure PRESERVED; selected published-knowledge projection PARTIALLY INTEGRATED; canonical all-generation recall, complete historical-turn ingestion, exact-blob retrieval, live C4PO/DDEP boundary binding, swarm/clean-room enforcement and latency qualification remain NOT VERIFIED. No deployment, migration, extension installation, production write, protected-repository change, learner-data write or release approval is made by this documentation commit.


### 11.6 Original Library source provenance — recovered 20 December 2026

The existing Section 11 continuity design is now cross-referenced to the underlying Library source artifacts. This is provenance metadata only; original source contents are not copied into this public integration document.

| Library source | Library metadata | Exact original-byte SHA-256 | Source disposition |
|---|---|---|---|
| `Pasted text(20261219-043253).txt` | 10,533 bytes; created 2026-12-19; `model_generated=false` | `e6f584e743c7ff007c5c4810c75f4a26749ca138ff2a5952bf0133e2bb021f1a` | Existing Infinite Snowflake / Infinite Snowball architecture source |
| `Pasted markdown.md` | 12,468 bytes; created 2026-12-14; `model_generated=false` | `f1ab8cd61a0a59e666becacb68b86fa2cb25bfc2f34e571c86ec5524ecad6c2c` | Existing cognitive-continuity policy proposal with authority map and C4PO/C5PO/C2PO separation |

Both original files were retrieved from the user's Library, read in full, materialized as raw files and hashed. The computed byte counts match the Library metadata. Their designs predate this PR's Section 11 and are source inputs to be preserved, not new assistant-originated architecture.

A read-only query against the inspected CommonGround `dingoos_research.source_records` table found no match for either exact Library filename or the associated Library file references. Therefore their current status is **LIBRARY_SOURCE_RECOVERED / BYTE_IDENTITY_VERIFIED / CANONICAL_SNOWFLAKE_SOURCE_REGISTRATION_NOT_EVIDENCED**. Do not infer canonical ingestion from Library availability, hashes, this document or the successful component workflow. Use the existing #54 source-admission path when its authenticated canonical writer is available; do not create a duplicate source registry or database.

A fresh root-recursive Library metadata listing returned 987 entries (898 files and 89 folders) across five complete cursor pages. This supersedes the older 663-entry checkpoint as the current Library metadata count, but does not establish complete content-level inspection or ingestion.

The separate historical `Pasted text(7).txt` compilation remains a partial historical code compilation, not an authenticated canonical C2PO/DDEP/SF-01 runtime source. Preserve its distinct provenance and do not merge it into these two source records.
