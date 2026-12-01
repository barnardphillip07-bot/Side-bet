# DINGOOS-POC-STD-001 — Requirements and Evidence Matrix

- Artifact: Requirements and Evidence Matrix
- Revision: Rev0.2 — controlled draft for review
- Date: 2026-12-02
- Repository: barnardphillip07-bot/Side-bet
- Branch: dingoos/poc-requirements-evidence-matrix-002
- Parent baseline: dingoos/poc-g0-o6-charter-001
- Status: DERIVED PUBLIC-SAFE DRAFT — NOT RATIFIED — POC NOT ACCEPTED
- Classification: New derived requirements artifact; not authenticated historical DingoOS/BIF source.
- Authority: Subject to human project-owner ratification and independent technical review.
- Supersedes: The informal in-chat Rev0.1 matrix only. Does not replace or modify the G0 Charter Rev0.1, canonical DingoOS, protected BIF or any existing subsystem baseline.

## 1. Purpose and governing rules

This matrix defines verifiable requirements, evidence, ownership, verification methods and acceptance status for the DingoOS proof-of-concept programme and its C4PO, Study Buddy and Knowledge Snowflake interfaces.

Governing method:

> Recover what existed, establish what is true, derive what follows, and only then claim what is new.

Requirements in this document are proposed DingoOS internal controls. They become normative only after the proper human authority adopts this revision. The NASA crosswalk is an engineering reference and applicability assessment; it does not state or imply NASA certification, endorsement or legal applicability.

### 1.1 Evidence classes

- AUTHENTICATED SOURCE: source identity and authority are established by evidence appropriate to the source.
- RECOVERED / HASH-VERIFIED: bytes and hash are verified; authorship, authority or legal chain of title may remain unknown.
- ESTABLISHED SCIENCE: externally supported scientific/engineering knowledge with a traceable source.
- DERIVED: result logically or mathematically derived from stated sources and assumptions.
- PROPOSED: design or requirement not yet adopted or tested.
- ASSUMPTION: input accepted provisionally, with owner and consequence stated.
- SIMULATED: synthetic or computational result; not empirical evidence.
- OBSERVED: directly measured/observed with traceable instrument, environment and raw data.
- REPRODUCED: independently repeated under documented conditions.
- EXPERIMENTALLY SUPPORTED: empirical evidence supports a defined claim within a stated domain.

A hash establishes byte identity relative to a known digest; it does not by itself authenticate source origin, authorship, scientific truth or chain of title.

### 1.2 Status vocabulary

| Status | Meaning |
|---|---|
| PASS | All applicable acceptance criteria met with traceable and reviewable evidence |
| FAIL | Evidence demonstrates that a mandatory criterion is not met |
| INCONCLUSIVE | Evidence is insufficient, ambiguous, underpowered or statistically indeterminate |
| BLOCKED | A prerequisite, authority, source, permission or required independent role is unavailable |
| NOT RUN | Required activity has not been executed |
| PROPOSAL | Proposed requirement/design not yet adopted or tested |
| SIMULATED | Synthetic or computational test result only |
| OBSERVED | Direct empirical observation recorded |
| REPRODUCED | Independent reproduction completed |
| EXPERIMENTALLY SUPPORTED | Appropriate experiment supports a scoped claim |

No result may be promoted from SIMULATED to OBSERVED, REPRODUCED or EXPERIMENTALLY SUPPORTED without the corresponding evidence. INCONCLUSIVE is not FAIL and cannot be promoted to PASS.

## 2. Programme acceptance gates

All applicable mandatory gate requirements are conjunctive. A high score on one dimension cannot compensate for a failed safety, privacy, source-integrity, validation or independent-review condition.

| Gate | Required outcome | Minimum evidence | Accountable owner | Current disposition |
|---|---|---|---|---|
| G0 — Authority and intended use | Define need, intended use, limits, roles, decision rights, risk, evidence custody and acceptance criteria | Approved charter, use-case/limits statement, role and conflict register, risk classification, acceptance plan | Human project owner | DRAFT — NOT CLOSED |
| G1 — Source and provenance | Identify exact source revisions and distinguish original, recovered, established, derived and proposed content | Immutable sources, digests, provenance, revision map, evidence classification, equation register | Evidence custodian; source owner | NOT CLOSED |
| G2 — Conceptual and mathematical validity | State model, assumptions, dimensions, units, boundaries, predictions and validity domain | Model dossier, dimensional analysis, derivations, independent mathematical review and counterexample attempts | Domain lead; Mathematician Coherence Oversight | NOT CLOSED |
| G3 — Software verification | Demonstrate implementation conforms to requirements and behaves safely at boundaries | Unit, integration, regression, property, negative, fault-injection and end-to-end test reports; pinned environment | Engineering lead; C5PO review | PARTIAL COMPONENT EVIDENCE — NOT ACCEPTED |
| G4 — Empirical validation | Compare the model/system against relevant real-world referents for its intended use | Data authority, pedigree, protocol, ground-truth/referent definition, validation report, domain of validation | Domain lead; independent reviewer | NOT RUN / HOLD |
| G5 — Uncertainty and robustness | Characterise uncertainty, calibration, sensitivity, generalisation, subgroup performance and credible failure modes | Statistical plan, split manifests, uncertainty and calibration report, sensitivity/robustness/falsification report | Evaluation lead; C5PO | NOT CLOSED |
| G6 — Evidence continuity | Use existing Knowledge Snowflake with immutable versions, exact dependencies and recoverable evidence | Object references, exact versions, hashes, lineage, audit verification, access/backup/restore reports | Knowledge Snowflake custodian | PROTOTYPE EVIDENCE — QUALIFICATION OPEN |
| G7 — Unified operation | Demonstrate controlled end-to-end C4PO/Study Buddy/evaluation/Snowflake interfaces | Runtime and interface versions, integration tests, replay, fault handling, user workflow evidence | Integration lead | NOT RUN |
| G8 — Independent acceptance and release | Independently review exact tested release and obtain human decision authority | C5PO report, MCIVP/Mathematician review where applicable, unresolved risks, signed acceptance and release manifest | Human project owner/release authority | NOT RUN / HOLD |

G0 readiness is not evidence that an innovation works. G3 software verification is not empirical validation. G6 storage integrity is not proof that stored scientific claims are true. C4PO cannot certify itself.

## 3. DingoOS internal requirements and evidence matrix

### 3.1 Governance, source integrity and mathematical validity

