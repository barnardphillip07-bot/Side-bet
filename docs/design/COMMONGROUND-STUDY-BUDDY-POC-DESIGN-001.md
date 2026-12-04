# CommonGround + DingoOS Study Buddy POC — Integrated Product and Technical Design

**Document ID:** CG-DINGOOS-POC-DESIGN-001  
**Revision:** 0.1  
**Status:** DESIGN BASELINE — FOR REVIEW; NOT A RELEASE AUTHORIZATION  
**Date:** 2026-12-05  
**Repository baseline:** Side-bet PR #69 head `3332b36c7d15a60686ac9f185a09ab52966dff57`  
**Related work:** PRs #51, #59, #60, #61, #63, #64, #67, #68, #69; governing Issue #66.

---

## 1. Executive intent

Deliver a demonstrable CommonGround POC that combines:

1. **Study Buddy** — a safe, supportive learning companion that helps a student understand, practise, reflect and build independent capability.
2. **CommonGround** — the application, identity, contribution, consent and collaboration layer.
3. **Knowledge Snowflake** — the canonical, versioned knowledge-object and provenance store.
4. **Encyclopaedia discovery** — an evidence-aware retrieval experience over only eligible, published knowledge.
5. **DingoOS assurance concepts** — provenance, coherence checks, explicit evidence classes and gated synthesis. These are product/engineering principles, not claims that unvalidated DingoOS physics is scientifically established.
6. **C4PO/C5PO roles** — C4PO may coordinate learning and synthesis; C5PO is an independent verification gate. Neither role may self-certify evidence or override human authority.

The POC succeeds when a student can complete a bounded learning journey, understand why the system gave an answer, inspect supporting sources, correct the system, and leave with a useful learning record—without exposing another student's information or promoting unapproved archive material.

**Non-goal:** this document does not claim a Google replacement, scientific breakthrough, production readiness, or a live archive-backed deployment. Those are separate hypotheses and release gates.

## 2. Product principles and non-negotiable constraints

- Student safety, dignity, privacy, accessibility and age-appropriate mentorship come before engagement or growth.
- The system supports learning; it does not impersonate a parent, teacher, clinician, emergency service or safeguarding authority.
- Encourage understanding and independent reasoning rather than answer-copying or dependence.
- Preserve original owner material byte-for-byte. Never silently rewrite, merge, delete, adopt or attribute reconstructed content as original.
- Every knowledge item carries provenance, version, classification, publication eligibility and evidence status.
- Separate **owner original**, **established external source**, **derived result**, **assistant proposal**, **assumption**, **simulation**, **observed result** and **independently reproduced result**.
- “Unprotected” does not mean “public”. Publication requires explicit eligibility and consent.
- Fail closed when identity, permission, provenance, source hash, safety classification or verification is missing.
- No AI-generated answer can change its own trust level, approve its own publication, attest a human contribution or certify its own correctness.
- No production write, deployment, migration, archive mutation or public release without explicit approval and a separately reviewed change plan.

## 3. Users, roles and authority

| Role | POC capability | Authority boundary |
|---|---|---|
| Student | Ask, learn, practise, reflect, view own progress and correct errors | Own learning data only; cannot publish shared knowledge by default |
| Teacher/mentor | Assign pathways, review permitted progress, provide feedback | Only students/classes explicitly assigned; no unrestricted browsing of private records |
| Parent/guardian | View consent and permitted safeguarding/progress information where configured | No automatic access to all student conversations |
| Knowledge contributor | Submit a proposed contribution with source and attribution | Submission is not publication |
| Knowledge curator | Review source, licence, classification, quality and publication request | Cannot alter original payload; approval is auditable |
| Safeguarding reviewer | Review escalated safety events under documented policy | Least-privilege, reason-coded, audited access |
| Operator/admin | Configure service and investigate system health | Operational role is not blanket permission to inspect student content |
| C4PO | Orchestrate retrieval, explanation, tutoring and synthesis | Cannot grant access, publish records or certify evidence |
| C5PO | Independently check defined evidence and policy gates | Reports pass/fail/unknown; cannot waive a failed gate |

