# DINGOOS-POC-DELIVERY-FOCUS-001 — POC-first portfolio board focus

- **Revision:** 0.1
- **Date:** 2026-12-03
- **Status:** PROPOSED BOARD PRIORITY UPDATE — owner review required
- **Parent delivery record:** [#54 DINGOOS-POC-DELIVERY-001](https://github.com/barnardphillip07-bot/Side-bet/issues/54)
- **Portfolio index:** [#41 DINGOOS-PORTFOLIO-ROADMAP-001](https://github.com/barnardphillip07-bot/Side-bet/issues/41)
- **Engineering continuity:** [#43 DINGOOS-ENG-CONSTRUCTION-001](https://github.com/barnardphillip07-bot/Side-bet/issues/43)
- **GitHub Projects infrastructure:** [#22](https://github.com/barnardphillip07-bot/Side-bet/issues/22)
- **Application integration:** [PR #51](https://github.com/barnardphillip07-bot/Side-bet/pull/51)
- **G1 verifier hardening:** [PR #53](https://github.com/barnardphillip07-bot/Side-bet/pull/53)

## 1. Purpose

Reprioritise the existing Side-bet portfolio around completion of one demonstrable DingoOS application POC:

**Knowledge Snowflake → Encyclopaedia → CommonGround (invitation-only education).**

The recovered source and bounded test evidence are sufficient to proceed with implementation, integration and reproducible end-to-end testing. The purpose of this board update is to focus execution and remove competing work from the immediate critical path—not to claim the POC is already accepted, production-ready or released.

This record supplements the existing multi-level board operating model. It does not replace specialist boards, create duplicate work items, or change the authority of original source repositories.

## 2. Priority lanes

### P0 — Primary POC delivery

The single coordination spine is issue #54. Its linked implementation and evidence records are:

- PR #53 — G1 orphan/canonical-record read-stability hardening.
- PR #51 — CommonGround / Encyclopaedia application integration.
- Existing Knowledge Snowflake v0.11.0 recovered source/archive and its original tests.
- Existing engineering continuity and governance controls (#43, #45).

P0 acceptance requires the work packages and criteria recorded in #54, in order: source pinning and reconciliation; repeatable G1 CI; archive-backed writer-to-discovery replay; synthetic invitation-only multi-role journey; deployment verification and explicit human acceptance.

### P1 — Direct blockers only

A work item qualifies for P1 only when it removes a demonstrated P0 blocker, including:
- source/branch reconciliation and reproducible test setup;
- trusted Snowflake service boundary and least-privilege authorization;
- C4PO/C5PO/human approval boundary;
- privacy, safeguarding, consent, retention/deletion and accessibility;
- CI, integration, deployment, backup/restore and security verification.

Supporting work remains on its existing issue and specialist board. Do not duplicate it under #54; link the exact dependency.

### DEFERRED — Preserve, do not close

Until the P0 POC acceptance decision:
- broad organisation-wide and department-wide GitHub Projects rollout;
- unrelated ZPE and physics expansion;
- global technology benchmarking;
- speculative architecture expansion that does not remove a P0 blocker;
- unrelated Study Buddy or C4PO work not on the demonstrated dependency path.

Deferred does not mean cancelled, rejected or deleted. Existing branches, issues, records, ownership and evidence remain intact.

## 3. Canonical board discipline

Retain the existing board model:
- one canonical work item per deliverable;
- portfolio → department → programme → workstream → execution traceability;
- separate Delivery State, Evidence Maturity and Decision/Release State;
- typed dependencies and explicit blockers;
- source references pinned to exact branch/commit/hash;
- evidence references, run IDs, limitations and unresolved questions;
- no composite completion or scientific-validity score.

The P0 coordination record #54 is a parent/index only. Domain issues and PRs retain their own implementation and acceptance criteria.

## 4. Evidence baseline and permitted claims

The following evidence supports starting the POC delivery phase:
- Knowledge Snowflake v0.11.0 archive SHA-256 pinned: `6672810b3874d1822a213ee838954566197808241212078473e79a1645bb4c58`.
- Archive integrity checks passed; original recovered v0.11.0 suite: 111 passed.
- Actual store inventory: 21 catalogued object versions, 4 dependency edges, 21 orphan blobs, 78 initial audit events.
- Archive-backed G1 read replay on a temporary copy: 21 orphan identity/hash pairs unchanged; 21 complete object-version records and 4 dependency edges unchanged; audit 78→79 with historical prefix unchanged and one successful read event; audit-chain and dependency integrity passed; source archive unchanged.
- G1 hardening regression tests: 10 passed locally; exact-head CI is still required.
- CommonGround / Encyclopaedia PR #51 is draft/unmerged and records outstanding current-head CI, writer-to-discovery replay, Auth bootstrap, live multi-role journey, privacy/safeguarding, trusted service boundary, Dictionary integration and deployment verification.

These are scoped software/source/replay results. They do not establish production security, real-user readiness, learner outcomes, independent scientific validation or owner acceptance.

## 5. State and release controls

- Keep the POC in HOLD for merge/release/real learner data until the applicable human gates are satisfied.
- A local test pass is not CI pass; CI pass is not end-to-end pass; end-to-end pass is not production approval.
- NOT_RUN is not PASS; INCONCLUSIVE is not FAIL.
- AI may assist analysis and synthesis but cannot self-certify evidence, approve release or replace independent human review.
- Preserve all original artifacts and unresolved orphan blobs byte-for-byte; no adoption, repair or deletion without explicit authority.

## 6. Live GitHub Projects boundary

This document and the issue-link updates establish a POC-first coordination direction. They do **not** mean native GitHub Projects views, fields, automations or item statuses have been configured. Issue #22 retains its authorised review, inventory and organisational prerequisites. Native Projects configuration remains NOT IMPLEMENTED / NOT VERIFIED until those preconditions and permissions are satisfied.

## 7. Review and adoption

This is a proposed priority update on a separate branch. It requires owner review before becoming an adopted board-governance revision. The POC delivery issue #54 can be used immediately as the traceable execution index without claiming this proposed governance document has been merged or adopted.