| ID | Requirement (shall) | Owner / component | Required evidence and verification | Gate |
|---|---|---|---|---|
| POC-GOV-001 | Each POC shall state intended use, intended users, affected parties, decision consequences, operating domain, exclusions and prohibited uses. | Human owner; all POCs | Approved use-case and limits statement; review against actual proposed use | G0 |
| POC-GOV-002 | Each POC shall assign accountable human ownership, technical/domain ownership, evidence custody, privacy/safety responsibility and independent review. | Human owner; C5PO; MCIVP | Role register, delegated authority, competence and conflict declarations | G0/G8 |
| POC-GOV-003 | Each POC shall maintain assumptions, limitations, risks, defects, deviations, unresolved questions and negative findings. | Programme lead; all components | Versioned risk/defect/assumption register and report audit | G0–G8 |
| POC-GOV-004 | Requirements, source, code, data, model, configurations, tests and release artefacts shall be version-controlled and recoverable. | Engineering lead; Knowledge Snowflake | Revision manifest, digests, dependency references, rollback/replay test | G1/G6 |
| POC-GOV-005 | No claim shall be promoted or released without an explicit decision linked to exact evidence and exact artefact versions. | Human owner; C5PO | Gate decision and release record, evidence-reference audit | G8 |
| POC-SRC-001 | Original source artefacts shall be preserved byte-for-byte; derived changes shall be separate and shall not silently overwrite originals. | Source custodian | Source digest comparison, immutable source reference and change history | G1 |
| POC-SRC-002 | Every equation, model and technical claim shall identify source, author/authority where known, revision, units, assumptions, evidence class and status. | Domain owner; mathematics | Equation/claim register and sampled source audit | G1/G2 |
| POC-SRC-003 | Original, established, recovered, reconstructed, derived, proposed, assumed, simulated, observed and experimentally supported material shall be explicitly distinguished. | All authors/reviewers | Schema validation and reviewer sampling | G1/G2 |
| POC-MATH-001 | Mathematical models shall define variables, dimensions, units, coordinate frames, assumptions, initial/boundary conditions and limits. | Mathematics/physics lead | Dimensional-analysis report, model dossier, independent review | G2 |
| POC-MATH-002 | Any novel mathematical or physical claim shall have a derivation or explicit hypothesis, falsifiable predictions, competing explanations and an appropriate verification/validation plan. | Domain owner; MCIVP | Derivation dossier; counterexample and falsification report; experiment design when needed | G2/G4 |
| POC-MATH-003 | D1–D4 shall not be labelled authenticated originals until original source material and provenance are recovered and verified. | Source custodian; mathematics lead | Original source location, byte digest, lineage, author/authority evidence and owner confirmation | G1 |
| POC-GOV-006 | Gate acceptance criteria, exclusions, evaluation units, decision thresholds and stop rules shall be fixed before access to locked evaluation outcomes. | Evaluation lead; human owner | Dated protocol, locked-test custody evidence and change log | G0/G5 |
| POC-GOV-007 | Safety, privacy, security, legal/data authority and resource constraints shall be hard constraints; a weighted score shall not compensate for a hard-constraint failure. | Safety/privacy/security owners | Risk assessment, test cases and release-blocking controls | G0/G3/G8 |

### 3.2 C4PO and objective innovation evaluation

| ID | Requirement (shall) | Owner / component | Required evidence and verification | Gate |
|---|---|---|---|---|
| C4PO-001 | Each evaluated episode shall expose traceable input, context/state, model/configuration, inference, output and evidence references. | C4PO runtime | Replayable episode manifest and exact versioned references | G3/G6/G7 |
| C4PO-002 | C4PO shall distinguish observation, inference, recommendation, assumption and verified fact in outputs and records. | C4PO | Output-schema tests; unsupported-certainty and citation tests | G3 |
| C4PO-003 | C4PO shall not certify its own model, teaching quality, scientific claim or promotion decision. | C4PO/C5PO | Authorization test; distinct review path; audit of decision authority | G0/G8 |
| C4PO-004 | Candidate comparisons shall use a justified conventional baseline, comparable conditions and metrics fixed before locked-test access. | OIE/O6 evaluator | Baseline roster, selection rationale, tuning budget and frozen protocol | G0/G5 |
| C4PO-005 | Evaluation splits shall reflect the claimed generalisation target and prevent entity, temporal, preprocessing and model-selection leakage. | C4PO-CV | Participant/learner-grouped splits for new-person generalisation; chronological/rolling-origin splits for future-episode claims; leakage audit | G0/G5 |
| C4PO-006 | Statistical analysis shall respect the independent sampling unit, clustering/repeated measures, dependence, stopping rules and multiplicity. | Evaluation lead; MCIVP | Preregistered estimand, analysis code, cluster/block method, multiplicity plan and reviewer report | G0/G5 |
| C4PO-007 | Calibration and uncertainty measures shall match the prediction type and shall not be assessed by a single coverage or ECE value alone. | C4PO uncertainty evaluation | Interval: coverage with uncertainty, width and proper interval score; probabilities: defined calibration diagnostics and proper scores; point-only: document non-applicability | G5 |
| C4PO-008 | A candidate's paired out-of-sample improvement shall exceed a positive, practically meaningful, preregistered threshold using an appropriate multiplicity-adjusted confidence bound. | O6 gate | Frozen primary loss, delta_min, paired evaluation units, adjusted lower confidence bound, precision/power rationale | G0/G5 |
| C4PO-009 | Candidate complexity and operational burden shall be measured and justified against demonstrated improvement. | OIE/O6 | Compute, latency, memory, data, maintenance, dependencies, energy and assurance burden report | G0/G5 |
| C4PO-010 | Each promotion candidate shall undergo credible negative controls, adversarial tests, sensitivity analysis and independent falsification. | C4PO/C5PO/MCIVP | Falsification register and reproducible test outputs | G3/G5/G8 |
| C4PO-011 | Missing, malformed, mismatched, non-finite or unauthenticated evidence shall fail closed; it shall not be silently truncated or treated as valid. | Evaluation/evidence adapters | Boundary, injection, malformed-input and missing-evidence tests | G3/G6 |
| C4PO-012 | The evaluator shall retain PASS, FAIL, INCONCLUSIVE, BLOCKED and NOT RUN as distinct dispositions. | O6 gate/C5PO | Unit tests for insufficient sample, failed control, missing prerequisites and valid pass cases | G3/G8 |
| C4PO-013 | Model selection, tuning, feature selection, threshold selection and calibration shall not use locked final test outcomes. | C4PO-CV/O6 | Nested validation or disjoint tuning/calibration/locked-test design; data-flow audit | G0/G5 |
| C4PO-014 | Independent reviewer assignment shall not be established solely by caller-provided role strings or two different text IDs. | Human governance/C5PO | Authenticated identity, scope/competence evidence, conflict review and independent custody record | G0/G8 |

