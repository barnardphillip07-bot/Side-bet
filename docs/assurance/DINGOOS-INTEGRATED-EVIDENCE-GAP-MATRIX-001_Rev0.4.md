# DINGOOS-INTEGRATED-EVIDENCE-GAP-MATRIX-001

**Revision:** 0.2  
**Checkpoint:** 2026-12-18  
**Status:** SOURCE-LINKED BASELINE / RECONCILIATION IN PROGRESS / RELEASE HOLD  
**Repository scope:** public-safe records in `barnardphillip07-bot/Side-bet`  
**Authority:** additive evidence crosswalk under issues #54, #56, #91, #93 and #100  
**Purpose:** one linked gap matrix; not a new ledger, authority registry, project board, architecture or replacement for domain-owned acceptance.

## 1. Executive disposition

DingoOS is an integrated human-centred intelligence and innovation environment. Study Buddy is the primary learner-facing product and the first practical demonstration; it is not the whole DingoOS programme. The P0 delivery spine remains:

**Knowledge Snowflake (canonical objects, versions, provenance and dependencies) → Encyclopaedia (discovery and navigation) → CommonGround (governed exchange) → Study Buddy (learning experience).**

The architecture, product requirements and multiple runnable proof-of-concept components exist in the public development workspace. The full system is not integrated or accepted. Current release decision remains **HOLD**.

This matrix consolidates the currently inspectable public repository evidence, live PR metadata, exact commit comparisons, workflow results and controlling issue requirements. It does not certify inaccessible private sources, protected `-cell` repositories, live production configuration, legal compliance, educational efficacy or scientific validity.

## 2. Status model

Do not collapse these independent axes:

- **Delivery:** NOT_STARTED / PARTIAL / IN_PROGRESS / READY_FOR_REVIEW / COMPLETE_FOR_DECLARED_SCOPE.
- **Evidence:** UNRETRIEVED / SOURCE_LINKED / REPRODUCIBLE / INDEPENDENTLY_REVIEWED / VALIDATED_FOR_DECLARED_SCOPE.
- **Decision:** NOT_ASSESSED / HOLD / ACCEPTED_FOR_DECLARED_SCOPE / RELEASED.

Use **UNVERIFIED** where source or runtime evidence is unavailable. NOT_RUN is not PASS. A passing test proves only the test's declared scope. A source hash proves byte identity, not correctness, ownership or truth. A simulation is not an observation, reproduction or experiment.

## 3. Integrated capability and evidence matrix

