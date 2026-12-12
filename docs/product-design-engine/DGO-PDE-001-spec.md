# DingoOS Product Design Engine — Study Buddy integration

**Document ID:** DGO-PDE-001  
**Revision:** 0.1  
**Status:** DESIGN SPECIFICATION / NOT IMPLEMENTED / NOT APPROVED FOR CUSTOMER OR LEARNER DATA  
**Parent candidate:** Study Buddy PR #81  
**Scope:** Customer-requested educational products, with English and Languages Other Than English (LOTE) as the first product family.

## 1. Purpose

Provide an inbuilt, repeatable product-design workflow. A customer describes a learning need in ordinary language. The engine converts that request into a traceable product brief, research dossier, learning design, UX prototype specification, evaluation plan and implementation backlog.

This is a product-design system, not an autonomous product publisher. It may draft and test artifacts in an isolated workspace. A human product owner approves scope, research use, customer commitments, pilot and release.

The first vertical is Study Buddy learning products. The architecture must allow later product families without mixing their data, evidence or acceptance rules.

## 2. Operating principles

1. Source-first: retrieve existing product requirements, approved curriculum, prior designs and canonical Knowledge Snowflake references before proposing replacements.
2. Provenance: every material claim and design decision is tagged as ORIGINAL, ESTABLISHED, OBSERVED_ANALYTICS, RESEARCH_SUPPORTED, DERIVED, ASSUMPTION, PROPOSAL or UNVERIFIED.
3. No invented evidence: research claims require retrievable sources; analytics claims require a connected property, date range, metric definition and aggregation.
4. Separation of duties: generation proposes; assessment tests; governance enforces controls; synthesis assembles the review package. AI does not self-certify.
5. Human agency: customer/owner approval is required before external commitments, data collection changes, spend, pilot or release.
6. Privacy by default: do not ingest names, email addresses, free-text learner answers, voice recordings, precise location or other direct identifiers into product analytics or research prompts.
7. Tenant isolation: one customer's analytics, research uploads and design artifacts must never be used to answer another customer's request.
8. Preserve Study Buddy: this engine is additive. It must not replace current lessons, local recovery, approved export or current privacy disclosures.
9. Accessibility and youth safety are design gates, not later polish.
10. No claim of learning efficacy or market demand without suitable evidence.

## 3. Request-to-product workflow

### Stage A — Request intake

Capture only what is necessary:
- customer/organisation workspace and authorised requester;
- problem statement and intended learner/customer group;
- subject/product family, language(s), locale and curriculum context;
- learning or business outcome sought;
- delivery context (web, mobile, classroom, self-directed, blended);
- constraints: timeline, budget band, accessibility, devices, connectivity, safeguarding and data residency;
- evidence/data sources the customer authorises;
- what success would look like.

The intake service produces a versioned Request Brief. Missing essential information becomes an explicit question or assumption, never a fabricated default.

### Stage B — Existing-work and source recovery

Search the approved project archive, Knowledge Snowflake references, existing Study Buddy lessons, customer-authorised documents and prior accepted designs. Return exact source pointers, version, digest when available, and retrieval status. A pointer is not proof that the canonical object bytes have been fetched and verified.

### Stage C — Research AI

Build a Research Dossier containing:
- research question and search strategy;
- source title, author/organisation, publication date, URL/identifier and retrieval date;
- evidence type and quality/limitations;
- claims supported by each source;
- disagreements, missing evidence and applicability to the target population;
- source-to-requirement traceability.

Use current web research and approved research tools. Do not fabricate citations or treat search snippets as full-text verification. Distinguish peer-reviewed research, official standards, vendor claims, customer evidence and general commentary.

### Stage D — Analytics intelligence (optional, consented)

Connect only to the customer's explicitly authorised analytics property. Initial supported source: Google Analytics 4 (GA4), through an approved connector or server-side GA4 Data API integration.

Use aggregated measures such as:
- acquisition channel and landing-page engagement;
- onboarding and lesson-start funnel;
- completion and return-visit cohorts;
- feature use and navigation drop-off;
- device class, broad locale and accessibility-related interaction only where collected lawfully and safely.

Analytics output must include property/workspace ID, date range, timezone, dimensions, metric definitions, filters, sample/threshold caveats and retrieval timestamp. Suppress small cohorts and avoid exposing identifiable learner-level rows. Never infer learning mastery from clicks, time-on-page or completion alone.

If analytics is disconnected, incomplete or unsuitable, mark it NOT_AVAILABLE and continue using research and explicitly labelled assumptions.

### Stage E — Product blueprint synthesis

