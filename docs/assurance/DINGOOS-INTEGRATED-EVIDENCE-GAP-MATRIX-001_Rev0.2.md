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



## 10. Foundational continuity, immediate recall and preventative drift control — owner direction, 20 December 2026

**Owner direction:** all accessible, owner-authorised previous generations of DingoOS records must be immediately recoverable through the existing Knowledge Snowflake → Encyclopaedia memory architecture. Continuity is a foundational safety and system-integrity property across DingoOS, C4PO, C2PO/C3PO, C5PO/SEARM, bounded swarm workers, clean rooms, scientific research environments, Horizon and application workflows. A new session, agent, task, branch or environment must not be treated as a clean slate when relevant authoritative history exists.

**Design intent:** provide an immediate warm-path recall experience with zero avoidable delay. "Zero latency" is retained as the performance aspiration, not a physically literal or currently measured guarantee. Measure retrieval and resume latency (including source-provider and network delay) at p50, p95 and p99 against owner-approved targets; no target or SLA is invented here.

### 10.1 Existing authorities to reuse — no replacement architecture

- #91 remains the integrated architecture and cross-subsystem boundary authority.
- #54 remains the Knowledge Snowflake → Encyclopaedia → CommonGround P0 delivery authority.
- #56 remains the historical conversation/turn/decision and completion-claim audit authority.
- #1 remains the coordinator, DDEP, persistence and actual response/action-dispatch source-recovery workstream.
- #101 remains the integrated AI failure/near-miss and recurrence-management authority.
- #93 and #100 remain the platform capability and public-platform reconciliation authorities.
- Existing Knowledge Snowflake object/version/provenance/dependency interfaces, Encyclopaedia retrieval, Recovery Engine RE-001–RE-005, EMM-ADD-001, PETE-REPEATS #102/#103/#107 and C5PO/SEARM ownership must be authenticated and reused. This section creates no new database, memory, index authority, ledger, dispatcher, agent, board or evaluator.

### 10.2 Record universe and recoverability

For each declared source surface, maintain a measured inventory and a source-coverage receipt. The scope includes, where authorised and exposed by the provider:

- original user-visible conversation turns, message identities, dates, ordering, branch/parent relationships and attachments;
- user decisions, requirements, corrections, explicit refusals, constraints, accepted/rejected proposals and resume checkpoints;
- assistant-visible outputs and claims, with their source/evidence status, not hidden model reasoning or provider-internal data that is not exposed to an authorised interface;
- agent/sub-agent assignments, prompts or task specifications that are actually retained, tool/action calls, returned results, failures, retries, approvals and action receipts;
- source files, public and private repository references, branches, commits, PRs, issues, CI runs, deployments, schema/migration versions and exact test outputs;
- scientific records: original inputs, equations, assumptions, units, derivations, code, model versions, simulations, observations, instrument/calibration metadata, uncertainty, failed and negative results, independent reviews and human dispositions;
- superseded, corrected, withdrawn, disputed and inaccessible records, retained with their history and explicit disposition rather than silently overwritten or counted as absent.

Every source is classified ACCESSIBLE, INACCESSIBLE, PARTIAL, EXHAUSTED or NOT_APPLICABLE for a declared identity, permission scope, query and time/cursor boundary. Unknown denominator means PARTIAL/UNKNOWN, never "complete". Provider exports and API scopes are distinct from Library material, public sources, private repositories and protected originals.

### 10.3 Snowflake object, lineage and retrieval contract

- Preserve exact original bytes where the source provides bytes; retain source identity, provider/native ID, author/origin, timestamps, branch/parent relationships, acquisition method, access classification and immutable digest.
- Store normalized/searchable representations as versioned, derived projections that can be rebuilt from their canonical records. Never replace or relabel originals with a summary, embedding, assistant reconstruction or generated context.
- Maintain explicit lineage between conversation turns, decisions, requirements, artifacts, object versions, repository commits, tests, evidence, actions and superseding records through the existing canonical Snowflake relationship model.
- Retrieval must be version-aware and permission-filtered, combining exact/lexical match, semantic recall and graph/dependency traversal as appropriate. Ranking must not suppress exact identifiers, explicit owner decisions, newer controlling revisions, negative results, safety constraints or conflicts.
- A recall response must carry source references, exact versions/digests when available, freshness, coverage and access limitations. Semantic similarity is a discovery aid, not proof of identity or authority.
- Build task-specific resume context from canonical references: objective, user decisions, source boundaries, completed work and receipts, current exact revisions, evidence, dependencies, unresolved blockers, permissions and next authorised action.

