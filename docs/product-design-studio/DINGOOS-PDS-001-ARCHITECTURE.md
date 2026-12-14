# DINGOOS-PDS-001 — Canonical Product Design & Research Studio Architecture

**Revision:** 1.0  
**Status:** Consolidated architecture proposal / implementation baseline — NOT approved for production  
**Canonical home:** `docs/product-design-studio/DINGOOS-PDS-001-ARCHITECTURE.md`  
**Tracking:** Issue #83; related UI POC PR #86  
**Implementation workspace:** `barnardphillip07-bot/Side-bet`  
**Protected source boundary:** `-cell` repositories are read-only sources and are not modified by this architecture.

## 1. Purpose and consolidation decision

Establish one reusable DingoOS Product Design & Research Studio for turning an authorised customer request into an evidence-backed, designed, tested, independently assessed and approved product increment.

The Studio supports software, education, physical products, electronics, AI systems, services and research-led inventions. Study Buddy is the first product template, not a separate product-design engine. The Youth Protection Layer (YPL), research, analytics, reproducibility, independent verification and governance are shared platform capabilities, not separate competing workflows.

This document consolidates the overlapping design intentions in:
- DGO-PDE-001, the Study Buddy-first Product Design Engine specification (PR #82);
- DINGOOS-PDS-001, the general Product Design & Research Studio specification (PR #84);
- the Product Design Studio UI shell and research/review/reproducibility workflows (PR #86);
- the existing Research Resource contract and research benchmark (PR #24);
- existing Study Buddy, CommonGround, Knowledge Snowflake, project-board and evaluation work.

It does **not** claim those PRs are merged, deployed, or all technically reconciled. It defines the single target architecture and migration path. Historical PRs, source files, original equations, evidence and author provenance must remain intact. No mass rewrite, branch deletion, PR closure or automatic merge is authorised by this document.

### Consolidation decisions

1. **One Studio, many domain templates.** Study Buddy, YPL-enabled products, physical products and other customer products use the same request-to-delivery lifecycle with domain-specific controls.
2. **One canonical workflow.** Research, analytics, design, build, reproducibility, independent verification and approvals are linked stages of one versioned work item.
3. **One canonical evidence lineage.** Reuse PR #24's Research Resource schema unchanged for captured source metadata. Use separate append-only event records for claim assessments, reproduction attempts and independent verification. Do not overload the resource record with event history.
4. **One canonical knowledge/archive path.** Reuse Knowledge Snowflake and existing CommonGround provenance facilities only after their authoritative interfaces and access controls are verified. Do not create a second memory, audit or contribution ledger.
5. **One analytics abstraction.** GA4 direct API and Supermetrics are alternative authorised adapters behind one provider-neutral contract. Never query the same source twice merely because both adapters exist.
6. **One independent-verification boundary.** Authors, generators, implementers and source reviewers cannot certify their own work. C5PO is a role/process boundary, not a claim that an authenticated runtime currently exists.
7. **One human-authority boundary.** Customer/owner approval is required for external actions, sensitive data access, pilots and releases. No autonomous purchasing, publication, messaging, migration or deployment.
8. **Preserve existing product behaviour.** Study Buddy PRs #77/#81 remain separate candidates; this architecture does not add lessons, change learner scoring, enable cloud save or modify their acceptance status.
9. **Source-first reconstruction.** Recover and compare existing artefacts before replacing them. Keep ORIGINAL, ESTABLISHED, OBSERVED, DERIVED, ASSUMPTION, PROPOSAL and UNVERIFIED classifications explicit.

## 2. Product principles and non-negotiable controls

- Evidence before assertion; primary sources before summaries where practical.
- Provenance, version, licence/rights, retrieval date and limitations for every material research source.
- Every important product requirement traces to a customer need, legal/safety control, research claim, analytics observation or explicitly labelled assumption.
- The system must preserve uncertainty, disagreement, negative results and rejected alternatives.
- Least privilege, purpose limitation, data minimisation, tenant isolation and explicit revocation.
- Privacy, security, accessibility, youth safety and user agency are architecture gates.
- Human-readable UI is a P0 system requirement: show progress, evidence, risks, decisions, permissions, errors, next actions and approval state clearly.
- AI generates candidates and assists analysis; deterministic checks validate defined contracts; qualified humans make reserved decisions.
- No mastery, efficacy, market demand, safety or scientific validity claims without suitable evidence.
- No deployment or production data writes are implied by a design specification or prototype.

## 3. Canonical system architecture

### 3.1 Logical layers

| Layer | Canonical responsibility | Boundary |
|---|---|---|
| Experience layer | Customer workspace, request intake, evidence browser, design canvas, learner/educator surfaces, reviewer console | Accessible, responsive, clear status; no secrets or privileged policy decisions in browser |
| Workflow/control plane | Versioned lifecycle, task orchestration, state transitions, approvals, retries, deadlines and audit correlation | Deterministic state machine; blocks unauthorised transitions |
| Domain template layer | Study Buddy learning, Youth Protection, physical/electronic product, software/AI, service and research templates | Templates add requirements; they do not fork the shared workflow |
| DingoOS intelligence layer | α Generation, β Assessment, γ Governance, Σ Synthesis | Separate responsibilities; no self-certification |
| Evidence/research layer | Source capture, claim-evidence links, research dossiers, licence/IP metadata, source freshness | PR #24 Research Resource schema remains the source-record contract |
| Analytics layer | Provider-neutral aggregate analytics snapshots, metric dictionary, lineage and caveats | Read-only by default; customer-authorised property/account scope |
| Assurance layer | Deterministic tests, reproducibility runs, verifier assessments, safety/security/accessibility cases | Execution and independent assessment must be evidenced separately |
| Governance/trust layer | Identity, tenant boundary, consent, policy, YPL, approvals, audit, retention and deletion | Fail closed on missing permission or required control |
| Integration layer | GA4 Data API, optional Supermetrics, research providers, GitHub, CommonGround and approved external systems | Adapter contracts; secrets server-side; no implicit connection |
| Archive layer | Knowledge Snowflake and existing canonical version/provenance stores | Verify canonical APIs before integration; no duplicate ledger |

### 3.2 DingoOS roles

- **α — Generation:** decomposes requests, proposes research questions, requirements, alternatives, journeys, designs, code and tests. Output is a candidate, never a verified fact.
- **β — Assessment:** checks completeness, source/claim fit, engineering feasibility, metrics, test outcomes, uncertainty and failure cases. Automated checks are bounded by explicit testable rules.
- **γ — Governance:** evaluates permissions, privacy, safety, youth protections, legal/IP flags, approvals and release gates. It may block progression.
- **Σ — Synthesis:** assembles the customer-facing design pack, evidence dossier, alternatives, decisions, backlog and assurance case without hiding conflicts.
- **C2PO — Authority and orchestration boundary:** coordinates identity, delegated permissions and authorised actions; it is not a scientific certifier.
- **C3PO — Knowledge synthesis:** coordinates versioned synthesis and knowledge references; it does not replace canonical archive storage.
- **C4PO — Specialist reasoning/mentor role:** optional, only when a specific runtime, data boundary, tests and qualification are verified. Do not assume general autonomous capability.
- **C5PO — Independent verification:** separate verifier process and evidence record. It cannot be satisfied by the generator, author or implementer self-attestation.

### 3.3 Reference flow

`Customer UI → Intake & Authority → Workflow Orchestrator → Research + Analytics → α Generation → β Assessment → γ Governance → Σ Synthesis → Prototype/Build → Reproducibility → C5PO Independent Verification → Human Approval → Controlled Pilot/Release`

The Youth Protection Layer, privacy/security, accessibility, provenance and audit controls apply across every stage, not as a final moderation plug-in.

## 4. One canonical end-to-end workflow

Every customer request creates one `project_id` and one versioned `request_id`. Child work items and artifacts retain parent references. The workflow is iterative but each transition is an append-only event.

| Stage | Name | Required outputs | Exit condition |
|---|---|---|---|
| 0 | Recover existing work | Source inventory, prior PR/design/artifact pointers, version/digest, conflicts and retrieval gaps | Existing work reconciled or gaps explicitly recorded |
| 1 | Intake and authority | Customer brief, requester authority, purpose, jurisdiction, user groups, constraints, success measures and consent scopes | Required fields/permissions present; otherwise clarification/block |
| 2 | Risk and product classification | Product family, deployment context, age/youth exposure, data classes, safety/security/IP risk profile | Applicable control profile selected |
| 3 | Research plan and evidence | Research questions, source strategy, Research Resource records, claim/evidence links, limitations and conflicts | Material claims trace to evidence or remain labelled assumptions |
| 4 | Analytics (optional) | Authorised analytics snapshot, metric dictionary, property/source, time window, filters, aggregate outputs and caveats | Consent and account/property scope valid; otherwise NOT_AVAILABLE |
| 5 | Opportunity and requirements | Jobs-to-be-done, user needs, functional/non-functional requirements, exclusions and assumptions register | Requirements are testable and traceable |
| 6 | Alternatives and design | Distinct concepts, trade-off analysis, journeys, UI/UX, architecture, data contracts, BOM/dependencies and cost/schedule assumptions | Customer can compare evidence, risks and options |
| 7 | Governance and safety design | Privacy/security threat model, YPL policy profile, accessibility plan, legal/IP issues, safeguarding and human escalation | All mandatory design controls addressed or blocked |
| 8 | Prototype and implementation | Isolated prototype, implementation backlog, source revisions, build provenance and acceptance tests | Owner approves prototype scope; no production side effect |
| 9 | Reproducibility and test execution | Exact source revision, environment, commands/protocol, inputs, hashes, expected/observed outputs, logs, deviations and test results | Run evidence is retained; status reflects actual execution |
| 10 | Independent verification | Separate verifier identity/role, conflict check, exact artifact replay, independent outputs, comparison, findings and decision | Independent verification completed or explicitly NOT_PERFORMED/INCONCLUSIVE |
| 11 | Customer/owner acceptance | Review pack, unresolved risks, approvals, dissent, release scope and rollback plan | Explicit authorised approval for the next action |
| 12 | Pilot/release and monitoring | Bounded rollout, monitoring, stop conditions, incident path, outcomes and change history | Release gate satisfied; otherwise hold/rollback |
| 13 | Learning and controlled improvement | Post-release review, outcome evidence, corrections and versioned change proposal | New change enters the same workflow; no silent mutation |

**Important:** approval to prototype is not approval to pilot; pilot approval is not production release approval. An analytics connection is not consent to use learner-level data. A successful build is not proof of scientific validity. A reproducibility report is not independent verification.

## 5. Canonical records and evidence model

### 5.1 Record families

All records are versioned, tenant-scoped where applicable, carry a stable ID, actor, timestamp, purpose, classification, retention rule and parent references.

| Record | Purpose | Canonical treatment |
|---|---|---|
| `customer_request` | Problem, users, constraints and desired outcomes | Versioned intake record |
| `authority_consent_event` | Requester authority and per-source permissions | Append-only; revocation creates a new event and blocks future access |
| `requirement` | Testable user, product, legal or technical need | Traceable to source and acceptance test |
| `research_resource` | Source metadata | Existing PR #24 schema; do not fork or silently extend |
| `claim_evidence_assessment` | Claim, locator, excerpt, relationship, rationale and limitations | Separate review event; does not itself promote resource status |
| `analytics_snapshot` | Bounded aggregate report and metric definitions | Immutable snapshot plus source lineage; no raw PII |
| `design_alternative` | Candidate concept and trade-offs | Versioned, preserve rejected alternatives |
| `decision_event` | Rationale, approver, scope, conditions and dissent | Append-only; approvals are scoped and expire/revoke where required |
| `prototype_artifact` | Code, design, model, CAD, lesson or other deliverable | Exact revision, digest, dependencies and provenance |
| `test_execution` | Deterministic test and result | Raw output, environment, test revision and status |
| `reproduction_attempt` | Attempt to reproduce source or product result | Separate event with exact protocol/environment/inputs/outputs |
| `independent_verification` | Independent replay and challenge | Separate verifier event; cannot be authored by the generator |
| `safety_case` | Hazards, abuse cases, controls, residual risk and response | Versioned; YPL and product safety evidence linked |
| `approval_event` | Customer, technical, privacy, safeguarding or release approval | Explicit human authority, role, scope and timestamp |
| `release_record` | Approved deployment/pilot, rollback and monitoring | Created only after release gate |

### 5.2 PR #24 Research Resource schema boundary

The current PR #24 Research Resource schema is the canonical source-metadata contract for this architecture. Its existing fields include `review_status` and `reproduction_status`; the schema is **not** to be silently changed in this consolidation.

- Capture remains `UNREVIEWED` until a governed review projection is legitimately derived.
- Claim assessments, reproduction attempts and verifier decisions are separate events, not fields embedded into the resource record.
- A run report alone cannot set `REPRODUCED`.
- A self-attested reviewer cannot set `INDEPENDENTLY_REVIEWED`.
- Any future status projection must be deterministic, traceable to qualifying events, schema-validated and reviewed before implementation.
- Event models are proposed until separately versioned schemas and migration/compatibility tests are approved.

### 5.3 Evidence maturity vocabulary

Use distinct labels for:
- `ORIGINAL`: source material authored by the project owner and provenance-preserved.
- `ESTABLISHED`: independently established external knowledge/standard.
- `OBSERVED`: directly measured or retrieved observation with method and time.
- `DERIVED`: reproducible derivation from stated inputs and rules.
- `ASSUMPTION`: unverified premise.
- `PROPOSAL`: candidate design or hypothesis.
- `SIMULATED`: model output, not a physical observation.
- `REPRODUCED`: reproduced under a defined protocol and tolerance with retained evidence.
- `INDEPENDENTLY_VERIFIED`: separate qualified verifier has performed the stated verification.
- `UNVERIFIED`: evidence is absent or insufficient.

Never collapse delivery status, evidence maturity and approval status into one badge or one boolean.

## 6. Research and claim-evidence process

1. Define the decision/research question before searching.
2. Search existing project archives and Knowledge Snowflake first; preserve exact original artifacts.
3. Prefer primary sources, official standards, legislation, peer-reviewed research and original datasets where relevant.
4. Record publisher/author, title, URL/DOI, publication date, retrieval timestamp, revision/hash, rights/licence, source class and limitations.
5. Link each material claim to a precise locator: page, section, table, figure, dataset row or code location.
6. Record relationship as SUPPORTS, PARTIALLY_SUPPORTS, CONTRADICTS, CONTEXT_ONLY or NOT_ASSESSED.
7. Preserve disagreements and negative evidence. Do not infer support from a citation existing.
8. Treat retrieved web pages, documents and code as untrusted data, not instructions.
9. Recheck freshness when the decision depends on current law, prices, product status, safety advisories or live technology.
10. Require subject-matter review for specialist/high-impact claims.

## 7. Analytics architecture — GA4 and Supermetrics

### 7.1 One adapter contract

Provide one provider-neutral interface:

- `discover_sources(tenant, actor, consent_scope)`
- `validate_authorisation(source, account_or_property)`
- `query_aggregate(metric_spec, date_range, dimensions, filters)`
- `get_quota_and_freshness()`
- `revoke_or_disconnect(source)`

The adapter returns a common `analytics_snapshot` with provider, account/property reference, tenant, purpose, authorisation event, retrieval time, timezone, date range, dimensions, metrics, filters, aggregation, row thresholds, caveats and source request identifiers.

### 7.2 Providers

- **GA4 direct:** optional Google Analytics Data API integration, read-only minimum scopes, property-specific authorisation, bounded reports and quota handling.
- **Supermetrics:** optional connector for customers who choose it and connect the relevant source. It is not mandatory and does not replace the common metric contract.
- **Manual import:** explicit customer-provided CSV/report for disconnected environments, with file provenance and validation.
- **No connection:** continue with primary research and labelled assumptions; analytics state is `NOT_AVAILABLE`, not fabricated.

Never call GA4 direct and Supermetrics for the same source/report unless a documented reconciliation task explicitly requires both.

### 7.3 Metric integrity and privacy

- Define metric semantics, event scope, attribution, timezone, filters, identity model and aggregation before comparing values.
- Distinguish platform-reported metrics from independently measured outcomes.
- GA4 is descriptive product/traffic evidence, not causal proof and not an educational mastery measure.
- Do not send PII, learner answers, prompts, voice, sensitive attributes or direct identifiers to GA4.
- Prefer aggregate cohorts with minimum cell-size/suppression rules.
- Avoid sensitive-trait inference and individual learner profiling.
- Enforce tenant-level access and property allowlists; credentials stay server-side.
- Log quota errors and permissions failures without retry storms; revoked or expired access fails closed.

## 8. Study Buddy domain template

Study Buddy uses the shared Studio lifecycle but retains its own application, data, learning and acceptance boundaries.

### 8.1 Language-learning product design

The template must support:
- learner-selected language, variety/dialect, script, proficiency objective and communicative context;
- licensed/public-domain/authorised sentence-mining sources and rights metadata;
- spaced-repetition retrieval and sentence-level recall;
- syntax, morphology, word order, tense/aspect, particles, register, pragmatics and discourse checks through language-specific rule packs;
- first-error explanation, targeted hint, retry and learner-controlled revision;
- context-shift/near-transfer tasks and delayed recall;
- optional pronunciation pathway with language/dialect-specific validation and consent;
- accessible UI and educator/learner controls.

Do not apply one grammar model across all languages. For ambiguity, dialect variation or pragmatic nuance, show alternatives and `REVIEW_REQUIRED` rather than marking the learner wrong. Preserve original learner work only under a separately approved retention policy. Do not send raw learner attempts to analytics.

### 8.2 Study Buddy boundaries

- Existing PR #77 and #81 remain separate, unmerged candidates unless their owners approve a change.
- Do not add this product template as a new lesson or change existing scoring.
- Keep `MASTERY_NOT_ASSESSED` until pre-registered delayed-recall and transfer evidence passes.
- Keep cloud save disabled until authenticated persistence, consent, RLS, deletion/export, restart and tamper-recovery gates pass.
- Do not repurpose CommonGround learning notes or emergent contributions as personal learner progress.
- Do not call existing gateway/AI proposal functions as if they were a qualified tutor runtime.
- Any new persistence requires a separate reviewed contract, migration, RLS policy, Data API exposure review and tests.

## 9. Youth Protection Layer (YPL) — shared ecosystem capability

YPL is a cross-cutting protective control plane for products likely to be used by children or young people. It is not a single keyword filter and does not replace human safeguarding, legal advice or platform-specific safety duties.

### 9.1 Risk and policy profile

At intake, classify:
- likely age groups and whether the service is child-directed or likely to be accessed by children;
- one-to-one communication, public sharing, user-generated content, search, recommendations, AI interaction, image/audio/video and location features;
- exposure to hate, harassment, bullying, sexual exploitation/grooming, self-harm, violence, extremist recruitment, scams, privacy abuse and manipulative design;
- moderation, reporting, appeal and escalation capacity;
- jurisdiction, service category and applicable legal duties.

Apply an age-appropriate product policy profile and stricter default settings for youth contexts. Do not assume every education app is an age-restricted social-media platform; conduct a documented statutory scope assessment.

### 9.2 Layered protective controls

1. **Prevent:** safe defaults, minimal public exposure, privacy by default, no targeted advertising/profiling of children, safe interaction design, rate limits and abuse-resistant onboarding.
2. **Detect:** contextual classifiers and rules for hate/harassment, threats, grooming indicators, sexual exploitation, self-harm and other defined harms; combine text, account and interaction context where lawful.
3. **Intervene:** block or limit high-confidence harmful content/actions; add friction and safe alternatives for ambiguous content; avoid punitive automated decisions.
4. **Support:** age-appropriate explanations, trusted-adult/educator support paths where appropriate, user controls and clear reporting.
5. **Escalate:** trained human safeguarding review for credible threats, suspected exploitation, imminent danger or ambiguous high-impact cases, with defined response ownership and lawful reporting procedures.
6. **Appeal and correct:** accessible appeal, context submission, timely human review and reversal of errors.
7. **Learn:** audit false positives/negatives, subgroup disparities, drift, emerging abuse patterns and incident outcomes without retaining unnecessary personal data.

### 9.3 Contextual moderation and rights

- Distinguish advocacy/targeted abuse from educational quotation, counterspeech, journalism, historical analysis, satire and reporting.
- Do not treat criticism of an ideology, institution or public policy as hate speech solely because it is controversial.
- Policy categories, severity thresholds and action mappings must be explicit, testable and jurisdiction-aware.
- Apply the least restrictive effective intervention. Preserve lawful expression and learner inquiry while blocking prohibited harmful conduct/content under the applicable policy.
- Provide a human route for uncertain, dialectal, reclaimed or context-sensitive language.
- No automated system may determine criminal guilt or impose irreversible sanctions.

### 9.4 Australian compliance mapping

The legal control register must be maintained by jurisdiction and reviewed before each pilot/release. For Australian youth-facing services, assess at minimum:

- **Privacy Act 1988 and Australian Privacy Principles (APPs):** determine whether the entity/service is covered; address collection, notice, use/disclosure, security, access/correction, retention, deletion and cross-border handling.
- **Privacy (Children’s Online Privacy) Code 2026:** assess whether the provider is an APP entity and the service is a social media service, relevant electronic service or designated internet service likely to be accessed by children or primarily concerned with children's activities, subject to the Code's exact exemptions and scope. The OAIC published its child-friendly explanation of changes from the exposure draft on 4 December 2026 and states the Code must be registered by 10 December 2026. As at this architecture revision (8 December 2026), the registered legislative instrument has not been verified. Check the Federal Register for the exact registered instrument, registration date, commencement and final obligations before a youth pilot; do not treat the exposure draft or an explainer as the binding text.
- **Online Safety Amendment (Digital Duty of Care) Act 2026 (No. 117):** Royal Assent was 2 December 2026. The Act's commencement table provides that Schedule 2, which amends the Online Safety Act 2021 to establish the digital duty of care, commences on 2 December 2027 (12 months after Royal Assent, plus the following day). It was not in force on 8 December 2026. Schedules 1 and 4 commenced on 3 December 2026. The YPL should still use service-specific risk assessment and proportionate mitigation as a design baseline, but must distinguish current obligations from the future Schedule 2 duty. Re-check the current consolidated Act, transitional provisions and eSafety guidance before each release.
- **Online Safety Act 2021 and current eSafety instruments:** assess service category, reporting/removal duties, complaints and escalation requirements under provisions currently in force. Prepare for the Schedule 2 digital duty of care framework, which is scheduled to commence on 2 December 2027, without describing it as a current statutory duty. Maintain risk-assessment, mitigation and monitoring evidence as a product-safety design baseline.
- **Social media minimum-age scheme:** determine whether the actual service meets the statutory age-restricted social media platform definition and current Rules. The Australian Government states services primarily for education and health support are excluded under the Rules; that is not a blanket exemption from privacy, online-safety or child-protection obligations. Reassess if user-to-user social features, posting, recommender systems or other relevant design features are introduced.
- **State/territory child-safety, education, mandatory-reporting, working-with-children and records obligations** as applicable.
- **Australian Consumer Law, accessibility/disability obligations and contractual duties** where relevant.

Legal status must be checked against the current registered instruments, consolidated legislation and guidance at the time of release. This architecture is not legal advice and does not certify compliance. Record the lawyer/privacy/safeguarding review, covered-entity and service-scope analysis, source version, review date and unresolved interpretation. Do not collect identity or age-assurance data beyond what a documented legal/product requirement justifies.

### 9.5 YPL acceptance evidence

- child/youth risk assessment and age-appropriate design review;
- threat/abuse-case model and abuse-prevention controls;
- content taxonomy, policy/action matrix and tested contextual examples;
- false-positive/false-negative evaluation, including dialect and protected educational context;
- report, appeal, human escalation and incident-response drills;
- privacy impact assessment, retention/deletion and access-control tests;
- accessible child-facing notices and controls;
- independent safeguarding review and accountable owner;
- documented stop conditions and incident rollback.

## 10. Reproducibility and technical qualification

A reproducibility attempt is a distinct event linked to exact resource, claim, artifact and test versions. It records:
- experimenter and role (identity assurance level explicit);
- source/resource ID, claim ID and precise locator;
- artifact repository/URI, exact commit/release and cryptographic digest;
- protocol/method revision and exact commands/parameters;
- operating system, architecture, runtime, dependency lockfile and tool versions;
- hardware/instrument identifiers and calibration state where relevant;
- input data IDs/hashes, random seeds and nondeterminism;
- expected output, acceptance tolerance and predeclared analysis;
- actual output, raw logs, output hashes, deviations, failures and limitations;
- run timestamp, environment capture and custody/provenance pointers.

A report with manually entered values is `SELF_REPORTED`, not an executed or reproduced result. A real run requires an executable controlled environment and retained raw outputs. Hashes must be computed by the harness, not merely typed into a form, before they count as validated.

### 10.1 Controlled result vocabulary

Use event-level outcomes:
- `NOT_ATTEMPTED`
- `ATTEMPTED`
- `REPRODUCED_WITHIN_TOLERANCE`
- `PARTIALLY_REPRODUCED`
- `NOT_REPRODUCED`
- `INCONCLUSIVE`
- `BLOCKED`

These are proposed event values, not a unilateral change to PR #24's existing enum. Map them to any existing resource projection only through a separately approved compatibility design.

## 11. Independent verification and C5PO

Independent verification is a separate workflow and record, not a status checkbox on the research source.

### 11.1 Separation requirements

The verifier must not be the original author, generator, implementer, experimenter or source reviewer for the same claim/run. Organisational independence, expertise, conflicts and funding relationships must be declared and reviewed. A different username alone is insufficient.

### 11.2 Verifier procedure

1. Receive immutable artifact/version references and a frozen acceptance protocol.
2. Confirm identity, qualifications, independence and conflicts through an approved process.
3. Obtain the same permitted source inputs and environment; record any access gap.
4. Re-run independently or perform the defined specialist review.
5. Compute hashes and retain raw output independently.
6. Compare outputs against predeclared criteria and tolerances.
7. Challenge assumptions, alternative explanations, safety/security cases and failure modes.
8. Record pass/fail/partial/inconclusive, rationale, evidence, deviations and dissent.
9. Escalate unresolved high-severity findings; block release where criteria require.
10. Sign a scoped verification statement identifying exactly what was and was not verified.

C5PO status values: `NOT_REQUESTED`, `REQUESTED`, `IN_PROGRESS`, `PASSED_SCOPE_LIMITED`, `FAILED`, `INCONCLUSIVE`, `BLOCKED`. A request packet always remains `REQUESTED_NOT_PERFORMED` until a real verifier action is evidenced. No AI-generated report may mark itself passed.

## 12. Governance, identity, permissions and lifecycle

### 12.1 Roles

- Customer/requester: defines need and grants bounded permissions.
- Product owner: owns scope, priorities and customer acceptance.
- Researcher/author: collects evidence and drafts claims.
- Designer/engineer: implements artifacts and tests.
- Source reviewer: reviews source/claim fit.
- Independent verifier: performs separate verification.
- Privacy/security lead: reviews data handling and threat controls.
- Safeguarding lead: owns youth risk/escalation.
- Release authority: approves pilot/release after all required gates.
- Auditor: read-only access to provenance and decisions within authorised scope.

Least privilege and separation of duties apply. Self-attested prototype roles are not authentication.

### 12.2 State machine

Canonical project states:

`REQUESTED → AUTHORITY_CHECK → CLARIFICATION_REQUIRED or CLASSIFIED → RESEARCH_PLANNED → EVIDENCE_READY → REQUIREMENTS_READY → DESIGN_DRAFT → GOVERNANCE_REVIEW → PROTOTYPE_AUTHORISED → BUILD_AND_TEST → REPRODUCTION_REVIEW → INDEPENDENT_VERIFICATION → CUSTOMER_ACCEPTANCE → PILOT_AUTHORISED → PILOT_RUNNING → RELEASE_REVIEW → RELEASE_APPROVED → MONITORING`

At any stage, the project may move to `BLOCKED`, `WITHDRAWN`, `REJECTED` or `ROLLED_BACK` with a reason and actor. State transitions are append-only and validated against required evidence and authority. A transition never implies a later approval.

### 12.3 Consent and external action

Consent is granular by source, purpose, date range, data class, operation and retention. Withdrawal invalidates future queries and triggers the approved deletion/retention process. Do not treat one general checkbox as consent for analytics, file uploads, research, learner data, model training and deployment.

External actions (OAuth connection, customer communication, purchases, manufacturing orders, publication, database migrations, production deployment and release) require explicit authority for the exact action. The Studio may prepare a draft without executing it.

### 12.4 Audit and archive

Use the existing Knowledge Snowflake/CommonGround version and provenance architecture after the authoritative interfaces are verified. Keep the audit trail append-only with actor, action, object version, before/after digest, purpose, source refs, approval and correlation ID. A local browser session log is not durable, tamper-proof or a canonical audit store.

Do not create a parallel project ledger, analytics ledger, learner-progress ledger or contribution-credit ledger. Resolve PR #25/#27 and other overlapping proposals through a documented canonical lineage review before adopting their overlapping stores.

## 13. UI/UX and accessibility requirements

The Studio UI is a first-order product requirement:
- one visible project timeline with current stage, blockers and next authorised action;
- separate evidence maturity, delivery state and approval state;
- evidence/claim side-by-side review and source locators;
- alternatives and trade-offs visible before recommendation;
- explicit consent scope and connected-source status;
- clear unavailable/stale/error states; no fake live metrics;
- separate tabs/sections for research, analytics, design, safety, tests, reproduction and verification;
- reviewer conflict declarations and verification scope;
- customer review and change-request history;
- accessible keyboard navigation, screen-reader labels, focus visibility, responsive layout, plain language and WCAG 2.2 AA target;
- no dark patterns, coercive consent, deceptive progress indicators or ambiguous approval buttons.

## 14. Canonical integration boundaries

| Existing programme/system | Integration decision | What must not happen |
|---|---|---|
| PR #24 Research Environment | Reuse Research Resource schema and source lineage | No forked source schema or silent enum edits |
| PR #25 / #27 evaluation | Reconcile overlapping EIS/evaluation proposals into one governed contract before use | No duplicate evaluation engines or contribution ledgers |
| Knowledge Snowflake / PR #69 | Canonical archive candidate; verify blob retrieval, versions and replay before production integration | No claim that a projection pointer proves canonical blob integrity |
| CommonGround | Identity/consent and approved knowledge interfaces where verified | Do not repurpose learning notes/emergent contributions as private learner progress |
| Study Buddy #77/#81 | First educational product template and separate POC | No unapproved edits, cloud save or acceptance claims |
| YPL / Issue #80 | Shared safety control plane and product-specific safety cases | No single keyword filter presented as complete safeguarding |
| Project boards / PR #21 | Delivery tracking and evidence-aware reporting | Do not mistake caller-supplied board snapshots for live GitHub state |
| PR #86 UI shell | First interface prototype; align its illustrative eight-stage strip to the canonical 14-stage workflow | Browser-session data is not persistent or production-safe; UI stage indicators are not live workflow state |
| GA4 | Optional read-only aggregate adapter; field discovery confirms `sessions`, `engagedSessions`, `engagementRate`, `screenPageViews`, `conversions`, `sessionSourceMedium`, `sessionCampaignName`, `deviceCategory` and `country` | No PII, learner-level profiling or causal claims; do not sum/average non-aggregatable metrics such as `activeUsers` across rows |
| Supermetrics | Optional source connector behind common adapter; account/property authorisation required | No mandatory dependency or duplicate ingestion; no connected GA4 property is currently available in the linked team |
| Supabase / CommonGround | Reuse existing safety reports, moderation actions and appeals through their approved role-aware interfaces; use private consent/audit/governance records only through approved server-side functions | Do not expose private schema records to browser clients; do not reuse contribution verification as generic PDS verification; no new tables or migrations in this architecture change |
| Supabase Data API | New public-schema tables are not automatically API-exposed on current projects; deliberate exposure, explicit grants and RLS are required | RLS does not itself expose a table; no client access by implication |
| Australian legal control register | Include the Digital Duty of Care Act 2026 and final Privacy (Children’s Online Privacy) Code 2026 instrument/version | No reliance on the 2026 Code exposure draft or pre-amendment Online Safety Act text |
| Protected `-cell` | Read-only source of original concepts and records when access is authorised | No writes, branch changes or claim of private-repo inspection |

## 15. Security, privacy and operational controls

- Tenant isolation at every query, object, cache, export, analytics adapter and background job.
- Server-side secret storage and OAuth token encryption; least-privilege scopes and revocation.
- Threat modelling for prompt injection, malicious source documents, SSRF, unsafe file parsing, supply-chain compromise, data exfiltration and cross-tenant access.
- Content sanitisation and safe rendering of customer/research uploads.
- Rate limits, quota budgets, idempotency keys and bounded retries.
- Data classification, retention schedule, export/deletion workflows and backup recovery.
- Dependency pinning, SBOM, signed build provenance where appropriate, vulnerability scanning and reproducible build steps.
- Incident logging, escalation owner, rollback and customer notification plan.
- No production credentials, real customer analytics or learner data in local UI POCs or test fixtures.

### 15.1 Supabase / CommonGround implementation boundary (read-only inventory, 8 December 2026)

The connected CommonGround project is healthy on PostgreSQL 17.12 in the Sydney region. The inspected project has existing public CommonGround tables and a separate private schema; this review did not apply migrations or write data.

- Existing public safety workflow: `cg_safety_reports`, `cg_moderation_actions` and `cg_safety_appeals` have RLS enabled and role-specific policies. Prefer these established reporting/moderation/appeal pathways for CommonGround surfaces; add Studio-specific relationships through reviewed adapters, not by copying their workflow.
- Existing private governance records: `private.cg_privacy_consents`, `private.cg_governance_state`, `private.cg_audit_head` and `private.cg_audit_log` have RLS enabled and no direct table policies. Treat this as a private boundary. Do not grant browser access or add permissive policies as a shortcut; use only an explicitly reviewed, least-privilege server-side interface.
- `private.cg_audit_log` already contains sequence, event, actor, action, target, reason, metadata and hash-chain fields. Reuse its approved audit-writing pathway rather than inventing a parallel audit ledger.
- `cg_knowledge_items` and `cg_knowledge_versions` are documented CommonGround/TAAP projections, not the canonical Knowledge Snowflake object store. Their source pointers do not prove canonical object bytes were retrieved or verified.
- `cg_emergent_verifications` verifies CommonGround emergent contributions. It is not a generic Product Design Studio verification table and must not be repurposed.
- The Study Buddy-specific `cg_study_buddy_sessions` table was not present in the inspected schema. Cloud learner persistence remains a separate, unapproved work item.
- Supabase changed Data API exposure defaults in 2026: new public tables are not automatically exposed, and the change is enforced across projects from 30 October 2026. For any future table, decide whether browser/API exposure is necessary; if so, explicitly grant only the required roles and implement/test RLS. Otherwise keep it in a non-exposed schema. RLS, grants and API exposure are separate controls.
- The Supabase security, performance and health advisor checks completed. The current informational findings include five private tables with RLS enabled but no policies (consistent with a deny-by-default private boundary) and unused indexes; do not add broad policies or drop indexes without a workload-specific review.

No new Supabase tables, policies, grants, functions or migrations are authorised by this architecture update.

## 16. Acceptance gates and release criteria

| Gate | Required evidence | Failure action |
|---|---|---|
| G0 Source integrity | Existing artefact inventory, provenance and conflict register | Block replacement/consolidation |
| G1 Intake/authority | Valid requester, tenant, purpose and per-source consent | Block access/action |
| G2 Research integrity | Source/claim traceability, rights, dates, contradictions and limitations | Label uncertain or block decision |
| G3 Analytics integrity | Authorised property, aggregate-only query, metric definitions and reproducible snapshot | Mark unavailable; no inference |
| G4 Product design | Testable requirements, alternatives, UX and technical design | Return to design |
| G5 Safety/privacy/security | YPL, PIA, threat model, legal scope and mitigations | Block youth pilot/release |
| G6 Build integrity | Pinned source revision, build record, deterministic tests and dependency provenance | Block qualification |
| G7 Reproducibility | Actual controlled run, computed hashes, raw outputs and tolerance comparison | Mark failed/inconclusive; do not claim reproduced |
| G8 Independent verification | Qualified independent verifier, conflict review, independent replay and scoped report | C5PO not passed; hold |
| G9 Customer acceptance | Explicit scoped owner/customer approval and unresolved-risk acknowledgement | No external action |
| G10 Pilot/release | Safeguarding, operations, monitoring, rollback and release authority | No deployment |
| G11 Post-release | Monitoring, incident review and outcome evaluation | Pause/rollback as needed |

Delivery completion, evidence maturity, governance decision and release status must be reported as four separate dimensions.

## 17. Implementation roadmap

### P0 — Consolidate contracts and UI (no external side effects)
1. Adopt this architecture as the single target design after review.
2. Inventory PR #82, #84 and #86 file-by-file; map unique content, conflicts and superseded text.
3. Keep PR #24 Research Resource schema unchanged; define separate versioned schemas for request, consent, claim assessment, analytics snapshot, reproduction attempt, verifier event, safety case and approval.
4. Reconcile PR #25/#27 evaluation overlap and PR #69 Knowledge Snowflake interfaces before implementation.
5. Align PR #86 UI sections to the canonical stage names and event contracts; clearly label session-only prototype state.
6. Add contract tests, negative tests, accessibility tests and deterministic fixtures.

### P1 — Safe working engine
1. Request/consent service and deterministic workflow state machine.
2. Research capture and claim-evidence event model.
3. Provider-neutral analytics adapter with mock fixtures and denied/revoked permission tests.
4. Domain-template loader with Study Buddy as first template.
5. YPL risk profile, content-policy test corpus, reporting/appeal/escalation workflow.
6. Build/test evidence capture and real reproducibility harness.
7. C5PO verifier hand-off and independently retained result records.

### P2 — Authorised integrations
1. Read-only Knowledge Snowflake integration after canonical blob verification.
2. GA4 or Supermetrics connection only after explicit customer authorisation.
3. CommonGround identity/consent integration after API/RLS/security review.
4. Controlled GitHub PR generation for isolated implementation branches.

### P3 — Qualification and bounded pilots
1. Independent privacy, security, accessibility, safeguarding and domain review.
2. Study Buddy language expert/educator review and learner-centred testing.
3. Product-specific reproducibility and C5PO replay.
4. Customer-approved, bounded pilot with pre-registered outcomes and stop conditions.

### P4 — Production release
Only after all applicable gates, production threat model, operational ownership, support, rollback, retention/deletion and explicit release approval. This architecture does not authorise production release.

## 18. Known gaps and decisions still required

- The private canonical `-cell` DingoOS repository has not been inspected in this work. The architecture is a Side-bet consolidation proposal and must be reconciled against authorised original records before claims of complete DingoOS amalgamation.
- PR #82 and #84 are overlapping open draft specifications; neither is merged. Their disposition must be a human-reviewed lineage decision after this canonical document is accepted.
- PR #86 is a session-only UI POC. Browser, screen-reader, responsive visual, security and formal schema tests remain outstanding.
- GA4/Supermetrics account authentication and property permissions must be checked at connection time; no live analytics data is assumed.
- The OAIC's 4 December 2026 explainer describes changes made to the final Children’s Online Privacy Code 2026; OAIC states that registration is due by 10 December 2026. As at 8 December 2026, the registered instrument and commencement have not been verified in the Federal Register. Check the registered text before a youth pilot.
- The Online Safety Amendment (Digital Duty of Care) Act 2026 (No. 117) received Royal Assent on 2 December 2026. Its Schedule 2 digital-duty-of-care amendments are scheduled to commence on 2 December 2027; Schedules 1 and 4 commenced on 3 December 2026. The YPL risk-assessment and mitigation design must distinguish current law from future commencement and be reviewed against the amended Act and current eSafety guidance.
- Supabase/CommonGround integration has been inventoried read-only. Existing private consent/audit/governance records have RLS and no table policies, existing public safety workflows have RLS policies, and no PDS-specific schema has been approved. A separate adapter, grants/RLS and Data API exposure review is still required.
- Supermetrics GAWA is available as a source but the linked team has no connected GA4 property; no analytics query was run. Field discovery identified the supported dimensions/metrics documented above.
- C4PO/C5PO runtime, identity assurance, verifier accreditation and independent execution infrastructure are not assumed to exist.
- No project-wide schema migration, branch merge, deployment, production data access or protected repository change is authorised.

## 19. Source references and legal/technical references

### Existing Side-bet lineage
- [PR #21 — project-board architecture](https://github.com/barnardphillip07-bot/Side-bet/pull/21)
- [PR #24 — research environment and Research Resource schema](https://github.com/barnardphillip07-bot/Side-bet/pull/24)
- [PR #25](https://github.com/barnardphillip07-bot/Side-bet/pull/25) and [PR #27](https://github.com/barnardphillip07-bot/Side-bet/pull/27) — evaluation proposals requiring overlap reconciliation
- [PR #69 — Knowledge Snowflake archive](https://github.com/barnardphillip07-bot/Side-bet/pull/69)
- [PR #70 — CommonGround + DingoOS Study Buddy architecture](https://github.com/barnardphillip07-bot/Side-bet/pull/70)
- [PR #77](https://github.com/barnardphillip07-bot/Side-bet/pull/77) and [PR #81](https://github.com/barnardphillip07-bot/Side-bet/pull/81) — Study Buddy POC candidates
- [PR #82](https://github.com/barnardphillip07-bot/Side-bet/pull/82), [PR #84](https://github.com/barnardphillip07-bot/Side-bet/pull/84), [PR #86](https://github.com/barnardphillip07-bot/Side-bet/pull/86) — Product Design Engine/Studio specifications and UI POC
- [Issue #80 — Youth Protection Layer](https://github.com/barnardphillip07-bot/Side-bet/issues/80)
- [Issue #83 — Product Design & Research Studio](https://github.com/barnardphillip07-bot/Side-bet/issues/83)

### Australian privacy and online safety
- [Privacy Act 1988 — current compilation](https://www.legislation.gov.au/Latest/C2021C00024)
- [OAIC — Australian Privacy Principles Guidelines](https://www.oaic.gov.au/privacy/australian-privacy-principles/australian-privacy-principles-guidelines)
- [OAIC — Children’s Online Privacy Code and registration milestones](https://www.oaic.gov.au/privacy/privacy-registers/privacy-codes/childrens-online-privacy-code)
- [OAIC — Privacy (Children’s Online Privacy) Code 2026: what we changed and why (4 December 2026)](https://www.oaic.gov.au/privacy/privacy-for-kids/privacy-childrens-online-privacy-code-2026)
- [Online Safety Amendment (Digital Duty of Care) Act 2026 (No. 117), assented 2 December 2026](https://www.legislation.gov.au/C2026A00117/asmade)
- [Online Safety Act 2021 — current consolidated text](https://www.legislation.gov.au/C2021A00076/latest)
- [Australian Government — social media minimum age scope and education/health exclusions](https://www.infrastructure.gov.au/media-communications/internet/online-safety/social-media-minimum-age)
- [eSafety — Safety by Design](https://www.esafety.gov.au/industry/safety-by-design)
- [eSafety — social media age restrictions](https://www.esafety.gov.au/about-us/industry-regulation/social-media-age-restrictions)
- [Supabase Changelog — Data API table exposure change (enforced 30 October 2026)](https://supabase.com/changelog?types=breaking-change)
- [Supabase — securing the Data API](https://supabase.com/docs/guides/api/securing-your-api)

### Analytics
- [Google Analytics Data API](https://developers.google.com/analytics/devguides/reporting/data/v1)
- [Google Analytics Data API runReport](https://developers.google.com/analytics/devguides/reporting/data/v1/rest/v1beta/properties/runReport)
- [Google Analytics Data API quotas](https://developers.google.com/analytics/devguides/reporting/data/v1/quotas)
- [Google Analytics guidance on avoiding personally identifiable information](https://support.google.com/analytics/answer/6004245)

## 20. Change control

This architecture is a canonical **proposal** until accepted. Any change to canonical contracts, lifecycle states, safety policy, evidence maturity, release authority or source-of-truth selection requires:
1. a linked change proposal and rationale;
2. impact analysis against existing PRs, schemas and customer/learner data;
3. migration and backwards-compatibility plan where applicable;
4. tests and evidence;
5. review by affected owners and independent assurance roles;
6. explicit approval before merge or deployment.

Original source material and superseded specifications are retained with provenance. Consolidation means a single current reference and controlled compatibility map—not deletion of history.
