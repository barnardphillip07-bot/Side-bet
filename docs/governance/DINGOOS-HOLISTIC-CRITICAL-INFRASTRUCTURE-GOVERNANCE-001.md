# DingoOS Holistic Critical-Infrastructure Governance Baseline 001

**Policy ID:** DINGOOS-HOLISTIC-CRITICAL-INFRASTRUCTURE-BASELINE-001  
**Version:** 1.0.0  
**Assessment date:** 2 December 2026  
**Status:** POC policy schema; not a certification, legal opinion or operational authorisation

## Purpose

Provide one proportional, cross-sector governance envelope for DingoOS services that may support essential public functions. CommonGround education is the first proving ground. The same baseline applies to all registered sectors; sector overlays add controls and cannot weaken the common baseline.

Every service assessment identifies its service boundary, owner/operator, jurisdiction, asset class, upstream/downstream dependencies and the consequences of loss, corruption, misuse or delayed recovery.

## Sector coverage

Education, health, energy, water, food, transport, communications, finance, emergency services, government, cloud/digital services and manufacturing. The list is extensible; an unregistered sector fails closed.

## Common mandatory controls

1. Accountable owner, decision authority and escalation.
2. All-hazards risk assessment and jurisdictional obligations mapping.
3. Unique identities, least privilege, strong privileged authentication and separation of duties.
4. Asset inventory, secure configuration, vulnerability and patch management.
5. Physical access, insider/personnel security and supply-chain risk.
6. Data classification, source/version lineage, integrity, retention and correction.
7. Privacy, purpose limitation, consent or other lawful basis, rights and redress.
8. AI provenance, uncertainty, human oversight, override and appeal; no AI self-certification.
9. Controlled changes, independent review, rollback and release evidence.
10. Incident detection, response, communication and post-incident learning.
11. Business continuity, recoverability, independent backup and tested restoration.
12. Cross-sector/cross-border dependency and cascading-failure analysis, including natural hazards, climate and public-health disruption.
13. Safety case, hazard register, safe operating envelope and stop-work authority.
14. Monitoring, tamper-evident audit and time integrity.
15. Open interfaces, data portability and provider exit.
16. Accessibility, fairness, human rights and community impact.
17. Environmental and lifecycle impact.

## Proportionality

Controls remain mandatory, but evidence depth, review frequency, test scope and assurance independence scale with service-failure consequence, affected population, safety/health/economic/democratic/environmental impact, interdependency and substitutability, cyber/physical exposure, recovery tolerance, jurisdiction and actual regulatory classification.

T1–T4 are DingoOS engineering triage tiers only; they do not replace a regulator's asset classification or an operator's statutory obligations.

## Evidence semantics

Each evidence record requires a control ID and policy version, evidence reference/hash, accountable owner, independent verifier, timezone-aware verification timestamp, status, expiry/review date and linked corrective action. The current evaluator accepts only independently verified evidence with a reference, verifier and timezone-aware timestamp. It returns EVIDENCE_COMPLETE or BLOCKED and always returns certification=false. Evidence completeness is not proof of evidence truth, legal compliance, safety or fitness for operation.

## Current framework alignment checked 2 December 2026

These are indicative control crosswalks, not blanket claims that every framework applies to every deployment:

| Framework | Status / scope | DingoOS use |
|---|---|---|
| Australia SOCI Act 2018 / CIRMP Rules LIN 23/006 | Latest Rules compilation surfaced as F2026C00562, C02, 10 June 2026; asset/entity scope-dependent | All-hazards, cyber, personnel, supply chain, physical and natural hazard risk |
| ASD Essentials series | Launched October 2026; initial chapters cover Enterprise IT, OT and Cloud | Use current technology-specific cyber mitigations; do not rely on Essential Eight alone as the complete cross-technology baseline |
| ASD Information Security Manual | September 2026 edition | Risk-based IT/OT system security and assurance |
| APRA CPS 230 | In force 1 July 2026 for APRA-regulated entities | Critical operations, tolerance levels, continuity and service-provider risk |
| NIST CSF 2.0 | Published February 2024 | Cross-sector cybersecurity risk outcomes and governance |
| ISO/IEC 27001:2022 | Published standard | Information security management system |
| ISA/IEC 62443 series | Industrial automation/control systems series | OT security and safety/security interface |
| EU NIS2 Directive 2022/2555 | Applies since 18 October 2024; national transposition and scope must be checked | Cyber risk management and incident reporting for in-scope entities |
| EU CER Directive 2022/2557 | In force; Member State critical-entity identification deadline 17 July 2026 | All-hazards, cross-sector and cross-border resilience |
| ISO 22301:2019 | Published business continuity standard; replacement draft is not a published replacement | Continuity management; do not treat ISO/CD 22301 as current normative text |

### Source register

- [Australian CIRMP Rules — Federal Register of Legislation](https://www.legislation.gov.au/F2023L00112/latest)
- [ASD Essentials — October 2026 announcement](https://www.cyber.gov.au/news/asd-essentials-evolving-our-approach-to-cyber-security-resilience)
- [ASD Information Security Manual — September 2026](https://www.cyber.gov.au/ism/2026-09)
- [APRA CPS 230](https://www.apra.gov.au/standards/cps-230)
- [NIST Cybersecurity Framework 2.0](https://www.nist.gov/publications/nist-cybersecurity-framework-csf-20)
- [ISO/IEC 27001:2022](https://www.iso.org/standard/27001)
- [ISA/IEC 62443 series](https://www.isa.org/standards-and-publications/isa-standards/isa-iec-62443-series)
- [EU NIS2 Directive](https://eur-lex.europa.eu/legal-content/EN/LSU/?uri=celex%3A32022L2555)
- [EU Critical Entities Resilience Directive](https://eur-lex.europa.eu/legal-content/en/ALL/?uri=CELEX%3A32022L2557)
- [ISO 22301:2019](https://www.iso.org/standard/75106.html)

## Application to DingoOS

- **Knowledge Snowflake:** single canonical version/provenance/audit backbone; no parallel content ledger.
- **CommonGround:** contribution, consent, collaboration and safeguarding.
- **Encyclopaedia:** read/search/presentation projection pinned to canonical object/version.
- **Dictionary:** controlled terminology, aliases, ontology and ambiguity handling.
- **C4PO:** analysis and structured proposals; cannot approve or certify itself.
- **C5PO:** independent verification evidence; cannot publish or replace accountable human authority.
- **Human governance:** risk acceptance, exceptions, publication and operational authorisation.
- **Operations:** independent telemetry, incident response, tested backup/restore and service exit.

## POC implementation status

Implemented in this branch: versioned JSON policy catalogue and sector overlays; fail-closed evaluator; tests for all-sector coverage, unsupported-sector rejection, attempted baseline weakening, self-asserted evidence and timestamp validity; CI integration.

Not yet implemented: user-facing governance console and service/asset registry; signed evidence envelopes and evidence expiry; automated jurisdictional applicability engine; live OT/IT telemetry, incident and continuity orchestration; regulator approvals, safety cases and external audits.

**Release rule:** a DingoOS POC evidence pass must never be represented as regulatory compliance, safety certification or authority to operate critical infrastructure.
