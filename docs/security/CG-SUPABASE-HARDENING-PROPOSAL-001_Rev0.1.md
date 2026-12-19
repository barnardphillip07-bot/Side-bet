# CommonGround / Study Buddy Supabase hardening proposal

**Record:** CG-SUPABASE-HARDENING-PROPOSAL-001  
**Revision:** 0.2  
**Date:** 19 December 2026  
**Status:** CANDIDATE PROPOSAL REV 0.2 — NOT APPLIED / NOT RELEASE APPROVED  
**Workspace:** Side-bet only  
**Target assessed:** Supabase project commonground-app-poc  
**Separate project:** study-buddy-acceptance (not the target of the seven-table revoke)

## 1. Decision requested

Approve this as a proposal for isolated verification, not as authority to change either live Supabase project.

The proposal has three work packages:

1. Revoke unnecessary effective anon table privileges from seven CommonGround public tables in commonground-app-poc, and separately revoke only the unnecessary PostgreSQL 17 MAINTAIN privilege on public.cg_knowledge_items while preserving its intentional anonymous SELECT path, RLS and all authenticated / service_role grants.
2. Record the leaked-password protection limitation accurately: the Supabase organisation is currently on Free, while Supabase documents the control as Pro-and-above. Keep the existing invitation-only email OTP/magic-link flow; do not claim the setting is enabled.
3. Pin user-data-processing Edge Function calls to Sydney (ap-southeast-2), reject requests executing in another region before business operations, and independently verify both the response region and function runtime region.

No DDL, Auth settings, Edge Function deployment, client code, secrets, production data, learner data or protected -cell source is changed by this PR.

## 2. Live evidence snapshot (read-only, refreshed 19 Dec 2026)

### Project and plan scope

Both available Supabase projects are ACTIVE_HEALTHY in ap-southeast-2:

- commonground-app-poc: the CommonGround POC, containing the seven tables below.
- study-buddy-acceptance: the isolated Study Buddy acceptance project. The seven CommonGround table ACLs are not present there; do not copy this revoke into that project.

The Supabase organisation reports the Free plan. This is separate from the user's ChatGPT subscription.

### Seven-table least-privilege finding

The following seven tables in public have RLS enabled, but no policy addressed to anon. A catalog/effective-privilege query confirmed that anon currently has the listed privileges, including PostgreSQL 17's MAINTAIN privilege:

| Table | Current effective anon privileges |
|---|---|
| cg_entries | INSERT, SELECT, MAINTAIN |
| cg_exchanges | SELECT, MAINTAIN |
| cg_knowledge_versions | SELECT, MAINTAIN |
| cg_learning_notes | INSERT, SELECT, MAINTAIN |
| cg_moderation_actions | INSERT, SELECT, MAINTAIN |
| cg_safety_appeals | INSERT, SELECT, UPDATE, MAINTAIN |
| cg_safety_reports | INSERT, SELECT, UPDATE, MAINTAIN |

The pre-change effective-privilege snapshot also shows that authenticated has the role grants required by the existing policies and service_role has its existing server privileges. The DDL in this proposal names only anon; it does not touch those roles.

**Public-read exception:** public.cg_knowledge_items is excluded from the seven-table REVOKE ALL. It has an explicit anonymous SELECT policy for public, published knowledge. The 19 December effective-privilege query found anon currently has both SELECT and MAINTAIN on this table. Preserve SELECT and its published-read policy, but revoke only the unnecessary MAINTAIN privilege. Do not remove or broaden the published-read path.

### Password security finding

Supabase's security advisor currently reports **Leaked Password Protection Disabled** on study-buddy-acceptance. The organisation plan is Free. Supabase's password-security documentation states that leaked-password protection is available on Pro and above.

The inspected CommonGround frontend uses signInWithOtp with shouldCreateUser: false (invited email OTP/magic-link sign-in); the inspected app code does not call signInWithPassword. That is evidence about this app path, not proof that password authentication is disabled at the project Auth service. The Supabase connector cannot read the complete Auth provider settings.

