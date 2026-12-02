# DingoOS Engineering Standard — Proportional Assurance and Release Gates

**ID:** DINGOOS-ENG-STD-001  
**Version:** 1.0.0  
**Effective:** immediately for new and amended POC work  
**Authority:** engineering baseline; sector law, regulator directions and formally adopted standards take precedence where applicable  
**Status:** mandatory repository practice; not a certification

## 1. Non-negotiable engineering rules

1. **Source-first, provenance-first.** Preserve source artefacts byte-for-byte. Never silently overwrite originals, invent missing source material, or attribute assistant-generated equations or text to the user.
2. **Truth labels.** Every material claim is tagged in records as ORIGINAL, ESTABLISHED, DERIVED, PROPOSED, ASSUMED, SIMULATED, OBSERVED, REPRODUCED or VERIFIED. A simulation is never described as an observation or experiment.
3. **Single canonical knowledge backbone.** Knowledge Snowflake is the canonical version/provenance/audit store. Application databases and search indexes are projections or workflow stores, not competing canonical ledgers.
4. **Fail closed.** Unknown identity, role, version, provenance, consent, policy, sector, dependency, verification or service state blocks consequential action. No demo bypass in a live path.
5. **Least privilege by default.** Deny by default; RLS and grants are both required; browser clients receive only necessary privileges; mutation occurs through narrow, audited RPC/service boundaries.
6. **Separation of duties.** Author, proposer, verifier, approver, publisher and operator are distinct duties where risk warrants. C4PO cannot self-certify. C5PO verification does not itself publish. Human authority remains accountable.
7. **Privacy and rights before collection or release.** Define purpose, minimum data, lawful basis/consent, notice version, retention, correction, export and deletion before live personal-data collection. No live cohort while notice/safeguarding is draft.
8. **Safety and human control.** Consequential operations require hazard analysis, safe states, human override, stop-work, escalation and tested recovery.
9. **Reproducible changes.** Every code, schema, policy or configuration change has a change record, tests, review, rollback and traceable commit. No unreviewed production migration.
10. **No unearned assurance.** “Passed tests” means only the named tests passed. It does not imply security, compliance, safety, deployment or production readiness.

## 2. Required change record

Every material change must state:
- purpose, user impact and system/service boundary;
- requirement IDs and threat/hazard/risk addressed;
- source artefacts and provenance classification;
- files, database objects, APIs and dependencies affected;
- data classification and privacy/rights impact;
- failure modes, abuse cases and cross-sector consequences;
- implementation and migration/rollback plan;
- automated tests, manual tests and evidence references;
- unresolved gaps, assumptions and accepted risks with named authority;
- exact commit, build and release identifiers.

No unresolved critical/high risk may be silently waived. Exceptions require a named accountable owner, rationale, compensating controls, expiry and review date; legal/safety prohibitions are not waivable by engineering.

## 3. Minimum definition of done

A change is not done until all applicable checks pass:

### Design
- Requirements are testable and linked to acceptance criteria.
- Threat model, misuse cases, hazard analysis and privacy/data-flow review are proportionate to impact.
- Interfaces, schemas, data ownership and canonical/projection boundaries are explicit.
- Accessibility, degraded mode, interoperability and exit/portability are considered.

### Build
- Input validation, output encoding, parameterised database access and secret hygiene are implemented.
- Authentication, authorisation, tenant isolation and RLS are tested independently.
- Migrations are forward-safe, repeatable where possible, reviewed, backed up and have a tested rollback/forward-recovery path.
- Dependencies are pinned/locked and build provenance is retained.
- Logs avoid secrets and unnecessary personal data; audit records are integrity-protected.

### Verify
- Unit, integration, contract, negative, permission-boundary and regression tests pass.
- Security tests include unauthenticated, wrong-role, stale-version, tampered-hash, replay, cross-tenant and privilege-escalation cases as applicable.
- Data integrity, provenance, dependency and audit-chain checks pass.
- Performance and capacity are measured against stated workload and service objectives; no invented capacity claims.
- Backup restore, disaster recovery and incident playbooks are exercised before critical service release.
- Independent review is required for critical/high impact, safety-related or security-boundary changes.

