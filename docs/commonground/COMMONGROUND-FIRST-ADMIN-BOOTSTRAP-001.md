# CommonGround first administrator bootstrap

**Status:** operator procedure required; no administrator or auth user exists in the connected project as of 2026-12-02.

## Current observed state

- Supabase Auth users: 0
- CommonGround profiles: 0
- Emergent contributions / versions / verifications: 0
- Knowledge items: 0
- The CommonGround app uses `signInWithOtp({ shouldCreateUser: false })`; public self-registration is intentionally disabled.
- The admin invitation workflow requires an already-active admin with AAL2, so the first administrator must be provisioned out-of-band by an authorised project owner.

## Safe bootstrap sequence

1. Confirm the nominated administrator's email address and authority with the project owner.
2. In Supabase Dashboard → Authentication → Users, send an invitation to that email. Do not enable public sign-ups.
3. Have the nominated administrator accept the invitation and sign in once. Confirm the user exists in `auth.users`.
4. As the authorised project owner, retrieve that user's UUID from Supabase Dashboard. Do not paste email addresses or UUIDs into public GitHub issues.
5. In the Supabase SQL editor, create the initial active admin profile for that exact UUID using the reviewed schema. Verify that no other profile exists and record the operator, date and reason in the protected operational record.
6. Require MFA enrollment and verify the session reaches AAL2 before using administrator invitation functions.
7. Keep `CG_PRIVACY_NOTICE_VERSION` unset until the responsible organisation has approved and published the privacy notice and community terms. Do not bypass the consent gate for learners.
8. Configure `DINGOOS_APP_ORIGIN` to the exact HTTPS application origin only after the preview deployment URL has been verified.
9. Send one test invitation to a controlled test account; verify token expiry, one-time redemption, consent version, active profile creation, audit event and denial of a second redemption.
10. Create separate controlled test accounts for participant, educator and C5PO verifier roles. Exercise the full contribution → exact C4PO snapshot/digest → C5PO current-version verification → human approval workflow. Confirm role separation and denial cases before any cohort.

## Do not

- Do not enable public sign-up to solve first-admin bootstrapping.
- Do not expose service-role keys, C4PO service tokens, or user UUIDs in browser code or public repositories.
- Do not set a draft privacy notice as approved merely to unlock invitation redemption.
- Do not invite real learners before safeguarding, retention/deletion, privacy, moderation/appeals and backup restore gates are accepted.
- Do not mark the app live or production-ready based on schema presence or unit tests alone.