Produce a versioned blueprint:
1. problem and target-user statement;
2. user journeys and jobs-to-be-done;
3. product scope and exclusions;
4. learning architecture and instructional sequence;
5. content map and assessment model;
6. UX/UI flows and responsive/accessibility requirements;
7. technical architecture and integrations;
8. privacy, security, safeguarding and governance controls;
9. analytics event taxonomy and outcome measures;
10. acceptance criteria, test plan and release gates;
11. effort, dependencies, risks and staged backlog.

For Study Buddy language learning, include contextual sentence mining, active retrieval, spaced review, syntax/morphology diagnostics, register/pragmatics, pronunciation where appropriate, and context-shift transfer. Support language-specific rules and dialect/locale variants; do not assume one universal grammar model. Auslan requires a visual-spatial language design, not a speech-first template.

### Stage F — Deterministic assessment and adversarial review

Validate:
- schema completeness and traceability;
- research citation existence and source/claim match;
- curriculum and language/locale consistency;
- accessibility and device constraints;
- data minimisation, consent and tenant isolation;
- measurable outcomes and valid scoring;
- test coverage and failure modes;
- prohibited unsupported claims.

Return findings with severity, evidence, remediation and status. An AI-generated blueprint cannot mark its own independent review as passed.

### Stage G — Prototype and customer review

Generate only in a non-production branch/workspace. Provide customer review artifacts and a clickable prototype where supported. Capture decisions, requested changes and approvals as versioned records. Do not publish, charge, send customer communications, collect learner data or deploy without explicit approval.

### Stage H — Pilot, measurement and iteration

After approval, run a bounded pilot with a pre-registered evaluation plan. Compare baseline and follow-up outcomes using appropriate methods. Report participation, attrition, uncertainty, subgroup limitations and adverse outcomes. Use GA4 for product interaction/funnel analysis, not as a substitute for validated educational assessment.

## 4. DingoOS responsibility mapping

| DingoOS function | Product Design Engine responsibility | Boundary |
|---|---|---|
| α Generation | Draft requirements, research questions, lesson/content structures, UX and implementation options | Generates candidates, not facts |
| β Assessment | Schema checks, evidence validation, test execution, accessibility/security checks, outcome analysis | Cannot approve its own work |
| γ Governance | Consent, privacy, safety, provenance, customer approvals, release gates and audit trail | Can block progression |
| Σ Synthesis | Assemble traceable brief, dossier, blueprint, backlog and decision record | Must preserve conflicts and uncertainty |

C2PO/orchestration may coordinate workflows but is not a certifier. C4PO may assist research synthesis and adaptive design only after its runtime and evidence boundaries are verified. C5PO/independent verification must remain separate from generation.

## 5. Core services and contracts

Initial service boundaries (names are proposed, not existing deployed services):
- `request-intake`: validates and versions customer requests.
- `source-recovery`: retrieves approved artifacts and canonical references.
- `research-orchestrator`: gathers sources and creates claim/source links.
- `analytics-adapter-ga4`: read-only, customer-authorised aggregate GA4 queries.
- `blueprint-synthesizer`: composes the product blueprint from approved inputs.
- `design-validator`: deterministic schema, traceability and policy checks.
- `prototype-builder`: creates isolated draft artifacts/branches.
- `evaluation-planner`: defines baseline, outcome measures and pilot design.
- `governance-gate`: records approvals and blocks unauthorised transitions.
- `audit-adapter`: writes provenance and version events to the existing canonical archive when its interface is verified; do not create a competing memory ledger.

Every service call carries `request_id`, `tenant_id`, `artifact_version`, `actor`, `purpose`, `source_refs`, `consent_scope` and `correlation_id`. Secrets remain server-side.

## 6. Artifact state machine

`REQUESTED → CLARIFICATION_REQUIRED → RESEARCHING → BLUEPRINT_DRAFT → VALIDATING → CUSTOMER_REVIEW → APPROVED_FOR_PROTOTYPE → PROTOTYPE_READY → PILOT_REVIEW → APPROVED_FOR_PILOT → EVALUATING → RELEASE_REVIEW → RELEASE_APPROVED`

Any state may transition to `BLOCKED` or `WITHDRAWN` with a reason and audit record. No automatic transition may cross customer approval, pilot approval or release approval.

## 7. Analytics event contract

Use a minimal, documented event vocabulary. Proposed events:
- `product_request_submitted`
- `request_clarification_completed`
- `research_dossier_ready`
- `blueprint_review_opened`
- `blueprint_approved`
- `prototype_started`
- `prototype_review_completed`
- `pilot_started`
- `pilot_completed`

Events must not contain free-text prompts, names, email addresses, learner answers, sentence attempts, audio, or sensitive attributes. Use pseudonymous workspace-scoped identifiers only where necessary and approved. Configure retention and consent before collection. Customer-level reporting is isolated by tenant.

