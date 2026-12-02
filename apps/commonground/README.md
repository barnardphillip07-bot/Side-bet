# DingoOS CommonGround — Education POC / MVP

## Purpose and deployment decision

- Community: education
- Priority: knowledge
- Participation: invitation
- Product focus: spontaneous knowledge capture, bilateral knowledge exchange, collaborative development, source/provenance preservation and governed publication.

This is an authenticated Supabase-backed proof of concept. It is not yet a publicly released or production-qualified education service.

## Run a local preview

From the repository root:

```bash
python3 -m http.server 8000
```

Open `http://localhost:8000/commonground/` if serving the `apps` directory, or `http://localhost:8000/apps/commonground/` if serving the repository root.

The browser client is configured in `supabase-client.js` with the Supabase project URL and publishable key. A publishable key is not an authorization boundary; database RLS, RPC checks and authenticated profiles are the security boundary. Never put a service-role key or C4PO service secret in browser code.

## Implemented workflows

1. Supabase Auth sign-in and active-profile access gate.
2. Invitation redemption and administrator invitation workflow through the authenticated TAAP gateway.
3. Offers and requests, exact-topic matching, owner withdrawal and bilateral exchange confirmation.
4. Contributor learning notes and educator/admin moderation.
5. Emergent-development capture: idea, question, discovery, experiment or design; immutable version history and content SHA-256.
6. Exact C4PO design-brief snapshot: browser serialises the handoff, calculates SHA-256, and the authenticated database RPC independently verifies the digest before persisting both exact JSON bytes and digest with the original contribution version.
7. C5PO verification evidence is recorded against the exact current contribution version and exact content digest. A current active C5PO verifier must be independent of the contributor.
8. Human approval is a separate educator/admin action and is blocked unless the current version has passing evidence from a currently active C5PO verifier.
9. C4PO handoff export is a structured design brief. It is not a live C4PO runtime call, autonomous agent or canonical Knowledge Snowflake write.

## Knowledge and governance boundaries

- Original human content is preserved as `human_contribution`; later versions do not overwrite earlier versions.
- C4PO design-brief provenance is separate from content provenance.
- AI-generated proposals must remain explicitly labelled and may not overwrite or claim original DingoOS principles.
- C5PO evidence is verification, not approval or publication.
- Human approval does not by itself mean an entry has been written to canonical Knowledge Snowflake.
- The Encyclopaedia read bridge and Knowledge Snowflake canonical write integration are separate release gates. No second ledger is introduced.
- Protected BIF material and unverified orphan blobs are not automatically ingested.

## Current release blockers

- The privacy notice at `privacy-notice.html` is a draft and is not approved for live participation.
- No invited learner cohort or end-to-end user acceptance trial has been evidenced.
- Admin bootstrap, MFA AAL2, invitation email delivery and operational owner assignment must be verified.
- Safeguarding incident reporting/appeals UX, retention/deletion, backup restore, accessibility and independent security review remain release gates.
- C5PO role assignment and verifier independence require an authorised operator and real test accounts.
- The CommonGround-to-Snowflake authenticated staging adapter, deterministic Encyclopaedia search/projection and production C4PO/C5PO runtime integration remain incomplete.
- GitHub Pages deployment has been configured as a preview workflow but no successful deployment URL has yet been verified.

## Tests and evidence

Run local CommonGround tests:

```bash
cd apps/commonground
npm test
node --check app.js
node --check supabase-client.js
```

Tests currently cover deterministic matching and handoff contracts. They do not establish security, safeguarding, correctness of educational outcomes or production readiness. Supabase migrations have been applied to the connected project and checked for expected schema/RPC presence; a real multi-role end-to-end cohort test remains outstanding.

## Data handling

Do not enter learner names, contact details, school identifiers, health information, sensitive personal information or identifiable case details until the responsible organisation has approved the privacy notice, retention schedule, safeguarding process and operating controls. This POC is not for emergency, counselling, safeguarding case management or high-stakes educational decisions.


## Live POC deployment

- **Web app:** https://aoddewfkyzpmljxhzzca.supabase.co/functions/v1/commonground-app
- **Hosting:** Supabase Edge Function `commonground-app` (static HTML/JS assets only; public GET/HEAD; no database access in the hosting function).
- **Deployment branch:** `commonground/poc-deploy-001`
- **Application backend:** Supabase project `aoddewfkyzpmljxhzzca` (Sydney region).
- **Access model:** invitation-only; no public self-registration.
- **Current gate:** no Auth users or profiles exist yet. The first administrator must be created in Supabase Auth and then assigned the `admin` role with an active profile before the authenticated workspace can be used.
- **Release restriction:** privacy notice remains a draft; do not invite real learners or use sensitive/identifiable learner information. The current app is an internal POC, not an approved live education service.
- **DingoOS boundary:** C4PO handoff is a structured export only, not a live C4PO execution. Knowledge Snowflake remains canonical; CommonGround tables are application/staging projections, not a replacement ledger.

The hosting endpoint is intentionally unauthenticated so browsers can load the static app. The app's data operations remain behind Supabase Auth, the TAAP gateway and database RLS.