| Workstream / authority | What is evidenced now | Material gap | Delivery | Evidence | Decision |
|---|---|---|---|---|---|
| DingoOS integrated architecture — #91 | Target separation of DingoOS UI/Horizon, C2PO, C3PO, C4PO, Study Buddy, C5PO/SEARM, Knowledge Snowflake, DDEP and governance is documented. | Architecture remains PROPOSED / NOT RATIFIED. Canonical source, interfaces, owners, call paths and runtime integration must be reconciled. | PARTIAL | SOURCE_LINKED | HOLD |
| Platform capability integration — #93 | Standards-led capability scope exists for systems engineering, simulation, engineering adapters, V&V/UQ, experimental data, agent execution, AI evaluation, software assurance and observability. | Capability-by-capability implementation and tool qualification are not demonstrated. Reuse existing contracts and domain boards. | PARTIAL | SOURCE_LINKED | HOLD |
| Public platform / Horizon — #100 | Public/private projection boundary and Horizon role are defined. Public board and Horizon branch records are referenced. | The accessible public baseline is not the protected canonical DingoOS runtime. Branch/contract reconciliation and an accepted executable Horizon slice remain outstanding. | PARTIAL | SOURCE_LINKED | HOLD |
| Study Buddy browser POC — PR #109 | Runnable browser POC; four authored academic lessons; algebra derivation; device-local recovery; 42 personal-development pathway/cohort/capability combinations; interactive demonstration/reflection/transfer. | Not the fully integrated canonical-source learner environment. Curriculum, accessibility, youth safety and independent pedagogical acceptance remain open. | IN_PROGRESS | REPRODUCIBLE (local scope) | HOLD |
| Study Buddy exact-head CI — PR #109 | At head `0b19d3b346ac9b0ef38d9c21e08dbdd50eef6758`, all three workflows completed SUCCESS: runs 50033129414, 50033129710 and 50033129299. | Authenticated browser acceptance skipped; deployed smoke test skipped. Green CI is not authenticated/deployed acceptance. | COMPLETE_FOR_DECLARED_CI_SCOPE | REPRODUCIBLE | HOLD |
| Study Buddy authenticated journey | Existing test exercises learner A/B and educator roles, owner save/read-back, reload and cross-role isolation when credentials are configured. | Workflow log shows all six existing synthetic-account secrets empty; authenticated test skipped with BLOCKED reason. No authentication attempt occurred. | BLOCKED | UNVERIFIED | HOLD |
| Study Buddy deployed rendering | Fresh production Edge logs show HTTP 200 but `response.headers.content_type=text/plain` for `/functions/v1/study-buddy-poc/study-buddy/` through 2026-12-17 10:37:45Z (function v2). The fetched deployed source contains a `Content-Type: asset.type` header, yet runtime logs contradict the intended HTML MIME. PR #109 source branch contains the later Blob + lower-case header remediation, which is not byte-identical to deployed source. | Live rendering remains BLOCKED. Diagnose why deployed response headers differ from source, then deploy only with explicit owner authorisation and verify actual browser rendering. Current PR CI runs deployed smoke only on manual dispatch. | BLOCKED | OBSERVED RUNTIME DEFECT | HOLD |
| Study Buddy / CommonGround source discovery | Browser adapter calls the authenticated RLS-filtered `cg_encyclopaedia_search_snowflake` RPC and displays source pointers, projection digest and explicit warning that canonical blobs were not fetched. | No end-to-end canonical blob retrieval, exact-version byte read-back or canonical digest verification in the learner runtime. The projection is not the canonical store. | PARTIAL | SOURCE-LINKED | HOLD |
| Supabase environment boundary | Read-only live metadata: acceptance project `study-buddy-acceptance` is ACTIVE_HEALTHY in `ap-southeast-2`, with 3 profiles and 1 synthetic Study Buddy session; its `commonground-app` function is ACTIVE v6. Production `commonground-app-poc` is ACTIVE_HEALTHY in `ap-southeast-2`; its `cg_knowledge_items` and `cg_knowledge_versions` projections have 0 rows, and no Study Buddy sessions table appears in its public schema. Production functions include `commonground-app` ACTIVE v3 and `study-buddy-poc` ACTIVE v2. | Acceptance data is isolated and does not prove production persistence. Production published-knowledge projection is empty; canonical source retrieval remains unavailable. No production schema/data change was made. | PARTIAL | OBSERVED LIVE METADATA | HOLD |
| Knowledge Snowflake archive / G1 — #54, PR #51/#53 | Issue #54 records recovered v0.11.0 archive SHA, 146/146 internal manifest checks, 111 original tests, 21 object versions, 4 dependency edges and 21 orphan blobs; bounded temporary-copy G1 read replay preserved objects and orphan blobs and appended one expected audit event. Source inspection at PR #51 branch confirms `snowflake_store_runtime.py` wraps a local SQLite `db_path`; the read-only bridge receives an already-open store and pinned archive bytes. | Archive-backed replay from a clean CI workspace, current writer-to-discovery replay and persistent owner-designated runtime integration remain outstanding. This is not a remote canonical runtime endpoint. Historical issue evidence must be refreshed against current source. | PARTIAL | REPRODUCIBLE (bounded local archive scope) | HOLD |
| Persistent Snowflake worker/runtime — PR #51 | The assurance outbox worker uses an injected existing store and Supabase RPC adapter; it does not create/open a canonical store. The factory requires an existing policy-enforced store instance. | No operational worker deployment/schedule or authenticated persistent runtime write/read-back is evidenced. Runtime identity, host, policy callback and credentials remain owner-controlled and unretrieved; no substitute store or guessed endpoint. | PARTIAL | SOURCE-LINKED / NOT OPERATIONAL | HOLD |
| CommonGround / Encyclopaedia integration — #54, PR #51/#63 | Deterministic discovery, invitation/role contracts, TAAP boundaries, G1 verifier and application POC code exist. PR #63 recorded four workflow passes on its historical exact head. | Current-head integrated replay, populated canonical-source projection, administrator bootstrap, live synthetic multi-role journey, operational C4PO/C5PO boundary and independent security/privacy review remain outstanding. | PARTIAL | SOURCE_LINKED / HISTORICAL CI | HOLD |
| C2PO / DDEP / ResearchLedger / EPC / EvidenceGraph / SEARM — #1 | Source recovery scope explicitly covers owners, symbols, mutation functions, call sites, durable boundaries, transaction scopes, idempotency, receipts, retry/replay and restart semantics. | Canonical private runtime source is inaccessible to this connection; write-path recovery is incomplete. No guessed dispatcher, registry, ledger or event store may be created. | IN_PROGRESS | UNRETRIEVED / PARTIAL | HOLD |
| C4PO / C5PO independence — #91/#54 | Responsibilities and design boundaries are documented; AI self-certification is prohibited. | Authenticated live handoff, independent verifier service, evidence binding and human disposition are not demonstrated as one operational path. | PARTIAL | SOURCE_LINKED | HOLD |
| Human Agency / YPL — #73/#80 | Consent, refusal, withdrawal, privacy, anti-manipulation, user control, youth protection and accountability requirements are recorded. | Operational moderation/reporting/appeals, staffed safeguarding, abuse-case tests, privacy retention/deletion, independent review and owner sign-off are not evidenced as effective runtime controls. | PARTIAL | SOURCE_LINKED | HOLD |
| Accessibility — PR #89 and assurance documents | Keyboard, skip-link, focus, reduced-motion, forced-colors and selected mobile checks are included. | Actual 200%/400% zoom, screen-reader/assistive-technology testing, independent WCAG 2.2 AA review and remediation acceptance remain open. | PARTIAL | REPRODUCIBLE (automated subset) | HOLD |
| Learning efficacy — PR #76 | Independent evaluation protocol and synthetic harness are specified. | No real learner recruitment, ethics review, intervention, randomized evaluation, retention or transfer results. Candidate forms are not psychometrically equated. | NOT_STARTED | PROPOSED | HOLD |
| Mathematics / BIF / AC — #92 and domain records | Mathematical audit and equation registers exist; the reciprocal constitutive relation is a bounded derived result. | Original BIF source authentication, AC-3/AC-4 recovery, alpha dimensional proof, relationship between distinct potentials and original GR/QM recovery proofs remain unverified. | IN_PROGRESS | UNRETRIEVED / RECONSTRUCTED WHERE LABELLED | HOLD |
| Physics / SW-ZPE-01 | Defined engineering baseline, virtual-first model and separate verification gates exist. | Authenticated source decks and acceptance limits, actual simulator runs, independent model credibility and physical measurements remain outstanding. Simulation must not be represented as measured energy output. | IN_PROGRESS | SOURCE-LINKED / SIMULATION NOT ESTABLISHED HERE | HOLD |
| ZPE-006 / wider invention portfolio | Distinct programme and related engineering portfolio are recorded. | Source-by-source invention/IP audit, subsystem interfaces, evidence and qualification remain to be reconciled under existing domain authorities. | PARTIAL | SOURCE-LINKED | HOLD |
| Product Design & Research Studio — #85, PRs #86–#88 | Architecture, 14-stage workflow, contract drafts, deterministic workflow engine and UI shell are recorded as draft work. | Current branch/source reconciliation, operational integration, user research evidence, analytics consent and independent product acceptance remain open. | PARTIAL | SOURCE-LINKED | HOLD |
| Supermetrics / marketing research | Existing connector and approved research use case are recorded. | At last recorded check Google Ads, Meta Ads and GA4 were not authenticated; no query or live dashboard evidence. Refresh connector state before any use. Aggregate research only; never export learner data to advertising audiences. | BLOCKED | UNVERIFIED | HOLD |
| Australian constraint lock — #105 | Both inspected Supabase database projects report region `ap-southeast-2` (Sydney). The production Study Buddy Edge logs for the deployed function report execution region `us-east-1` (and one `us-west-2`) during the synthetic browser smoke window. | Database region alone is insufficient: current Edge execution is observed outside Australia. No real learner data was used in those smoke requests, but AU learner processing must remain blocked until the complete processing path (Edge execution, inference, logs, backups, telemetry, support and subprocessors) is verified within the approved boundary or separately authorised. Runtime/CI residency and cost gates remain unimplemented. | BLOCKED | OBSERVED NON-AU EDGE EXECUTION / OTHER PATHS UNVERIFIED | HOLD |
| Organisation / GitHub Projects — #22, #46 | Five-level operating model and independent delivery/evidence/decision axes are specified. | Organisational authority and permissions, PR #21 ratification, live Projects inventory/configuration and board acceptance are outstanding. | NOT_STARTED / PARTIAL | SOURCE_LINKED | HOLD |
| Conversation continuity / audit — #56 | Historical conversation audit is an explicit P0 package and selected summaries/artifacts are available. | Complete transcript retrieval coverage is not guaranteed; source-backed decision/assistant-claim/artifact/commit/test crosswalk and independent review are incomplete. Do not claim all conversations audited. | IN_PROGRESS | PARTIAL COVERAGE | HOLD |
| Whole-system evolution — #45 | Change lifecycle EV-0 through EV-8 and evidence-state discipline are documented. | Portfolio-wide adoption, exact-source change records, independent reviewer assignment, runtime enforcement and rollback demonstration are incomplete. | PARTIAL | SOURCE_LINKED | HOLD |