### 3.3 Study Buddy educational POC

| ID | Requirement (shall) | Owner / component | Required evidence and verification | Gate |
|---|---|---|---|---|
| SB-001 | Study Buddy shall declare learner group, age range, educational purpose, subject scope, parent/learner roles and use limits. | Product owner/parent | Intended-use and safeguarding statement | G0 |
| SB-002 | Learner profiles shall be dated, evidence-based, revisable and correctable; unsupported permanent learner labels shall not be used. | Study Buddy | Profile provenance and correction tests; prohibition on unsupported diagnosis/learning-style claims | G2/G3 |
| SB-003 | Learning objectives shall trace to teaching activities, assessment evidence and a next-step decision. | Study Buddy | Objective-to-lesson-to-assessment traceability and curriculum/learning-area coverage report | G0/G4 |
| SB-004 | Learning effectiveness shall be evaluated using objective outcomes against a credible comparator, not engagement or completion alone. | Study Buddy/C4PO | Predeclared baseline, independent assessment and effect/uncertainty report | G4/G5 |
| SB-005 | Learning claims shall distinguish immediate prompted performance, independent mastery, transfer to unfamiliar tasks and delayed retention. | Study Buddy | No-hint assessment, novel transfer task and delayed retention assessment, with rubric and marking record | G4/G5 |
| SB-006 | The tutoring system shall not use its own hints or generated answers as sufficient evidence of independent mastery. | C4PO tutor/Study Buddy assessment | Hints/use log, blind assessment conditions and independent scoring | G3/G4 |
| SB-007 | Parent/operator shall be able to inspect, correct and export learning evidence and maintain control over programme decisions. | Study Buddy | Parent workflow, export, correction and access-control tests | G3/G7 |
| SB-008 | Study Buddy shall include age-appropriate safety, escalation, human oversight and prohibited high-stakes use controls. | Study Buddy/C4PO | Safety case, scenario test, escalation log and stop/override controls | G0/G3/G8 |
| SB-009 | Study Buddy shall minimise collection of learner personal information and define purpose, access, retention, correction and deletion controls. | Privacy owner/Snowflake | Data inventory, privacy assessment and technical access/retention/deletion tests | G0/G6 |
| SB-010 | Identifiable learner data shall not be used for advertising, unrelated profiling or general model training by default. | Product/privacy owner | Policy/configuration audit and third-party data-flow review | G0/G6/G8 |
| SB-011 | When Victorian home-education support is the declared use case, Study Buddy shall map evidence to the relevant eight Victorian learning areas. | Parent/product owner | Programme map for English; Mathematics; Sciences; Humanities and Social Sciences; The Arts; Languages; Health and Physical Education; ICT, Design and Technology | G0/G4 |
| SB-012 | Study Buddy shall not represent its output as VRQA registration approval, legal compliance or a substitute for parent responsibility. | Product owner/parent | Report wording, human-review steps and current regulatory review | G0/G8 |
| SB-013 | Educational testing involving children shall use age-appropriate consent/assent and safeguarding processes, representative sampling where feasible, and human oversight. | Study Buddy study owner | Approved study protocol, consent records, ethics/legal review as applicable, safeguarding incident path | G0/G4 |
| SB-014 | Study Buddy evaluation shall consider subgroup differences, accessibility, adverse effects, parent workload and learner agency where sample size and study design permit. | Evaluation lead | Subgroup/qualitative analysis plan; accessibility and user feedback record; uncertainty limitations | G4/G5 |

### 3.4 Knowledge Snowflake and continuity

| ID | Requirement (shall) | Owner / component | Required evidence and verification | Gate |
|---|---|---|---|---|
| KS-001 | C4PO and POC adapters shall use the existing injected KnowledgeObjectStore instance and shall not create a parallel persistent store. | Snowflake custodian/integration lead | Interface inspection and schema/table-count comparison | G6/G7 |
| KS-002 | Persisted POC objects shall use immutable object/version identifiers and content integrity checks. | Snowflake | Put/get, exact-version retrieval and hash-integrity tests | G6 |
| KS-003 | Evidence lineage shall link source, dataset, split, model, configuration, run, calibration, evaluation, falsification and decision objects by exact versions. | Snowflake/C4PO adapter | Dependency graph and replay manifest; dangling-edge tests | G1/G6 |
| KS-004 | Corrected or superseded records shall be written as new versions or new linked records; historical evidence shall not be silently rewritten. | Snowflake custodian | Historical retrieval and correction/version tests | G6 |
| KS-005 | Object and audit integrity shall be independently verified; privileged-writer trust assumptions and external checkpoint requirements shall be documented. | Security/Snowflake/C5PO | Corruption injection, audit verification, checkpoint and access review | G6/G8 |
| KS-006 | Dataset and model pedigree shall record origin, authority, collection, transformations, quality, permissions and known limitations. | Data custodian/Snowflake | Data-card/pedigree object and lineage audit | G1/G6 |
| KS-007 | Operator-attested authentication flags shall not be represented as independently authenticated author identity or legal chain of title. | Evidence custodian | Data schema and policy review; adversarial provenance test | G1/G6 |
| KS-008 | Protected originals shall use the existing protected-vault pathway and approved key custody; derived POC results shall not be labelled ORIGINAL. | Source/security custodian | Classification and ProtectedVault access tests | G1/G6 |
| KS-009 | Backup, recovery, retention and restore shall be demonstrated for the exact evidence and object versions supporting acceptance. | Snowflake operations | Backup/restore drill, integrity recheck and replay | G6/G8 |
| KS-010 | Raw datasets shall not be duplicated into a second C4PO ledger when an approved source reference and exact version dependency are sufficient. | C4PO adapter/Snowflake | Adapter inspection and storage architecture review | G6/G7 |
| KS-011 | Sensitive learner data shall have purpose-limited access, correction and deletion/retention processes consistent with applicable policy and law. | Privacy owner/Snowflake | Role and data lifecycle tests | G0/G6 |
| KS-012 | A reviewer shall be able to reconstruct the decision from stored versioned artefacts and manifests without relying on unstored session state. | Snowflake/C5PO | Cold replay in isolated environment and comparison of reconstructed result | G6/G8 |

