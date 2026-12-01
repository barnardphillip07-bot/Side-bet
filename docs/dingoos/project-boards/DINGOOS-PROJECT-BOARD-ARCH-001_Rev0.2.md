# DINGOOS-PROJECT-BOARD-ARCH-001 — Multi-Level Project Development Board Architecture

- Revision: 0.2
- Date: 2026-12-01
- Status: DERIVED BOARD ARCHITECTURE — MODEL AND ANALYTICS IMPLEMENTED IN BRANCH — LIVE PROJECTS NOT CONFIGURED — NOT OWNER-RATIFIED
- Workspace: barnardphillip07-bot/Side-bet
- Branch: dingoos/dept-audit-resource-catalogue-001
- Parent context: DINGOOS-DEPT-AUDIT-001; DINGOOS-DEPT-OBJECTIVES-001
- Governing controls: Side-bet Workspace Mandate; Recovery Engine RE-001–RE-005; DINGOOS-AI-RESEARCH-RECOVERY-ASSURANCE-001 Rev0.2

## 1. Purpose and design target

Create a single coherent system for DingoOS strategy, departmental outcomes, research programmes, technical workstreams, execution and evidence. The board must answer five questions:

1. Why is the work being done, and which strategic objective does it serve?
2. Who owns the outcome and who contributes?
3. What must be delivered, in what order, and what blocks it?
4. How do we know the deliverable or scientific claim meets its acceptance criteria?
5. What is next—the specific authorised action, rather than a new plan or duplicate task?

The board system is a coordination and analytics layer. It does not replace canonical source records, equations, experiment data, provenance, technical authority, human approval or the implementation repository.

## 2. Core architecture

### 2.1 One canonical work identity; many views

Create a work item once. Use its GitHub Issue/PR identity and native parent/sub-issue relations to represent decomposition. Add that same item to one or more Projects/views when the same work must appear in portfolio, department and programme contexts.

Do not clone issues to make departmental dashboards. A board is a view of canonical work—not a second copy of the work.

### 2.2 Separate delivery from evidence

The following are independent axes:

- Delivery status: Proposed, Ready, In Progress, Blocked, In Review, Complete, Cancelled.
- Evidence state: Unassessed, Source-pinned, Derived, Analytically checked, Numerically reproduced, Physically validated, Independently reviewed, Contradicted, Inconclusive.

Closing an issue or merging a PR may update delivery status, but must never promote scientific evidence. A documentation deliverable can be Complete while the underlying physical claim remains Unassessed or Inconclusive.

### 2.3 One accountable owner

Each objective, programme and execution item has one accountable owner. Contributors and reviewing authorities are separate fields. Multi-department participation does not create multiple programme owners or duplicate work items.

### 2.4 Evidence remains outside the board

Board items link to exact source/evidence locators, run IDs, PRs and artifact hashes. Raw data, controlled equations and formal evidence remain in their correct owner-controlled storage. A board count or custom field is not itself an evidence record.

## 3. Five-level hierarchy and objective cascade

| Level | Object | Main question | Typical content |
|---|---|---|---|
| L0 | Portfolio | What strategic outcomes and cross-department decisions matter? | DingoOS portfolio, objectives, major programmes, critical risks |
| L1 | Department | Which capability and assurance outcomes does each department own? | MATH, PHYS, ENG, TECH, EVOL, EDU, GOV |
| L2 | Programme | What bounded outcome is being delivered? | MFR, AC-KERNEL-003, Physics lineage, SW-ZPE-01, NGH-001, Study Buddy |
| L3 | Workstream | What coherent stream of work produces programme outcomes? | Source recovery, dimensional closure, derivation, numerical verification, metrology, curriculum |
| L4 | Execution | What is the smallest assignable, reviewable unit? | Issue, experiment, test, decision, risk, PR, evidence reference |

The relationship is:

**Portfolio objective → department outcome → programme → workstream → execution item → acceptance evidence → decision.**

The machine-readable board model was extended to revision 0.2 and includes ten strategic objectives, programme-to-objective links, programme dependencies, metric definitions, risk rules and a board view matrix. Its companion schema is schemas/board-model-v0.2.schema.json.

## 4. Initial department and programme topology

Departments:
- MATH: Mathematics and mathematical foundations.
- PHYS: Physics and physical validation.
- ENG: Engineering and computational science.
- TECH: Technology and applied systems.
- EVOL: Mathematical Evolution and independent challenge.
- EDU: Science Education and Study Buddy.
- GOV: Shared governance, provenance and platform ownership.

