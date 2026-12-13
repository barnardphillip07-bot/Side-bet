# DingoOS assurance persistence: Supabase outbox → Knowledge Snowflake

**Record:** DINGOOS-ASSURANCE-PERSISTENCE-001  
**Status:** IMPLEMENTED IN REPOSITORY / SYNTHETIC E2E ROUND TRIP PASS / PERSISTENT CANONICAL RUNTIME NOT VERIFIED / WORKER NOT DEPLOYED

## Existing live implementation recovered

The live Supabase project `study-buddy-acceptance` (Australia Southeast) already contained the private `cg_assurance_runs` table and four applied migrations:

- `20261212042406_dingoos_assurance_run_outbox_001`
- `20261212042450_dingoos_assurance_run_outbox_function_fix_001`
- `20261212042915_dingoos_assurance_outbox_lease_recovery_001`
- `20261212043641_dingoos_assurance_schema_mapping_status_001`

The SQL statements were recovered from the live `supabase_migrations.schema_migrations` records into this repository. These are recovery copies of migrations already applied to the inspected project; do not blindly reapply them or alter the live schema.

The table is in the private schema, RLS is enabled and forced, direct table grants are revoked, and the user-facing read/write path is through scoped RPCs. Authenticated users stage and list their own runs; the claim/complete/fail RPCs are service-role operations. Direct authenticated table access was denied, as intended.

The outbox contract keeps every staged report `UNVERIFIED`, sets `release_approval=false`, limits retries, leases worker claims, and clears report text only after a canonical pointer is recorded. It is a delivery queue, not a second knowledge store.

## Live UI recovery

The deployed `commonground-app` Edge Function was version 6 at inspection. Its served application already called:

- `cg_assurance_record_run` to stage an operator-supplied report;
- `cg_assurance_list_my_runs` to retrieve the caller's recent runs.

The deployed page's static evidence-boundary text was stale: it claimed the panel did not persist to Supabase. The repository's recovered page and Edge Function source now describe the actual outbox behaviour and the separate trusted-worker/canonical-write gate. No Edge Function deployment was performed; the live page remains unchanged until a separately approved deployment.

## Worker implementation

- `services/assurance/snowflake_assurance_writer.py` validates the exact report digest, authenticated actor binding, complete criterion set, criterion-linked source-reference counts, metric/status consistency, aggregate evaluation status, and the non-promotable fields.
- It writes the exact UTF-8 report bytes under deterministic object ID `ASR-<run UUID>`, kind `DINGOOS_ASSURANCE_RUN`, classification `PROPOSED`, with provenance identifying Supabase as the source and Knowledge Snowflake as canonical authority.
- It requires an owner-configured store `policy_enforcer`, checks the write decision, then verifies exact-version metadata and byte-for-byte read-back.
- `services/assurance/snowflake_assurance_outbox_worker.py` uses the existing claim/complete/fail RPC contract. The already-open canonical Knowledge Snowflake store instance is injected; no second SQLite store, ledger or replacement root is created.
- The worker uses only the service-role RPC boundary. Browser code never receives service credentials.
- Retries are idempotent. A mismatched object at the deterministic ID blocks rather than creating a new version.
- External source references are retained as declared references only. The worker does not fetch them or promote their evidence status.

## Verification evidence

1. GitHub Actions integrated CommonGround run `48933222927` passed on the then-current implementation head. It ran the CommonGround unit/syntax checks, 34 Encyclopaedia tests, 13 existing CommonGround writer tests, 14 assurance persistence tests, 23 governance tests, and the remaining integration guards.
2. A live Supabase transaction probe successfully called `cg_assurance_record_run` under an authenticated synthetic educator context. It returned a `pending` run with evaluation `BLOCKED`, evidence `UNVERIFIED`, and `release_approval=false`. The transaction was rolled back; the post-rollback outbox row count was zero.
3. Earlier failed RPC/migration probes are visible in database logs. The function-fix and lease-recovery migrations were subsequently applied; the later transactional probe succeeded. These historical failures are retained as audit context, not erased.
4. The inspected Knowledge Snowflake v0.11.0 interface supports immutable versioned `put`, exact `metadata`, verified `get`, dependency records and a policy callback. Its original archive hash remains `6672810b3874d1822a213ee838954566197808241212078473e79a1645bb4c58`. The earlier audit also identified 21 orphan blobs; they remain preserved and unresolved.

5. **Synthetic end-to-end persistence round trip (2026-12-12).** The authenticated staging RPC, service-role claim RPC, writer/read-back against a temporary extraction of the recovered v0.11.0 archive, and service-role completion RPC all succeeded for run `4540bfc9-ce0e-4d44-bd41-edc724af2346`. The accepted object was `ASR-4540bfc9-ce0e-4d44-bd41-edc724af2346@1`, version 1, with SHA-256 `c4b65bd37016711f05c6b594460223812d09766ef094415717ef99bdd02af6a1`. A fresh read-only inspection of the acceptance project confirms one retained synthetic outbox receipt in `canonical_written_proposed`, matching pointer/version/hash, cleared report text and cleared lease. The evaluation remains `BLOCKED`, evidence `UNVERIFIED`, and release approval false. The Snowflake operation was performed only on the temporary archive extraction; the original archive remained byte-identical and its 21 pre-existing object-version rows were unchanged. See `DINGOOS-ASSURANCE-E2E-TEST-001.md` for the full record.

## Current gate

**Implemented:** Supabase outbox schema, UI RPC staging/listing, exact-byte writer, service-role RPC adapter, lease worker, fail-closed policy check, idempotent receipt/read-back logic, regression suite, recovered migration source and CI integration.

**Not demonstrated / not deployed:** a production worker invocation, the approved active Knowledge Snowflake instance and policy callback wired into that worker, a persistent canonical assurance object and matching receipt against that runtime, scheduler/operational monitoring, or independent C5PO/human acceptance. The synthetic Supabase completion receipt exists, but it acknowledges an object written in a temporary archive extraction, not the owner-designated persistent runtime.

Do not describe the integration as operational or the report as verified until an actual worker run writes the canonical object, reads back the exact version, and completes the outbox lease with the matching receipt.
