# Study Buddy POC MVP — Release Gates

**Scope:** CommonGround-integrated Study Buddy POC in PR #71. This checklist distinguishes repository tests from live integration and production release.

## Current implementation

- Authenticated CommonGround session and active learner-profile verification.
- Learner progress writes restricted to the `participant` role, with recorded consent version, exact RLS binding to the profile's current consent version, and explicit in-session approval. A consent-version change hides records written under an older version pending the governed retention/deletion decision.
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
| SQL migration source contract | Passed on functional head `7e70857` | Regression test verifies participant-only SELECT/INSERT, active consent gate, grants and account-erasure cascade |
| PostgreSQL 17 migration and RLS integration | Passed on head `2d27a23`, workflow #1 | Ephemeral CI database applied the migration and tested owner isolation, role/status/consent revocation, educator denial, malformed-data rejection, no direct UPDATE/DELETE and account-erasure cascade; no Supabase project was changed |
| Authenticated learner browser save | Not yet verified | Requires a non-production Supabase database and real invited learner session |
| Privacy and student safeguarding review | Outstanding | Required before enabling persistent learner records for real students |
| Production migration, merge and deployment | Not authorized / not performed | Separate explicit release approval required |

## Non-production integration acceptance

1. Confirm the new table is exposed through the project's Data API settings; explicit SQL grants alone do not prove API exposure. Repeat the migration and RLS acceptance against an approved isolated non-production Supabase project. The PostgreSQL 17 ephemeral CI test has passed, but it does not verify Supabase Auth, PostgREST or project API exposure. The connected project currently has no separate development branch; do not use production as a test substitute.
2. The PostgreSQL 17 CI test already verifies migration application and rejection of extra learner fields; extend the isolated Supabase acceptance to cover malformed arrays, invalid counts, invalid question order, invalid resolution states and unsupported lesson/level values.
3. Verify unauthenticated users cannot read or insert.
4. Verify a learner can insert and read only their own rows after the current consent gate is satisfied.
5. Verify educator/admin roles cannot insert learner progress.
6. Verify learner A cannot read learner B's rows; verify educator/admin and inactive or consent-withdrawn profiles cannot read or insert; verify direct UPDATE and DELETE are denied.
7. In a real browser, sign in as an invited learner, search published knowledge, complete a lesson, explicitly approve one save, confirm the saved record, and confirm a second save in the same session is prevented.
8. Verify sign-out, missing profile, inactive profile, missing consent, RPC errors and database errors fail closed without false success messages.
9. Account-deletion cascade is verified in PostgreSQL 17 CI. Define retention and consent-withdrawal deletion handling, then complete privacy, accessibility and child-safeguarding review before production use.

## Release rule

Passing repository CI is not proof of live Supabase integration or production readiness. Do not apply this migration to production, merge PR #71, deploy an Edge Function, or alter live data without separate explicit approval.


## Connected Supabase project snapshot — read-only, 2026-12-05

- Connected project `commonground-app-poc` is `ACTIVE_HEALTHY`, region `ap-southeast-2`, PostgreSQL `17.12`.
- The active `commonground-app` Edge Function is version 3 with deployed bundle SHA-256 `c9cea285604e5027044aca48af6a8f803de7b5e6ebcd1c33c8b685409395fbe2`.
- Its deployed asset map contains only `/`, `/index.html`, `/app.js`, `/supabase-client.js` and `/privacy-notice.html`; it does **not** contain the Study Buddy or Encyclopaedia routes from the integrated MVP branch.
- The connected database does not contain `public.cg_study_buddy_sessions`; the latest applied migration is `20261203051932`. The Study Buddy migration remains source-only.
- Supabase branch inventory contains only the default `main` branch; there is no isolated development branch for the authenticated browser acceptance.
- Security, performance and health issue checks returned no findings at warning severity. This is not a substitute for the project-specific privacy, security and safeguarding review.

**Disposition:** the integrated Study Buddy source candidate is ahead of the currently active connected-project deployment. Do not describe the deployed application as the integrated Study Buddy MVP.


## Acceptance specification

The frozen-scope draft for the first deterministic mathematics vertical slice is `MVP-ACCEPTANCE-SPEC.md`. It defines the supported equation grammar, benchmark construction, source-integrity requirements, measurable thresholds, safeguarding boundaries and release gates. The 100-case benchmark and the new solver workflow are not yet implemented or accepted.
