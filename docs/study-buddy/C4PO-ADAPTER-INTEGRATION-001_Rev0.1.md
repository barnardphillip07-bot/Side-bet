# C4PO Study Buddy adapter integration — Rev 0.1

**Artifact:** DINGOOS-SB-C4PO-ADAPTER-CONTRACT-001  
**Status:** CANDIDATE IMPLEMENTATION / NOT AUTHENTICATED / NOT WIRED TO LEARNER UI  
**Workspace:** Side-bet only  
**Base learner commit:** 3ed08522b6113088e68481c6eef25f695282b3ec  
**Candidate branch:** study-buddy/c4po-contract-adapter-001

## 1. Purpose and boundary

This candidate adapts the existing C4PO mentorship orchestration contract to independently injected protection, C4PO runtime, teaching, learner-continuity, consent, provenance and evidence-verification providers.

It preserves the current Study Buddy browser interface. No learner-facing HTML, app.js, lesson, pathway, CommonGround or Supabase file is changed. The candidate does not import itself into the learner application.

This is a contract boundary, not evidence of a connected C4PO runtime. It creates no network client, local storage, database, second Snowflake root, parallel learner-memory store, or fallback provider.

## 2. Recovered source provenance

The following original Library archives were recovered and their pinned SHA-256 values rechecked:

| Source | SHA-256 | Local suite |
|---|---|---:|
| C4PO reference v0.1 | ee207a08f4beca01cdccfb1d7f9e45d53b5f6d9b796d6f00d0a9b45896a125ac | 5/5 |
| C4PO–Knowledge Snowflake adapter v0.1.0 | 2eaa53b7f9aff703cbfd1620af31a83d75f68cf9cc003bc03b3634390936d434 | 8/8 |
| Knowledge Snowflake v0.11.0 | 6672810b3874d1822a213ee838954566197808241212078473e79a1645bb4c58 | 111/111 |
| Bot Array v0.2 | 373cdaa0bceac7663370d520f67ca20e209ca386235e75dce2096e0b5cfff530 | 7/7 |

The adapter suite emits SQLite connection ResourceWarnings. The recovered C4PO v0.1 is a deterministic, bounded reference implementation; it is not a live LLM or general autonomous reasoning runtime.

**Privacy constraint discovered:** the recovered C4POSnowflakeSession.process() path persists the supplied goal in C4PO cognitive event history and the operational self-model. It must not receive raw learner messages by default. C4PO cognitive continuity and learner continuity are separate responsibilities.

## 3. Adapter contract

Contract identifier: DINGOOS-SB-C4PO-ADAPTER-CONTRACT-001/0.1.0.

All dependencies are injected. The adapter requires:
- Protection provider: screenInput, screenOutput, safeResponse.
- C4PO runtime provider: analyseEphemeral with an independently verified no-raw-input-persistence boundary.
- Teaching provider: composeEphemeral with the same ephemeral boundary.
- Learner continuity provider: loadApprovedContext and appendApprovedLearningRecord.
- Consent verifier: verifies a learner's specific, revocable approval for a minimal learning summary.
- Provenance verifier: verifies context coverage, prior-art coverage and exact write receipts.
- Evidence verifier plus a separate attestation verifier.
- Processing-boundary verifier: independently verifies that the configured C4PO/teacher provider does not persist raw learner input.

No provider is supplied by default. Missing, malformed or unverified dependencies stop the operation. The candidate adapter is not a substitute for authenticating the real provider or its deployed configuration.

### Proposed receipt requirements

A learner context read must return records, provenance and a coverage receipt accepted by the independent provenance verifier.

A learner-summary write must return:
- accepted = true;
- exact recordRef and objectRef;
- positive integer version;
- 64-character SHA-256 digest;
- receiptRef;
- separate provenance-verifier acceptance.

The adapter passes a consent reference to the writer, not the raw consent token. It uses the session ID as the idempotency key. These are candidate boundary requirements; exact canonical Knowledge Snowflake schema mapping remains subject to source authentication.

## 4. Eight engineering invariants

| Invariant | Enforcement in this candidate |
|---|---|
| 1. Generation and verification separation | C4PO, teacher, evidence verifier and attestation verifier are separate injected trust boundaries. C4PO output is limited to PROPOSED/UNVERIFIED and cannot self-certify. |
| 2. Falsifiable specification first | RESEARCH, ENGINEERING and CODE_CHANGE tasks require non-empty successCriteria and explicit constraints before reasoning. |
| 3. Mandatory prior-art reconciliation | Those task classes require a scoped, complete priorArtReceipt; an independent provenance verifier must accept it. |
| 4. Cryptographic provenance and reproducibility | Context coverage and write receipts are independently verified; source evidence references require SHA-256 digests; writes require exact object/version/digest receipts. |
| 5. Explicit authority and safeguarding bounds | Input and output protection wrap the turn; only LEARNING_ONLY authority is accepted; no consequential action or release authority is exposed. |
| 6. Dependency and system-boundary integrity | All providers are injected; learner continuity is separate from C4PO cognitive memory; no new database, network client or local persistence is created. |
| 7. Continuous regression and change-impact control | Dedicated adapter tests cover contract failures and invariants. UI/source parity remains untouched. Exact-head CI is required after PR creation. |
| 8. Safe failure, recovery and reversibility | Missing providers, failed attestations, incomplete receipts or runtime errors fail closed. No learner write occurs without verified consent and receipt; session ID is the idempotency key. |

## 5. Verification scope and known gaps

The adapter tests are authored in this branch. They are not yet evidence of a successful exact-head CI run. The existing mentorship engine's historical tests remain preserved separately.

The recovered Python C4PO–Snowflake adapter is not yet a compliant raw-input ephemeral provider: its current process path persists the supplied goal. A new authenticated provider must prove its ephemeral input boundary before it can be injected here. No such provider is currently authenticated.

The learner-context and learner-summary providers also remain unbound to the canonical Knowledge Snowflake runtime. A successful fake-provider test cannot prove canonical persistence, user identity, consent authority, object ownership, or deployed runtime behaviour.

The existing Study Buddy app does not import this candidate. The adapter is not enabled for learners and is not a live C4PO integration.

## 6. Acceptance sequence

1. Review this proposed contract against authenticated canonical C4PO, Snowflake, consent, safeguarding and C5PO/SEARM interfaces.
2. Implement or bind a real ephemeral C4PO runtime provider; prove no raw learner prompt is persisted.
3. Bind the authenticated learner-context and consented-summary providers to the existing canonical Knowledge Snowflake store, with exact-version byte read-back.
4. Run exact-head CI, browser regression, provider-failure, restart/replay and adversarial tests.
5. Obtain independent C5PO/SEARM challenge and human safeguarding/accessibility review.
6. Only then propose a separately reviewed learner-journey integration. Do not merge, deploy, migrate or release from this candidate automatically.

**Disposition:** CANDIDATE ONLY / NOT AUTHENTICATED / NOT INTEGRATED / NOT ACCEPTED. Study Buddy POC remains HOLD.
