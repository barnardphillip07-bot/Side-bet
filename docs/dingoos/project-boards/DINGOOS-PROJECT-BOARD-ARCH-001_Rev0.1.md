# DINGOOS-PROJECT-BOARD-ARCH-001 — Multi-Level Project Development Board Architecture

- Revision: 0.1
- Date: 2026-12-01
- Status: DERIVED BOARD ARCHITECTURE PROPOSAL — NOT OWNER-RATIFIED — NOT YET CONFIGURED AS LIVE GITHUB PROJECTS
- Workspace: `barnardphillip07-bot/Side-bet`
- Implementation branch: `dingoos/dept-audit-resource-catalogue-001`
- Parent context: DINGOOS-DEPT-AUDIT-001; DINGOOS-DEPT-OBJECTIVES-001
- Governing controls: Side-bet Workspace Mandate; Recovery Engine RE-001–RE-005; continuation and scope-fidelity requirements in DINGOOS-AI-RESEARCH-RECOVERY-ASSURANCE-001 Rev0.2

## 1. Purpose

Establish a multi-level project-development board system that can coordinate the whole DingoOS portfolio without fragmenting ownership, duplicating work items or confusing progress with evidence qualification.

The boards must connect:
- strategic objectives and portfolio outcomes;
- department responsibilities and capability development;
- programmes and projects;
- workstreams and deliverable packages;
- execution tasks, experiments, pull requests, evidence and decisions.

The board architecture is a coordination layer. It does not replace the source repository, authoritative evidence/provenance services, equation register, experiment records, department decision authority or human approval.

## 2. Design decisions

1. **One canonical work-item identity.** A task, experiment, defect, decision or deliverable is created once as a GitHub issue (or appropriate PR/evidence artifact) and linked into the relevant project views. Do not create near-identical copies for different boards.
2. **Hierarchy expresses decomposition.** Use parent issues and sub-issues to represent portfolio → department/initiative → programme → workstream → execution item where the work genuinely decomposes. GitHub supports multiple levels of issue sub-hierarchy.
3. **Projects provide views, not competing truth stores.** Use GitHub Projects tables, boards and roadmaps as views over the canonical issues and PRs. Reuse the same work items in portfolio and departmental views where supported.
4. **Separate delivery state from evidence state.** “Done” means the assigned deliverable is complete; it does not automatically mean mathematically proven, experimentally validated, independently reproduced or accepted.
5. **Evidence-first gates.** A work item cannot move to a stronger evidence status solely because a status field, PR merge or test workflow completed.
6. **Departmental autonomy with shared interfaces.** Mathematics, Physics, Engineering/Computational Science, Technology, Mathematical Evolution and Science Education retain their own acceptance authority.
7. **No parallel governance infrastructure.** Reuse existing DingoOS provenance, evidence, workflow, authority and project ownership once source recovery confirms exact interfaces.
8. **Preserve negative history.** Rejected, failed, superseded and inconclusive work remains linked and queryable.

## 3. Five-level board model

### Level 0 — Portfolio Board

**Purpose:** Whole-DingoOS strategy, objectives, cross-department dependencies, major risks, investment/resource allocation and release decisions.

**Tracks:** department objectives, major programmes, strategic risks, cross-cutting audit findings, portfolio gates and outcomes.

**Default views:**
- Executive roadmap: objectives and programme milestones.
- Portfolio health: status, risk, next gate, blockers and owner.
- Dependency table: upstream/downstream relationships.
- Evidence/decision view: open acceptance decisions and evidence gaps.

**Not for:** detailed task management, raw experimental data or daily engineering activity.

### Level 1 — Department Boards

One board/project view per accountable department:
- Mathematics
- Physics
- Engineering and Computational Science
- Technology
- Mathematical Evolution
- Science Education
- Shared Governance and Platform

**Purpose:** department-owned outcomes, capability gaps, staffing/tools/resources, acceptance gates, cross-programme blockers and departmental assurance.

Department boards aggregate programme-level parent items; they should not copy all programme tasks into new independent issue records.

### Level 2 — Programme Boards

A programme is a bounded objective with one accountable owner, defined outcome, source boundary, scope, schedule/iteration, dependencies and acceptance criteria.

Initial programme candidates:
- Mathematical Foundations Recovery (MFR)
- AC-KERNEL-003 and DingoOS original equation development
- Physics equation-to-code lineage and model verification
- Physics metrology and experimental validation
- SW-ZPE-01 controlled electromechanical technology programme
- NGH-001 photonics/holographic technology programme
- Mathematical Evolution and independent challenge
- Study Buddy / Science Education qualification
- Altered-state experience and perception research methods (subjective experience and blinded objective-perception hypotheses kept separate)
- Whole-system departmental audit and remediation

A programme board tracks outcomes, milestones, gates and risks. Use its parent issue to link workstream children.

### Level 3 — Workstream Boards

A workstream is a coherent technical stream inside a programme, such as:
- source recovery and equation provenance;
- symbol, dimension and unit completion;
- analytical derivation and counterexample search;
- numerical implementation and convergence;
- physical protocol, calibration and uncertainty;
- prototype integration and reliability;
- curriculum mapping and learner assessment;
- independent review and release preparation.