### Release
- Named service owner and operator accept the exact build and residual risks.
- Applicable jurisdictional and sector obligations are mapped by a competent reviewer.
- Privacy notice, safeguarding, consent and user support are approved before live participants.
- Deployment environment, access, monitoring, alerting, rollback and recovery are verified.
- Release is signed/traceable and has a tested rollback or safe disable path.

### Operate and evolve
- Monitor service objectives, security events, data quality, drift and dependency health.
- Exercise incident response, continuity, restore and supplier exit at risk-based intervals.
- Track vulnerabilities, corrective actions, exceptions, evidence expiry and review dates.
- Publish corrections and version history; preserve superseded evidence.

## 4. Risk-based assurance tiers

- **T1 — Critical/high consequence:** independent design/security/safety review; adversarial testing; multi-failure and cascading-impact exercises; witnessed backup restore and recovery; formal operational authorisation.
- **T2 — Major essential service:** independent review of critical boundaries; integration and resilience exercises; documented recovery and supplier exit.
- **T3 — Important service:** peer review, automated security/negative tests, documented continuity and recovery.
- **T4 — Low consequence:** automated tests and peer review remain mandatory; simplify evidence depth, never remove baseline controls.

Tier is based on consequence and interdependency, not project budget or team preference. Reassess after architecture, exposure, user population or dependency changes.

## 5. AI and C4PO/C5PO requirements

- Record model/provider/version, tools, prompt/configuration version, input data classes, output hash, reviewer and uncertainty for material AI-assisted work.
- AI output is a proposal until verified; do not let the model grant itself authority, fabricate citations, or convert missing evidence into facts.
- Preserve original human artefacts separately from AI transformations.
- High-impact AI-supported decisions require meaningful human review, explanation, appeal and override.
- C4PO may analyse, plan and propose; C5PO must independently verify exact-version evidence; neither can exercise legal/operator authority.
- No claim of sentience, consciousness, autonomy or validated intelligence from conversational behaviour alone.

## 6. DingoOS-specific architecture rules

- CommonGround is the collaboration and consent workflow, not the canonical knowledge ledger.
- Encyclopaedia is a search/discovery/presentation projection pinned to exact Snowflake object/version identifiers.
- Dictionary is controlled terminology and ontology, with ambiguity and provenance retained.
- Knowledge Snowflake preserves immutable versions, dependencies and audit provenance; orphan source blobs are preserved and never silently adopted.
- TAAP/search indexes are rebuildable projections; no TAAP-only canonical publication.
- C4PO/C5PO evidence is bound to exact content and version hashes.
- Publication and operational activation are separate human-authorised gates.

## 7. Mandatory status vocabulary

Use explicit statuses: NOT STARTED, IN PROGRESS, BLOCKED, IMPLEMENTED, TESTED, INDEPENDENTLY VERIFIED, DEPLOYED, OPERATIONAL, RELEASED, RETIRED. Do not collapse them into “complete”.

For scientific/engineering claims, also state evidence class: PROPOSED, DERIVED, SIMULATED, OBSERVED, REPRODUCED or EXPERIMENTALLY SUPPORTED.

## 8. POC boundary

The current DingoOS/CommonGround work remains a POC until real identities, approved privacy/safeguarding, trusted Snowflake service boundary, verified preview deployment, operational runbooks, tested restore and independent security review exist. A POC must use synthetic data for tests and must not connect to live critical-infrastructure control systems or execute operational commands.

## 9. External standards and law

Use the current applicable jurisdictional law, regulator rules and authoritative standards for each service. Indicative crosswalks in the governance baseline are discovery aids only. Record edition, publication/effective date, scope, regulator interpretation and reviewer. Never claim compliance solely from a mapping or checklist. For Australian critical infrastructure, assess SOCI Act/CIRMP scope and applicable sector-specific rules; use current ASD guidance appropriate to IT, OT or cloud; apply APRA CPS 230 only to in-scope APRA-regulated entities. International deployments require local legal and regulatory mapping.

## 10. Gate decision

A reviewer records PASS, FAIL or NOT APPLICABLE for each gate with evidence. NOT APPLICABLE requires rationale. Missing evidence is FAIL/BLOCKED, never an implicit pass. Release is blocked by any failed mandatory gate or unexpired critical/high risk without authorised exception.
