# DingoOS Defensive Cybersecurity Training Programme

**Artifact:** DINGOOS-SEC-EDU-001  
**Revision:** 0.1.0  
**Status:** PROPOSED / DEFENSIVE TRAINING ONLY

## Programme purpose

Train builders, operators, analysts and learners to prevent, detect, contain and recover from cyber incidents using authorised, isolated training environments. All exercises must use systems owned by the programme or covered by written authorisation.

## Learning pathways

### 1. Security foundations
- Threat modelling: assets, actors, trust boundaries, attack surface, likelihood and impact.
- Identity, authentication, authorisation, least privilege and zero trust.
- Secure configuration, patching, backups and recovery.
- Data classification, confidentiality, integrity and availability.
- Privacy, evidence handling and responsible disclosure.

**Assessment:** draw a data-flow/trust-boundary map and identify at least ten abuse cases for a toy application.

### 2. Secure software and supply chain
- Input validation, output encoding and safe parsing.
- Session management, MFA, access control and secrets handling.
- Dependency pinning, SBOM, signing and build provenance.
- Code review, static analysis, dynamic tests and security regression.
- Secure CI/CD and protected release processes.

**Assessment:** repair a deliberately vulnerable local training application and demonstrate tests for each fixed issue.

### 3. Defensive operations
- Read authentication, endpoint, application and cloud audit events.
- Detect credential stuffing, unusual session use, privilege escalation and suspicious egress.
- Build alert logic with precision/recall and false-positive measurements.
- Triage severity, maintain an incident timeline and preserve evidence.
- Use playbooks and escalation paths without exceeding authority.

**Assessment:** triage a synthetic event corpus, justify severity, identify missing telemetry and create a safe response plan.

### 4. Deception and closed-loop learning
- Distinguish decoy accounts, honeytokens, honeypots and production identity.
- Build isolated, synthetic-data-only decoy labs.
- Confirm network segmentation and outbound-egress denial before activation.
- Observe and record interaction without attacking, tracking beyond lawful boundaries or contacting third parties.
- Convert confirmed observations into reviewed detection tests and regression cases.

**Assessment:** tabletop or isolated lab exercise with synthetic events. Learners must prove no route to production and no outbound internet connectivity.

### 5. Incident response and recovery
- Preparation, detection, analysis, containment, eradication, recovery and lessons learned.
- Evidence chain of custody, clock synchronisation and log integrity.
- Credential rotation, session revocation and scoped host isolation.
- Backup restoration, recovery objectives and post-incident review.
- Communication and notification under the applicable legal and contractual obligations.

**Assessment:** conduct a simulated incident; restore a toy service from a known-good backup and produce an evidence-backed after-action report.

### 6. Security architecture and IP protection
- Segmented trust zones and separate operational control planes.
- Private IP vaults, cryptographic key custody and export approvals.
- Public-safe implementation versus restricted canonical source.
- Provenance, licensing, trade-secret handling and contributor agreements.
- Secure research environments and sanitised publication.

**Assessment:** classify a sample set of source, design, dataset and equation artefacts; propose access controls and demonstrate a denied unauthorised export.

## Closed-loop curriculum lifecycle

1. Train on synthetic systems and data.
2. Assess against a declared rubric.
3. Record only necessary training evidence.
4. Review errors and false assumptions with an instructor.
5. Add a versioned test to the defensive exercise library.
6. Re-run regression exercises after curriculum or control changes.
7. Independently review outcomes and refresh content when standards or threats change.

No psychological conditioning, coercive persuasion, behavioural manipulation or diagnosis profiling is used. "Belief redirection" means challenging unsafe assumptions with evidence, explaining why the safe control applies, and guiding the learner towards an authorised sandbox exercise.

## Evaluation

Track:
- time to detect and triage synthetic incidents;
- true/false positive and false negative rates;
- proportion of privileged actions requiring phishing-resistant MFA;
- time to patch priority vulnerabilities;
- success rate of tested backup restoration;
- decoy isolation and egress-test results;
- policy regression pass rate;
- learner ability to explain decisions and limits;
- number of unresolved critical/high findings.

A score is not a certification. Completion requires practical demonstration, instructor review and a documented scope of competence.
