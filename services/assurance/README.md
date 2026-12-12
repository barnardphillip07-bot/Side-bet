# Assurance outbox → Knowledge Snowflake worker

Supabase is a temporary delivery outbox. The existing Knowledge Snowflake v0.11.0 object store remains the canonical persistence authority.

## Execution contract

1. The authenticated CommonGround UI stages an exact report through the existing `cg_assurance_record_run` RPC.
2. A trusted worker uses the service-role-only `cg_assurance_claim_next` RPC to claim a lease.
3. The worker validates the exact report bytes, SHA-256, actor binding, all 12 criterion IDs, criterion-linked reference counts, metric-to-criterion status consistency, overall status, and the non-promotable evidence/release fields.
4. It writes those exact bytes once to the already-open Knowledge Snowflake store as `DINGOOS_ASSURANCE_RUN`, classification `PROPOSED`, object ID `ASR-<run UUID>`.
5. It reads back the exact object/version and compares both metadata digest and bytes.
6. Only after successful read-back does it call `cg_assurance_complete` with the exact object ID, version and report hash. The Supabase completion RPC then clears the temporary report text and records a proposed canonical pointer.

## Non-negotiable boundaries

- Inject the existing, already-open `ClosingKnowledgeObjectStore` / `KnowledgeObjectStore` instance. Do not create a new SQLite database, alternate ledger, temporary production store, or new Snowflake root.
- The injected store must be the existing, already-open KnowledgeObjectStore/ClosingKnowledgeObjectStore instance with an owner-configured `policy_enforcer` (the recovered v0.11 API accepts this callback at construction). The worker does not open a new store root. Missing or denying policy blocks the write.
- Keep the recovered v0.11.0 source archive immutable. The live canonical store instance and its authorised persistence location must be supplied by the existing Knowledge Snowflake runtime.
- The worker uses a server-side Supabase client with the service-role credential. Never expose that credential to browser code or the learner-facing Edge Function.
- Operator-supplied URLs are not fetched. Source references remain `DECLARED_NOT_AUTHENTICATED`; evidence remains `UNVERIFIED`; release approval remains false; classification remains `PROPOSED`.
- The deterministic object ID and byte-for-byte read-back make retries idempotent. A mismatched object at that ID blocks; it does not create a new version.
- Do not delete, adopt or rewrite the 21 previously identified orphan blobs. Their status remains an independent preservation/reconciliation item.

## Status

The writer, RPC adapter, worker and regression tests are in this PR. The live Supabase outbox schema and migrations have been recovered into version control. A transactional RPC probe succeeded and was rolled back; no live assurance record remains. The worker has not been deployed or scheduled, and no canonical assurance object has yet been written. Production operation still requires the existing canonical store instance, its approved policy callback, protected worker credentials, a real invocation and a verified canonical receipt.
