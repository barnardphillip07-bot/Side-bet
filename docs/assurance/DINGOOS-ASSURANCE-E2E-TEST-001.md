# DINGOOS-ASSURANCE-E2E-TEST-001 — synthetic persistence round trip

**Date:** 2026-12-12  
**Classification:** synthetic integration test evidence; not production qualification  
**Supabase project:** `study-buddy-acceptance` (`kvonywoqyaylqsfpscfj`)  
**Supabase run:** `4540bfc9-ce0e-4d44-bd41-edc724af2346`

## Result

The synthetic report completed the Supabase outbox → Knowledge Snowflake v0.11.0 API → Supabase completion protocol.

- Authenticated staging RPC: `cg_assurance_record_run` returned `pending`.
- Service-role claim RPC: `cg_assurance_claim_next` returned the exact staged report and lease.
- Knowledge Snowflake object: `ASR-4540bfc9-ce0e-4d44-bd41-edc724af2346@1`.
- Kind/classification: `DINGOOS_ASSURANCE_RUN / PROPOSED`.
- Exact report SHA-256: `c4b65bd37016711f05c6b594460223812d09766ef094415717ef99bdd02af6a1`.
- Exact metadata digest and byte-for-byte `get()` read-back matched.
- Service-role completion RPC `cg_assurance_complete` accepted the exact run ID, lease token, object ID, version and report digest.
- Final Supabase row: `canonical_written_proposed`; canonical pointer/version/hash match; report text cleared; lease cleared; attempt count 1.
- Evaluation remains `BLOCKED`; evidence remains `UNVERIFIED`; release approval remains false.

## Archive and store isolation

The original v0.11.0 ZIP was materialised read-only and independently re-hashed before and after the test:

`6672810b3874d1822a213ee838954566197808241212078473e79a1645bb4c58`

The store test used a temporary extraction of the archive's embedded object-store snapshot, with the repository's resource-safe SQLite runtime behaviour and a narrowly scoped synthetic policy callback. The extracted copy moved from 21 to 22 object-version rows; all 21 pre-existing object-version identities and plaintext hashes remained unchanged. The original ZIP remained byte-identical. No orphan blobs were adopted, rewritten or deleted.

## Runtime binding change

`build_assurance_worker_with_existing_store(...)` now binds the Supabase RPC adapter to a caller-supplied, already-open Knowledge Snowflake store. It refuses a missing object-store interface or absent policy callback and never creates or opens a new store root. Regression tests cover both acceptance and fail-closed rejection.

## CI

GitHub Actions integrated CommonGround run [48939369102](https://github.com/barnardphillip07-bot/Side-bet/actions/runs/48939369102) passed on commit `1053db1595881fc1640cccf947a309e736386a3f`.

- Encyclopaedia: 34 passed.
- Existing CommonGround writer: 13 passed.
- Assurance persistence: 16 passed, including injected-runtime factory tests.
- Governance: 23 passed.
- Integrated CommonGround checks and JavaScript checks: passed.

## Qualification boundary

**This is a successful synthetic protocol round trip, not yet a production canonical-runtime write.** The Knowledge Snowflake write was made against a temporary working extraction of the recovered v0.11.0 archive, not a persistent, owner-designated live Knowledge Snowflake root. The Supabase RPCs were genuinely executed against the connected acceptance project, including the service-role claim and completion paths. The worker is not deployed or scheduled, and no production service credential or owner-approved production policy callback is configured.

Therefore, do not use this test to claim production operation, learner-data readiness, independent verification, or release approval. The remaining operational integration is to inject the approved persistent runtime instance and policy callback into the worker service, then repeat this exact round trip against that designated runtime.