## 4. Study Buddy branch and PR reconciliation

Live PR metadata and commit comparisons on 2026-12-18 establish:

- PR #109 head: `0b19d3b346ac9b0ef38d9c21e08dbdd50eef6758`, branch `study-buddy/usable-learner-app-001`; base is PR #89's branch at `8b42726293108d40b12c739aa06ee439c4f40b91`. PR #109 is open, draft and unmerged.
- PR #109 is 22 commits ahead of its exact base and 0 behind.
- PR #89 base is `c620542285e04389a7a0ca3e6f1ed2356aa3f460`; its head is `8b42726293108d40b12c739aa06ee439c4f40b91`.
- PR #81's live head metadata reports `661c7ec1de578a490a88539cf04bba589ef56e95`, while its body records an earlier checkpoint at `c620542...`. Comparing #81's live head with PR #89's base shows 9 commits ahead.
- Comparing PR #81's live head with PR #89's head reports 81 commits ahead and 9 behind (diverged). The workflow and authenticated-browser test files are not byte-identical between those branch tips.
- PR #109 therefore stacks cleanly on PR #89, but the overall PR #81 → #89 lineage is not a simple linear ancestry chain. Treat the familiar #77 → #81 → #89 → #109 sequence as a programme dependency map, not proof of a fully reconciled Git ancestry.
- Do not blindly merge, rebase, force-push, close or cherry-pick these branches. Reconcile the two differing shared files and the 9-commit delta with a merge-tree/file-level review, preserving both histories and exact test evidence.

