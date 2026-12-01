# DINGOOS AI RMF MEASURE Crosswalk — Verification Note

- **Record:** DINGOOS-AI-RMF-MEASURE-001
- **Revision:** Rev0.1
- **Date:** 2026-12-02
- **Repository:** barnardphillip07-bot/Side-bet
- **Branch:** dingoos/poc-requirements-evidence-matrix-002
- **Related:** DINGOOS-POC-STD-001 Requirements and Evidence Matrix Rev0.2
- **Status:** Derived assurance crosswalk — proposed — not ratified
- **Classification:** Public-safe, source-based engineering note

## 1. Purpose and status of reference

This note completes the MEASURE-focused NIST AI RMF 1.0 crosswalk referenced in the DINGOOS-POC-STD-001 matrix.

NIST's AI RMF 1.0 is voluntary, not a certification. The NIST AI Resource Center currently states that AI RMF 1.0 is being updated and that a revised version is in progress. Accordingly, this crosswalk identifies its baseline explicitly as **AI RMF 1.0 (2023)** and requires a version-delta review when NIST publishes its successor. Do not describe this DingoOS crosswalk as compliance or certification.

NIST MEASURE requires rigorous, documented testing and performance assessment with uncertainty, benchmark comparison and independent review. Its core also emphasises deployment-like evaluation, human-subject protections, generalisation limits, safety, security, transparency, explainability, privacy, fairness, environmental impact, and evaluation of TEVV efficacy.

## 2. MEASURE 1 — methods and metrics

| NIST subcategory | Intent | DingoOS mapping | Evidence |
|---|---|---|---|
| MEASURE 1.1 | Select methods and metrics for the most significant mapped AI risks; document what cannot/will not be measured | POC-GOV-006; C4PO-006/007/008/009; SB-004/005/014 | Metric register, rationale, non-measurable-risk register, validation and calibration plan |
| MEASURE 1.2 | Reassess appropriateness of metrics and controls, including errors and potential impacts | POC-GOV-003; C4PO-010; SB-014 | Periodic metric review, error/incident reports and change log |
| MEASURE 1.3 | Involve internal experts outside frontline development and/or independent assessors | POC-GOV-002; C4PO-003/014; G8 | Independent review, competence and conflict declarations, dissent record |

## 3. MEASURE 2 — trustworthy-characteristic evaluation

| NIST subcategory | Intent | DingoOS mapping | Evidence |
|---|---|---|---|
| MEASURE 2.1 | Document test sets, metrics and TEVV tools | C4PO-005/006/013; KS-003; ART-005/007 | Dataset and split manifests; tool/software versions; analysis scripts and reports |
| MEASURE 2.2 | Human-subject evaluations meet applicable protections and represent relevant populations | SB-013/014; POC-GOV-007 | Consent/assent and safeguarding process as applicable; population definition; inclusion/exclusion; sampling limitations |
| MEASURE 2.3 | Demonstrate performance/assurance under conditions similar to deployment | SB-004/005; C4PO-004/005; G4 | Deployment-like controlled study, comparator and documented differences from the actual use setting |
| MEASURE 2.4 | Monitor functionality and behaviour of deployed systems/components | INT-003/004; POC-GOV-003; KS-003 | Operational logs, versioned incidents, quality drift and override/feedback monitoring, where a deployed use is authorised |
| MEASURE 2.5 | Demonstrate validity/reliability and document limits on generalisation beyond development conditions | C4PO-005/006/015; SB-004/005/014/015 | Fixed-benchmark vs target-population declaration; learner/task split design; validity/reliability report; extrapolation limits |
| MEASURE 2.6 | Evaluate safety, residual risk, robustness and safe failure | POC-GOV-007; SB-008; INT-004 | Hazard analysis, fail-safe/override/escalation tests, monitoring and risk acceptance record |
| MEASURE 2.7 | Evaluate security and resilience | KS-005/009; INT-004 | Threat/control assessment, integrity and access tests, fault injection, backup/restore |
| MEASURE 2.8 | Examine transparency and accountability risks | C4PO-002/003/014; POC-GOV-002/005; SB-007/012 | Provenance and explanation records, human decision-rights, user-facing limitations and appeal/correction path |
| MEASURE 2.9 | Explain, validate and document models; interpret output in context | POC-MATH-001/002; C4PO-001/002/007; SB-003 | Model dossier, output context, explanation/interpretation limits and independent validation |
| MEASURE 2.10 | Examine and document privacy risks | SB-009/010; KS-011; POC-GOV-007 | Data inventory, purpose/retention/access controls, deletion/correction tests, third-party flow review |
| MEASURE 2.11 | Evaluate and document fairness and bias | C4PO-010; SB-014; POC-GOV-007 | Predeclared subgroup/fairness metrics, sample-size limits, mitigation and dissent |
| MEASURE 2.12 | Assess environmental impact and sustainability of AI training/management | C4PO-009; POC-GOV-003 | Compute/energy/resource accounting where material; lifecycle and operational-burden record |
| MEASURE 2.13 | Evaluate and document effectiveness of TEVV metrics and processes themselves | C4PO-006/010/012; POC-GOV-003/006 | Metric sensitivity, known blind spots, test-suite effectiveness, false-pass/false-fail review, audit of evaluator behaviour |