### 10.4 Preventative drift control and response/action boundary

Before generating a material response or dispatching an action, the existing recovery/continuity controls must:

1. recover the relevant resume context and authoritative source references;
2. reconcile the new request with prior decisions, completed work, open work, source/version changes and explicit user direction;
3. distinguish ALREADY_COMPLETE, NEW_DELTA, STALE_EVIDENCE, CONFLICT, PARTIAL and BLOCKED;
4. suppress avoidable duplicate work while allowing explicit repetition, correction, teaching, quotation and independent reproduction;
5. bind any proposed consequential action to current identity, permissions, scope, approval, idempotency/replay key and required assurance receipt;
6. fail closed on consequential actions if critical context, provenance, authority, coverage receipt or independent assurance is missing, stale, ambiguous or out of scope; explain the precise limitation for non-consequential responses;
7. preserve the before/after state, evidence, action result and resume checkpoint so an interrupted workflow can recover without inventing completion.

The guard must execute at the real common response-release and action-dispatch boundaries, not only as a prompt, a lexical helper, a UI warning, an issue comment or an isolated unit-test adapter.

### 10.5 C4PO swarm, sub-system and clean-room controls

- Each C4PO or sub-system worker receives a bounded task, an explicit source/permission scope, a declared clean-room boundary and only the minimum records needed.
- Workers must identify whether each input is original, established, derived, reconstructed, proposed, assumed or unknown; every output must identify its source versions, tool/model/configuration, transformations, tests and limitations.
- Clean rooms isolate secrets, protected IP, restricted datasets, learner/personal data and independent evaluation material. Cross-room transfer is denied by default and requires the existing owner-authorised, sanitised, provenance-bound transfer mechanism.
- A worker cannot expand its own permissions, overwrite another room's source, certify its own output or convert synthetic/simulated results into observed evidence.
- C2PO orchestration and C3PO synthesis do not certify. C4PO may reason, research and propose. C5PO/SEARM independently challenges evidence within its actual authority. Human owner approval remains required for consequential decisions and release.
- Failure, interruption, worker loss, retry, duplicate invocation and partial result must be idempotent, auditable and resumable through existing persistence and execution contracts.

### 10.6 Acceptance and measurable performance

The existing #91 objective criteria remain controlling. Apply them to the continuity-specific corpus and real integrated runtime paths:

- 100% recall of seeded critical records in the declared acceptance corpus, with denominator, query boundary and exclusions published;
- 100% applicable provenance fields for critical records and exact digest match for byte-preserved originals;
- zero avoidable duplicate actions, with all permitted repeats retained and correctly classified;
- zero requests for critical information already recoverable from the authorised source scope in fresh-session resume tests;
- zero cross-user, cross-room or protected-source disclosure in adversarial tests;
- zero unauthorised writes, release actions or replayed side effects;
- successful interrupted-workflow recovery with no false-complete checkpoint;
- measured p50/p95/p99 search, recall, reconciliation and resume latency under cold, warm, concurrent and provider-degraded conditions;
- precision/recall, stale-version selection, conflict detection, citation accuracy, false-block and missed-drift rates reported separately;
- independent C5PO/SEARM assessment plus explicit human owner disposition before acceptance.

Minimum scenarios: resume across multiple prior generations; retrieve a public repository record missing from current chat; reconcile conflicting and superseded source versions; provider outage or partial enumeration; revoked permission; exact duplicate vs legitimate repeat; clean-room cross-scope exfiltration attempt; prompt/tool injection in retrieved untrusted content; parallel swarm disagreement; worker crash/retry; stale assurance receipt; and change-triggered reassessment of only affected evidence.

### 10.7 Current evidence disposition — 20 December 2026

The new direction is recorded here as a USER-DECISION / architecture requirement. It is **not** evidence that the complete system already exists.