### 3.5 Unified runtime and integration

| ID | Requirement (shall) | Owner / component | Required evidence and verification | Gate |
|---|---|---|---|---|
| INT-001 | Integrated components shall expose versioned, documented interface contracts and validated schemas. | Integration lead | API/schema tests, compatibility matrix and integration report | G7 |
| INT-002 | The responsibilities of C2PO orchestration, C3PO synthesis, C4PO cognitive function and C5PO independent verification shall remain distinct. | Architecture owner | Role/permission tests and traceability of decisions | G0/G3/G7 |
| INT-003 | An integrated run shall be replayable from one manifest and exact evidence-object versions. | Runtime/Snowflake | End-to-end cold-replay report | G6/G7 |
| INT-004 | Runtime shall fail closed when data, evidence, authorization or required verifier services are missing, ambiguous or inconsistent. | Runtime/C4PO/C5PO | Fault injection; BLOCKED state; no silent fallback test | G3/G7 |
| INT-005 | Release shall be blocked until the accountable human authority accepts the exact tested manifest and its permitted-use limits. | Human release authority | Recorded release decision and rollback record | G8 |

## 4. NASA-STD-7009B Appendix A — full 43-requirement crosswalk

### 4.1 Source and application rules

The reference is NASA-STD-7009B, Revision B, Change 1, approved 2024-03-05. NASA's official record lists it as ACTIVE. The standard states it contains 43 verifiable requirements, identified by numbered M&S shall-statements. NASA Appendix A allows projects/programmes to mark each requirement applicable or not applicable and record comments/rationale. NASA's scope is M&S used in NASA activities; use for other categories is encouraged, not automatically mandatory. NASA-specific tailoring approval by a delegated NASA Technical Authority applies within NASA's programme/project context and is not authority over DingoOS.

For this crosswalk:
- YES means adopt as an internal DingoOS shall requirement for the defined M&S/POC scope.
- CONDITIONAL means apply when the listed model, referent, result report or use condition exists; record the applicability decision and rationale for each candidate.
- NO is not currently preassigned. A project may propose NO only with a written, approved reason and evidence that the requirement's subject does not exist in its intended use.
- NASA's shall remains a NASA standard requirement in its own applicable context. This table is DingoOS tailoring/adoption, not a statement that NASA has authority over this programme.

| NASA ID | NASA section | Requirement subject (faithful concise paraphrase) | DingoOS mapping | DingoOS applicability |
|---|---|---|---|---|
| M&S 40 | 4.1.1.1 | Maintain a record of intended M&S use | POC-GOV-001; SB-001 | YES |
| M&S 6 | 4.1.1.2 | Maintain assessed criticality associated with M&S use | POC-GOV-002/007; SB-008 | YES |
| M&S 41 | 4.1.1.3 | Maintain acquisition/development/operation/maintenance/retirement plan and responsible organisations | POC-GOV-002/004; KS-009 | YES |
| M&S 42 | 4.1.1.4 | Maintain programme and technical metrics for M&S | C4PO-008/009; POC-GOV-006 | YES |
| M&S 43 | 4.1.1.5 | Maintain acceptance criteria for verification, validation, uncertainty, sensitivity and capability/results assessment thresholds | G0–G8; POC-GOV-006; C4PO-008 | YES |
| M&S 44 | 4.1.1.6 | Maintain relevant M&S-specific information needed in results reporting in addition to M&S 32–39 | POC-GOV-003/005; C4PO-001/002 | CONDITIONAL — required for each formal M&S results report where additional model-specific information is relevant |
| M&S 9 | 4.1.1.7 | Maintain results of technical reviews conducted during the M&S lifecycle | POC-GOV-002/003; C4PO-014 | YES |
| M&S 51 | 4.1.1.8 | Track M&S defects/problems from discovery through closure | POC-GOV-003; INT-004 | YES |
| M&S 10 | 4.2.1.1 | Maintain relevant real-world-system characteristics/data and pedigree | POC-SRC-001; KS-006; SB-013 | CONDITIONAL — applies when an M&S has a real-world referent or empirical inputs |
| M&S 45 | 4.2.1.2 | Maintain datasets and supporting software used in M&S development | POC-GOV-004; KS-003/006 | YES |
| M&S 46 | 4.2.1.3 | Maintain units and vector coordinate frames for quantities and inputs/outputs where applicable | POC-MATH-001 | CONDITIONAL — required whenever physical quantities, vectors or frames occur |
| M&S 11 | 4.2.1.4 | Maintain model assumptions/abstractions, rationales and consequences for intended use | POC-MATH-001; POC-GOV-003 | YES |
| M&S 12 | 4.2.1.5 | Maintain concepts, structures, mathematics, techniques, equations, characterized behaviours/states, execution flow and conceptual models | POC-SRC-002; POC-MATH-001; C4PO-001 | YES |
| M&S 13 | 4.2.1.6 | Maintain M&S limits, including boundary conditions | POC-MATH-001; POC-GOV-001/003 | YES |
| M&S 14 | 4.2.1.7 | Maintain permissible uses of M&S | POC-GOV-001; C4PO-004 | YES |
| M&S 48 | 4.2.1.8 | Maintain assessed M&S capability by data pedigree, verification, validation, development technical review and development process/product management | G2/G3/G4; POC-GOV-005 | YES |
| M&S 47 | 4.2.1.9 | Maintain user guidance for setup, execution, model interfaces, result analysis, obsolescence, calibration and computational requirements | INT-001/003; POC-GOV-004 | YES |
| M&S 15 | 4.2.3.1 | Verify the M&S | G3; C4PO-010 | YES |
| M&S 16 | 4.2.3.2 | Maintain the domain over which M&S verification was performed | G2/G3; POC-MATH-001 | YES |
| M&S 17 | 4.2.5.1 | Validate the M&S | G4; C4PO-010; SB-004/005 | CONDITIONAL — required when the candidate makes a real-world validity/performance claim |
| M&S 18 | 4.2.5.2 | Maintain the domain over which M&S validation was performed | G4; POC-MATH-001; SB-004 | CONDITIONAL — required for every validated model and claim |
| M&S 19 | 4.2.7.1 | Maintain process and rationale for characterising uncertainty in referent data | C4PO-007; SB-004 | CONDITIONAL — applies when referent-data uncertainty is material or quantified |
| M&S 21 | 4.2.7.2 | Maintain qualitative or quantitative uncertainties incorporated into M&S | C4PO-007; POC-MATH-001 | YES |
| M&S 22 | 4.3.1.1 | Maintain proposed M&S use(s) | POC-GOV-001; SB-001 | YES |
| M&S 23 | 4.3.1.2 | Maintain assessment of M&S appropriateness for proposed use(s) | C4PO-004; SB-001/004 | YES |
| M&S 24 | 4.3.1.3 | Maintain input records and input pedigree | C4PO-001/005; KS-003/006 | YES |
| M&S 25 | 4.3.1.4 | Maintain processes and rationale for M&S setup and use | C4PO-001; KS-003; INT-003 | YES |
| M&S 26 | 4.3.1.5 | Ensure use remains within permissible uses and V&V domains, or placard results with warning, limit exceeded, extent and consequences | POC-GOV-001/003; C4PO-002; INT-004 | YES |
| M&S 27 | 4.3.1.6 | Maintain observed warning/error messages and explanations resulting from M&S use | POC-GOV-003; INT-004 | YES |
| M&S 28 | 4.3.3.1 | Maintain processes/rationale for characterising uncertainty in M&S inputs, results and derived quantities | C4PO-007; POC-MATH-001 | YES |
| M&S 29 | 4.3.3.2 | Maintain uncertainties in M&S inputs, outputs/results (including MUFs/FS where relevant) and derived quantities | C4PO-007; POC-MATH-001 | YES |
| M&S 30 | 4.3.5 | Maintain extent and results of sensitivity analyses | C4PO-010; G5 | YES |
| M&S 31 | 4.3.6.1 | Maintain results assessment by use, input pedigree, uncertainty, robustness, use/analysis technical review and use process/product management | G5/G8; C4PO-006–010 | YES |
| M&S 49 | 4.3.6.2 | Maintain assessed risks associated with use of M&S-based analysis | POC-GOV-003/007; SB-008 | YES |
| M&S 32 | 4.3.8.1 | Report explicit warnings for unmet criteria, violated assumptions/limits, errors, unsuitable use, setup issues, waivers and open defects | POC-GOV-003/005; C4PO-002/012 | YES |
| M&S 33 | 4.3.8.2 | Report uncertainty quantitatively, qualitatively, or clearly state that no estimate/description is available | C4PO-007; POC-GOV-003 | YES |
| M&S 34 | 4.3.8.3 | Report how uncertainty estimates were obtained | C4PO-007 | YES |
| M&S 50 | 4.3.8.4 | Report the outcome of M&S capability assessment | G8; POC-GOV-005 | YES |
| M&S 35 | 4.3.8.5 | Report the outcome of M&S results assessment | G8; C4PO-012 | YES |
| M&S 36 | 4.3.8.6 | Include technical-review findings concerning M&S development, management and use | POC-GOV-002; G8 | YES |
| M&S 37 | 4.3.8.7 | Include relevant qualifications of M&S developers, users, operators and analysts in results report | POC-GOV-002; G8 | CONDITIONAL — required for formal M&S results reports and reviews where people produce or interpret results |
| M&S 38 | 4.3.8.8 | Include the Appendix A M&S development/use records in results reports to decision makers | KS-012; G8 | YES |
| M&S 39 | 4.3.8.9 | Report risk acceptance assessment and rationale from M&S 49 | POC-GOV-003/007; G8 | YES |