Initial programme candidates are recorded in the model:
- Mathematical Foundations Recovery (MFR).
- AC-KERNEL-003.
- Physics equation-to-code lineage.
- Physics metrology and experimental validation.
- SW-ZPE-01 (separate controlled engineering programme).
- NGH-001 photonics/holographic technology.
- Mathematical Evolution and independent challenge.
- Study Buddy qualification.
- Altered-state experience/perception research methods.
- Whole-system department audit and remediation.

These are seed candidates, not a claim that all programme boards exist or have been authorised.

## 5. Project configuration model

### 5.1 Recommended native GitHub features

Use:
- GitHub Issues as canonical work items.
- Native issue types, labels and parent/sub-issue links for work classification and decomposition.
- GitHub Projects as saved views over issues and pull requests.
- Native issue fields for metadata that must be consistent across projects, where repository ownership and visibility permit.
- Project fields only for genuinely project-specific planning metadata.
- Table, board and roadmap views for different management needs.

GitHub documentation describes Projects as table, board and roadmap views over issues, pull requests and draft items; it also documents custom fields, charts and automation. Issue fields can be reused across projects for issues under the same user/organisation, while project fields are scoped to one project. Current documented limits are 25 issue fields and 50 total fields per Project, including system fields. Keep the common field set small and avoid defining the same concept twice.

### 5.2 Shared field dictionary

Recommended shared fields:
- Level
- Work type
- Department
- Programme ID
- Status
- Priority
- Evidence status
- Next gate
- Risk
- Target date
- Blocker / unblock condition
- Source/evidence references
- Last reviewed

Use native assignee, labels, issue type, parent/sub-issue and linked-PR fields where available rather than recreating them as custom fields.

### 5.3 View matrix

| View | Level | Layout | What it answers |
|---|---|---|---|
| Portfolio roadmap | L0 | Roadmap | Are strategic objectives and programmes sequenced? |
| Portfolio health | L0 | Table | Which outcomes, risks and gates need decisions? |
| Department outcome | L1 | Table | Are department responsibilities and capabilities covered? |
| Department delivery | L1 | Board | What is active, blocked or under review for this department? |
| Programme execution | L2 | Board | Which workstreams and milestones are progressing? |
| Workstream queue | L3 | Board | What is ready, active, blocked or awaiting review? |
| Evidence/gate review | L4 | Table | Which claims are missing evidence for the next gate? |
| Critical path | L0–L2 | Table | Which high-impact dependencies constrain the portfolio? |
| Reproducibility | L4 | Table | Which runs have source pins, environments, inputs and replay evidence? |

## 6. Status, gates and evidence contracts

### 6.1 Delivery status definitions

- Proposed: not yet accepted into an approved work package.
- Ready: owner, scope, deliverable, dependencies and acceptance criteria are complete.
- In Progress: execution has started.
- Blocked: a specific dependency or authority prevents progress; blocker and unblock condition are mandatory.
- In Review: deliverable is submitted for technical or independent review.
- Complete: this work item's own acceptance criteria are met and evidence references are attached.
- Cancelled: owner-authorised cancellation with rationale; preserve history.

### 6.2 Common gates

- G0 — Intent and scope: objective, boundaries, accountable owner and acceptance criteria.
- G1 — Source and provenance: source identity, revision, integrity and lineage adequate for the claim.
- G2 — Mathematical completeness: symbols, units, dimensions, assumptions, domain and boundary conditions.
- G3 — Analytical/formal verification: derivation, proof assumptions, limiting cases and counterexamples.
- G4 — Computational verification: implementation binding, numerical method, solver, reference solution, convergence and error.
- G5 — Physical/engineering validation: test protocol, measurand, calibrated setup, uncertainty, controls, safety and performance.
- G6 — Independent review: independent technical review or reproduction appropriate to the claim.
- G7 — Controlled adoption/release: authorised decision, revision record, publication classification and release evidence.

Not every work item requires every gate. Mark N/A with a reason. Gate applicability belongs to the claim type, not a universal one-size-fits-all pipeline.

### 6.3 Evidence-promotion contracts

The analytics package validates minimum evidence packets for these states:
- Source-pinned: primary source references.
- Derived: source references plus an explicit derivation and transformation.
- Analytically checked: derivation, assumptions and independent check.
- Numerically reproduced: run, test, environment and reference-solution references.
- Physically validated: protocol, raw data, calibration/traceability and uncertainty references.
- Independently reviewed: review record and explicit independent-reviewer flag.
- Contradicted / Inconclusive: evidence and a recorded contradiction or limitation.

This is a minimum metadata contract, not a substitute for inspecting the artifacts or making a technical judgement.

## 7. Dependency and critical-path intelligence

The board model has explicit programme dependencies. Execution items may depend on other work items or programme parents.