## 4. MEASURE 3 — risk tracking

| NIST subcategory | Intent | DingoOS mapping | Evidence |
|---|---|---|---|
| MEASURE 3.1 | Establish personnel, methods and records to track known, unanticipated and emerging risks | POC-GOV-002/003/007; KS-003 | Risk/incident register; ownership; periodic review and versioned context |
| MEASURE 3.2 | Consider tracking where risk is hard to measure or metrics are unavailable | POC-GOV-003; C4PO-012 | Explicit unknown/unmeasurable risk record; INCONCLUSIVE or BLOCKED policy; qualitative monitoring |
| MEASURE 3.3 | Establish user/affected-community feedback and appeal processes | SB-007/008; POC-GOV-002; C4PO-002 | Learner/parent feedback, correction/appeal route, escalation and evidence of adjudication |

## 5. MEASURE 4 — feedback on measurement

| NIST subcategory | Intent | DingoOS mapping | Evidence |
|---|---|---|---|
| MEASURE 4.1 | Connect measurement methods to deployment context and consult domain experts/end users | POC-GOV-001; C4PO-004; SB-001/014 | Context-of-use review, domain-expert and parent/operator consultation |
| MEASURE 4.2 | Use domain experts and AI actors to assess whether real deployment performance matches intent | G4/G5/G8; C4PO-003/014; SB-004/005 | Independent review of field evidence, limitations and discrepancy analysis |
| MEASURE 4.3 | Identify and document performance changes using actor consultation and context-relevant field data | POC-GOV-003; C4PO-010; SB-014; KS-003 | Longitudinal drift/impact/feedback review and version-linked improvement decisions |

## 6. Implementation decision

1. Keep the NIST AI RMF crosswalk voluntary and separate from NASA-STD-7009B's 43 Appendix A M&S shall-requirements.
2. Do not use NIST category names as proof that a requirement is met. Each DingoOS mapped requirement needs its own evidence and reviewer disposition.
3. Apply MEASURE 2.2 human-subject protections to Study Buddy evidence collection where applicable; children are affected participants, not just data rows.
4. For Study Buddy, evaluate learner/task generalisation and delayed transfer/retention. Fixed question-bank scores remain benchmark-conditional.
5. Apply MEASURE 2.12 resource/sustainability accounting where computation or deployment scale makes it material.
6. Reconcile this table against the next NIST AI RMF version after it is published. Preserve this AI RMF 1.0 mapping as a dated baseline.

## 7. References

1. NIST, *Artificial Intelligence Risk Management Framework (AI RMF 1.0)*, NIST AI 100-1 (2023): https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf
2. NIST AI RMF Core (official AIRC web edition), sections 5.1–5.3 and Tables 1–3; current page reports the 1.0 framework is being updated: https://airc.nist.gov/airmf-resources/airmf/5-sec-core/
3. NIST AI RMF Playbook — MEASURE: https://airc.nist.gov/airmf-resources/playbook/measure/
4. NIST AI 800-3 (2026), *Expanding the AI Evaluation Toolbox with Statistical Models*: https://doi.org/10.6028/NIST.AI.800-3

**Disposition: PROPOSED CROSSWALK COMPLETION — NIST AI RMF 1.0 BASELINE ONLY; VERSION-DELTA REVIEW REQUIRED WHEN THE SUCCESSOR IS PUBLISHED.**
