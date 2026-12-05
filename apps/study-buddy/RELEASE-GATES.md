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
| Study Buddy unit and browser tests | Passed on functional head `7e70857` | Browser POC workflow #266 completed successfully; deterministic lesson and Chromium browser end-to-end tests passed |
| CommonGround unit and contract tests | Passed on functional head `7e70857` | Integrated MVP checks workflow #343 completed successfully |
| Deterministic Edge bundle | Passed on functional head `7e70857` | Integrated checks #343 verified the regenerated 17-route bundle byte-for-byte against canonical sources |
| Live search RPC presence | Verified | Read-only query confirms existing RPC is present |
| Progress table presence | Not present | Read-only query confirms migration is unapplied |
| SQL migration source contract | Passed on functional head `7e70857` | Regression test verifies participant-only SELECT/INSERT, active consent gate, grants and account-erasure cascade; this is static source verification, not runtime SQL execution |
| Authenticated learner browser save | Not yet verified | Requires a non-production Supabase database and real invited learner session |
| Privacy and student safeguarding review | Outstanding | Required before enabling persistent learner records for real students |
| Production migration, merge and deployment | Not authorized / not performed | Separate explicit release approval required |

## Non-production integration acceptance

1. Confirm the new table is exposed through the project's Data API settings; explicit SQL grants alone do not prove API exposure. Apply the migration to an isolated non-production database only. The connected project currently has no separate development branch; do not use production as a test substitute.
2. Verify table constraints reject malformed arrays, extra JSON keys, invalid counts, invalid question order, invalid resolution states and unsupported lesson/level values.
3. Verify unauthenticated users cannot read or insert.
4. Verify a learner can insert and read only their own rows after the current consent gate is satisfied.
5. Verify educator/admin roles cannot insert learner progress.
6. Verify learner A cannot read learner B's rows; verify educator/admin and inactive or consent-withdrawn profiles cannot read or insert; verify direct UPDATE and DELETE are denied.
7. In a real browser, sign in as an invited learner, search published knowledge, complete a lesson, explicitly approve one save, confirm the saved record, and confirm a second save in the same session is prevented.
8. Verify sign-out, missing profile, inactive profile, missing consent, RPC errors and database errors fail closed without false success messages.
9. Verify account deletion cascades to erase linked progress; define retention and consent-withdrawal handling, then complete privacy, accessibility and child-safeguarding review before production use.

## Release rule

Passing repository CI is not proof of live Supabase integration or production readiness. Do not apply this migration to production, merge PR #71, deploy an Edge Function, or alter live data without separate explicit approval.