## 5. Exact-head CI and deployed-state distinction

For PR #109 exact head `0b19d3b...`:

| Workflow | Run | Result |
|---|---:|---|
| Study Buddy browser POC tests | 50033129414 | SUCCESS |
| CommonGround education MVP preview | 50033129710 | SUCCESS |
| CommonGround integrated MVP checks | 50033129299 | SUCCESS |

The Study Buddy job ran 34 tests and reported 4 skipped. Its authenticated test was explicitly skipped because the six existing synthetic-account credentials were unavailable as Actions secrets. The workflow's deployed smoke test was skipped because it is only run on manual dispatch. These skips are acceptance blockers, not successful test results.

Earlier PR #109 comments recorded the deployed MIME defect and the source-only remediation. The latest workflow's local success must not be used to imply that the deployed learner page has been repaired. The live route requires a separately authorised deployment and read-only smoke replay.

## 6. Critical path and dependency order

1. **Preserve and reconcile sources.** Keep protected `-cell` untouched. Reconcile public branch ancestry, exact source files, PRs and current exact-head evidence. Refresh stale issue checkpoints.
2. **Complete Knowledge Snowflake runtime contract recovery.** Identify the owner-designated persistent runtime, authentication model, read/write contract and authority boundary from actual source. Do not create another store or infer credentials/endpoints.
3. **Prove canonical retrieval.** Implement only against recovered interfaces. Demonstrate exact object/version retrieval, byte-for-byte read-back, canonical digest, provenance, dependency and audit behaviour, with negative tests.
4. **Connect learner content to canonical sources.** Show which explanations are authored, established, derived or source-verified. Do not label projection pointers as canonical-byte verification. Preserve a useful honest fallback when no admissible source exists.
5. **Complete the browser learner journey.** Test lesson/problem intake, guided reasoning, feedback, comprehension and transfer, opt-in recovery and resume, accessible navigation and user-controlled progress.
6. **Enforce human protection.** Prove consent/refusal/withdrawal, privacy/data minimisation, anti-targeting, child-safe escalation, retention/deletion, accessibility and abuse-case controls. No learner data to advertising/analytics.
7. **Complete isolated authenticated and deployed verification.** Reuse existing synthetic identities only. Never put credentials in chat or source. Re-run the six-secret authenticated test when configured; separately verify deployed MIME/rendering and route behaviour after authorised deployment.
8. **Independent reviews and owner disposition.** Obtain independent accessibility, privacy/security, safeguarding, curriculum/learning and technical review. Record unresolved defects. Human owner alone decides acceptance and release.
9. **Extend DingoOS platform capabilities.** Continue PDS, Horizon, C4PO/C5PO, mathematics/physics, engineering, PETE-REPEATS, Supermetrics and Projects through their existing domain authorities after P0 dependencies are satisfied.