The validator rejects:
- duplicate objective, department, programme or work-item identifiers;
- unknown programme, objective, parent or dependency references;
- programme dependency cycles;
- work-item parent/dependency cycles;
- blocked items with no blocker/unblock statement;
- completed items with no acceptance evidence reference;
- active items without an accountable owner.

Portfolio analytics report unresolved blockers and risks. Critical-path ranking should be based on actual dependency graph, business/scientific consequence, gate impact and owner-approved priority—not merely number of child tasks.

## 8. Analytics and decision support

The analytics engine currently reports:
- total, open and completed work-item counts;
- cohort completion ratio with numerator/denominator and scope;
- status and evidence-state distributions;
- breakdown by department and programme;
- blocked-item inventory;
- overdue and stale-review items;
- unowned active items;
- high/critical-risk active items;
- model/work-item integrity checks.

Metric safeguards:
- Every report declares its snapshot date and exact input scope.
- Completion ratio is a delivery measure, not scientific maturity.
- Work counts are not effort-weighted unless valid effort estimates exist.
- No unsupported percent-complete claims.
- No automatic promotion from a merged PR or closed issue to a scientific evidence state.
- WIP limits, blocker-age bands and targets are set after measuring a baseline and obtaining owner approval.

The CLI accepts an explicitly supplied JSON export. Its hash is an integrity identifier, not proof that the source data are authentic or live. Reports must say whether their inputs are synthetic, manual or a verified GitHub export.

## 9. Automation and governance

Permitted automation:
- set initial delivery status when a canonical issue enters a project;
- synchronise issue/PR closure with delivery status;
- archive items only under explicit rules that preserve retrieval;
- refresh derived dashboard analytics from a versioned export.

Never automate:
- source authentication;
- proof approval;
- physical validation;
- independent review;
- owner-authorised adoption/release;
- evidence-state promotion based only on issue closure, PR merge or a green CI result.

GitHub Projects may initialise workflows that set delivery Status to Done when issues or PRs are closed or merged. Review and configure those defaults deliberately; keep Evidence status outside those workflows.

## 10. Operating cadence and escalation

| Level | Proposed review cadence | Agenda |
|---|---|---|
| Portfolio | Monthly and at major gate changes | Outcomes, resource conflicts, critical dependencies, risks and owner decisions |
| Department | Fortnightly | Department outcomes, capability gaps, programme health and assurance |
| Programme | Weekly | Milestones, workstreams, gates, dependencies and blockers |
| Workstream | Weekly or experiment cycle | Technical progress, test queue, evidence gaps and next action |
| Execution | As work is performed | Deliverable, test/review evidence, deviations and handoff |

A blocked P0 item is escalated to the programme owner and department lead. A dependency cycle or missing critical reference fails board validation. A protected-IP publication risk stops release and routes to authorised private handling.

## 11. Implementation status

**Repository implementation:**
- five-level architecture specification: present;
- model JSON with strategic objectives and dependencies: present;
- JSON Schema for model v0.2: present;
- canonical work-item schema and example: present;
- Python validator and analytics package: present;
- CLI for input JSON and report generation: present;
- GitHub Actions tests: present; current result must be checked against the latest branch head.

**Not yet implemented/configured:**
- live GitHub Projects and saved views;
- native issue fields and access settings;
- actual parent/sub-issue links;
- automated ingestion of live GitHub Projects/Issues state;
- production permissions, branch protections or release controls;
- owner approval and departmental adoption.

The available GitHub connection can create/update repository files and issues, but did not expose the GitHub Projects creation/configuration operation in the current tool set. Therefore this record does not claim that live Project boards were created.

## 12. External references

- GitHub Projects overview: https://docs.github.com/en/issues/planning-and-tracking-with-projects/learning-about-projects/about-projects
- GitHub planning and tracking documentation: https://docs.github.com/en/issues/planning-and-tracking-with-projects
- GitHub managing issue fields and field limits: https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/managing-issue-fields
- GitHub Projects layouts: https://docs.github.com/en/issues/planning-and-tracking-with-projects/customizing-views-in-your-project/changing-the-layout-of-a-view
- GitHub built-in automations: https://docs.github.com/en/issues/planning-and-tracking-with-projects/automating-your-project/using-the-built-in-automations
- GitHub sub-issues: https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/browsing-sub-issues

Checked 1 December 2026. Re-check current feature availability and permissions before live configuration.

## 13. Change history

| Revision | Date | Change |
|---|---|---|
| 0.1 | 2026-12-01 | Initial five-level portfolio/department/programme/workstream/execution architecture; shared fields, gates, views and adoption boundary. |
| 0.2 | 2026-12-01 | Added objective cascade, explicit programme dependencies, evidence-promotion contracts, analytics, critical-path integrity checks, GitHub field/automation guardrails and repository implementation status. |
