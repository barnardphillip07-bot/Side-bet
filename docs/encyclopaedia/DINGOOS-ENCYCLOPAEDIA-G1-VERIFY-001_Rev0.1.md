# DINGOOS Encyclopaedia — G1 Source & Read-Only Bridge Verification Record

**Record:** DINGOOS-ENCYCLOPAEDIA-G1-VERIFY-001 Rev 0.1  
**Date:** 2026-12-02  
**Target branch:** `commonground/taap-foundation-001`  
**Disposition:** SOURCE IDENTITY VERIFIED; MANIFEST VERIFIED; PROTOTYPE TESTS PASS; READ-ONLY SNAPSHOT BRIDGE EXERCISED ON SCRATCH COPY; PRODUCTION INTEGRATION NOT CLAIMED.

## 1. Exact source recovery

The Library originals were materialised to a working directory. The original Library files were not modified.

| Artifact | Bytes | SHA-256 | ZIP members | CRC |
|---|---:|---|---:|---|
| `dingoos_knowledge_snowflake_v0.11.0.zip` | 835,439 | `6672810b3874d1822a213ee838954566197808241212078473e79a1645bb4c58` | 198 | PASS |
| `C4PO_SNOWFLAKE_ADAPTER_v0.1.0.zip` | 56,811 | `2eaa53b7f9aff703cbfd1620af31a83d75f68cf9cc003bc03b3634390936d434` | 29 | PASS |

Both archive hashes match the independently recovered package identity record.

## 2. Internal manifest and test execution

- Snowflake internal `SHA256SUMS`: 146/146 entries verified against extracted bytes.
- Snowflake v0.11.0 test suite: 111 passed (Python 3.13, 2.27 seconds).
- C4PO reference implementation tests: 5 passed.
- C4PO-Snowflake adapter tests: 8 passed.
- Adapter tests emitted repeated Python `ResourceWarning` messages for unclosed SQLite connections originating in the recovered `object_store.py` connection lifecycle. Test outcomes passed, but this warning is an unresolved engineering defect; do not suppress it or patch the preserved archive.

## 3. Actual snapshot bridge exercise

The embedded object-store snapshot was copied to an isolated scratch directory before opening it through the v0.11.0 public `KnowledgeObjectStore` API. The Library archive and extracted source snapshot were not opened for writes.

- Catalogued object versions before read: 21.
- Audit events before read: 78.
- Read one exact object version through bridge metadata/get APIs.
- Returned payload SHA-256 matched the recorded `plaintext_sha256`.
- Catalogued object versions after read: 21 (unchanged).
- Audit events after read: 79 (one expected successful read event).
- Audit chain after read: PASS, 79 events checked.
- Dependency integrity: PASS; no dangling pinned edges and no legacy unpinned edges in this snapshot.

**Read-only interpretation:** the bridge does not create, alter, or delete canonical object versions or blob bytes. The Snowflake v0.11.0 public `get()` method appends a normal access event to the audit log. That expected audit-side effect is disclosed and retained; it is not a canonical object-version mutation. The bridge is not a zero-write filesystem mount.

## 4. Governance migration validation

The C5PO/human-approval separation migration was executed against the connected Supabase database inside an explicit transaction and rolled back.

- SQL parse and object-reference validation: successful.
- Persistent schema change: none (transaction rolled back).
- Migration deployment: NOT APPLIED.
- Runtime role-behaviour tests: NOT RUN.

The intended policy is: C5PO writes version-bound verification evidence; only an educator or administrator can approve; approval requires a passing C5PO record for the current contribution version. C5PO does not publish.

## 5. Bridge implementation notes

- Bridge source: `services/encyclopaedia/snowflake_encyclopaedia_bridge.py`.
- It validates the exact v0.11.0 archive SHA-256 before exposing reads.
- It uses the actual v0.11.0 metadata schema (`provenance_json`, `dependencies_json`) and integer object versions.
- It checks the exact returned payload against the stored plaintext SHA-256.
- CommonGround contributions are represented as immutable transport envelopes only; they are not queued locally and are not written to the Snowflake.
- Full SHA-256 handoff digest is required; short Git commit prefixes are not accepted as content hashes.
- No canonical Snowflake `put()` call is exposed by the bridge.

## 6. Open issues and next gates

1. Fix the SQLite connection lifecycle upstream in a separately reviewed revision; do not alter v0.11.0 recovered source bytes.
2. Add automated bridge regression tests and a repeatable CLI harness to the repository.
3. Add an authenticated backend staging action that persists the contribution and C4PO handoff digest in the existing CommonGround governance path. Do not use `taap-ai-proposal` as-is: its current payload does not preserve a full C4PO handoff digest.
4. Apply the C5PO migration only after reviewed migration deployment and role-behaviour tests.
5. Reconcile the existing emergent-contribution workflow and the separate `cg_knowledge_items` TAAP workflow so there is one explicit staging-to-publication path, not parallel competing ledgers.
6. Implement deterministic Encyclopaedia projection/search against exact object/version references.
7. Preserve the 21 orphan blobs and their unresolved provenance; do not adopt, delete, reserialize, or synthesize provenance.

## 7. Gate disposition

| Gate | Disposition |
|---|---|
| G0 — recovered source identity | PASS (archive identity evidence) |
| G1 — source package and manifest verification | PASS |
| G1 — test suites on recovered working copy | PASS, with SQLite ResourceWarnings noted |
| G1 — read-only object-version bridge on scratch snapshot | PASS for exercised path |
| G1 — production identity/policy/security | NOT QUALIFIED |
| G2 — CommonGround live staging integration | NOT STARTED |
| G3 — Encyclopaedia projection/search | NOT STARTED |
| G4 — Dictionary integration | NOT STARTED |
| G5 — C4PO runtime integration | NOT STARTED |
| G6 — C5PO production verification integration | NOT STARTED |
| G7 — human-governed publication | NOT STARTED |

This record does not claim production readiness, authenticated canonical DingoOS A0 status, or live user deployment.