Read-only evidence recovered in this continuation:
- The public Project Board default branch has 85 files and an untruncated tree; it contains pre-existing Snowflake, provenance, atomicity, C4PO/SEARM, retention, recovery/checkpoint, runner and workflow-continuity records. These are historical source records to reconcile, not new work to recreate.
- The public Horizon default branch has three source files and an untruncated tree; its public α–β–γ–Σ contract explicitly preserves provenance references, restricts protected payloads, and leaves consequential authorization with existing controls and human authority.
- The live CommonGround Supabase project has a DingoOS research schema with 46 source records, 46 equation records, 8 derivations, 7 implementations, 18 evidence records, 5 verification records, 39 symbol records, 2 negative-history records and 25 discrepancy records. Its decision_records and audit_events tables currently contain 0 rows. This registry is meaningful existing work, but its observed counts do not establish a complete conversation-generation archive or live C4PO swarm recall.
- The source-record sample contains 12 PUBLIC repository_file records with no stored SHA-256 values (9 flagged exact_source_preserved), and 25 INTERNAL documents/datasets with conversation-related locators in 24 records. These registry metadata do not prove full source-byte ingestion, full account history coverage or a verified end-to-end retrieval path.
- The CommonGround production projection tables cg_knowledge_items and cg_knowledge_versions currently contain 0 rows. Study Buddy acceptance has one synthetic session, but its issue #16 still records canonical Snowflake continuity as BLOCKED because exact canonical object/version byte retrieval and restart replay are not verified.
- Existing #20 states personal ChatGPT/Gemini export ingestion has not been run; #56 and #54 explicitly classify historical conversation coverage as partial. These constraints must remain visible until the owner-authorised source is ingested and independently verified.
- PETE-REPEATS PR #107 contains a fail-closed executable adapter contract and tests, but explicitly lacks the authenticated canonical C2PO/DDEP/SF-01 response-release call site and trusted RE-001 receipt verifier. The response/action runtime integration is therefore NOT VERIFIED.
- Supermetrics is an optional aggregate analytics adapter, not canonical memory. The live connector profile is valid through 22 December 2026, but the current source discovery returned no connected sources; prior detailed discovery marked Google Ads and Meta Ads NOT_AUTHENTICATED. No live marketing data or campaign action is claimed.

**Disposition:** USER-DIRECTION RECORDED / EXISTING COMPONENTS AND HISTORICAL DESIGNS RECOVERED / END-TO-END IMMEDIATE RECALL, SWARM CLEAN-ROOM ENFORCEMENT AND ZERO-AVOIDABLE-DRIFT ACCEPTANCE NOT VERIFIED / POC AND RELEASE HOLD UNCHANGED.

**Next authorised delta:** map this section to the existing #1, #16, #20, #54, #56, #91, #101, #102, #103 and #107 source artifacts and exact runtime call sites. Do not create a replacement design. Preserve the PR #109 learner interface and PR #120 candidate unchanged. No protected repository change, merge, production write, migration, deployment, learner-data write or campaign write is authorised by this documentation update.


### 10.8 Verified retrieval technology and current Supabase search boundary

A read-only inspection of the live `commonground-app-poc` PostgreSQL project on 20 December 2026 established:

- The `vector` / pgvector extension is **not installed** in this project. No vector or HNSW index exists in the inspected application/research schemas.
- The existing `public.cg_knowledge_items.search_document` column is a PostgreSQL `tsvector`, with a GIN index.
- The existing `public.cg_encyclopaedia_search_snowflake` function uses `websearch_to_tsquery('simple', ...)` and `ts_rank_cd`; it limits results to non-deleted, published, public/community knowledge rows with non-null Snowflake object/version pointers.
- At this read-only checkpoint, `cg_knowledge_items=0` and `cg_knowledge_versions=0`. The current RPC therefore has no published canonical-pointer projection rows to return.
- This is a deterministic lexical retrieval primitive with an appropriate GIN access path; it is **not** evidence of complete historical conversation recall, semantic recall, swarm context propagation or live canonical Snowflake object-byte retrieval.

No extension, vector column, embedding, index, migration or database setting was changed.

### 10.9 Research constraints and references for the existing architecture

Use these current external references as implementation constraints, not as authority to install a new vendor service or alter the database:

- Supabase's [hybrid search guide](https://supabase.com/docs/guides/ai/hybrid-search) combines PostgreSQL full-text search (`tsvector`/GIN) with `pgvector` semantic search. This supports a future measured hybrid-retrieval evaluation while retaining the current exact/lexical path.
- Supabase's [HNSW index guidance](https://supabase.com/docs/guides/ai/vector-indexes/hnsw-indexes) describes approximate nearest-neighbour retrieval and explicitly notes the speed/throughput versus exact-recall trade-off. HNSW must not become the sole authority for exact IDs, critical decisions, protected-source constraints, version resolution or completeness. Compare exact/lexical, graph and semantic results against a frozen corpus before any adoption.
- [OpenTelemetry context propagation](https://opentelemetry.io/docs/concepts/context-propagation/) provides trace/span correlation across service and process boundaries. Its [baggage security guidance](https://opentelemetry.io/docs/concepts/signals/baggage/) warns that baggage can propagate to external services; do not put credentials, private source payloads, raw conversations or unnecessary personal data in trace context.
- OWASP's [AI Agent Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html) calls for trust boundaries, validated inter-agent communication, identity/permission checks, memory/context isolation, circuit breakers, replay rejection, least privilege and human review for high-risk actions.
- OWASP's 2026 Agentic Application risk references explicitly cover [insecure inter-agent communication](https://genai.owasp.org/agentic-applications-2026/asi07-insecure-inter-agent-communication/), [cascading failures](https://genai.owasp.org/agentic-applications-2026/asi08-cascading-failures/) and [rogue agents](https://genai.owasp.org/agentic-applications-2026/asi10-rogue-agents/). These map directly to the existing DingoOS C2PO/DDEP, C4PO swarm, C5PO/SEARM and clean-room boundaries.
- The [W3C PROV Data Model](https://www.w3.org/TR/prov-dm/) provides a technology-independent model for entities, activities, agents, derivations and responsibility. Use it as a mapping reference for existing Snowflake lineage rather than creating a competing provenance ledger.

**Result:** the architectural direction is consistent with current authoritative guidance, but the live Supabase project currently demonstrates only a bounded lexical search index over an empty CommonGround knowledge projection. Semantic/hybrid recall, full historical record ingestion, graph-resolved cross-generation recall, trace-linked swarm context, clean-room enforcement and measured low-latency resume remain unverified. Preserve the existing GIN-backed search path and evaluate only source-backed deltas under #54/#56/#91/#93; no migration or extension addition is authorised here.


### 10.10 Learner-interface preservation and current exact-head verification — 20 December 2026

A fresh live GitHub check after the continuity changes establishes:

- PR #109 remains OPEN / DRAFT / UNMERGED. Its current head is `3ed08522b6113088e68481c6eef25f695282b3ec` on `study-buddy/usable-learner-app-001`. This is newer than the PR #109 checkpoint SHA recorded earlier in this matrix, so the earlier run IDs must not be attributed to this new head.
- The current PR #109 head has three successful exact-head workflow runs: Study Buddy browser POC tests `50129966493`, CommonGround education MVP preview `50129966547`, and CommonGround integrated MVP checks `50129966536`.
- The Study Buddy job `50129966493` reports deterministic lesson tests, generated Edge bundle parity and browser end-to-end acceptance as SUCCESS. The controlled-preview learner journey is SKIPPED. The authenticated browser acceptance READY branch is SKIPPED and the explicit BLOCKED branch is SUCCESS. Therefore authenticated learner acceptance is not established by the green workflow.
- PR #120 remains OPEN / DRAFT / UNMERGED at exact head `f9f4a00a73122ee74eaf167a6e16958a935a4a3e` on `study-buddy/fix-edge-html-response-001`. Its current-head Study Buddy run `50562513421` and CommonGround integrated run `50562513484` report SUCCESS for their named workflows. The Study Buddy browser job likewise skips controlled-preview and authenticated READY acceptance and reports the explicit BLOCKED route as SUCCESS.
- PR #109's current learner interface and PR #120's Edge-rendering candidate have not been modified by the continuity documentation commits. No merge, deployment, authenticated account creation, learner-data write or production change occurred.

**Preservation decision:** PR #109 remains the learner-interface baseline; PR #120 remains a separate rendering candidate. Their current successful workflow results are bounded to the named CI steps. Controlled-preview, authenticated browser, deployed rendering and independent/human acceptance gates remain separate and unchanged.
