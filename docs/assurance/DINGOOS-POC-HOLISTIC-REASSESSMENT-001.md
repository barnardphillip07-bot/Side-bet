# DingoOS POC Holistic Reassessment 001

**Assessment date:** 2 December 2026  
**Repository:** `barnardphillip07-bot/Side-bet`  
**Branch:** `commonground/taap-foundation-001`  
**Latest code-change head at this reassessment:** `e7faf8e522e14b84dadbbe2dfa19a29a3b06070d`  
**PR:** #51 — open, draft, unmerged  
**Disposition:** POC engineering progress verified in named scopes; end-to-end deployment and operational acceptance remain BLOCKED.

## 1. Recovered canonical source package

The Library copy of `dingoos_knowledge_snowflake_v0.11.0.zip` was materialized read-only and independently checked.

- Bytes: 835,439
- SHA-256: `6672810b3874d1822a213ee838954566197808241212078473e79a1645bb4c58`
- ZIP CRC: PASS
- Internal SHA256SUMS: 146/146 entries PASS
- Catalogued object versions in extracted store: 21
- Audit chain before read: 78 events, PASS
- Dependency integrity: PASS
- Unreferenced/orphan blobs: 21, preserved
- Read-path replay: exact payload SHA-256 matched metadata; object-version count remained 21; audit count advanced 78→79 for the expected read-access event; orphan count remained 21.
- Original ZIP bytes remained unchanged.

This verifies byte identity, package integrity and the tested local prototype read path. It does not establish authorship, canonical private A0 status, scientific validity of stored claims, production durability or legal chain of title. The 21 orphan blobs remain forensic material: no catalogue rows, dependencies or audit events were recreated.

## 2. Replayed software tests

Using the recovered source package and isolated temporary working copies:

| Suite | Result | Scope |
|---|---:|---|
| Knowledge Snowflake v0.11.0 | 111 passed | Archived package tests |
| C4PO reference implementation v0.1 | 5 passed | Archived reference implementation |
| C4PO–Snowflake adapter v0.1.0 | 8 passed | Adapter persistence, recovery, immutability, hash and schema contract |
| Resource-safe runtime wrapper | PASS | Temporary-store round-trip, audit/dependency checks, exception close and zero ResourceWarnings |

The first adapter-test invocation lacked the separate C4PO reference package on PYTHONPATH and failed import. With the three documented source roots supplied, all eight adapter tests passed. The Snowflake package test suite is pytest-based; unittest discovery found no tests, while pytest ran and passed all 111. These distinctions are retained rather than masking the initial harness mismatch.

## 3. Supabase security hardening

Migration `20261202180000_commonground_public_table_privilege_hardening_001.sql` was committed and applied to the connected project.

The migration removes `REFERENCES`, `TRIGGER` and `TRUNCATE` table privileges from `anon` and `authenticated` across public base/partitioned tables. Existing RLS policies and explicit application DML/SELECT grants remain unchanged.

Post-migration verification:

- Public base tables without RLS: none.
- Public tables where anon/authenticated retain TRUNCATE, TRIGGER or REFERENCES: none.
- Public views without security_invoker: none.
- Supabase security/performance/health issue checks at warning severity or above: no findings reported.

This is a database permission verification, not a penetration test or independent security certification.

## 4. Resource-lifecycle correction

The recovered v0.11.0 source uses SQLite connection context managers that commit/rollback but do not close connections. The source archive is immutable and was not patched.

A repository-side compatibility subclass, `ClosingKnowledgeObjectStore`, now supplies a closing SQLite connection factory while preserving the recovered `KnowledgeObjectStore` public API. The read-only bridge and CommonGround writer verification harnesses now use this wrapper. A regression test checks successful close after normal and exceptional context exit and rejects ResourceWarnings.

The wrapper's local isolated test passed with zero ResourceWarnings. CI for the latest wrapper commit must still complete before the change is marked CI-verified.

## 5. GitHub workflow evidence