## 7. Non-negotiable execution boundaries

- No protected `phillipbarnard07-cell/DingoOS` modification or private-source substitution.
- No merge, deployment, production write, migration, data transfer, public publication, paid commitment or secret/configuration change without the applicable explicit authorisation.
- No new database, memory store, evidence ledger, dispatcher, authority registry, duplicate project board or replacement test suite.
- No learner data, raw answers, private reflections or identifiers supplied to advertising audiences or analytics.
- No original mathematical or scientific claim without authenticated provenance and appropriate proof/evidence.
- No claim of Australian legal compliance, child-safety readiness, accessibility certification, educational efficacy, scientific validation or production acceptance from specifications or CI alone.
- Preserve original artifacts, orphan blobs, failed results, unresolved contradictions and all historical provenance.

## 8. Acceptance definition for this matrix

This matrix is a usable baseline only when:

- Every row has an exact controlling source, branch/commit, implementation artifact, test/run, owner, dependency and decision authority.
- Historical or issue-body claims are refreshed against source and exact-head evidence before promotion.
- Unknown and inaccessible items remain UNRETRIEVED / UNVERIFIED.
- Domain-owned acceptance criteria remain authoritative.
- The critical path is closed with reproducible evidence and independent review.
- A human owner records explicit acceptance or release disposition.