Disposition:
- Keep the CommonGround product path invitation-only and passwordless.
- Do not add password registration or password sign-in to this POC while the plan-gated breached-password control is unavailable.
- Verify the Auth provider configuration in Dashboard before any pilot; do not infer provider settings from frontend code.
- If password-based access is later required, first obtain an approved plan that exposes the control, enable leaked-password protection in Auth settings, and verify it with a controlled test. Do not build a custom client-side password checker or send user passwords to another service.
- Do not mark this item complete based on the UI alone.

### Current Edge invocation path

Source inspection at the preserved PR #109 baseline found:

- apps/commonground/supabase-client.js imports @supabase/supabase-js@2.120.0.
- Its invokeTAAP helper calls client.functions.invoke("taap-user-gateway", ...) without a region.
- apps/commonground/app.js also has a direct client.functions.invoke("taap-user-gateway", ...) for the administrator invitation action. This direct path bypasses the helper.
- The deployed taap-user-gateway uses withSupabase({ auth: "user" }), verifies the user with auth.getUser(), checks the profile, role and MFA for privileged actions, and performs server-side actions.
- The static commonground-app and study-buddy-poc Edge Functions serve GET/HEAD assets. They are not the learner data-write gateway.
- taap-ai-proposal is a separate service-token-protected endpoint using a server-side Supabase secret for its RPC. Its caller is not part of the inspected browser invocation path; any activation must be separately region-pinned and runtime-guarded.

The current Edge Function project sources show no explicit regional pin at these browser invocation sites.

## 3. Proposed database DDL

The proposed SQL is deliberately stored under supabase/proposals/, **not** under supabase/migrations/. It is not automatically applied by Supabase migration tooling.

File: supabase/proposals/CG-SUPABASE-HARDENING-001/001_revoke_anon_grants.sql

It revokes ALL PRIVILEGES from anon on only the seven tables above. It also revokes only MAINTAIN from anon on public.cg_knowledge_items, preserving the intended SELECT grant and published-read RLS policy. The seven-table revoke includes SELECT, INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER and MAINTAIN effective on PostgreSQL 17.

It does **not**:
- disable RLS or modify any policy;
- revoke grants from authenticated, service_role or PUBLIC;
- remove the public-published-knowledge policy on cg_knowledge_items;
- alter schemas, tables, functions, data, storage, Auth or Edge Function configuration.

### Expected authorization effect

Anonymous requests against the seven tables should be denied at the privilege layer, before an RLS policy could be considered. Authenticated requests continue through the existing policies, including owner/cohort checks and independent moderator rules. Service-role access remains as-is.

### Required tests before any migration is created

Run the read-only verification query in verify_effective_privileges.sql after applying the proposed DDL to an isolated branch/test project. Acceptance requires:

1. All seven target tables still have RLS enabled.
2. For each of the seven target tables, has_table_privilege('anon', ...) returns false for all eight PostgreSQL 17 table privileges, including MAINTAIN.
3. No anonymous or PUBLIC RLS policy is present on those seven tables.
4. Authenticated effective privileges match the 19 December pre-change table-by-table baseline, and authenticated positive/negative tests pass.
5. Service_role effective privileges match the 19 December pre-change baseline.
6. public.cg_knowledge_items retains RLS and its existing anonymous published SELECT policy; anon has exactly SELECT (not MAINTAIN or any write privilege); authenticated and service_role privileges remain unchanged.
7. The CommonGround invitation, board read, exchange, contribution and safety-report/appeal flows continue to pass as their intended authenticated roles.

After isolated tests pass, generate a real migration using the Supabase CLI workflow and run supabase test db plus the security advisors. That later migration is a separate change requiring explicit approval; no migration number is allocated here.

## 4. Proposed Sydney regional-invocation control

Supabase documents that Edge Functions default to the region nearest the caller. Regional invocations are supported in Sydney, and the SDK supports choosing a region on an individual invocation. The exact @supabase/supabase-js@2.120.0 source imported by this app defines FunctionRegion.ApSoutheast2; its invoke response includes the raw Response.

### Client-side implementation proposal

Centralise every browser invocation of the data-bearing taap-user-gateway through one region-enforcing helper. Do not leave the direct administrator-invite call as a bypass.

~~~js
import { createClient, FunctionRegion } from "@supabase/supabase-js";

// In the shared TAAP helper:
const { data, error, response } = await client.functions.invoke(
  "taap-user-gateway",
  {
    body: payload,
    region: FunctionRegion.ApSoutheast2,
  }
);