Anonymous/demo users must be isolated from real student identities and production datasets. A synthetic demo invitation must never become a production account or permission grant.

## 4. POC scope

### 4.1 Included

- Authentication-backed student and mentor entry points (only in an isolated test environment until reviewed).
- Student profile with minimal necessary fields and explicit role/relationship links.
- Study Buddy session: learning goal → diagnostic question → guided explanation → practice → comprehension check → reflection → saved progress.
- Encyclopaedia search with source citation, version pointer, evidence status and clear uncertainty.
- Human-submitted knowledge contribution workflow: draft → review → approval/rejection → publication.
- Deterministic archive audit/export as a separate offline process.
- Provenance-preserving CommonGround contribution envelope and append-only review events.
- C5PO verification result displayed as a separate assessment, not blended into the model's answer.
- Accessibility baseline: keyboard navigation, screen-reader labels, readable contrast, adjustable text, plain-language explanations.
- Audit events for sensitive access, review decisions, publication, safeguarding escalation and administrative actions.

### 4.2 Explicitly excluded from this POC

- Autonomous public publishing or archive-to-public auto-promotion.
- Browser-side access to the canonical SQLite archive or private object blobs.
- Service-role or secret keys in any browser bundle.
- AI-only safeguarding decisions, diagnosis, discipline, grading with high-stakes consequences, or autonomous contact with guardians/authorities.
- Payments, marketplace, token economics, financial settlement or autonomous agent spending.
- Claims of zero-scarcity energy, validated Ambient Coherence physics, GR/QM unification or experimentally demonstrated DingoOS effects.
- Production student onboarding, production school integration, production data migration, public launch or broad-scale load claims.
- Deleting, adopting, reconstructing or cataloguing the 21 historical orphan blobs without a separately approved provenance decision.

## 5. Student learning journey

### Journey A — first learning session

1. **Entry and identity:** authenticate; resolve the user identity from a verified Supabase Auth context; load active profile and assigned role. Do not trust a client-supplied user ID or role.
2. **Safety and consent:** show age-appropriate explanation, privacy summary and applicable consent state. If required consent is absent, restrict the experience to the approved low-risk mode.
3. **Learning goal:** student chooses a topic or assignment objective. The system records the student's own wording and learning intent.
4. **Diagnostic:** ask one or two low-stakes questions to estimate prior understanding. Do not label ability or intelligence.
5. **Plan:** propose a short pathway with learning objective, prerequisite, explanation, practice and success criteria. Student can ask for a simpler explanation or a different example.
6. **Retrieve:** query only records the student is allowed to see and only published, eligible Encyclopaedia items. Retrieve source pointer, version, content hash, classification, evidence status and attribution.
7. **Teach:** explain in age-appropriate language; distinguish fact from interpretation and uncertainty. Cite the exact source version used.
8. **Practise:** provide a worked example, then a similar problem with progressively reduced scaffolding. Do not expose hidden chain-of-thought; provide concise reasoning, method and evidence.
9. **Check understanding:** ask the student to explain, apply or compare. Assess against a transparent rubric, not answer similarity alone.
10. **Reflect:** ask what became clearer and what remains confusing. Student may correct the record or request another approach.
11. **Save:** store minimal progress events, learning objective, rubric outcome, source references and consent context. Do not store unnecessary sensitive narrative.
12. **Mentor handoff:** where configured, show a bounded summary to the assigned mentor. Do not silently share private conversation transcripts.

### Journey B — incorrect or unsupported answer

1. Student or mentor flags the answer.
2. Mark the answer disputed; do not overwrite the original answer or source.
3. Re-run retrieval and evidence checks against exact source versions.
4. C5PO returns PASS, FAIL or INDETERMINATE with machine-readable reasons and test version.
5. If unresolved, state that clearly and route to human review.
6. Corrected answer is a new version with a correction link and audit event; the prior answer remains traceable.

