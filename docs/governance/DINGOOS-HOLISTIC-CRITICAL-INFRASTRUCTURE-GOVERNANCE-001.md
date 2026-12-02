# DingoOS Holistic Critical-Infrastructure Governance Baseline 001

**Policy ID:** DINGOOS-HOLISTIC-CRITICAL-INFRASTRUCTURE-BASELINE-001  
**Version:** 1.0.0  
**Assessment date:** 2 December 2026  
**Status:** POC policy schema; not a certification, legal opinion or operational authorisation

## Purpose

Provide one proportional, cross-sector governance envelope for DingoOS services that may support essential public functions. CommonGround education is the first proving ground. The same baseline applies to all registered sectors; sector overlays add controls and cannot weaken the common baseline.

The policy is designed for systems-of-systems and interdependent infrastructure. A service assessment must identify its actual service boundary, owner/operator, jurisdiction, asset class, upstream and downstream dependencies, and the consequences of loss, corruption, misuse or delayed recovery.

## Sector coverage

The machine-readable catalogue currently covers education, health, energy, water, food, transport, communications, finance, emergency services, government, cloud/digital services and manufacturing. The list is extensible; an unregistered sector fails closed rather than inheriting an assumed profile.

## Common mandatory controls

The policy engine enforces evidence for:

1. accountable ownership, authority and escalation;
2. all-hazards risk assessment and regulatory obligation mapping;
3. identity, least privilege, strong privileged authentication and separation of duties;
4. asset inventory, secure configuration, vulnerability and patch management;
5. physical/personnel security and supply-chain risk;
6. data classification, source/version lineage, integrity, retention and correction;
7. privacy, purpose limitation, consent or other lawful basis, rights and redress;
8. AI system provenance, uncertainty, human oversight, override and appeal; no AI self-certification;
9. controlled changes, independent review, rollback and release evidence;
10. incident detection, response, communication and post-incident learning;
11. business continuity, recoverability, independent backup and tested restoration;
12. cross-sector/cross-border dependency and cascading-failure analysis;
13. safety case, hazard register, safe operating envelope and stop-work authority;
14. monitoring, tamper-evident audit and time integrity;
15. open interfaces, data portability and provider exit;
16. accessibility, fairness, human rights and community impact;
17. environmental and lifecycle impact.

## Proportionality

Controls remain mandatory, but evidence depth, review frequency, test scope and assurance independence scale with:
- consequence of service failure or misuse;
- number and vulnerability of affected people;
- safety, health, economic, democratic and environmental impact;
- interdependency, concentration and substitutability;
- cyber/physical threat exposure;
- recovery time and tolerance for degraded operation;
- jurisdiction and actual regulatory classification.

T1–T4 tiers are engineering triage categories only; they do not replace a regulator's asset classification or an operator's statutory obligations.

## Evidence and decision semantics

Every control evidence record must contain:
- control ID and policy version;
- evidence reference and immutable hash where appropriate;
- responsible owner;
- independent verifier identity;
- timezone-aware verification timestamp;
- status: missing, planned, implemented, tested, independently_verified, accepted_exception, or rejected;
- expiry/review date and linked corrective action where applicable.

The current prototype evaluator accepts only `status=verified`, a non-empty evidence reference, a verifier identity and a timezone-aware timestamp. It returns `EVIDENCE_COMPLETE` or `BLOCKED`; it always returns `certification=false`. Evidence completeness is not proof of the evidence's truth, legal compliance, safety or fitness for operation. A future version should model evidence freshness, signatures, scope, expiry and exception authority before operational use.

## Framework alignment — current reference set

These are indicative control crosswalks, not blanket claims that any one framework applies to every DingoOS deployment:

| Framework | Current status checked 2 Dec 2026 | DingoOS use |
|---|---|---|
| Australia SOCI Act 2018 / CIRMP Rules LIN 23/006 | Rules latest compilation surfaced as F2026C00562, C02, 10 June 2026; scope and enhanced requirements asset-dependent | All-hazards, cyber, personnel, supply chain, physical and natural hazard risk |
| ASD Essentials series | Launched October 2026; initial chapters cover Enterprise IT, OT and Cloud | Use current technology-specific cyber mitigations; do not rely on Essential Eight alone as the full cross-technology baseline |
| ASD Information Security Manual | September 2026 edition | Risk-based IT/OT system security and assurance |
| APRA CPS 230 | In force 1 July 2026 for APRA-regulated entities | Critical operations, tolerance levels, continuity and service-provider risk |
| NIST CSF 2.0 | Published February 2024 | Cross-sector cyber risk outcomes and governance |
| ISO/IEC 27001:2022 | Published standard | Information security management system |
| ISA/IEC 62443 series | Industrial automation/control systems series | OT security, safety/security interface and lifecycle |
| EU NIS2 Directive 2022/2555 | Rules apply since 18 October 2024; national transposition and scope must be checked | Cyber risk management and incident reporting for in-scope entities |
| EU CER Directive 2022/2557 | In force; Member State critical-entity identification deadline 17 July 2026 | All-hazards, cross-sector and cross-border resilience |
| ISO 22301:2019 | Published business continuity standard; replacement draft is not yet a published replacement | Continuity management; do not treat ISO/CD 22301 as current normative text |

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

## Application to DingoOS architecture

- **Knowledge Snowflake:** single canonical version/provenance/audit backbone; no parallel content ledger.
- **CommonGround:** contribution, consent, collaboration and safeguarding workflow.
- **Encyclopaedia:** read/search/presentation projection pinned to canonical object/version.
- **Dictionary:** controlled terminology, aliases, ontology and ambiguity handling.
- **C4PO:** analysis and structured proposals; cannot approve or certify itself.
- **C5PO:** independent verification evidence; cannot publish or replace accountable human authority.
- **Human governance:** risk acceptance, exception approval, publication and operational authorisation.
- **Monitoring/continuity:** independent operational telemetry, incident response, tested backup/restore and service exit.

## POC implementation status

Implemented in this branch:
- versioned JSON policy catalogue and sector overlays;
- fail-closed evaluator requiring independently verified evidence;
- tests for all-sector baseline coverage, unsupported-sector rejection, attempted baseline weakening, self-asserted evidence and timestamp validity;
- CI integration.

Not yet implemented:
- user-facing governance console and service/asset registry;
- cryptographically signed evidence envelopes and evidence expiry;
- automated legal/jurisdictional applicability engine;
- live OT/IT telemetry, incident-management and continuity orchestration;
- sector regulator approvals, safety cases and external audits.

**Release rule:** a DingoOS POC evidence pass must never be represented as an operator's regulatory compliance, safety certification or authority to operate critical infrastructure.
