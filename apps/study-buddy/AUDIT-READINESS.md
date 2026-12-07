# Study Buddy POC — Independent Audit Readiness

**Document:** STUDY-BUDDY-AUDIT-READINESS-001  
**Revision:** 0.1  
**Status:** Public, non-confidential audit index — draft for owner review  
**Scope:** Study Buddy POC in this repository only  
**Evidence cut:** 2026-12-07  
**Source head reviewed:** `f1cd3e236598e105f2ebbcaa4df9b592ee05ddc8`

## 1. Purpose and disclosure boundary

This document applies a claim-led independent-audit process to the Study Buddy POC. It is intentionally safe for a public repository and is **not** the confidential DingoOS IP audit pack.

This repository is currently public. Accordingly:
- Treat all repository contents, branches, commit metadata, issues, pull requests and CI logs as publicly disclosable.
- Do not place confidential equations, unpublished DingoOS/BIF material, private keys, credentials, student records, personal information, confidential auditor reports or restricted source exports here.
- Do not rely on an NDA to make already-public repository contents confidential.
- Any owner-controlled confidential evidence must remain outside this repository in an encrypted, access-controlled audit room, released only after the owner approves the exact artifact and the auditor agreement is signed.
- No auditor should receive real student data for the initial code and design audit. Use synthetic fixtures unless a separate lawful and ethical basis is documented.

Changing repository visibility is an owner decision and is not performed by this change.

## 2. Audit objectives

The auditor is invited to reach independent findings on these separate questions:
1. Does the pinned source implement the described deterministic learning and restricted algebra workflows?
2. Are the published-source search and provenance checks correctly fail-closed?
3. Are learner progress consent, minimisation, ownership and RLS controls correctly implemented in source and reproduced in an isolated database?
4. Do the browser, unit, integration and migration tests reproduce on the exact reviewed commit?
5. Are educational, accessibility, privacy and child-safeguarding claims appropriately limited and supported?
6. Does the actual deployed application match the reviewed source? This remains a separate deployment-verification task.

The auditor must be free to report unsupported, partly supported, contradicted, not reproducible, not tested or out-of-scope findings.

## 3. Evidence classifications

Use these labels consistently:
- **SOURCE-OBSERVED:** directly inspected at a pinned commit.
- **CI-PASSED:** an automated workflow passed on the stated commit; this is limited to that workflow's tests.
- **CI-FAILED:** an automated workflow failed; preserve the failure and root-cause evidence.
- **SIMULATED / SYNTHETIC:** generated fixtures or ephemeral test data, not real learner observations.
- **LIVE-OBSERVED:** directly verified against the named live environment at a recorded time.
- **INDEPENDENTLY-REPRODUCED:** reproduced by an independent reviewer using a separately controlled method/environment.
- **UNVERIFIED / BLOCKED:** evidence is missing, access is unavailable or the test has not been performed.

A passing CI workflow is not a scientific certification, privacy approval, security certification, safeguarding approval or production release authorization.

## 4. Current source and test snapshot

At the evidence cut, PR #71 is open and draft. Its reviewed head is `f1cd3e236598e105f2ebbcaa4df9b592ee05ddc8`.

Latest pull-request workflow snapshot observed for that exact head:
- Study Buddy browser POC tests: **passed** (run 302).
- Study Buddy PostgreSQL 17 migration and RLS tests: **passed** (run 35; ephemeral CI database only).
- CommonGround education MVP preview: **passed** (run 276).
- CommonGround integrated MVP checks: **failed** (run 379). The failure is in deterministic Edge bundle verification: `CommonGround Edge bundle is stale; run scripts/generate_commonground_bundle.py`. Unit/contract tests in that job passed; later steps were skipped.

This is a current failure, not a green overall CI result. The bundle must be regenerated from canonical sources, reviewed, committed on a controlled branch, and all workflows rerun before the exact head can be described as passing.