### Journey C — contribute new knowledge

1. Contributor submits source material, authorship/rights statement, summary and proposed classification.
2. Preserve submitted bytes and calculate content digest.
3. Validate schema, provenance completeness, malware/file safety and duplicate identity.
4. Curator reviews evidence, rights, privacy, safety and publication eligibility.
5. Human decision is recorded with actor, time, reason, source digest and policy version.
6. Only approved eligible records enter the published projection. Rejection or pending review remains private.
7. Corrections create new versions; never mutate historical source bytes.

### Journey D — safeguarding concern

1. Detect a defined safety signal using an explicit, documented policy. Detection is not a diagnosis or final determination.
2. Pause ordinary tutoring if continued interaction may increase risk.
3. Give calm, supportive, age-appropriate language and clear limitations.
4. Provide the approved help pathway appropriate to the deployment jurisdiction and age group.
5. Escalate only to an authorized, trained human under configured policy and applicable law.
6. Record minimum necessary event metadata, access rationale and action; restrict visibility.
7. Human reviewer decides next steps. AI cannot independently contact third parties or make consequential determinations.

## 6. System architecture

```text
Student / Mentor Web App
        |
        | Supabase Auth session (user JWT)
        v
CommonGround Application API / Edge boundary
        |
        +--> Profile + role + consent resolution
        |       (verified identity; least privilege)
        |
        +--> Study Buddy Orchestrator (C4PO role)
        |       |
        |       +--> Policy / safeguarding gate
        |       +--> Learning pathway and assessment
        |       +--> Retrieval client
        |               |
        |               v
        |        Encyclopaedia Search RPC
        |        (SECURITY INVOKER + RLS)
        |               |
        |               v
        |        Published projection only
        |        exact Snowflake source pointers
        |
        +--> Contribution / curation workflow
        |       (human approval required)
        |
        +--> C5PO verification service
        |       (independent, versioned checks)
        |
        +--> Audit / learning progress events
                (minimal data, role-scoped)

Offline / operator-controlled lane:
Original Snowflake archive
        |
        v
Read-only bridge + integrity verifier
        |
        v
Deterministic private export + manifest
        |
        v
Human curation and publication eligibility
        |
        v
Separately approved authenticated importer
        |
        v
Published CommonGround projection
```

### 6.1 Trust boundaries

- **Browser:** publishable key only; user JWT for user-scoped operations; no service role, secret key, archive filesystem or privileged import endpoint.
- **Application/Edge:** verifies caller credentials; derives actor identity from validated claims; checks active profile, role, consent and assignment. Never accepts client-supplied actor ID as authority.
- **Database:** grants determine whether an operation is callable; RLS determines which rows are visible or mutable. Use SECURITY INVOKER for user-facing functions where feasible. Any SECURITY DEFINER function requires narrow grants, fixed search_path, explicit auth checks, reviewed privilege analysis and negative tests.
- **Canonical archive:** offline, read-only during audit/export. The browser never opens it.
- **Projection:** derived, rebuildable read model; not the canonical source. It carries exact source identity/version/hash separately from projection content digest.
- **C5PO:** separate verifier identity and code path; it must not share mutable model state as the sole basis of certification.
- **Human review:** explicit authority for publication, safeguarding actions and release signoff.

## 7. Knowledge and projection data contract

Each exported candidate record must carry:

| Field | Meaning |
|---|---|
| `source_archive_sha256` | Exact archive bytes digest |
| `source_object_id` | Canonical Snowflake object identity |
| `source_version` | Exact immutable object version |
| `source_payload_sha256` | Digest of canonical source payload bytes |
| `projection_schema_version` | Version of export mapping |
| `projection_row_sha256` | Digest of deterministic projected row |
| `classification` | Original classification, never silently upgraded |
| `publication_status` | Pending / approved / rejected / withdrawn |
| `publication_scope` | Private / assigned cohort / community / public |
| `approval_record_id` | Human approval evidence, required for published scope |
| `attribution` | Author/source/licence metadata |
| `evidence_status` | Proposed / established / derived / simulated / observed / reproduced / disputed |
| `created_at` | Source timestamp, not export time |
| `manifest_order` | Deterministic ordering key |

The manifest must pin archive digest, schema version, generator version, deterministic ordering, per-row hashes, excluded-record reasons and aggregate digest. Repeated runs over identical inputs and policy must produce byte-identical output.

### 7.1 Current archive publication decision

The inspected v0.11.0 catalogue contains 21 rows: 12 PROPOSED, 5 DERIVED and 4 EXPERIMENTAL; zero PUBLIC/COMMUNITY. All are marked `protected=0`, but that is not a publication grant. Accordingly, the first public/community projection export from this archive must contain **zero records** unless a separate explicit owner-approved publication decision establishes scope, rights and eligibility. A private audit manifest may inventory records and exclusions without exposing payloads.

Historical orphan blobs remain outside the publication pipeline. Preserve identity and stored-byte hash; do not delete, adopt, reconstruct or create canonical records for them in this POC.

## 8. Minimum data model (logical)

- `profiles`: auth subject, active state, minimal display attributes.
- `role_assignments`: subject, role, scope, grantor, validity window, revocation.
- `guardian_relationships`: verified relationship, consent scope, validity and revocation (only if required by deployment).
- `consent_records`: subject, purpose, policy version, guardian/subject authority, timestamp, withdrawal.
- `learning_goals`: owner, goal, subject area, status and timestamps.
- `study_sessions`: owner, goal reference, bounded status and timestamps.
- `learning_events`: minimal event type, rubric version, outcome and source references.
- `knowledge_contributions`: contributor, source digest, provenance, rights and workflow status.
- `knowledge_versions`: immutable content reference, source pointer, digest and version.
- `curation_decisions`: human reviewer, decision, reason, policy and evidence.
- `published_knowledge_projection`: rebuildable public/cohort index with exact canonical source pointer and publication decision reference.
- `verification_runs`: verifier version, input digest, test suite, result, limitations and timestamp.
- `safeguarding_events`: restricted metadata, category, escalation status and access audit; no general app access.
- `audit_events`: append-only security and governance events.

This is a logical model, not approved SQL or a migration. Before implementation, reconcile every entity against existing migrations and tables to avoid duplicate ledgers. Prefer extending the existing schema where its semantics are correct.

## 9. API and workflow contracts

| Operation | Caller | Required controls | Result |
|---|---|---|---|
| Search published knowledge | Authenticated user | Verified JWT, active profile, RLS, published status, scope filter | Source-linked results |
| Read own progress | Student | Owner predicate in RLS | Own progress only |
| Mentor progress view | Assigned mentor | Verified assignment and consent/policy | Minimal permitted summary |
| Start learning session | Student | Auth + active profile + consent/safety mode | Session ID |
| Save learning event | App service | Server-derived owner, schema validation, idempotency | Append-only event |
| Submit contribution | Authenticated contributor | Source digest, rights/provenance fields | Pending review |
| Approve publication | Authorized curator | MFA/role as required, explicit scope, reason, audit | Decision record |
| Run archive export | Operator-controlled offline runner | Pinned archive digest, read-only input, deterministic tool version | Private export + manifest |
| Import projection | Restricted backend operator/service | Verified manifest, approved decision, idempotency, exact source hash, rollback plan | Rebuildable projection |
| Run C5PO verification | Independent verifier | Immutable input digest, pinned verifier, test suite | PASS/FAIL/INDETERMINATE |