if (error) {
  // Preserve the existing structured error handling.
  throw error;
}

const actualRegion = response?.headers.get("x-sb-edge-region");
if (actualRegion !== "ap-southeast-2") {
  throw new Error("Sydney Edge execution could not be verified.");
}

return data;
~~~

The administrator invitation flow must call this helper rather than invoking the Edge Function directly. The SDK's regional option applies the x-region header and forceFunctionRegion routing parameter. Keep the SDK version pinned and covered by tests.

### Server-side execution guard

Add an early guard to each data-bearing Edge Function handler before it parses learner content or performs application reads/writes:

~~~ts
const edgeRegion = Deno.env.get("SB_REGION");
if (edgeRegion !== "ap-southeast-2") {
  return Response.json(
    { error: "required_execution_region_unavailable" },
    { status: 503, headers: { "Cache-Control": "no-store" } },
  );
}
~~~

Apply this to taap-user-gateway. If/when taap-ai-proposal is called in an active workflow, its caller must request Sydney and the function must enforce the same runtime check before the service-role RPC.

The GET/HEAD-only static asset functions are not learner-data handlers. Their globally routed delivery must not be confused with the location of the database/Auth operations or treated as proof that all data processing is region-pinned.

### CORS and response visibility

The current gateway uses Supabase's withSupabase wrapper. Current Supabase guidance says this wrapper handles browser CORS/preflight automatically. Because the SDK regional option sends an x-region header, explicitly test the browser OPTIONS/preflight path. Also verify that x-sb-edge-region is exposed to browser JavaScript; if it is not, configure the response's exposed headers through the supported CORS mechanism without replacing the SDK's standard CORS headers.

### Regional acceptance test

Using only a synthetic test account and a non-production acceptance environment:

1. Invoke the gateway with FunctionRegion.ApSoutheast2.
2. Verify the response x-sb-edge-region is exactly ap-southeast-2.
3. Verify the function runtime's SB_REGION is exactly ap-southeast-2; corroborate with Edge Function log metadata.
4. Prove a request routed to a deliberately non-Sydney test region is rejected by the early guard before any business RPC or learner-data write.
5. Test browser CORS preflight with the SDK's added x-region header.
6. Confirm no request body, learner identifier, access token or private content is written to diagnostic logs.
7. Repeat for every activated data-bearing Edge Function and each caller path, not just the main CommonGround page.

A successful database read/write in a Sydney project is not proof that the Edge Function itself ran in Sydney. Regional invocation pins function execution; it does not alone prove the residency of backups, logs, CDN caches, support access, inference providers or other subprocessors. Those remain a separate data-flow/subprocessor review gate.

## 5. Changelog and documentation review

Reviewed current Supabase documentation and changelog entries relevant to the proposal:

- Row Level Security guidance: grants must be least-privilege and are distinct from RLS policies.
- Password security guidance: leaked-password protection is Pro-and-above.
- Regional Invocations guidance (updated 18 Nov 2026): nearest-caller default, Sydney support, FunctionRegion / x-region, response x-sb-edge-region, and runtime SB_REGION.
- JavaScript Functions invoke reference and exact supabase-js@2.120.0 implementation: per-invocation region option and raw response metadata.
- CORS guidance: current withSupabase wrapper handles preflight; confirm this against the actual deployed version and region header.

The latest relevant Edge Functions changelog item located was 14 Dec 2026, describing skipping unchanged deploys and source checksums. It does not change the regional invocation approach. No relevant breaking change affecting these three controls was identified in the reviewed current sources.

## 6. Release gates and ownership

| Gate | Evidence needed | Current disposition |
|---|---|---|
| Seven-table anon grants | Isolated DDL + effective privilege verification + pgTAP role tests | PROPOSED / NOT APPLIED |
| Password protection | Project Auth settings and product auth-mode verification; plan capability | BLOCKED ON FREE PLAN for leaked-password toggle; keep OTP-only path |
| Sydney Edge execution | Client pin + early runtime guard + response/log evidence + CORS tests | NOT IMPLEMENTED / NOT VERIFIED |
| Data residency | Backup, log, CDN, support, inference and subprocessor data-flow evidence | OPEN |
| Learner pilot | Youth privacy/safeguarding, consent, human review and owner approval | HOLD |

