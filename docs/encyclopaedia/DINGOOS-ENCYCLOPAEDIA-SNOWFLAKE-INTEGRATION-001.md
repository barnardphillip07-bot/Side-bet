# DINGOOS-ENCYCLOPAEDIA-SNOWFLAKE-INTEGRATION-001
Revision: 0.1
Status: ENGINEERING BASELINE / IMPLEMENTATION IN PROGRESS
Date: 2026-12-02

## 1. Purpose

Make the Encyclopaedia the discovery, navigation and presentation layer over the existing DingoOS Knowledge Snowflake. CommonGround is the first collaborative contribution surface. The Dictionary is the controlled terminology and cross-reference surface. C4PO may assess and synthesise; C5PO must independently verify. No component may silently promote its own output to canonical knowledge.

This is a derived engineering integration record. It does not replace, redefine or authenticate the original DingoOS architecture, source code, equations, or canonical A0.

## 2. Recovered implementation baselines

### Knowledge Snowflake v0.11.0
- Recovered package SHA-256: `6672810b3874d1822a213ee838954566197808241212078473e79a1645bb4c58`.
- Target API: `dingoos_ai_math.object_store.KnowledgeObjectStore`.
- Existing operations include `put`, `get`, `metadata`, `list_objects`, `verify_audit_chain`, and `dependency_integrity_report`.
- Use the existing immutable object/version, provenance, classification and exact-version dependency mechanisms.
- Do not create a competing SQLite/JSONL ledger or duplicate object store.

### C4PO–Snowflake adapter v0.1.0
- Recovered adapter archive SHA-256: `2eaa53b7f9aff703cbfd1620af31a83d75f68cf9cc003bc03b3634390936d434`.
- Adapter contract adds no Snowflake tables or columns.
- Fresh isolated rerun in this assessment: 5 C4PO reference tests, 8 adapter tests and 111 Snowflake tests passed (124 total).
- ZIP CRC checks passed; the v0.11.0 archive SHA-256 matched exactly and all 146 internal manifest entries verified.
- A read-only bridge contract harness passed against a temporary extracted copy of the actual v0.11.0 `knowledge-object-store` data root. It read catalogued object `09366fb8-3fa6-4106-badc-0ce687649146@1` (541-byte payload), verified its exact plaintext hash, and left object_versions at 21. The expected read audit count rose from 78 to 79; audit-chain and dependency checks passed; the 21 unreferenced blobs remained unchanged. The original ZIP was not modified.
- Adapter principal is a caller-supplied label, not production authentication. It does not implement C5PO.

### Orphan forensic recovery
- Forensic report: `DINGOOS-KS-ORPHAN-FORENSIC-001 Rev0.1`, dated 2026-12-02.
- Both v0.10.0 and v0.11.0 snapshots contain 42 physical blob files and 21 catalogued object_versions; the same 21 unreferenced blob paths and full stored-byte hashes occur in both.
- All 21 unreferenced blobs pass stored-byte SHA-256, zlib decompression, UTF-8 and JSON parsing checks.
- No object-specific successful `put` audit event exists for these blobs. Content is recoverable; original author, transaction and intent are not authenticated.
- Preserve the original archives and raw/decoded forensic copies. Do not delete, adopt, reserialize, recreate catalogue rows, synthesize audit events or attach dependencies automatically.
- Four coupling-comparison records are only present in orphan blobs; 12 spatial, 4 coupled wrappers and one architecture record are the other classes.
- Their scientific standing remains as recorded: numerical test records are not experimental validation; coupling comparisons do not prove equivalence.

## 3. Canonical flow

1. Capture: CommonGround records a human contribution with immutable source wording, contributor attribution, timestamp and consent/visibility scope.
2. Stage: after verified Supabase identity, approved consent/rights, exact C5PO evidence and human approval, use the CommonGround Snowflake writer to create a new immutable `PROPOSED` object. The adapter never publishes or creates `ORIGINAL` material.
3. Develop: append new versions. Never overwrite the source object. Each derived object pins exact source object IDs and versions.
4. Index: Encyclopaedia discovery metadata in Supabase is a rebuildable projection/cache only. Snowflake remains the source of truth. Search index entries must retain exact object/version pointers and provenance. TAAP `cg_knowledge_items` is not a second canonical store; the TAAP-only staging/publication RPC was revoked and the Encyclopaedia search RPC now returns only records pinned to an exact Snowflake object/version.
5. Dictionary: terms and aliases resolve to versioned definitions and source pointers. Unreviewed definitions are `SOURCE_REVIEW_REQUIRED`.
6. Assess: C4PO creates derived assessment/synthesis objects, labelled as proposals or derived material, with dependencies on every source version.
7. Verify: C5PO operates independently and writes a separate verification record. It cannot modify source objects or approve its own C4PO output.
8. Publish: a human-governed admission decision checks source provenance, evidence, rights, review status and safety. Only then can an Encyclopaedia projection mark the object canonical/released.
9. Correct: corrections create new immutable versions and explicit supersession/correction relationships. Old versions remain retrievable under policy.

## 4. Required object envelope

The integration must use existing Snowflake fields and canonical serialization. This envelope is a mapping contract, not a new Snowflake schema:

- logical kind (for example `ENCYCLOPAEDIA_ENTRY`, `DICTIONARY_TERM`, `SOURCE_CAPTURE`, `C4PO_ASSESSMENT`, `C5PO_VERIFICATION`);
- classification and provenance values already supported by the recovered store;
- stable object ID and immutable version;
- exact-version dependencies;
- media type and deterministic canonical JSON bytes.

Do not assert that these example kind labels are canonical DingoOS vocabulary until owner review. Never store protected BIF or other protected original material through this unprotected adapter.

## 5. Discovery requirements

The first deterministic release must support:
- full-text and exact-term search;
- title, topic, entity and dictionary-term filters;
- provenance/status filters;
- relationship traversal through exact-version dependencies;
- source-to-derivative lineage;
- visible distinction between original source, historical archive, derived analysis, proposal, independently verified result and released entry;
- explainable result ranking and reproducible query logs.

Semantic/vector retrieval is a later additive retrieval method. It must not replace exact search, source pointers, deterministic filters or provenance checks.

## 6. Security and governance

- No AI identity can grant itself human approval or C5PO standing.
- C4PO cannot certify its own output; C5PO must be operationally and logically independent.
- Authenticated principals and policy enforcement must be supplied by a reviewed service boundary; a principal string is not authentication.
- Secrets, service-role keys and encryption keys must never enter browser code or public repository files.
- RLS and service authorization are separate controls; neither substitutes for Snowflake object-level policy.
- Preserve original bytes, exact source hashes, versions and audit history.
- No automatic orphan adoption or canonical promotion.
- Production requires key custody, backup/restore, access-control, threat-model, privacy, safeguarding and disaster-recovery reviews.

## 7. Build gates

| Gate | Deliverable | Exit condition |
|---|---|---|
| G0 | Source recovery | PASS — v0.11.0 and adapter archive hashes reproduced; 146/146 internal manifest entries verified; 124 tests freshly passed |
| G1 | Read-only bridge | PASS — scratch-store contract harness verified list/read/hash/audit/dependency API behaviour without changing object-version count; live recovered data-store binding still outstanding |
| G2 | Contribution staging | CommonGround contribution staged as a new versioned object with provenance and visibility controls |
| G3 | Encyclopaedia projection | Rebuildable index maps search hits to exact Snowflake object/version references |
| G4 | Dictionary | Versioned term/alias/definition cross-references with source lineage |
| G5 | C4PO | Derived synthesis stored with exact source dependencies; no self-approval |
| G6 | C5PO | Independent verification record and adversarial tests |
| G7 | Publication | Human-governed admission and complete end-to-end lifecycle replay |

No gate is passed by documentation alone. Each requires executable tests and retained evidence.

## 8. Immediate next actions

1. Run the archive-backed writer verification harness against a temporary copy and verify no source archive/orphan mutation.
2. Build the trusted service boundary that verifies Supabase JWT, active profile, admin AAL2/MFA, approved privacy notice, consent/rights, exact C5PO evidence and human approval before calling the writer.
3. Implement a projection rebuild job that reads only human-released Snowflake objects and writes rebuildable pointers/search fields to TAAP.
4. Add end-to-end replay proving no TAAP-only publication, no duplicate ledger, exact source hash/version pins and complete audit evidence.
5. Only then enable Encyclopaedia canonical result display and publication.

## 9. Current disposition

- Forensic orphan content recovery: COMPLETE for the two recovered snapshots.
- Orphan transaction/author provenance: UNRESOLVED.
- Catalogue reconstruction/adoption: NOT AUTHORIZED / NOT PERFORMED.
- Adapter and Snowflake archive integrity: VERIFIED; 146/146 manifest entries pass.
- Fresh tests: 111 Snowflake + 8 adapter + 5 C4PO reference tests PASS.
- Read-only bridge against a temporary copy of the actual archive data root: PASS; object-version count 21→21, audit events 78→79, orphan blobs 21→21, audit chain PASS, dependency integrity PASS. Original ZIP unchanged.
- Loopback-only local archive browser: IMPLEMENTED; local runtime test/deployment still required.
- TAAP-only stage/finalise RPCs: DISABLED; Supabase TAAP rows are projection-only, not canonical DingoOS records.
- Encyclopaedia search UI: IMPLEMENTED but intentionally returns only published Snowflake-pinned projections; currently zero results because no projection rows exist.
- CommonGround-to-Snowflake writer adapter: IMPLEMENTED, unit-tested and exercised against a temporary copy of the actual v0.11.0 data root. One synthetic PROPOSED object was written; idempotent retry created no second version; object count 21→22; audit events 78→80; orphan blobs 21→21; audit/dependency checks passed. Original archive unchanged.
- Writer authentication/consent service boundary and live integration: NOT IMPLEMENTED. The adapter remains disabled until the privacy notice is approved and a trusted JWT/profile verifier is deployed.
- Dictionary: NOT IMPLEMENTED.
- C4PO live integration: NOT IMPLEMENTED in CommonGround.
- C5PO integration: NOT IMPLEMENTED.
- Production deployment: NOT CLAIMED.