No endpoint accepts a user ID, role, publication status or source version from the browser as trusted authority. The server derives identity from validated auth context and resolves the exact permitted scope.

## 10. Security, privacy and safeguarding design

### Identity and access
- Verify JWT at the platform boundary and use caller-scoped database clients for user operations.
- Resolve profile and role server-side. An authenticated role alone is not authorization.
- Apply owner, assignment, cohort and consent predicates in RLS.
- Avoid authorization based on user-editable metadata.
- Revoke EXECUTE on internal functions from PUBLIC/anon; grant only to required roles.
- Keep service/secret credentials in server-side secret storage; rotate and audit them.
- For sensitive operations, consider session revocation and freshness checks, MFA and short-lived authorization.

### Student privacy
- Data minimisation: store learning outcomes and source pointers, not entire conversations by default.
- Define retention and deletion schedules before collecting student data.
- Separate identifiers from learning content where feasible.
- Encrypt transport and storage; restrict logs from containing prompts, secrets or sensitive student narratives.
- Do not use student content for model training or external sharing without valid, explicit authority and disclosure.
- Provide access, correction, export and deletion processes consistent with law and institutional policy.

### Safeguarding
- Define age bands, prohibited content, escalation triggers, response scripts and human responsibilities before any student pilot.
- No private one-to-one mentor messaging feature in the first POC unless moderation, reporting, retention and audit controls are implemented.
- No AI promise of secrecy; explain privacy boundaries honestly.
- Build an abuse/report button and visible help route.
- Test false positives, false negatives, adversarial prompts and handoff failures with qualified reviewers.
- Obtain jurisdiction-specific legal and safeguarding review before use with minors.

### Current Supabase platform considerations
- Keep RLS enabled on every exposed table and combine grants with row policies.
- Use SECURITY INVOKER for user-facing database functions where possible; scrutinise every SECURITY DEFINER function.
- Supabase's 2026 Data API exposure changes mean new public-schema tables may not be automatically exposed; table grants and API exposure must be reviewed explicitly rather than assumed.
- Use user-scoped Edge Function calls for user operations; do not use an admin client for ordinary user reads.
- Pin SDK/CLI versions and lockfiles. Do not upgrade CLI major versions as part of this POC without a separate compatibility review.

## 11. DingoOS and evidence governance integration

DingoOS contributions are represented as explicit, versioned modules:

- **α Generation:** proposes explanations, learning steps or candidate knowledge.
- **β Assessment:** evaluates comprehension and checks candidate outputs against defined rubrics.
- **γ Governance:** enforces provenance, privacy, role, consent, safety and publication constraints.
- **Σ Synthesis:** combines only eligible, traceable inputs and preserves disagreement/uncertainty.

C2PO may orchestrate; C3PO may synthesise; C4PO may provide broad cognitive/tutoring behaviour; C5PO verifies bounded claims. These names describe software roles, not proof of sentience or scientific validity.

For owner-supplied DingoOS equations D1–D4:
- Preserve source forms and source artifacts unchanged.
- Mark source authentication as incomplete until original provenance is verified.
- Store equations, dimensional analyses, code, test vectors and results as separate linked records.
- Keep simulations labelled SIMULATION; they cannot become physical evidence or promotion eligibility.
- Require Mathematician Coherence Oversight before new AI-derived mathematics is attributed to DingoOS or promoted.
- Do not use AC phase-current or other unvalidated equations as a student-facing factual explanation or production decision rule.

## 12. Observability and audit

Record structured events for:
- authentication failure and role/consent denial;
- source retrieval (source pointer, version, digest, result count; avoid logging sensitive query text unless justified);
- answer/source citations shown;
- user correction/dispute;
- assessment rubric version and outcome;
- curation/publication decisions;
- verification run input digest, code version and result;
- safeguarding escalation and authorized access;
- export/import manifest digests and idempotency key.

Audit records must be append-only or tamper-evident, access-controlled, time-synchronised and retained under a documented schedule. Hash chains help detect modification; they do not alone prove truth, authorship or authorization.

