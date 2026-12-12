# DingoOS Assurance → Knowledge Snowflake persistence contract

**Record:** DINGOOS-ASSURANCE-SNOWFLAKE-PERSISTENCE-001 Rev 0.1  
**Status:** Supabase staging path implemented; canonical worker integration blocked pending an owner-authorised existing-store binding.  
**Authority:** Existing Knowledge Snowflake KnowledgeObjectStore only. Supabase is not a second knowledge store.

## 1. Authority boundary

- Supabase private.cg_assurance_runs is a restricted, temporary delivery outbox.
- The full report is held only while pending/retrying/blocked.
- After the worker verifies an exact Knowledge Snowflake read-back and receipt, Supabase clears report_text and retains only the canonical object ID, version and content SHA-256.
- Proposed object-kind label (not adopted): DINGOOS_ASSURANCE_RUN.
- Canonical EvidenceObject/EvidenceRecord mapping: UNRETRIEVED.
- Canonical classification for any eventual object: PROPOSED.
- Canonical object ID: ASR-<Supabase run UUID>.
- ORIGINAL, ESTABLISHED, VERIFIED, publication and release approval are never assigned by this path.
- The existing Knowledge Snowflake SQLite schema is not changed. No second SQLite database, JSONL ledger or shadow knowledge store is created.

## 2. Evidence semantics

The report records:
- protocol and evaluator version;
- authenticated Supabase actor ID and active educator/admin role;
- all 12 fixed criteria and the supplied metrics;
- criterion-linked declared evidence references, each with a source reference, artifact SHA-256, evidence class and capture time;
- exact report SHA-256;
- explicit evidence_origin=OPERATOR_SUPPLIED;
- explicit source_refs_status=DECLARED_NOT_AUTHENTICATED;
- evidence_status=UNVERIFIED;
- release_approval=false;
- independent_verification=NOT_RUN.

A reported 100% metric without a criterion-linked reference is BLOCKED. The human release-approval criterion is always BLOCKED by the metric evaluator; it requires a separate owner decision.

## 3. Supabase controls

- Private schema table, RLS enabled and forced, no direct table grants or policies.
- Authenticated active educators/administrators can create a run and list only their own receipts.
- Service-role-only claim/complete/fail RPCs.
- Public RPC wrappers are SECURITY INVOKER; implementation functions live in private with fixed empty search paths.
- Claims use row locks, SKIP LOCKED, random lease tokens, expiry and bounded retry/backoff.
- Completion requires the exact ASR-<run UUID> ID, positive version and a canonical content hash identical to the staged report hash.
- Completion clears the staging payload. Supabase retains only a pointer and digest.
- Failure records a bounded error code, never raw source content or credentials.

## 4. Worker controls

The worker:
1. claims one outbox row;
2. validates exact report bytes and SHA-256;
3. refuses evidence promotion or release approval;
4. requires an injected, already-open Knowledge Snowflake store instance;
5. requires the configured database path to exist before factory invocation and verifies the returned store is bound to that exact path;
6. pins object_store.py and models.py to recovered v0.11.0 source hashes;
7. requires a trusted policy-enforcer callback and explicitly authorises metadata, write and read-back operations;
8. verifies the Snowflake audit chain and dependency graph before writing;
9. writes through the existing public KnowledgeObjectStore.put() API;
10. reads the exact object/version back and checks content hash, metadata, provenance and non-protected PROPOSED classification;
11. acknowledges the exact receipt to Supabase.

Stable object IDs and read-back make retry after a lost acknowledgement idempotent. A conflicting object under the same ID is blocked rather than versioned.

## 5. Source identity and limitations

Recovered Knowledge Snowflake v0.11.0 archive SHA-256:
6672810b3874d1822a213ee838954566197808241212078473e79a1645bb4c58

Pinned src/dingoos_ai_math/object_store.py SHA-256:
ca3bb07ff1cda9ca0e96b065e1e8b6b1935e7d5c630a4355c965da2d8d6922d8

Pinned src/dingoos_ai_math/models.py SHA-256:
ce0a9df7952fa55681633f1f3480684de1e8be9d21856f82bf885f375aa3a157

The recovered archive is a verified local prototype snapshot, not authenticated canonical DingoOS A0 and not proof of a live user store. It must not be silently used as the canonical write target. Existing provenance reconciliation says EvidenceObject/EvidenceRecord schemas and canonical mapping remain UNRETRIEVED; the DINGOOS_ASSURANCE_RUN kind is therefore a proposed metadata label, not an adopted schema. No owner-authorised store factory/policy adapter or approved kind mapping is currently connected. Therefore the worker is not deployed or run, and no canonical assurance object has yet been written.

## 6. Acceptance evidence

- Supabase migration applied to the Study Buddy Acceptance project.
- Authenticated educator RPC and list flow exercised inside a transaction and rolled back.
- Service-role claim/complete state transition exercised with a synthetic receipt inside a transaction and rolled back.
- Persisted assurance run count remains zero after rollback.
- Live commonground-app Edge Function updated to v6; static UI calls the authenticated RPC and distinguishes Supabase staging from canonical write.
- A separate working copy of the recovered v0.11.0 store accepted one PROPOSED assurance object through the existing public object-store API; exact read-back matched, audit chain passed (80 events), dependency integrity passed, object count moved 21→22, and the original archive SHA-256 remained unchanged.
- This local working-copy write is interface compatibility evidence only. It is not a write to the canonical live store.