Workstream views should normally be filtered views of the same programme/project issues rather than new boards with duplicated work items.

### Level 4 — Execution and Evidence Items

Atomic, assignable records:
- task / bug / feature;
- equation or model recovery item;
- experiment or numerical run;
- test and verification item;
- decision or risk;
- evidence artifact;
- pull request / code change;
- review and acceptance record.

Each item must have a unique ID or native GitHub issue number, one parent where applicable, accountable owner, explicit deliverable, testable acceptance criteria, dependencies and evidence references.

Raw measurement data and formal evidence artifacts remain in their proper controlled storage, with board items linking to immutable identifiers and hashes where available.

## 4. Board topology and item flow

```text
L0  DINGOOS PORTFOLIO
     |
     +-- L1 Mathematics Department
     |      +-- L2 Mathematical Foundations Recovery
     |      |      +-- L3 Original equation recovery
     |      |      +-- L3 Units / dimensions / proof
     |      |      +-- L3 Independent mathematical challenge
     |      +-- L2 AC-KERNEL-003
     |
     +-- L1 Physics Department
     |      +-- L2 Equation-to-code lineage
     |      +-- L2 Physical validation and metrology
     |
     +-- L1 Engineering / Computational Science
     |      +-- L2 Numerical verification
     |      +-- L2 Solver and reproducibility assurance
     |
     +-- L1 Technology Department
     |      +-- L2 SW-ZPE-01
     |      +-- L2 NGH-001
     |
     +-- L1 Mathematical Evolution
     |      +-- L2 Candidate derivations and challenge
     |
     +-- L1 Science Education
     |      +-- L2 Study Buddy qualification
     |      +-- L2 Curriculum and learning assessment
     |
     +-- L1 Shared Governance / Platform
            +-- L2 Provenance, evidence and integration
     
L2 programme -> L3 workstream -> L4 issue / experiment / PR / evidence
```

A programme may be cross-departmental. It has one accountable programme owner and multiple contributing departments; cross-department participation does not create multiple copies of the programme.

## 5. Canonical fields

Use a small shared field set and extend only when a demonstrated use case requires it.

| Field | Type | Values / purpose |
|---|---|---|
| Level | Single select | Portfolio, Department, Programme, Workstream, Execution |
| Work type | Single select | Objective, Programme, Workstream, Task, Experiment, Test, Risk, Decision, Evidence, PR |
| Department | Single select | MATH, PHYS, ENG, TECH, EVOL, EDU, GOV |
| Programme ID | Text | Stable parent programme identifier |
| Status | Single select | Proposed, Ready, In Progress, Blocked, In Review, Complete, Cancelled |
| Priority | Single select | P0, P1, P2, P3 |
| Evidence status | Single select | Unassessed, Source-pinned, Derived, Analytically checked, Numerically reproduced, Physically validated, Independently reviewed, Contradicted, Inconclusive |
| Next gate | Single select | G0–G7, N/A |
| Risk | Single select | Low, Medium, High, Critical |
| Owner | Assignee | One accountable owner; contributors separately identified |
| Start / target | Date | Planning only; not proof of completion |
| Source / evidence refs | Text or linked artifacts | Immutable source locators, issue/PR/run IDs, artifact hashes |
| Dependency | Issue relationship | Parent/sub-issue, blocked-by, relates-to; preserve exact IDs |

GitHub Projects currently supports table, board and roadmap views, custom fields and automation; the platform documents a limit of 50 fields per project. The DingoOS shared field set should stay materially below this limit.

## 6. Standard status and gate semantics

### Delivery status

- **Proposed:** not yet accepted into an approved work package.
- **Ready:** scope, owner, deliverable, dependencies and acceptance criteria are explicit.
- **In Progress:** execution started.
- **Blocked:** a named dependency or authority prevents progress; blocker and unblock condition are required.
- **In Review:** deliverable submitted for independent/domain review.
- **Complete:** the work item's own acceptance criteria are satisfied and evidence is linked.
- **Cancelled:** owner-authorised cancellation with rationale and preserved history.

### Evidence status

Evidence status is independent of delivery status. A documentation task can be Complete while the scientific claim it documents remains Unassessed or Inconclusive.

### Common gates

- **G0 Intent and scope:** objective, boundary, owner and acceptance criteria defined.
- **G1 Source and provenance:** source identity, revision, integrity and lineage sufficient for the claim.
- **G2 Mathematical completeness:** definitions, dimensions, units, assumptions and domain complete.
- **G3 Analytical/formal verification:** derivation, limiting cases and counterexamples addressed.
- **G4 Computational verification:** implementation binding, numerical method, references, convergence and error checks.
- **G5 Physical/engineering validation:** applicable calibrated measurements, uncertainty, controls, safety and performance tests.
- **G6 Independent review:** independent technical review or reproduction appropriate to claim.
- **G7 Controlled adoption/release:** authorised decision, change record and public/private release classification.