## 13. Acceptance criteria

### A. Student learning
- [ ] Student can complete the defined learning journey end-to-end in isolated test environment.
- [ ] Each knowledge-backed answer shows exact source and version.
- [ ] Unsupported answer returns an uncertainty/abstention response.
- [ ] Student can flag an error and see a correction without loss of prior history.
- [ ] Assessment checks application/explanation, not only answer matching.
- [ ] Student sees own progress only; assigned mentor sees only permitted summary.

### B. Knowledge integrity
- [ ] Archive SHA verified before processing.
- [ ] Every source pointer resolves to exact object/version.
- [ ] Canonical payload SHA remains distinct from projection digest.
- [ ] Orphan identities and hashes are unchanged before/after reads.
- [ ] Export is byte-identical on repeated runs.
- [ ] Missing, duplicate, unsupported or digest-mismatched source fails closed.
- [ ] No unapproved source appears in public/community projection.
- [ ] Current v0.11.0 public/community export is empty absent explicit publication approvals.

### C. Security and privacy
- [ ] Anonymous, wrong-user, inactive-user, wrong-role and revoked-consent negative tests fail closed.
- [ ] Browser bundle contains no service/secret credentials.
- [ ] RLS and grants are independently inspected for every exposed table/function.
- [ ] User-facing operations execute with caller-scoped authority.
- [ ] Mentor/guardian scope cannot be expanded by client-supplied identifiers.
- [ ] Safeguarding events are not readable through ordinary student/mentor APIs.
- [ ] Logs contain no secrets or unnecessary sensitive content.

### D. Independent assurance
- [ ] C5PO input digest binds all inputs, runner and verifier implementation.
- [ ] C5PO result is reproducible and versioned.
- [ ] SIM-only evidence cannot be promoted to observed/reproduced.
- [ ] Human review exists for publication, safeguarding and release.
- [ ] A failed or indeterminate check blocks the relevant release gate.

### E. Release readiness
- [ ] Repository candidate, exact commit and test evidence are pinned.
- [ ] Candidate app and live deployment parity are established.
- [ ] Authenticated end-to-end tests use synthetic identities in isolated environment.
- [ ] Backup, rollback, incident response, monitoring and support processes are tested.
- [ ] Accessibility and safeguarding reviews are signed.
- [ ] Data retention, consent and jurisdictional legal reviews are signed.
- [ ] Named human owner explicitly authorizes deployment.

## 14. Test strategy

1. **Unit:** schema validation, source pointer parsing, digest calculations, role/scope predicates, learning rubric and safeguarding rules.
2. **Property/determinism:** repeated export, stable ordering, canonical serialization, duplicate pointer rejection, idempotency.
3. **Archive integration:** exact pinned archive; object-store tests; bridge reads; before/after catalogue, dependency, audit and orphan snapshots.
4. **Security:** anonymous, wrong-user, inactive, wrong-role, revoked consent, forged actor ID, replayed token, stale role, mentor outside assignment, public function EXECUTE and RLS bypass attempts.
5. **Application E2E:** student session, retrieval, tutoring, practice, assessment, correction, progress, mentor summary and logout.
6. **Safeguarding:** qualified human-authored scenarios, escalation correctness, privacy boundaries and failure modes.
7. **Regression:** existing PR #63–#69 suites and exact-head CI.
8. **Operational:** backup/restore, migration rollback, secrets rotation, observability, rate limits and degraded-mode behaviour.

Use synthetic data only until legal, safeguarding, privacy and security gates permit a controlled pilot.

## 15. Delivery phases and gates