Reconciliation check: this matrix contains the complete 43 NASA Appendix A requirement identifiers. The identifiers are non-sequential; no omitted numbers are implied to be requirements. The DingoOS applicability labels are internal project decisions and are not the blank NASA applicability column.

## 5. NASA-STD-7009B Appendix B recommendations — separately tracked

NASA Appendix B contains recommendations expressed as should. They are not automatically mandatory NASA requirements. The following are adopted as proposed DingoOS internal engineering guidance for M&S work; they remain distinct from the 43 shall-requirements above. A DingoOS project may record ADOPTED, TAILORED or NOT APPLICABLE with rationale.

| NASA recommendation section | Subject | DingoOS mapping | Proposed DingoOS treatment |
|---|---|---|---|
| 4.1.2a | Record waiver processes | POC-GOV-005 | ADOPT |
| 4.1.2b | Record work-product/process management, measurement, control, change, CM, support and maintenance | POC-GOV-004; KS-009 | ADOPT |
| 4.1.3a | Identify applicable recommended practices | G0/G2 | ADOPT |
| 4.1.3b | Consider data/input pedigree, audit method, V&V, uncertainty, sensitivity, discipline understanding, inference/statistics, improvement, reporting and interface constraints | G2–G5; C4PO-006/007/010 | ADOPT |
| 4.1.4a | Determine required training/experience for developers, operators and analysts | POC-GOV-002 | ADOPT where M&S role is performed |
| 4.1.4b | Record role training topics and verify training requirements | POC-GOV-002 | ADOPT where M&S role is performed |
| 4.2.2a | Record uncertainty-characterisation methods and uncertainties in development inputs | C4PO-007; POC-MATH-001 | ADOPT |
| 4.2.2b | Provide failure messages that identify failure mode and location | C4PO-011; INT-004 | ADOPT |
| 4.2.2c | Record model updates with version, description and justification | POC-GOV-004; KS-004 | ADOPT |
| 4.2.2d | Include controlled benchmark cases spanning model limits | G3; C4PO-010 | ADOPT |
| 4.2.2e | Provide user feedback path for unusual results | POC-GOV-003; SB-007 | ADOPT |
| 4.2.2f | Maintain conceptual, mathematical and computational models in controlled CM | POC-GOV-004; KS-003 | ADOPT |
| 4.2.2g | Maintain development datasets and supporting software in controlled CM | KS-003/006 | ADOPT |
| 4.2.2h | Escalate serious M&S concerns promptly | POC-GOV-003/007 | ADOPT |
| 4.2.4a | Record verification techniques used | G3 | ADOPT |
| 4.2.4b | Record numerical error estimates | POC-MATH-001; G3/G5 | ADOPT where numerical models are used |
| 4.2.4c | Record conceptual, mathematical and computational verification status | G2/G3 | ADOPT |
| 4.2.4d | Record unverified aspects | POC-GOV-003; G3 | ADOPT |
| 4.2.6a | Record validation techniques, design and analysis | G4 | ADOPT when validation applies |
| 4.2.6b | Record validation metrics, referents and datasets | G4; KS-006 | ADOPT when validation applies |
| 4.2.6c | Record validation studies, status and results | G4; POC-GOV-003 | ADOPT when validation applies |
| 4.2.6d | Record aspects not validated | POC-GOV-003 | ADOPT |
| 4.2.8 | Record significant physical processes/effects/scenarios/environments omitted from uncertainty analysis | C4PO-007; POC-MATH-001 | ADOPT where physical/environmental uncertainty applies |
| 4.3.2a | Record relevant subject-system characteristics | POC-SRC-002; KS-006 | ADOPT |
| 4.3.2b | Record M&S revisions used | POC-GOV-004; KS-003 | ADOPT |
| 4.3.2c | Record parameter calibrations and calibration domain | C4PO-007; G5 | ADOPT where calibration is performed |
| 4.3.2d | Record datasets/software used for input preparation | KS-003/006 | ADOPT |
| 4.3.2e | Record simulation and analysis processes | C4PO-001; KS-003 | ADOPT |
| 4.3.2f | Record versions of M&S results | KS-002/003 | ADOPT |
| 4.3.2g | Record relevant prior M&S use history | KS-003; G5 | ADOPT |
| 4.3.2h | Record/explain all failure modes, points and messages | POC-GOV-003; INT-004 | ADOPT |
| 4.3.4 | Record significant omitted effects/scenarios/environments in use uncertainty assessment | C4PO-007; POC-GOV-003 | ADOPT where relevant |
| 4.3.7 | Justify results assessment for each factor under M&S 31 | G5; G8 | ADOPT |
| 4.3.9a | State whether results are credible enough for actual use | G8 | ADOPT |
| 4.3.9b | Point to detailed backup material, model description, assumptions and validity limits | KS-012; POC-GOV-003 | ADOPT |
| 4.3.9c | Place results in the CM system | KS-002/003 | ADOPT |
| 4.3.9d | Summarise deviations from recommendations | POC-GOV-003 | ADOPT |
| 4.3.9e | Include dissenting technical opinions | G8; C4PO-010 | ADOPT |
| 4.3.9f | Convey serious concerns promptly | POC-GOV-003/007 | ADOPT |