## 8. First product template: English / LOTE

Template ID: `language-learning-syntax-retrieval-v1`

Required design dimensions:
- language, locale, dialect/variety, script and proficiency framework;
- target communicative tasks and contexts;
- vocabulary and sentence-mining source/licensing;
- grammar, morphology, syntax, register, pragmatics and discourse features;
- first-error diagnostics with explanation and learner-controlled revision;
- retrieval schedule and item-level recall history;
- context-shift and delayed transfer assessments;
- optional audio/pronunciation pathway with consent and separate retention controls;
- teacher/guardian/learner controls appropriate to the deployment context.

Language-specific deterministic checks must be bounded and transparent. Where grammar/register is ambiguous, dialect-sensitive, pragmatic or context-dependent, return REVIEW_REQUIRED with alternatives rather than declaring the learner wrong. Preserve the learner's original attempt in the learner's own session only under an explicit retention policy; do not send it to GA4.

## 9. Privacy, security and Australian youth safeguards

Before any youth-facing pilot:
- complete a privacy impact assessment and applicable Australian legal review;
- confirm the applicable Children's Online Privacy Code requirements and commencement;
- implement age-appropriate notices, lawful consent/authorisation, withdrawal and deletion;
- minimise collection and prohibit behavioural advertising/profiling of children;
- provide human safeguarding escalation and response ownership;
- test abuse reporting, appeals, access control, audit and incident response;
- independently review accessibility against WCAG 2.2 AA;
- do not let automated systems determine criminal guilt or impose irreversible sanctions.

No youth pilot or production data collection is authorised by this specification.

## 10. Acceptance gates

| Gate | Acceptance evidence |
|---|---|
| G0 Request integrity | Required fields validated; missing inputs explicit; tenant isolation tests pass |
| G1 Source integrity | All reused artifacts have provenance/version; canonical verification status honest |
| G2 Research quality | Citations resolve; claims map to sources; limitations and contradictions recorded |
| G3 Analytics integrity | Authorised property only; aggregate-only contract; metric definitions and date ranges reproducible |
| G4 Blueprint quality | Complete traceable blueprint; scope, UX, technical, accessibility and evaluation plans present |
| G5 Deterministic validation | Adversarial and negative tests pass; unsupported claims blocked |
| G6 Privacy and safety | PIA/legal/safeguarding/security reviews accepted for the intended deployment |
| G7 Prototype | Isolated prototype, reproducible build, customer review and change history |
| G8 Pilot | Explicit approval, baseline, outcome measures, human response and stop conditions |
| G9 Release | Independent verification, owner acceptance, rollback and operational support |

## 11. Initial implementation backlog

P0 — establish the product engine without external data writes:
1. Request Brief JSON schema and deterministic validator.
2. Product Blueprint JSON schema with provenance tags and state machine.
3. Research Dossier schema with source/claim traceability.
4. GA4 analytics adapter interface with mock fixtures and strict aggregate allowlist; no credentials or live calls in tests.
5. DingoOS governance/evidence adapter interface; no new ledger.
6. Language-learning product template.
7. Customer-facing request-to-blueprint review UI prototype with clear progress, evidence and approval states.
8. Unit, contract, tenant-isolation, privacy, negative and accessibility tests.

P1 — authorised integrations:
1. Connect GA4 through the customer's selected authorised provider; read-only first.
2. Add research source retrieval and evidence capture.
3. Connect canonical Knowledge Snowflake read path after verifying the authoritative object-store interface.
4. Add isolated prototype generation and pull-request workflow.

P2 — controlled pilots:
1. Add learning outcome instrumentation and spaced retrieval evaluation.
2. Run teacher/learner usability and accessibility studies.
3. Add approved pilot analytics and longitudinal evaluation.

## 12. Explicit non-goals for this revision

- No live GA4 connection or customer analytics retrieval.
- No Google Analytics credentials, OAuth scopes or secrets created.
- No Supabase migration, learner-data write or new memory ledger.
- No automatic curriculum publication, product sale, advertising, deployment or customer notification.
- No claim that DingoOS/C4PO is already a qualified autonomous research engine.
- No youth deployment approval.
- No changes to the protected `-cell` repositories.

## 13. Definition of done for the first build increment

A customer can submit a structured request; the system returns a versioned draft brief and a validated, source-traceable blueprint shell; missing evidence is visibly marked; GA4 is represented by a tested read-only adapter contract with mock data; no external data is accessed; the customer can review and request changes; all state changes are auditable; and CI verifies schemas, policy gates, tenant isolation and accessibility basics.