At commit `1e462513489d3f96dd8d8dd22e20bb03609847e3`, all five workflows completed successfully:

- CommonGround integrated MVP checks
- CommonGround POC checks
- CommonGround education preview tests
- Study Buddy browser POC tests
- Study Buddy isolated MVP tests

The resource-lifecycle wrapper was committed afterwards. At the time of this report, no workflow runs were yet returned for latest head `6c57c6b58e85fa3d4130aed637c05ec1fa2787a9`; do not inherit the previous commit's pass status as proof for the new commit.

## 6. Operational blockers

The connected Supabase project currently has:

- Auth users: 0
- CommonGround profiles: 0
- Emergent contributions: 0
- Encyclopaedia knowledge projection rows: 0

Therefore the following remain BLOCKED:

1. First administrator bootstrap and MFA/AAL2 verification.
2. Real authenticated multi-role journey, including wrong-role and cross-user negative tests.
3. Approved privacy notice, safeguarding and retention/deletion procedures.
4. Invitation email delivery and approved origin configuration.
5. Actual Knowledge Snowflake service boundary with authenticated principal and key custody.
6. Governed ingestion of one synthetic/non-sensitive proposal into a temporary or explicitly authorised Snowflake copy, followed by projection rebuild and search replay.
7. Dictionary integration and exact terminology/version links.
8. Live C4PO and independent C5PO runtime integration; current CommonGround C4PO is a handoff snapshot and C5PO is a human verifier role/evidence workflow.
9. Verified Pages deployment URL and end-to-end browser test against the deployed origin.
10. Backup restoration, incident response, service exit, accessibility and independent security review.

No live learner cohort, protected original, BIF confidential source, orphan blob or unverified mathematical claim is to be ingested as a shortcut.

## 7. Next execution sequence

1. Confirm CI on latest wrapper commit; fix failures before advancing.
2. Run the committed read-only bridge and governed writer verification scripts against the recovered archive, each using an isolated temporary copy.
3. Rebuild the Encyclopaedia projection from explicitly authorised, verified Snowflake objects; keep projection identifiers separate from canonical object/version identifiers.
4. Add deterministic search acceptance tests against a seeded synthetic fixture, including empty results, pagination, stale versions, classification and RLS denial.
5. Add the authenticated service boundary and idempotent ingestion orchestration; do not enable canonical publication.
6. Complete admin/MFA bootstrap only after the user nominates and explicitly authorises the administrator.
7. Conduct a controlled synthetic multi-role end-to-end test before any live learner data or cohort.

## 8. Evidence semantics

- **PASS** applies only to the exact test or query named.
- **BLOCKED** means a required external identity, approval, service boundary or operational capability is absent.
- **NOT TESTED** is not PASS.
- The policy evaluator and this report do not confer statutory compliance, critical-infrastructure classification, safety certification or authority to operate.

**Overall:** the source package is recovered and integrity-verified; core local software suites pass; Supabase table-level privilege hardening is applied and verified; the latest runtime correction awaits CI. The integrated DingoOS POC is not yet end-to-end deployed or operationally accepted.


## 9. Reassessment amendment — discovery and runtime fixes

**Amendment commit:** `183e8f248df4d40b9c0520a1fcc69705ab430ab6`

The first widened integrated CI run exposed three issues. They were not waived:

1. The discovery tokenizer used an incorrectly escaped word-character class, so ordinary word searches could return no matches. The expression is corrected to Unicode-aware word tokenization; the exact-version and kind/classification filter tests now pass.
2. The resource-safe wrapper test originally required the private/recovered Snowflake source package to be present in generic CI. The runtime now has an explicit import-safe boundary, while its connection factory is tested independently of the absent archive. Production verification scripts still load the actual recovered package before instantiating the subclass.
3. The broader Encyclopaedia suite is now included in integrated CI rather than only the local read-server subset.

At the latest status check for amendment commit `183e8f248df4d40b9c0520a1fcc69705ab430ab6`:

- CommonGround integrated MVP checks: PASS.
- CommonGround POC checks: PASS.
- Study Buddy isolated MVP tests: PASS.
- CommonGround education preview tests: RUNNING.
- Study Buddy browser POC tests: RUNNING.

Do not claim 5/5 until the final two runs complete successfully. The PR remains draft and unmerged.


## 10. Reassessment amendment — contribution-to-discovery compatibility and live access review

**Amendment commits:** `3cd776bcdde391a2e7641a4a0e2bf9d004c256f4`, `fcdad52df90cf08ec5c7354bc5bd319a6fcfafcb`, `a1093a12b29a6e0c5d605cd90467c2482d1a9127`, `7dfac96fe2ba0b81e995379508056571aa51bbd5`, `f99f9595fd5d56359a95c1e875ea316cb0cc47c0`, `e7faf8e522e14b84dadbbe2dfa19a29a3b06070d`.

A code review identified an integration defect: the CommonGround writer persists contribution content as UTF-8 text, while the Encyclopaedia discovery projection previously assumed every Snowflake payload was a JSON object. The read-only bridge returned the correct bytes and hash, but discovery could raise a JSON decode error before indexing the contribution. The projection also did not use the title already retained in contribution provenance.

Corrections committed:
- Discovery now indexes both JSON-object and ordinary UTF-8 text payloads without changing canonical bytes.
- Non-object JSON values are represented as searchable body content in the ephemeral projection.
- Contribution title metadata is recovered from provenance when the payload itself has no title field.
- Regression tests cover plain-text CommonGround payloads, non-object JSON, exact SHA-256 preservation and title recovery.
- The archive-backed CommonGround writer verification harness now reads the exact written Snowflake object/version through the read-only bridge, rebuilds the deterministic discovery projection twice, and asserts identical object/version/hash, PROPOSED classification, title preservation and exclusion from ORIGINAL-class results. This harness has been updated but has **not yet been run against the recovered archive after these changes**.

### Live Supabase inspection (read-only)

Connected project inspection confirms:
- RLS is enabled on `cg_emergent_contributions`, `cg_emergent_versions` and `cg_emergent_verifications`.
- Authenticated users have SELECT only on those tables; no direct table DML grants were found in the inspected ACLs.
- The verification SELECT policy limits visibility to the contribution creator, the assigned verifier, or active admin/educator profiles.
- The 5-argument C4PO-snapshot contribution RPC and version RPC are executable by authenticated users; the legacy 3-argument version RPC is postgres-only.
- TAAP-only stage/finalise publication wrappers are postgres-only and unavailable to application roles.
- `cg_encyclopaedia_search_snowflake` is SECURITY INVOKER and returns only published public/community projection rows carrying exact Snowflake object/version pointers. Its query is capped at 200 characters, result limit at 50 and offset at 5000.
- Supabase security issue check returned no warning-or-higher findings and reported the security check complete. This is not a penetration test or independent security certification.
- Auth users: 0; CommonGround profiles: 0; knowledge items: 0. No real-user or multi-role journey can yet be exercised.

### Current branch/CI disposition

- PR #51 remains open, draft and unmerged.
- Current branch head at this amendment: `e7faf8e522e14b84dadbbe2dfa19a29a3b06070d`.
- The latest observed workflow-run lookup for that head returned no runs; the five successful workflows previously observed belong to earlier head `1d5b97363482bc8a82e4f6ff4cc9012130f50fc6` and must not be inherited as proof for these new commits.
- GitHub compare reports the feature branch 203 commits ahead and 12 behind `main`. An initial PR metadata read returned `mergeable=false`; a subsequent refreshed PR metadata read returned `mergeable=true`. The branch remains behind `main`; no automatic rebase or merge has been performed.

**Disposition:** the plain-text contribution discovery defect is patched and regression coverage is committed; latest CI and archive-backed integration replay remain NOT VERIFIED. The integrated POC remains NOT RELEASED / NOT ACCEPTED.