No live project change is authorized by this record. Any later migration, Auth setting change, Edge Function deployment, application code change, or production test must be separately reviewed and expressly approved. No actual learner account or data may be used for verification. Keep CLOUD_PERSISTENCE_ENABLED=false until its own learner consent, RLS, region and operational acceptance gates have passed.

## 7. Source references

- Supabase Edge Function HTML response restriction: https://supabase.com/docs/guides/functions/http-methods
- Supabase Edge Function limits and custom-domain HTML caveat: https://supabase.com/docs/guides/functions/limits
- Supabase custom domains are API-oriented and not intended for frontend app hosting: https://supabase.com/docs/guides/platform/custom-domains

- Supabase RLS: https://supabase.com/docs/guides/database/postgres/row-level-security
- Supabase securing your data: https://supabase.com/docs/guides/database/secure-data
- Supabase password security: https://supabase.com/docs/guides/auth/password-security
- Supabase regional invocations: https://supabase.com/docs/guides/functions/regional-invocation
- Supabase JavaScript Functions invoke: https://supabase.com/docs/reference/javascript/functions-invoke
- Supabase browser CORS: https://supabase.com/docs/guides/functions/cors
- Supabase regional data residency: https://supabase.com/regions
- Supabase changelog: https://supabase.com/changelog?tags=edge-functions

**Final disposition:** a reviewed engineering proposal is prepared. The database change is a narrow least-privilege correction; the password control is plan-gated and not falsely marked complete; regional execution is specified with client, server, CORS and independent evidence checks. The proposal is not permission to make live changes.

## 8. Live ACL reassessment — 19 December 2026 (read-only)

The current commonground-app-poc project is aoddewfkyzpmljxhzzca, ACTIVE_HEALTHY in ap-southeast-2, PostgreSQL 17.12. A fresh catalog/effective-privilege query confirms the seven-table findings remain present. Every one of the seven target tables has RLS enabled and no anon policy; anonymous table grants remain broader than the intended policy surface even though RLS currently denies anon rows. Authenticated and service_role baselines were captured for post-change comparison.

The same query exposed one additional privilege outside the seven-table list: public.cg_knowledge_items has anon MAINTAIN and SELECT, plus an explicit anon SELECT policy for public, published knowledge. The intended public-read exception is valid; the MAINTAIN privilege is not required for that feature. Revision 0.2 therefore adds REVOKE MAINTAIN ON TABLE public.cg_knowledge_items FROM anon and a dedicated post-change check that expects anon effective privileges to equal SELECT only. No grant, RLS policy or data was changed during this reassessment.

The separate study-buddy-acceptance project (kvonywoqyaylqsfpscfj) is also ACTIVE_HEALTHY in ap-southeast-2, PostgreSQL 17.12. Its current public ACL inventory shows only authenticated access for cg_profiles and cg_study_buddy_sessions; the CommonGround seven-table revoke is not applicable there. Its existing Auth advisor warning for leaked-password protection remains open, consistent with the Free organization plan.

The current Supabase organization is Free. No isolated development branch exists under commonground-app-poc at this check (only main was returned). Therefore the proposal has not been executed or post-change tested. An isolated branch must be cost-quoted and approved before database DDL or post-change verification. No production SQL, migration or Edge deployment was run.

## 9. Study Buddy frontend hosting correction — 19 December 2026

Supabase's current Edge Function Routing documentation states that ordinary project URLs rewrite GET responses with text/html to text/plain; HTML responses are allowed only with a custom domain. However, Supabase's Custom Domains documentation also states that custom domains are not intended for hosting frontend apps, including through Edge Functions. Therefore a custom API domain is not the recommended frontend-hosting workaround. The deployed static-asset function source does set the asset MIME type, so a header-only patch is not the remedy. The prior failed smoke check (HTTP 200 with text/plain) is consistent with this platform restriction. The learner UI should be served from its existing authorised static-frontend host and Edge Functions should remain API endpoints. The canonical frontend source/hosting configuration is still access-blocked and must be recovered before a hosting change is made. No deployment or frontend rewrite is authorised by this proposal.