**Current overall disposition: SOURCE-LINKED BASELINE CREATED / RECONCILIATION IN PROGRESS / P0 DELIVERY IN PROGRESS / RELEASE HOLD.**


## 9. Current exact-source refresh — 2026-12-18

This addendum supersedes the older PR #109 head and workflow identifiers in sections 3–5 where they differ. Historical results remain preserved as historical evidence.

### 9.1 Study Buddy exact current head

- PR #109 remains OPEN / DRAFT / UNMERGED, head `75ccd05a7355f61ac7504d03af564b2d535e8254`, on `study-buddy/usable-learner-app-001`, based on `study-buddy/multi-subject-ia-001`.
- All three GitHub Actions workflows completed SUCCESS on that exact head:
  - CommonGround integrated MVP checks — run 50107168663.
  - CommonGround education MVP preview — run 50107168842.
  - Study Buddy browser POC tests — run 50107168743.
- Browser suite: 36 tests ran; 4 explicitly skipped. The authenticated learner-A/learner-B/educator save, reload and cross-role isolation test was skipped because the six existing synthetic-account GitHub Actions secrets were unavailable. No authentication attempt or account creation occurred.
- Three deployed-smoke checks were not run because the workflow had no explicitly supplied deployment URL. Local/preview CI success does not establish a successful deployed learner journey.
- The earlier head `0b19d3b346ac9b0ef38d9c21e08dbdd50eef6758` and its run IDs in this matrix are historical and must not be used as the current PR #109 status.

### 9.2 Production function/source reconciliation

- Production `study-buddy-poc` remains ACTIVE v2. The latest branch bundle and deployed bundle each contain 20 paths; 17 embedded asset bodies match, while exactly three differ: `/study-buddy/`, `/study-buddy/index.html` and `/study-buddy/app.js`. The deployed route resolver matches the branch resolver.
- Production `public.cg_study_buddy_sessions` is absent. Production `public.cg_knowledge_items` exists with RLS enabled and zero rows. No production Study Buddy cloud persistence is available.
- Production function logs for synthetic browser requests on 17 December show HTTP 200 responses with `Content-Type: text/plain`, not HTML. The logged `x-sb-edge-region` values include `us-east-1`, `us-east-2` and `us-west-2`; the associated synthetic test traffic originated in the United States. This is not evidence that real learner data was processed, but it proves the deployed function is not currently constrained to Australia for every invocation.
- Supabase's current Regional Invocations documentation states that Edge Functions execute by default in the region closest to the caller; callers can request a region using the invocation region option or `x-region`, and the actual region can be checked via `x-sb-edge-region`. The Sydney database region alone does not enforce Australian Edge execution. An approved runtime and CI control must fail closed when the actual function region is outside `ap-southeast-2` for protected learner processing.
- The acceptance project remains isolated: its session table has RLS and one synthetic fixture; the assurance outbox still reports BLOCKED / UNVERIFIED / release_approval=false. Acceptance Auth leaked-password protection remains a warning requiring an owner-controlled configuration change.
- No production migration, data write, deployment, secret change, Auth change or region setting change was made during this refresh.

### 9.3 Supermetrics research connector status

- Current live Supermetrics discovery reports Google Ads (`AW`), Meta/Facebook Ads (`FA`), Google Analytics 4 (`GAWA`) and Meta Ad Library (`MAL`) as NOT_AUTHENTICATED.
- The team currently has no saved Studio dashboards and no saved team business context. No account-level marketing data has been queried in this checkpoint.
- Meta Ad Library (`MAL`) is discoverable and supports public ad-transparency searches by keyword or Page IDs, with country, ad-category and active-status settings; its demographic-breakdown report is also listed. It is separate from authenticated campaign-performance reporting and is currently not authorised.
- Supermetrics product updates dated 11 December 2026 list Campaign Benchmarks and Campaign Planner (Beta), BigQuery/Snowflake/Databricks warehouse connectors (Beta), Supermetrics Audiences (Beta), the Meta Ad Library connector and general availability of Connector Builder. These are candidate research/integration capabilities, not claims that this Side-bet environment has them configured.
- Marketing use is limited to aggregate, authorised product/market research. Do not send learner identities, prompts, answers, progress, private reflections or protected source material to advertising systems, audience syncs or ad-targeting workflows. No audience sync, campaign write or marketing activation is authorised.