| Phase | Deliverable | Exit gate |
|---|---|---|
| P0 — design baseline | This document, threat model, data-flow map, role matrix | Human review of scope and safeguarding assumptions |
| P1 — archive verification | Run exact PR #69 verifier against pinned original archive | Full archive verifier PASS; no mutation |
| P2 — offline export | Deterministic private manifest/export and fixture suite | Byte-identical replay; source digest and exclusion tests PASS |
| P3 — publication governance | Curator workflow and explicit eligibility decision | No automatic promotion; decision audit verified |
| P4 — authenticated projection | Restricted, idempotent importer and RLS-safe projection | Synthetic identity/role matrix PASS; rollback proven |
| P5 — Study Buddy integration | Authenticated learning journey and progress | End-to-end test PASS; safeguarding/accessibility reviews |
| P6 — independent assurance | C5PO verification and evidence report | Independent reviewer signs bounded claims |
| P7 — release candidate | Deployment parity, runbooks, monitoring and rollback | Explicit owner release authorization |

**Current phase:** design baseline / P1 preparation. PR #69 replay CI passes, but exact PR #69 archive verifier execution remains unproven. No authenticated importer or end-to-end Study Buddy proof is claimed.

## 16. Known gaps and decisions still required

| Gap | Current state | Required resolution |
|---|---|---|
| Exact archive verifier | Not yet run from exact PR #69 source against original archive | Execute in controlled environment and record exact commit + archive digest |
| Archive delivery to CI | No approved version-pinned private artifact mechanism established | Owner chooses approved secure delivery path |
| Publication eligibility | 0 PUBLIC/COMMUNITY rows in v0.11.0 catalogue | Owner/curator explicitly approves rights and scope or export remains empty |
| Projection builder | Discovery path exists; deterministic publisher/rebuilder not proven | Implement offline exporter, then independently review |
| Authenticated handoff wiring | Reader and handoff components exist; app call path absent | Wire through server-side verified auth context |
| Live deployment parity | Live app is older than integrated candidate | Separate deployment inventory and approved release plan |
| Student safeguarding | Product principles exist; operational policy and qualified review incomplete | Jurisdiction-specific policy, escalation design and signoff |
| Study Buddy E2E | Not yet demonstrated against authenticated Supabase path | Isolated synthetic user journey |
| DingoOS math provenance | Owner equation source authentication incomplete | Recover original source and Mathematician review |
| Production readiness | Not established | Complete P0–P7 gates; no shortcut |

## 17. Definition of a successful POC demonstration

A reviewer can use a synthetic student account to:
1. sign in and see only the permitted student workspace;
2. select a learning goal;
3. receive a short, age-appropriate pathway;
4. retrieve a published, eligible source with exact provenance (or correctly receive no results when none is eligible);
5. work through a guided example and independent practice;
6. complete a transparent comprehension check;
7. flag an incorrect answer and see a traceable correction;
8. save and inspect own progress;
9. allow an assigned synthetic mentor to view only the approved summary;
10. inspect the evidence and audit record for each material action.

The demonstration must also show negative controls: wrong-user access denied, unapproved source excluded, missing source digest rejected, publication without human approval blocked, and service credentials absent from the browser.

A demo that uses in-memory fixtures must label them as synthetic and must not be represented as proof of Supabase persistence, real archive connectivity, production authentication or live student safeguarding.

## 18. Change control

This is a design baseline only. Implementation must be split into small reviewable PRs with:
- explicit scope and non-goals;
- source and artifact hashes;
- tests and exact workflow run links;
- security and privacy impact;
- migration/deployment impact (expected none until separately approved);
- rollback strategy;
- unresolved questions and evidence limitations.

Any change to canonical source records, publication classification, consent scope, student data access, safeguarding policy or production environment requires explicit human authorization and a separate review.

---

**Design conclusion:** The CommonGround + DingoOS Study Buddy POC is architecturally feasible as a staged, evidence-gated application. The present repository contains important components, but it does not yet prove the complete authenticated student journey or production deployment. The safe next build is the offline deterministic export and explicit publication-governance layer, followed by the verified-auth projection path and isolated Study Buddy E2E.