## 6. AI assurance crosswalk — NIST AI RMF 1.0 (voluntary reference)

NIST AI RMF 1.0 is a voluntary, use-case-agnostic framework, not a certification. Its MEASURE function calls for rigorous software testing and performance assessment, uncertainty measures, benchmark comparisons, documented outcomes and independent review to reduce internal bias/conflicts. Its subcategories further emphasise representative human-subject evaluation, deployment-like conditions, generalisation limits, safety, security, privacy, fairness and ongoing feedback.

| NIST AI RMF area | DingoOS mapping | Evidence expectation |
|---|---|---|
| GOVERN — roles, accountability, policies and oversight | POC-GOV-001/002/005; C4PO-003/014; INT-002 | Accountable decision-maker, separation of duties, documented risk tolerance and release authority |
| MAP — context, intended use, affected people and foreseeable harms | POC-GOV-001/007; SB-001/008/009 | Context-of-use statement, affected-learner/parent analysis, hazard/privacy/security and misuse scenarios |
| MEASURE 1 — methods/metrics chosen and updated | C4PO-006/007/008/009; SB-004/005/014 | Metric rationale, excluded/unmeasurable attributes, uncertainty, benchmark and subgroup plans |
| MEASURE 2.1 — test sets, metrics and TEVV tools documented | C4PO-005/006/013; KS-003 | Test-set/split manifests, tools, versions, methods and run logs |
| MEASURE 2.2 — human-subject evaluation meets relevant protections and population representation | SB-013/014 | Consent/assent and safeguarding protocol as appropriate, target population definition and sampling limitations |
| MEASURE 2.3 — performance demonstrated in deployment-like conditions | SB-004/005; C4PO-004/005 | Controlled real-use study, documentation of test-vs-use differences |
| MEASURE 2.5 — validity/reliability and generalisability limits | C4PO-005/010; SB-004/005 | New learner and future-episode evaluation, limits, independent transfer/retention outcomes |
| MEASURE 2.6 — safety and safe-failure evaluation | SB-008; INT-004; POC-GOV-007 | Hazard scenarios, human override, escalation and fail-closed tests |
| MEASURE 2.7 — security/resilience | KS-005/009; INT-004 | Access, integrity, recovery and fault-injection reports |
| MEASURE 2.10 — privacy risk | SB-009/010; KS-011 | Data inventory, purpose and retention controls, access/deletion/correction testing |
| MEASURE 2.11 — fairness/bias | SB-014; C4PO-010 | Subgroup analyses, limitations and mitigation decisions |
| MEASURE 3/4 — risk tracking and feedback | POC-GOV-003; SB-007; C4PO-010 | Incident/feedback register, complaints/corrections, change and monitoring loop |

## 7. O6 objective innovation protocol — evaluation requirements

O6 is the statistical/empirical innovation gate. It is not the same as the existing multi-objective OIE interval/Pareto evaluator.

### 7.1 Primary estimand

For each predeclared independent evaluation unit j, define paired loss improvement:

    d_j = L(y_j, yhat_baseline,j) - L(y_j, yhat_candidate,j)

Positive values favour the candidate. Fix loss, unit, aggregation, exclusions and direction at G0. The candidate passes the skill criterion only if:

    familywise_adjusted_LCB_95%(mean(d)) > delta_min > 0

The confidence procedure must be suitable for the dependence/sampling design and adjusted for the registered confirmatory family. delta_min must be justified by intended-use consequences and stated in the same units as the estimand or by an explicitly defined normalisation. Do not use a universal hard-coded DeltaS threshold across unrelated applications.

### 7.2 Splitting and leakage

- Claim of generalisation to unseen learners: hold out participants/learners as groups.
- Claim of prediction into the future for known learners: use chronological/rolling-origin holdouts.
- Claim of both: test both dimensions separately or use a justified design covering both.
- Model/feature/hyperparameter selection must occur only inside training/validation data; use nested CV or a separate final locked test.
- Calibration data must not become the final test. All preprocessing, feature selection, candidate/baseline tuning and threshold choice must be fit without locked-test labels.
- Repeated questions/timesteps from one learner are not independent people. Treat the independent unit as a learner, class, site, episode or physical run as justified by the actual design.

### 7.3 Calibration and uncertainty

For central prediction intervals with nominal miscoverage alpha, report:
- empirical coverage and an appropriate uncertainty interval;
- mean/median interval width and relevant tail behaviour;
- an interval score that penalises both width and missed observations;
- subgroup/operating-regime performance where data support it.