### 9.4 DingoOS workspace boundary and programme disposition

- Side-bet remains the public planning/build/reconciliation workspace. Protected `phillipbarnard07-cell/DingoOS` remains a separate, protected integration target; no source, repository, branch, settings, data or release state there was accessed or changed.
- This document is an additive programme evidence crosswalk, not an implementation of the DingoOS runtime, not an authority registry or ledger, and not an approval to merge or deploy.
- PR #113 remains a documentation-only DRAFT / UNMERGED review candidate. No workflow runs were returned for its current pre-refresh documentation head. The refreshed documentation itself still requires owner review; no DingoOS acceptance/release state is promoted.



## 10. Exact-source and runtime refresh — 18 December 2026 (Rev 0.3)

### 10.1 Study Buddy branch reconciliation after acceptance-control fix

- PR #109 remains OPEN / DRAFT / UNMERGED on `study-buddy/usable-learner-app-001`.
- Prior exact head: `75ccd05a7355f61ac7504d03af564b2d535e8254`.
- New exact head: `b6f44616edcb85ed7e3148c85e8ec441677cb1c6`.
- The new commit changes exactly one file: `.github/workflows/study-buddy-app.yml`. The learner-facing `apps/study-buddy/app.js`, `index.html`, lesson content, development-pathway content and browser test source are unchanged by this correction.
- PR #109 now compares to PR #89 head `8b42726293108d40b12c739aa06ee439c4f40b91` as 30 commits ahead / 0 behind.
- PR #81 live head `661c7ec1de578a490a88539cf04bba589ef56e95` and PR #89 remain diverged from merge base `c620542285e04389a7a0ca3e6f1ed2356aa3f460`: #81 is 9 commits ahead and 81 behind #89.
- Comparing PR #81 live head to the new PR #109 head remains diverged: #109 is 111 commits ahead and 9 behind #81. The common files `.github/workflows/study-buddy-app.yml` and `apps/study-buddy/test_authenticated_browser.py` have branch-specific versions. This is not a safe fast-forward or merge; the branch ancestry remains unresolved.
- The #109 workflow previously set `STUDY_BUDDY_AUTHENTICATED_ACCEPTANCE=1` unconditionally. That made the test's environment-flag guard ineffective as an explicit opt-in. The corrected workflow now exposes a manual `workflow_dispatch` boolean input, defaults it to false, sets the test flag to 1 only when a manual dispatch explicitly selects true, and blocks in preflight before authentication when that selection is absent. The six existing synthetic-account secrets remain independently required.
- No branch merge, rebase, force-push, retarget, learner UI edit, production operation or protected `-cell` operation was performed.

### 10.2 Exact-head verification after the workflow correction

For new exact head `b6f44616edcb85ed7e3148c85e8ec441677cb1c6`, GitHub Actions created:
- CommonGround integrated MVP checks — run 50111120081: SUCCESS.
- CommonGround education MVP preview — run 50111119860: IN PROGRESS at the time of capture.
- Study Buddy browser POC tests — run 50111120018: IN PROGRESS at the time of capture.
- Study Buddy branch-push browser workflow — run 50111101840: IN PROGRESS at the time of capture.

The Study Buddy job had completed deterministic Node tests and generated Edge bundle parity check successfully before the browser test step was still running. These in-progress jobs are not PASS evidence. Refresh exact-head run state before promotion. The authenticated test remains opt-in and is not to be run unless explicitly selected by an authorised owner with the existing synthetic-account credentials configured.

### 10.3 Fresh Supabase runtime evidence

