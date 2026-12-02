# CommonGround → Knowledge Snowflake read-only handoff

**Record:** COMMONGROUND-SNOWFLAKE-HANDOFF-001 Rev 0.1  
**Status:** VERSION-PINNED TRANSPORT ENVELOPE IMPLEMENTED; LIVE SERVICE TRANSPORT NOT DEPLOYED  
**Authority:** CommonGround owns authenticated contribution capture and governance. The Knowledge Snowflake remains the canonical immutable object/version store. This handoff does not write to it.

## 1. Source record contract

The backend must load the contribution and the exact current version from the existing CommonGround records:

- `cg_emergent_contributions`: `contribution_id`, `creator_id`, `status`, `current_version`.
- `cg_emergent_versions`: exact matching `contribution_id` + `version_number`, `contributor_id`, `content`, `content_sha256`, `c4po_brief_json`, `c4po_brief_sha256`.

The actor profile must be loaded from `cg_profiles` using the authenticated JWT subject. The new `SupabaseRestReadRepository` performs GET-only Data API reads with the user's access token and publishable key; it never uses a service-role credential. Do not trust actor IDs, roles, profile status, contribution version, or digests supplied by the browser.

## 2. Handoff validation

`make_versioned_contribution_envelope()` validates:

1. An active CommonGround profile and an allowed role.
2. Actor ownership of the exact version, or educator/admin authority.
3. Contribution version equals the contribution's current version.
4. SHA-256 of the exact UTF-8 contribution content matches `content_sha256`.
5. SHA-256 of the exact UTF-8 C4PO brief snapshot matches `c4po_brief_sha256`.
6. The C4PO snapshot is valid JSON object data.
7. Archived contributions are rejected.

The resulting envelope pins contribution ID, contributor ID, version number, source content, source content digest, exact C4PO brief JSON and digest, provenance classification, handoff state and an envelope SHA-256.

## 3. Authority and side-effect boundary

The function returns an in-memory `ContributionEnvelope`. It does not:

- authenticate a JWT or replace backend authorization;
- query Supabase or create a second contribution ledger;
- queue or persist a local handoff;
- call Snowflake `put()`, `update()`, `delete()`, or repair APIs;
- create a canonical object/version or mark anything verified/published.

The existing `ReadOnlySnowflakeBridge` remains read-only. Reads may append the Snowflake store's ordinary access audit event, as already disclosed in G1. The source contribution and C4PO snapshot remain in CommonGround until a separately governed, authenticated Snowflake writer is designed, reviewed and approved.

## 4. Integration sequence

1. Authenticated CommonGround backend reads the current version and active profile.
2. The `CommonGroundSnowflakeHandoff` adapter reads the exact current version and profile through `SupabaseRestReadRepository`, using the authenticated user's JWT and RLS.
3. It passes those database-derived values to `make_versioned_contribution_envelope()`.
4. The envelope is passed to `ReadOnlySnowflakeBridge.validate_contribution_handoff()` for validation/preview only.
5. Bridge returns a validation result and exact source pointers; no canonical write or Snowflake store audit event occurs.
6. A future writer must independently revalidate identity, hashes, version pin, C5PO evidence and human approval before creating an immutable Snowflake object/version. That writer is not part of this change.

## 5. Test contract

Regression tests cover valid exact-version handoff, source byte preservation, envelope digest, stale-version rejection, content tampering, C4PO brief tampering, non-owner participant rejection, inactive profiles and archived contributions.

## 6. Release gate

This change implements the transport envelope and its local contract tests. It does not claim an authenticated production route, a running bridge service, successful end-to-end Supabase-to-Snowflake transport, or canonical Snowflake ingestion. Those remain explicit deployment/integration gates.