For probabilities/predictive distributions, specify probability calibration and suitable proper scoring rules. For point predictions with no uncertainty claim, declare calibration not applicable. The label ECE_90 shall not be used as an undefined proxy for 90% interval calibration.

One accepted interval-score form is:

    IS_alpha(l,u,y) = (u-l) + (2/alpha)(l-y)I(y<l) + (2/alpha)(y-u)I(y>u)

For a 90% interval use alpha=0.1. Lower is better. Coverage alone is not enough because arbitrarily wide intervals can achieve high coverage.

### 7.4 Bootstrap and clustered samples

The existing MCIVP percentile-bootstrap implementation declares an IID sampling assumption. It must not be applied to repeated learner/question or longitudinal observations as though those rows were independent. Use learner-/cluster-level or block/time-aware inference when warranted and record the actual sampling unit. If an appropriate method or sample size is unavailable, disposition is INCONCLUSIVE/BLOCKED, not PASS.

### 7.5 O6 conjunctive conditions

O6 PASS requires all applicable controls:
1. Predeclared candidate and strongest justified conventional baseline.
2. Fair and comparable protocol/data/compute/tuning.
3. Locked, leakage-audited out-of-sample evaluation.
4. Familywise-adjusted lower confidence bound greater than delta_min.
5. Appropriate uncertainty/calibration and interval utility.
6. No hard safety/privacy/legal/operational constraint failure.
7. Complexity/resource burden justified by the measured gain.
8. Robustness, negative control and adversarial tests complete.
9. Independent C5PO review with identity/competence/conflict and test-custody assurance.
10. Human project-owner acceptance for the exact candidate and use domain.

## 8. Repository implementation baseline — observed scope and limits

This section records source-level observations from accessible public Side-bet branches and recovered Library audit records. It does not authenticate the private canonical DingoOS A0 repository, and it does not claim full POC integration.

| Evidence ID | Source / exact revision | Verified observation | Limitation / requirement implication |
|---|---|---|---|
| REP-001 | PR #33, head 3ccd0dd74e95de44e28f60f402e4e051c234939e | G0 charter and O6 rules exist as one 374-line draft document; PR open/draft; no reviews | O6 evaluator and its 18 synthetic cases are specified but not implemented/executed; G0 not closed |
| REP-002 | PR #8, branch labs/objective-innovation-engine-001, head 1f51b19381433b174afffa5c8c9bec3c006e03c2 | Existing OIE code performs interval-based feasibility and multi-objective/Pareto comparison; unit/protocol/evidence-basis checks | OIE is not the O6 statistical superiority gate; preserve it as a separate evaluator |
| REP-003 | PR #8 CI run 46094707370 | GitHub Actions completed successfully for pytest -q tests/labs | Scoped tests only; no full-repository acceptance or empirical validation |
| REP-004 | PR #9, branch labs/mcivp-001, head e39eb41a7872467920b2b4d345619b991126d12f | MCIVP-derived evidence/measurement/statistics/review controls exist in draft | PR itself documents that distinct string IDs do not authenticate reviewer identity or competence; IID bootstrap limitations remain |
| REP-005 | PR #9 CI run 46095924231 | GitHub Actions completed successfully for pytest -q tests/labs | Scoped tests only; not independent scientific review or full integration |
| REP-006 | PR #32, branch study-buddy/mvp-vertical-slice-001, head 29bfa0727da5834ab8a20bd072bbd4b1d5af96da | Standard-library teaching-loop demonstrator; objective, example, diagnostic and lexical checklist rubric; persistence fails closed without adapter | Explicitly not original Study Buddy POC, not canonical C4PO/CSRE/SEARM/Snowflake interface, not semantic assessment or mastery certification |
| REP-007 | PR #32 CI run 46622455031 | GitHub Actions unit tests and CLI smoke test completed successfully | Software demonstration only; no authenticated persistence, educational outcome study, independent review or POC acceptance |
| REP-008 | Study Buddy board issue #10 | Work packages and G0–G6 scope recorded; POC remains NOT ACCEPTED/HOLD | Source recovery and contract mapping still blocked; runtime/restart/acceptance evidence not run |
| REP-009 | Study Buddy issue #14 | Mentor/professor workflow specification remains NOT_RUN | Workflows need objective-to-teaching-action-to-assessment evidence and next-step acceptance |
| REP-010 | Recovered Library record C4PO_Knowledge_Snowflake_Audit_and_Interface_Contract_Rev0.1.md | v0.10/v0.11 archives and a C4PO-Snowflake adapter were byte/hash tested; local prototype interfaces inspected | Canonical A0/production authentication not established; archives not modified; exact user database not opened/written |
| REP-011 | Same recovered Knowledge Snowflake audit | Existing public API includes KnowledgeObjectStore.put/get/metadata/list_objects/verify_all/verify_audit_chain/dependency_integrity_report/scan_storage; adapter design injects an existing store instance | Use thin adapter and exact-version dependencies; do not create parallel SQLite/JSONL/event ledger |
| REP-012 | Same recovered Knowledge Snowflake audit | Recovered v0.11 snapshot: object integrity and audit chain reported clean, but storage scan identified 21 orphan blobs; no automatic deletion/adoption | Preserve orphans pending forensic reconciliation; whole-storage hygiene is not PASS |
| REP-013 | Same recovered Knowledge Snowflake audit | _connect() connection lifecycle emitted ResourceWarning because context manager does not itself close SQLite connection | Fix in separately versioned Snowflake upstream release; do not patch recovered archives or C4PO adapter |
| REP-014 | Source retrieval for private canonical phillipbarnard07-cell/DingoOS | Private canonical repository/source remained UNRETRIEVED in prior provenance reconciliation | Public Side-bet branches and historical progress notes are not proof of current private canonical source state |

### 8.1 Existing component contracts to preserve

- OIE: retain the existing interval/Pareto multiobjective comparison and its conservative INDETERMINATE feasibility handling. Implement O6 as a separate statistical gate, not a change to OIE semantics.
- MCIVP: reuse evidence integrity, provenance, measurement validity and claim/review scaffolding where its actual interfaces apply. A distinct reviewer ID string is not proof of real independent identity.
- Study Buddy: keep the auxiliary lexical demonstrator separate from the original Study Buddy POC. Its 9-test CI success is a scoped software verification result only.
- Knowledge Snowflake: inject the already-open existing KnowledgeObjectStore, store references/manifests and exact-version dependencies. Never create a parallel memory/evidence database or duplicate raw data without explicit need.
- Private canonical source: remain UNRETRIEVED until exact source authority and branch/revision are authenticated. Do not use public branch work as a substitute.