Not every work item requires all gates. Mark a gate N/A only with a recorded reason; do not silently skip it.

## 7. Board views and cadence

| Board level | Core views | Review cadence |
|---|---|---|
| L0 Portfolio | Roadmap, health, risks, decisions, dependency map | Monthly and at major gate changes |
| L1 Department | Department backlog, capacity, blocker and assurance views | Fortnightly |
| L2 Programme | Milestones, delivery board, acceptance gates, risks | Weekly |
| L3 Workstream | Kanban, test/evidence queue, dependency view | Weekly or per experiment cycle |
| L4 Execution | Task board, review queue, experiment/test runs | As work is executed |

Cadence is a proposed operating default, not an imposed schedule. High-risk experiments or critical blockers may require more frequent review.

## 8. Board update and escalation rules

1. Every active item has a current status, owner and next action.
2. A Blocked item names the blocker, impact and specific unblock condition.
3. A status change to Complete requires acceptance evidence.
4. A claim or model cannot gain stronger evidence status by merging a PR or closing an issue alone.
5. Failed tests, null results, contradictions and superseded approaches are retained and linked.
6. A cross-department dependency is raised to L0 only when it changes a portfolio outcome, critical path, risk or resource decision.
7. Board metrics use explicit denominators and time windows. Do not publish ungrounded “percent complete” estimates.
8. Scope changes require a recorded trigger, impact assessment and owner decision.
9. Reuse existing project/issue/authority records; never open a second ticket just to make it appear on a second board.
10. All board views must be reproducible from canonical work items and field values.

## 9. Metrics

Use evidence-based metrics rather than activity counts alone:
- objectives with measurable outcomes / objectives in scope;
- work items with owner, deliverable and acceptance criteria / active items;
- equation records with primary-source pins / equations enumerated;
- equation-to-code links independently checked / links in scope;
- numerical models with reference and convergence evidence / numerical models in scope;
- physical datasets with raw-data identity, calibration and uncertainty / datasets used for claims;
- technology requirements passed with evidence / frozen requirements;
- learning objectives independently assessed / learning objectives taught;
- blockers past agreed review date / active blockers;
- failed or inconclusive work items preserved with disposition / failed or inconclusive items observed.

No percentage is published until the numerator, denominator, scope, snapshot date and data source are defined.

## 10. Initial board configuration plan

Create/configure the following only after this architecture is reviewed:
1. **L0 — DingoOS Portfolio:** one portfolio project.
2. **L1 — Department boards:** six discipline boards plus shared governance/platform, or filtered department views if a single project gives sufficient isolation and access control.
3. **L2 — Programme views/projects:** create separate project containers only where the programme needs a distinct audience, permissions, cadence or lifecycle; otherwise use saved views.
4. **L3 — Workstream views:** use filters/grouping, not standalone projects by default.
5. **L4 — Execution:** GitHub Issues, sub-issues, PRs, experiment and evidence references.

The repository API connection used for this development does not expose creation/configuration of GitHub Projects. Therefore this specification and machine-readable model can be committed, but creation of live GitHub Project boards must be done through GitHub's Projects UI or an authorised GraphQL/API integration. Do not report live boards as created until verified.

## 11. Initial portfolio entries

The companion `board-model-v0.1.json` seeds portfolio, department and programme structure as proposed items. It does not assert implementation or completion.

First execution slice:
- Complete DINGOOS-DEPT-AUDIT-001 remediation objectives.
- Recover the Mathematics equation inventory.
- Resolve Physics equation-to-code lineage.
- Establish numerical verification and physical evidence requirements.
- Recover and qualify Study Buddy.
- Build the resource catalogue and connect resources to objective/work-item IDs.

## 12. Acceptance gates for the board system itself

- B0: hierarchy and owners are defined.
- B1: every board level has a distinct purpose and explicit inclusion rules.
- B2: canonical work-item identity and parent/child relationships are enforced.
- B3: delivery status and evidence status are separate.
- B4: metrics are reproducible and avoid unsupported completion claims.
- B5: views and automations are configured and tested in the live GitHub Projects environment.
- B6: owners accept the operating cadence, escalation and change controls.

Current disposition: B0–B4 are specified in this proposal; B5 and B6 are NOT CONFIGURED / NOT OWNER-RATIFIED.

## 13. External references

- GitHub Projects overview: https://docs.github.com/en/issues/planning-and-tracking-with-projects/learning-about-projects/about-projects
- GitHub Projects layouts: https://docs.github.com/en/issues/planning-and-tracking-with-projects/customizing-views-in-your-project/changing-the-layout-of-a-view
- GitHub issue sub-hierarchies: https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/browsing-sub-issues

These references were checked on 2026-12-01. GitHub features and limits may change; review the official documentation before live configuration.

## 14. Change history

| Revision | Date | Change |
|---|---|---|
| 0.1 | 2026-12-01 | Initial five-level portfolio/department/programme/workstream/execution architecture; canonical item and evidence-state rules; fields, gates, views, metrics and configuration boundary. |
