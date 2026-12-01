# DINGOOS-PROJECT-BOARD-IMPLEMENTATION-ROADMAP-001 — Board Configuration and Adoption

- Revision: 0.1
- Date: 2026-12-01
- Status: DERIVED IMPLEMENTATION ROADMAP — NOT OWNER-RATIFIED
- Parent: DINGOOS-PROJECT-BOARD-ARCH-001 Rev0.1
- Branch: `dingoos/dept-audit-resource-catalogue-001`

## Phase 0 — Freeze the board operating contract
- Review the five-level hierarchy and ownership rules.
- Approve shared work-item fields and status/evidence separation.
- Identify canonical issue, evidence and authority services already owned by DingoOS.
- Confirm whether existing GitHub Projects should be a single multi-view project or multiple projects with shared issues.

**Exit:** owner decision, named portfolio owner and department owners, agreed field dictionary.

## Phase 1 — Build the portfolio/department skeleton
- Create the L0 DingoOS Portfolio project.
- Add L1 Department items (MATH, PHYS, ENG, TECH, EVOL, EDU, GOV).
- Configure portfolio roadmap, portfolio health, department backlog, risks and decisions views.
- Use the same canonical issue identities across views.

**Exit:** live Projects links, project owners, field configuration and screenshots/API readback proving the views exist.

## Phase 2 — Create programme parent issues
- Create only the programme parents in `board-model-v0.1.json` that the owner approves.
- Add programme parent issues to portfolio and responsible department views.
- Add contributing departments as collaborators/dependencies, not duplicate parents.

**Exit:** every active programme has an owner, scope, outcome, milestones, dependencies and acceptance criteria.

## Phase 3 — Decompose workstreams and execution tasks
- Add workstream sub-issues under each programme.
- Add execution tasks, experiment/test records and evidence/decision items under workstreams.
- Link pull requests and immutable evidence records to the canonical task.
- Enforce the work-item schema through repository validation where practical.

**Exit:** no orphan active work item; each has one parent where applicable, one accountable owner, explicit acceptance criteria and next gate.

## Phase 4 — Add automations and controlled metrics
- Automate routine status changes only where events are unambiguous.
- Require explicit human review for evidence promotion, physical validation and controlled adoption.
- Build charts from reproducible item fields.
- Publish metrics only with defined scope, denominator, time window and data source.

**Exit:** test evidence for automation rules; no workflow can convert a closed issue/merged PR into a higher scientific evidence state by itself.

## Phase 5 — Pilot and review
Pilot with:
1. Mathematical Foundations Recovery;
2. Physics Equation-to-Code Lineage;
3. AC-KERNEL-003;
4. Study Buddy qualification;
5. one technology programme selected by owner.

**Exit:** real work completed through all applicable levels, board drift and duplicate rates reviewed, owners approve or revise the architecture.

## Rollback and change control
- Do not delete original issues or historical failures to tidy a board.
- Re-parenting requires a recorded reason and dependency review.
- Keep project visibility and access aligned with public/private source classification.
- Preserve exported snapshots before material field or hierarchy changes.
- This roadmap does not authorize publication of protected BIF/GUT-IP content.

## Current implementation boundary
Repository architecture, seed configuration, schema, work-item fixture and tests are committed on the dedicated branch. Live GitHub Projects have **not** been created or configured by this integration. The available GitHub connection supports repository changes but does not expose the Projects creation/configuration action. Complete live board setup through an authorised GitHub Projects UI/API path and verify the resulting IDs, views, fields and access settings.