## 9. Evidence artefact register

| Artefact ID | Required artefact | Minimum content | Gates |
|---|---|---|---|
| ART-001 | Requirements baseline | Requirement ID/revision, applicability, owner, rationale, acceptance criteria and status | G0 |
| ART-002 | Intended-use/limits record | Users, decisions, domain, assumptions, exclusions, prohibited uses and criticality | G0 |
| ART-003 | Source-authentication register | Exact source, revision, hash, origin/authority and evidence class | G1 |
| ART-004 | Mathematical/model dossier | Equations, concepts, dimensions, units, assumptions, boundaries and predictions | G2 |
| ART-005 | Software verification plan/report | Test specifications, code/environment versions, results and failures | G3 |
| ART-006 | Empirical validation plan/report | Referent, data pedigree, protocol, validation domain, results and limitations | G4 |
| ART-007 | Statistical/uncertainty report | Split manifests, baseline, estimand, confidence method, multiplicity, calibration and robustness | G5 |
| ART-008 | Snowflake evidence manifest | Object ID/version, hash, dependencies, audit verification and recovery reference | G6 |
| ART-009 | Integration/replay report | Component versions, API contracts, end-to-end scenarios, faults and cold replay | G7 |
| ART-010 | Independent acceptance report | C5PO/MCIVP/Mathematician review, dissent, blockers, disposition and limitations | G8 |
| ART-011 | Release/permitted-use record | Exact candidate manifest, human decision, permitted domain, conditions and rollback | G8 |

All records must resolve to exact source/model/data/software versions. Corrections create new linked records; they do not erase prior failed, null, contradictory or superseded evidence.

## 10. Current status and open engineering actions

| Work item | Current status | Next verifiable action |
|---|---|---|
| G0 Charter | Controlled draft on PR #33; no review/ratification | Human owner review and role appointment; keep PR draft until review |
| Requirements/NASA matrix | Rev0.2 draft in this branch | Independent crosswalk audit and owner ratification |
| O6 gate | Not implemented | Implement a separate evidence-gated statistical decision module without altering OIE |
| OIC-SYN-001…018 | Specified in G0 charter, not executed | Write deterministic positive, null, negative and adversarial tests; preserve raw test report |
| OIE | Existing multiobjective evaluator; scoped CI success | Keep API stable and add explicit boundary tests only where needed |
| MCIVP | Draft evidence-control modules; scoped CI success | Add identity/competence/conflict attestation interface; avoid asserting authentication from IDs |
| Study Buddy | Auxiliary lexical demonstrator; scoped CI success | Recover original POC source/contracts; separately specify and test mastery/transfer/retention workflows |
| Knowledge Snowflake | Recovered archive/prototype test reports exist | Pin injected-store contract; write adapter test against an already-open store; separately repair DB connection closure upstream |
| Canonical DingoOS | UNRETRIEVED | Recover exact canonical repository/source authority before integration claims |
| Empirical validation | NOT RUN | Preregister protocol, data authority, independent evaluator and suitable sample before performance claim |

### 10.1 Explicitly prohibited until evidence exists

- No claim of artificial sentience or subjective experience for C4PO.
- No claim that a Study Buddy checklist score is mastery, semantic understanding or demonstrated learning gain.
- No claim that synthetic O6 cases validate real-world performance.
- No claim that a green component CI run is integrated POC acceptance.
- No claim that Snowflake hashes authenticate authorship or provide production-grade immutability.
- No claim that D1–D4 are authenticated originals until source recovery is completed.
- No empirical promotion, physical validation or release while mandatory prerequisites remain BLOCKED, NOT RUN or INCONCLUSIVE.

## 11. References

1. NASA, NASA-STD-7009B, Standard for Models and Simulations, Revision B, approved 2024-03-05, Change 1. Official record: https://standards.nasa.gov/node/263. Appendix A (Requirements Identification Matrix) and Appendix B (Recommendations Adoption Matrix) checked against official PDF: https://standards.nasa.gov/sites/default/files/standards/NASA/B/1/NASA-STD-7009B-Final-3-5-2024.pdf.
2. NASA, NASA-HDBK-7009B, Implementation Guide for NASA-STD-7009B, document date 2026-02-03. Companion guidance, not an independent mandatory standard: https://standards.nasa.gov/standard/nasa/nasa-hdbk-7009.
3. NIST, Artificial Intelligence Risk Management Framework (AI RMF 1.0), NIST AI 100-1, published 2023-01-26; voluntary and use-case agnostic: https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-ai-rmf-10.
4. NIST AI RMF Core, MEASURE function and subcategories: https://airc.nist.gov/airmf-resources/airmf/5-sec-core/.
5. Cawley, G.C. and Talbot, N.L.C. (2010), On Over-fitting in Model Selection and Subsequent Selection Bias in Performance Evaluation, Journal of Machine Learning Research, 11, 2079–2107: https://jmlr.org/papers/v11/cawley10a.html.
6. Létourneau et al. (2025), A systematic review of AI-driven intelligent tutoring systems (ITS) in K-12 education, npj Science of Learning. Review of 28 studies and 4,597 students; generally positive outcomes but mitigated effects relative to non-intelligent tutoring and need for longer, larger and more diverse studies: https://doi.org/10.1038/s41539-025-00320-7.
7. European Commission ENESET (2026-09-23), The impact of intelligent tutoring systems in general education. Benefits are not automatic or uniform; learning outcomes/skills evidence is stronger than motivation or socio-emotional evidence, and implementation in teaching matters: https://education-socioeconomic-experts.ec.europa.eu/publications/analytical-reports/impact-intelligent-tutoring-systems-general-education_en.

## 12. Revision history

| Revision | Date | Change |
|---|---|---|
| 0.2 | 2026-12-02 | Adds complete DingoOS internal requirements/evidence matrix; reconciles all 43 NASA-STD-7009B Appendix A requirements, including M&S 16, 26, 27 and 44; separates NASA Appendix B recommendations; adds NIST AI RMF crosswalk, O6 statistical protocol, live repository implementation evidence and open engineering actions. |

**Disposition: CONTROLLED DRAFT FOR REVIEW. POC ACCEPTANCE REMAINS HOLD.**
