# DINGOOS-MULTILEVEL-BOARD-OPERATING-MODEL-001 — Multi-Level Project Boards and Analytics

- **Revision:** 0.2
- **Date:** 2026-12-01
- **Status:** PROPOSED IMPLEMENTATION BASELINE — OWNER REVIEW REQUIRED
- **Branch:** dingoos/multilevel-project-boards-001
- **Parent:** Rev0.1
- **Implementation:** src/dingoos_project_analytics/
- **CI:** DingoOS project analytics tests

## 1. Revision purpose

Rev0.2 extends Rev0.1 without changing its core design:
- one canonical work item;
- five levels of decomposition;
- three independent state axes (delivery, evidence maturity, decision/release);
- reproducible metrics with explicit denominators and null/staleness handling;
- dependency-aware portfolio coordination;
- human authority for evidence and release decisions.

This revision adds executable hierarchy-integrity checks, domain-specific evidence-promotion contracts and multi-level roll-up analytics. It does not create live GitHub Projects or authorise adoption as canonical governance.

## 2. Objective cascade and work-item lineage

Every work item follows a parent/traceability chain:

**Portfolio objective → Department → Programme → Workstream → Execution item.**

The portable work-item contract retains:
- stable ID;
- parent ID and related IDs;
- level and type;
- department and programme;
- accountable owner and independent reviewer;
- delivery state, evidence maturity and decision/release state;
- explicit acceptance criteria;
- dependencies and relation type;
- source references with revision/hash;
- evidence references, assumptions, limitations and unresolved questions;
- start/target/update/last-verification timestamps.

The graph validator enforces unique IDs, known parents, immediate parent-level relationships, known dependency targets, no self-dependency and no blocking dependency cycles. Missing owners and missing blocked timestamps are surfaced as warnings rather than silently imputed.

## 3. Dependency semantics

Dependency relations remain typed:
- BLOCKS
- REQUIRES_EVIDENCE
- DERIVES_FROM
- IMPLEMENTS
- VERIFIES
- SUPERSEDES
- INTERFACES_WITH

Only BLOCKS and REQUIRES_EVIDENCE cycles are treated as scheduler deadlocks by default. A DERIVES_FROM or INTERFACES_WITH cycle is preserved for semantic review; it is not automatically re-labelled as a delivery blocker.

Unknown target IDs and duplicate edges are integrity failures. Critical-path analysis remains UNKNOWN when duration estimates or dependency coverage are incomplete.

## 4. Evidence-maturity contract

Evidence maturity is not a linear reward for closing tasks. Each requested maturity state has its own minimum evidence packet:

| State | Minimum packet |
|---|---|
| E0_NONE | No evidence asserted |
| E1_ASSERTED | Claim text; explicitly an assertion, not source support |
| E2_SOURCE_LINKED | Primary source references |
| E3_REPRODUCIBLE | Run ID, code revision, environment, input hash and result |
| E4_INDEPENDENTLY_REVIEWED | Review record, reviewer identity, accepted result and independent-review flag |
| E5_VALIDATED_IN_SCOPE | Domain, method, scope, limitations, accepted independent review and domain-specific evidence |

### 4.1 Domain-specific E5 evidence

- **MATHEMATICAL:** formal proof or derivation reference, assumptions and limitation scope.
- **COMPUTATIONAL:** reproducibility package with run/environment/input identity.
- **PHYSICAL:** protocol, raw data, calibration chain and uncertainty budget.
- **EDUCATIONAL:** assessment instrument, cohort definition, assessment result and privacy review.
- **HUMAN_SUBJECTIVE:** session log, instrument/questionnaire, consent/ethics reference and explicit claim scope.

For HUMAN_SUBJECTIVE evidence, E5 can validate a scoped subjective/self-report outcome only. It cannot be used to convert a participant's report into objective proof of external events or literal separation from the body.

The validator only checks minimum metadata presence and explicit state conditions. It does not inspect the evidence artifact, certify scientific truth or issue an approval. Human decision/release state remains a separate axis.

## 5. Multi-level analytics

The board-health snapshot reports separate dimensions and roll-ups.

### Delivery
- counts by delivery state;
- completion ratio with numerator, denominator and cohort scope;
- blocked items;
- overdue items;
- unassigned active items.

### Evidence
- counts by evidence maturity;
- stale or unverified evidence references.

### Decision/release
- counts by decision state, including HOLD, PENDING_REVIEW and APPROVED_WITH_LIMITS.

### Roll-ups
- by department;
- by portfolio level;
- by programme.

Every snapshot includes an as-of timestamp and a scope statement. It does not claim to be live GitHub data unless the calling integration supplies and verifies the source query, export timestamp and immutable snapshot identity.

No composite overall completion or maturity score is computed.

## 6. Executable components

| Component | Responsibility |
|---|---|
| metrics.py | Ratio metrics, cycle-time median and typed dependency-cycle detection |
| validation.py | Hierarchy integrity, duplicate IDs, parent-level rules, dependency checks and evidence-promotion packet validation |
| analytics.py | Portfolio/department/programme roll-ups with independent delivery/evidence/decision dimensions |
| test_metrics.py | Metric denominator, cycle-time and dependency-cycle tests |
| test_board_validation.py | Hierarchy, domain evidence, scope and roll-up tests |

## 7. Verification evidence

GitHub Actions workflow: .github/workflows/dingoos-project-analytics.yml

Latest inspected workflow run for head commit 73afa61498f5eb03664cdac268b906ffc5b56d67:
- 19 tests executed;
- all 19 tests passed;
- Python 3.12.16;
- test command: python -m unittest discover -s tests/project_analytics -v.

This is software-test evidence for the implemented contracts and test cases only. It does not establish live Projects configuration, production integration, complete department deployment or scientific validity of DingoOS claims.

## 8. Remaining implementation and acceptance work

1. Owner review and merge of PR #21.
2. Inventory existing GitHub Projects, views, fields, workflows, labels, milestones, issues, permissions and access boundaries.
3. Select one portfolio project and only split programme/department projects where scale or access control justifies it.
4. Establish native parent/sub-issue hierarchy and canonical items without duplicates.
5. Configure the three independent state axes and saved views.
6. Implement live GitHub export ingestion with pinned query, pagination, timestamp and snapshot hash.
7. Run export/replay, missing-field, permission, stale-evidence and dependency integrity acceptance tests.
8. Pilot Mathematics equation inventory and Physics equation-to-code lineage.
9. Obtain independent review and explicit owner adoption before operational status is claimed.

**Live GitHub Projects configuration remains NOT PERFORMED / NOT VERIFIED.** Issue #22 remains the execution and acceptance work item; its precondition is review and merge of PR #21 by an authorised owner.