## 5. Implementation boundaries already stated by the POC

The current application describes itself as a runnable browser POC, not a production child-facing service or a live AI tutor. The mathematics solver is restricted to documented one-variable linear equation forms. It is not a general computer algebra system or natural-language tutor.

Published knowledge search uses an RLS-filtered published projection. A projection pointer or projection digest is not proof that the canonical Knowledge Snowflake blob was fetched or independently verified.

Learner progress is optional and requires explicit in-session approval and an authenticated active participant profile with current consent. The source migration for `cg_study_buddy_sessions` has not been applied to the connected Supabase project. The PostgreSQL CI workflow uses an ephemeral database and is not a live Supabase acceptance test.

No mentor or guardian access is enabled. Do not infer mentor safeguarding, review, escalation or supervision capabilities that are not implemented and tested.

## 6. Audit method and required controls

### A. Pin the evidence
Record repository, branch, exact commit SHA, source-file hashes, workflow run IDs, dependency versions, runtime versions and test commands. Never report results against a moving branch name alone.

### B. Independent software verification
The auditor should clone or obtain a read-only snapshot, independently run the documented tests, inspect the solver grammar and negative cases, and verify the generated Edge bundle. Record all commands, exit codes, logs and deviations.

### C. Data protection and RLS
Inspect the migration and policies. Re-run the database suite in an isolated non-production environment. Test unauthenticated access, owner isolation, educator/admin denial, role/status/consent revocation, stale consent version, malformed records, restricted grants and account deletion. Do not use production as a test environment.

### D. Provenance
Trace displayed source references to published projection rows and confirm that missing or invalid provenance is rejected. Keep projection integrity distinct from canonical archive integrity.

### E. Education and safeguarding
Obtain independent educational review, accessibility review, privacy assessment and child-safeguarding review before any real-student pilot. Review consent wording, age-appropriate explanations, error handling, retention/deletion, complaint pathways and human support arrangements. These reviews are not replaced by CI.

### F. Deployment correspondence
Compare the exact proposed release commit and generated bundle with the deployed function and asset map. Until this is independently checked, do not state that the integrated Study Buddy POC is live or production-ready.

## 7. Release gates

The POC must remain **NOT APPROVED FOR REAL-STUDENT OR PRODUCTION USE** until all applicable gates are independently evidenced:
- exact-head CI is green, including deterministic bundle verification;
- isolated Supabase integration and authenticated browser acceptance pass;
- privacy, accessibility and child-safeguarding reviews are complete;
- source/projection provenance and retention/deletion behaviour are documented;
- deployment source/bundle correspondence is verified;
- owner gives separate explicit approval for migration, merge and deployment.

## 8. Auditor access model

This public repository can be used for the public source review. Any confidential DingoOS background IP, private architecture, unreleased equations or restricted evidence must be supplied separately by the owner through a controlled environment. The auditor may request a minimum necessary artifact against a specific claim. The owner may approve, narrow, substitute or decline the request; a declined request must be recorded as an audit limitation, never as a pass.

No access to production credentials, private keys, real learner data, unrelated DingoOS projects or the private BIF archive is included in this POC audit scope.

## 9. Audit output

For each claim, report:
- exact claim and scope;
- source commit and artifacts inspected;
- method, environment, commands and raw test evidence;
- result and uncertainty;
- counterexamples, failures and unresolved issues;
- independent reproduction status;
- limitations caused by withheld or unavailable evidence;
- disposition: supported within scope / partially supported / not supported / contradicted / not reproducible / not tested — insufficient access / out of scope.

Keep software correctness, educational effectiveness, privacy/security, safeguarding, deployment status and DingoOS scientific validity as separate conclusions.

## 10. Change control

This document is a derived audit-readiness specification for owner review. It does not change application behaviour, database schema, access permissions, production configuration or DingoOS canonical source. Any future remediation must be separately reviewed, tested and authorized.