- Acceptance and production projects remain ACTIVE_HEALTHY in `ap-southeast-2` (Sydney).
- Production public schema still has no `cg_study_buddy_sessions` table; the `cg_knowledge_items` and `cg_knowledge_versions` application projection tables are empty. No production Study Buddy cloud persistence is available.
- The isolated acceptance project remains separate from production. Prior inspected session data is synthetic only; its assurance outbox record remains BLOCKED / UNVERIFIED with `release_approval=false`.
- Current production `study-buddy-poc` Edge Function is version 2, updated 2026-12-17T09:42:14Z. Retrieved source permits only GET/HEAD and explicitly sets the response `Content-Type` to the bundled asset's `asset.type` (HTML and JavaScript MIME types are present in the source bundle).
- However, production function logs for the deployed version-2 synthetic static-page requests at 2026-12-17T10:22Z–10:37Z report HTTP 200 with `response.headers.content_type=text/plain`, while the request's Accept header expects HTML. This is a source-versus-observed-runtime discrepancy. It remains unresolved until a fresh read-only HTTP header/body replay confirms the served route's actual MIME type and browser rendering. No production deployment was performed.
- The same log window records Edge execution in `us-east-1`, `us-east-2` and `us-west-2` for synthetic requests originating in the United States. The inspected function is serving static GET/HEAD assets; this is not evidence that real learner records or answers were processed in those regions. It does establish that the static asset endpoint is not region-pinned for every invocation. The complete Australian learner-data path (browser/API, inference, logs, backups, telemetry, support and subprocessors) remains to be evidenced before Australian-residency acceptance.
- Supabase Auth leaked-password protection remains disabled on the isolated acceptance project (warning). This is an owner-controlled configuration decision; it was not changed.
- No production migration, data write, deployment, Auth setting change, secret change or region setting change was made.

### 10.4 Current disposition

- Learner UI: preserved; no UI file changed by the latest correction.
- Branch integration: partially reconciled at the #109 delivery line; #81/#89 shared-file divergence remains open and must be resolved by file-level review, not blind merge.
- Workflow safety: explicit manual opt-in correction committed; exact-head CI still in progress at capture.
- Authenticated persistence: NOT VERIFIED; secrets unavailable and no authenticated test run.
- Production route: MIME source/runtime discrepancy unresolved; production still differs from candidate bundle and has not been deployed.
- Australian residency: database region confirmed; full processing path not verified.
- Accessibility, privacy, safeguarding, curriculum, learning efficacy, canonical Knowledge Snowflake read/write and independent owner acceptance remain separate acceptance gates.
- Overall disposition remains **POC NOT ACCEPTED / RELEASE HOLD**.


## 11. Final exact-head CI results — 18 December 2026 (Rev 0.4)

The four workflow executions associated with corrective commit `b6f44616edcb85ed7e3148c85e8ec441677cb1c6` have now completed:

| Workflow | Run | Final result |
|---|---:|---|
| CommonGround integrated MVP checks | 50111120081 | SUCCESS |
| CommonGround education MVP preview | 50111119860 | SUCCESS |
| Study Buddy browser POC tests | 50111120018 | SUCCESS |
| Study Buddy branch-push browser workflow | 50111101840 | SUCCESS |

The Study Buddy browser workflow ran 36 tests: 32 passed and 4 were skipped. The three deployed smoke tests were skipped because this was not an explicitly supplied deployed-test run. The authenticated learner save/reload test was skipped because the manual opt-in was not selected; the preflight explicitly reported that no authentication attempt or learner progress write was made. The SHA-256 integrity manifest was generated and every listed source/bundle file passed its checksum check. The deterministic lesson tests and generated Edge bundle parity check passed.

These results verify the code and workflow at this exact Side-bet commit. They do not verify authenticated persistence, a deployed learner journey, production MIME behavior, Australian processing boundaries, independent reviews or owner acceptance. PR #109 remains OPEN / DRAFT / UNMERGED; overall POC disposition remains NOT ACCEPTED / RELEASE HOLD.
