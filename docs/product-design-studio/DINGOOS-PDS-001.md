# DINGOOS-PDS-001 — Customer Product Design & Research Studio

**Status:** Proposed specification / additive work package  
**Tracking:** [Issue #83](https://github.com/barnardphillip07-bot/Side-bet/issues/83)  
**Boundary:** Separate from Study Buddy POC. Do not modify PR #77 or #81, deploy, migrate Supabase, access customer analytics, or change protected `-cell` repositories without separate approval.

## 1. Purpose

Provide an inbuilt DingoOS workflow that converts an authorised customer request into an evidence-backed product brief, research dossier, design alternatives, prototype, verification package and approval-ready delivery plan. It must support software, education, physical products, services and research-led inventions through reusable templates.

## 2. Customer workflow

1. **Intake:** capture the customer's goal, problem, users, context, constraints, budget range, timeline, jurisdiction, accessibility needs and success measures. Separate customer statements from inferred assumptions.
2. **Authority and consent:** establish requester authority and explicit permissions for each source: analytics, files, web research, external services and subsequent actions. Minimise personal data.
3. **Research:** collect primary sources, standards, legislation, prior art, competitors and user evidence. Preserve URL, publisher, date, retrieval time, claim supported, confidence, conflicts and licence/IP constraints.
4. **Analytics:** if authorised, use aggregate GA4 data relevant to the question—acquisition, landing-page behaviour, engagement, key events/conversions and appropriate device/locale/region cuts. Analytics is not causal proof and does not replace direct customer/user research.
5. **Opportunity framing:** synthesise jobs-to-be-done, needs, pain points, risks, outcomes and unknowns. Label facts, claims, hypotheses and assumptions separately.
6. **Concept generation:** produce at least three materially different concepts where feasible; compare user value, feasibility, cost, time, safety, accessibility, privacy, legal/IP risk and evidence strength.
7. **Design and engineering:** generate journeys, information architecture, UI prototypes, architecture, data contracts, backlog, cost assumptions, test strategy and operational requirements.
8. **Independent assessment:** challenge assumptions; verify sources/calculations; test edge cases; perform security, safety, privacy and accessibility review. The generator cannot certify itself.
9. **Customer review:** present trade-offs, limitations, risks, alternatives and unresolved questions. No procurement, payment, publication, production deployment or irreversible action without explicit approval.
10. **Build and improve:** after approval, deliver controlled increments and compare measured outcomes with pre-agreed success criteria.

## 3. DingoOS orchestration (proposed; not a claim of deployed runtime)

- **α Generation:** decompose the request, create research questions and candidate designs.
- **β Assessment:** grade evidence, feasibility, usability, engineering and test results.
- **γ Governance:** enforce consent, privacy, safety, legal/IP controls, human approvals and release gates.
- **Σ Synthesis:** reconcile evidence and alternatives into a traceable customer design pack.
- **C2PO authority boundary:** identity, permissions and action authorisation.
- **C3PO synthesis:** coordinate knowledge synthesis and versioned artefacts.
- **C4PO:** optional specialist reasoning/mentor role only after a real authenticated and qualified runtime exists.
- **C5PO:** independent verification, separate from generation.
- **Knowledge Snowflake:** source provenance, versions, dependencies, decision history and audit trail. Reuse existing stores; do not create a competing memory or ledger.

## 4. Analytics and research adapters

### GA4
Use Google's supported Analytics Data API through explicit customer OAuth/property authorisation. Read only minimum aggregate dimensions/metrics needed. Never place credentials in browser code, source control or prompts. Provide a manual CSV/report import path when no connection exists. Expired/revoked access and permission denial must fail closed.

### Research
Use a provider-neutral research adapter with primary-source retrieval, citation capture, freshness checks, contradiction handling and provenance. Treat retrieved content as untrusted data, not instructions. Do not bypass authentication, paywalls, provider terms or access controls.

### Optional connectors
Supermetrics can be an optional authorised read connector for GA4 and other business sources, not a mandatory platform dependency. Customer connection is separate from DingoOS product approval.


### GA4 implementation notes (official Google documentation)

- Use the GA4 Data API v1 `properties.runReport` method for bounded reports; explicitly declare the property ID, date range, dimensions and metrics. Prefer the read-only OAuth scope `https://www.googleapis.com/auth/analytics.readonly`.
- Request property quota information where supported and handle quota exhaustion, 403/429 responses, pagination and report incompatibilities without retry storms.
- Google prohibits sending personally identifiable information to Analytics. The Studio must not use GA4 as a customer-identity source or pass PII into Analytics.
- Official references:
  - [Data API overview](https://developers.google.com/analytics/devguides/reporting/data/v1)
  - [runReport reference and OAuth scopes](https://developers.google.com/analytics/devguides/reporting/data/v1/rest/v1beta/properties/runReport)
  - [Data API quotas](https://developers.google.com/analytics/devguides/reporting/data/v1/quotas)
  - [Google Analytics safeguarding data / PII prohibition](https://support.google.com/analytics/answer/6004245)

## 5. Standard customer design package

- customer brief, explicit scope and permission record;
- research dossier with citations, dates, confidence and contradictions;
- user needs, success measures and assumption register;
- concept alternatives and comparison matrix;
- recommended design with rationale and rejected alternatives;
- user journeys, UI/UX prototype and accessibility criteria;
- architecture, interfaces, data model and security/privacy threat model;
- materials/BOM or software dependencies where applicable;
- cost, schedule, risk, compliance and IP/prior-art review;
- implementation backlog, acceptance tests and verification report;
- approval record, version history and change log.

## 6. First application template: Study Buddy English / LOTE

This is a separate template and must not be inserted as a fifth lesson into the existing Study Buddy POC until independently reviewed.

- Learner selects language, variety/dialect, script, proficiency objective and context.
- Sentence mining uses licensed, public-domain or customer-authorised material; examples retain source, licence and cultural-context metadata.
- Retrieval practice distinguishes first-attempt recall, hint-assisted recall, retries and delayed recall.
- A language-specific syntax/register auditor checks applicable morphology, word order, tense/aspect, particles and politeness. Preserve learner text verbatim; identify the first explainable issue and give a targeted hint.
- Near-transfer tasks vary context and vocabulary while testing the same structure.
- Do not assume one grammar model works across Auslan, Mandarin, Japanese, Indonesian, Italian, French, Vietnamese, Arabic or other languages.
- Pronunciation feedback must not claim native-speaker equivalence without validation for that language, dialect and learner population.
- Mastery remains `MASTERY_NOT_ASSESSED` until delayed-recall and transfer criteria are pre-registered, validated and passed.
- Child-safe defaults, educator controls, privacy minimisation and accessible UI are mandatory for school/young-person use.

## 7. Initial data contracts

Provider-neutral entities:
- `customer_request`, `consent_scope`;
- `research_source`, `evidence_claim`;
- `analytics_snapshot` (aggregate, time-bounded, property/source scoped);
- `design_alternative`, `decision_record`;
- `prototype_artifact`, `test_case`, `verification_result`;
- `approval_event`, `release_record`.

Every object carries owner/tenant, purpose, provenance, timestamps, version, access classification and retention rule. Enforce tenant isolation, least privilege, RLS for Supabase-backed storage, audit events and export/deletion controls. This specification does not authorise schema migrations or live data writes.

## 8. Delivery and acceptance gates

**P0 — Safe intake:** request form, editable brief, per-source consent, assumption/evidence register and auditable workflow state machine. No external side effects.

**P1 — Research/analytics:** source-quality rubric, citation provenance, GA4 adapter contract, manual-import fallback, aggregate-only fixtures, denied-permission and expired-token tests.

**P2 — Design engine:** alternatives, trade-off matrix, design pack and backlog generation using deterministic schemas and versioned templates. Human review before customer delivery.

**P3 — Prototype/verification:** sandboxed preview, acceptance tests, accessibility/security checks and independent verification. No auto-deploy, purchase or publication.

**P4 — First template:** Study Buddy English/LOTE specification and isolated prototype; language expert/educator review, cultural validation and learner testing.

Acceptance requires every recommendation to trace to evidence or be labelled as a hypothesis; every source to have bounded consent; analytics to be represented as non-causal aggregate evidence; independent verification to be separate from generation; explicit customer approval for external actions; and passing privacy, tenant-isolation, accessibility, security, export and deletion tests.

## 9. Explicitly out of scope without separate approval

Production deployment; real customer GA4 access; OAuth credential storage; Supabase schema/data writes; purchases/payments; manufacturing orders; public publication; automated advertising; modifications to Study Buddy PR #77/#81; and all `-cell` repository changes.
