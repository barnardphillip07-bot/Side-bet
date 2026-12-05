# Study Buddy POC MVP — Release Gates

**Scope:** CommonGround-integrated Study Buddy POC in PR #71. This checklist distinguishes repository tests from live integration and production release.

## Current implementation

- Authenticated CommonGround session and active learner-profile verification.
- Learner progress writes restricted to the `participant` role, with recorded consent version and explicit in-session approval.
- Progress is append-only, owner-scoped by `auth.uid()`, and contains only a bounded two-question outcome summary.
- One successful save per completed browser session; local JSON export remains available.
- Published knowledge discovery uses the existing `cg_encyclopaedia_search_snowflake` RPC and rejects rows without required provenance.
- Canonical Knowledge Snowflake blobs are not fetched or mutated by this POC.
- Teaching content is authored and deterministic. It is not a live AI tutor, mastery assessor, or human-mentor handoff.

## Verification status (2026-12-05)

| Gate | Status | Evidence / boundary |
|---|---|---|
| Study Buddy unit and browser tests | Pending on latest source head | GitHub Actions must pass after the final source and bundle commits |
| CommonGround unit and contract tests | Passed on preceding head; latest run required | Latest prior run failed only at deterministic Edge bundle freshness; bundle has since been regenerated |
| Deterministic Edge bundle | Regenerated from canonical source files | `scripts/generate_commonground_bundle.py --check` must pass in CI |
| Live search RPC presence | Verified | Read-only query confirms existing RPC is present |
| Progress table presence | Not present | Read-only query confirms migration is unapplied |
| SQL constraints and RLS integration | Blocked pending isolated database | Do not test by changing production |
| Authenticated learner browser save | Not yet verified | Requires a non-production Supabase database and real invited learner session |
| Privacy and student safeguarding review | Outstanding | Required before enabling persistent learner records for real students |
| Production migration, merge and deployment | Not authorized / not performed | Separate explicit release approval required |

## Non-production integration acceptance

1. Apply the migration to an isolated non-production database only.
2. Verify table constraints reject malformed arrays, extra JSON keys, invalid counts, invalid question order, invalid resolution states and unsupported lesson/level values.
3. Verify unauthenticated users cannot read or insert.
4. Verify a learner can insert and read only their own rows after the current consent gate is satisfied.
5. Verify educator/admin roles cannot insert learner progress.
6. Verify learner A cannot read learner B's rows; verify UPDATE and DELETE are denied.
7. In a real browser, sign in as an invited learner, search published knowledge, complete a lesson, explicitly approve one save, confirm the saved record, and confirm a second save in the same session is prevented.
8. Verify sign-out, missing profile, inactive profile, missing consent, RPC errors and database errors fail closed without false success messages.
9. Complete privacy, retention, consent-withdrawal, accessibility and child-safeguarding review before production use.

## Release rule

Passing repository CI is not proof of live Supabase integration or production readiness. Do not apply this migration to production, merge PR #71, deploy an Edge Function, or alter live data without separate explicit approval.
