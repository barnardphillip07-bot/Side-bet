# DINGOOS-MULTILEVEL-BOARD-OPERATING-MODEL-001
## Multi-Level Project Development Boards and Analytics
**Revision:** 0.1  
**Status:** PROPOSED / IMPLEMENTATION BASELINE  
**Branch:** `dingoos/multilevel-project-boards-001`  
**Scope:** Side-bet public engineering workspace  
**Authority:** Owner review required before adoption as canonical DingoOS governance.

## 1. Purpose

Provide one coherent, evidence-aware operating model for planning, executing, integrating and reviewing DingoOS work across departments. The model must scale without multiplying duplicate tickets, ledgers or competing definitions of status.

This document is a proposed implementation. It does not claim that the GitHub Projects themselves, automation, analytics or department gates have already been configured.

## 2. Design invariants

1. **One canonical work item:** each deliverable, risk, decision, experiment or defect has one stable identifier and one authoritative record.
2. **Many views, not many copies:** portfolio, department, programme, workstream and execution boards are filtered/grouped views over shared work items wherever GitHub Projects permits.
3. **Bidirectional traceability:** every lower-level work item traces to its parent objective; every objective can enumerate its supporting deliverables and evidence.
4. **Three independent axes:** delivery state, evidence maturity and decision/release state must never be collapsed into one percentage or status.
5. **Evidence before promotion:** a claim advances only when its required evidence exists, is reviewable and meets the stated acceptance criteria.
6. **Preserve source truth:** original equations, source files and historical artifacts are immutable inputs; corrections and derivations create linked revisions, never silent replacements.
7. **No invented progress:** missing denominator, missing baseline, stale evidence or unverified automation means UNMEASURED, not zero or complete.
8. **Human authority:** AI may classify, summarise, detect inconsistencies and recommend; it cannot independently certify scientific truth or approve protected-IP release.
9. **Public/private boundary:** Side-bet contains only material authorised for that workspace. Confidential BIF and private canonical DingoOS source material remain outside it unless explicitly cleared.
10. **Reproducible analytics:** every metric has a definition, population, numerator, denominator, timestamp, source query and version.

## 3. Five-level hierarchy

| Level | Entity | Primary responsibility | Typical outputs |
|---|---|---|---|
| L0 | Portfolio objective | Strategic value, sequencing, portfolio risk | Outcomes, investment decisions, cross-department priorities |
| L1 | Department | Discipline quality and departmental acceptance | Department plans, standards, gates, capability reviews |
| L2 | Programme | Coordinated delivery of a major outcome | Programme baseline, milestones, integrated risks |
| L3 | Workstream | A bounded technical question or capability | Derivation, model, experiment, subsystem, learning module |
| L4 | Execution item | One actionable unit of work | Issue, test, PR, decision, evidence receipt |

Use GitHub issue parent/sub-issue relationships for decomposition when available. Use explicit stable IDs and parent IDs in the record as a fallback and for export portability. Do not create duplicate child issues merely to populate another board.

### 3.1 Initial DingoOS department map

- Mathematics Department: source recovery, equation registry, definitions, dimensional consistency, derivations, proofs, numerical analysis and identifiability.
- Physics Department: physical interpretation, constitutive assumptions, measurable predictions, experiment design, metrology, calibration and uncertainty.
- Engineering Department: numerical implementation, discretisation, solver stability, software/hardware integration and reproducibility.
- Technology Department: technology-specific models, materials, devices, manufacturing constraints and demonstrator qualification.
- Mathematical Evolution: controlled discovery, derivation, counterexample search, independent challenge, versioning and adoption.
- Science Education: learning objectives, curriculum/knowledge graph, learner modelling, assessment validity, feedback and education outcomes.
- Cross-Department Governance: provenance, safety, privacy, IP, risk, independent review, release authority and decision records.

These are proposed responsibility boundaries, not evidence that all charters or department structures have been formally adopted.

## 4. Board architecture

Prefer one portfolio project with department/programme/workstream/execution views if the volume and permissions remain manageable. Split into linked projects only where access control, scale, separate owners or independent lifecycle genuinely require it.

Recommended views:

- **Portfolio / Strategy:** L0 objectives, value hypothesis, strategic priority, risk exposure, target window, decision required.
- **Department / Health:** L1 department, owner, gate status, capability gaps, overdue evidence, risk trend.
- **Programme / Roadmap:** L2 programme, milestones, dependencies, target dates, critical path.
- **Workstream / Flow:** L3 workstream, technical question, blocked-by links, current hypothesis, next falsifiable test.
- **Execution / Kanban:** L4 actionable issues, assignee, priority, status, estimate, due/iteration.
- **Evidence / Qualification:** evidence objects, claim supported, method, provenance, reproducibility, review status, limitations.
- **Decision / Change Control:** decision requests, alternatives, impact assessment, approver, effective revision.
- **Risk / Blocker:** risk or blocker, probability, impact, trigger, mitigation, owner, due date, residual risk.
- **Education / Learner Outcomes:** learning objectives, assessment instruments, cohort/session data with privacy controls; no mixing personal learner data into public engineering issues.

## 5. Common work-item contract

Each item should carry:

- Stable ID (e.g. DGO-OBJ-001, DGO-MATH-001, DGO-PHYS-001).
- Title and bounded outcome.
- Item type: objective, department, programme, workstream, task, experiment, defect, risk, decision, evidence, learning outcome.
- Parent ID and related IDs.
- Department and programme.
- Owner and reviewer (separate where independence is required).
- Delivery state.
- Evidence maturity.
- Decision/release state.
- Priority and impact.
- Start/target dates or iteration.
- Dependencies and blockers.
- Acceptance criteria stated before execution.
- Source/provenance references and exact revision/hash where applicable.
- Test/evidence links and last verified timestamp.
- Assumptions, limitations and unresolved questions.
- Change history and supersession links.

Do not store secrets, sensitive personal data, confidential BIF material or private source excerpts in public issue fields.

## 6. Independent state axes

### 6.1 Delivery state
`INTAKE`, `READY`, `IN_PROGRESS`, `BLOCKED`, `IN_REVIEW`, `DONE`, `CANCELLED`.

`DONE` means the work item met its delivery acceptance criteria; it does not imply scientific validation or release approval.

### 6.2 Evidence maturity
`E0_NONE`, `E1_ASSERTED`, `E2_SOURCE_LINKED`, `E3_REPRODUCIBLE`, `E4_INDEPENDENTLY_REVIEWED`, `E5_VALIDATED_IN_SCOPE`.

Evidence classes must be qualified by domain:
- mathematical: checked derivation/proof under explicit assumptions;
- computational: reproducible run with pinned inputs, code and environment;
- physical: calibrated measurements with uncertainty and controls;
- educational: valid assessment evidence and documented learner/privacy methodology;
- experiential/self-report: accurately logged subjective report, not objective proof of external events.

E5 is always scope-limited. It is not a universal truth certificate.

### 6.3 Decision/release state
`NOT_REQUESTED`, `PENDING_REVIEW`, `APPROVED`, `APPROVED_WITH_LIMITS`, `REJECTED`, `HOLD`, `REVOKED`.

A work item can be DONE / E2_SOURCE_LINKED / HOLD simultaneously.

## 7. Gates and promotion rules

Every gate must specify entry criteria, required evidence, reviewer, decision authority, failure path and recorded rationale.

- G0 Intake: problem, owner, scope and intended outcome defined.
- G1 Source integrity: original inputs identified, provenance and hashes captured, rights/access checked.
- G2 Formalisation: definitions, units, assumptions, model boundaries and acceptance tests explicit.
- G3 Verification: analytical checks, counterexamples, software tests or measurement controls executed as appropriate.
- G4 Independent review: reviewer independent of the producer examines evidence and limitations.
- G5 Qualification: domain-specific acceptance criteria met; deviations documented.
- G6 Release/adoption: authorised decision recorded; version pinned; downstream consumers notified.

No automatic promotion based solely on issue closure, elapsed time, AI confidence, test count or green CI.

## 8. Dependency and integration model

Represent dependencies as directed edges:
- `BLOCKS`: work cannot proceed until dependency is satisfied.
- `REQUIRES_EVIDENCE`: item requires a specific evidence object.
- `DERIVES_FROM`: mathematical/model lineage.
- `IMPLEMENTS`: code or hardware implements a specification.
- `VERIFIES`: test/review evaluates a claim or artifact.
- `SUPERSEDES`: controlled replacement with historical retention.
- `INTERFACES_WITH`: cross-department interface.

Detect cycles in BLOCKS and REQUIRES_EVIDENCE graphs. Do not automatically treat DERIVES_FROM cycles as blockers; flag them for semantic review.

Critical path must be computed only from explicit dependency and duration data. If estimates or dependencies are absent, report UNKNOWN.

## 9. Analytics contract

Publish separate metrics, never a composite “overall completion” score unless its formula, weights, population and uncertainty are explicitly approved.

### Delivery
- Throughput = count of items meeting delivery criteria in period.
- Cycle time = completed_at - started_at; report median and distribution, not just mean.
- WIP = count of IN_PROGRESS items.
- Blocked age = now - blocked_since.
- Plan reliability = completed committed items / committed items; freeze commitment set at period start.

### Evidence
- Evidence coverage = items with required evidence / items requiring evidence.
- Reproducibility pass rate = reproducible runs passing declared criteria / reproducibility runs attempted.
- Independent review coverage = items requiring independent review with accepted review / items requiring independent review.
- Evidence freshness = now - last_verified_at.
- Qualification coverage = accepted gates / gates due; distinguish not assessed from failed.

### Risk and dependencies
- Open critical risks by severity and age.
- Blocked work proportion = blocked active items / active items.
- Dependency debt = unresolved upstream dependencies on critical-path items.
- Change impact = downstream nodes affected by a proposed change.

### Scientific quality
- Equation lineage completeness = registered equations with source, symbol definitions, units, assumptions, derivation status and implementation/test links / equations in declared inventory.
- Model qualification completeness = required model checks passed / required checks defined for that model.
- Experimental evidence completeness = experiments with protocol, calibration, raw data, uncertainty, controls and analysis / experiments claimed as evidence.
- Defect escape rate = defects found after gate / all defects found for that release window.

### Education quality
- Learning objective coverage = objectives with mapped content and assessment / objectives in approved scope.
- Assessment validity status is categorical and review-based, not a fabricated numeric score.
- Learning gain requires a declared instrument, cohort, baseline, follow-up and analysis plan; do not infer from engagement or completion alone.
- Personal learner data must be minimised, access-controlled and aggregated before portfolio reporting.

## 10. Analytics integrity requirements

Every chart must display:
- metric definition and unit;
- numerator and denominator;
- scope/filter and excluded records;
- source project/query;
- as-of timestamp;
- data completeness/freshness;
- metric version;
- known caveats.

Missing values remain missing. Stale values are labelled stale. Small samples show n. No traffic-light score without published thresholds and rationale. No ranking of departments based on raw issue counts.

## 11. Amalgamation and cross-department synthesis

Use a shared evidence/claim graph rather than merging domain-specific truth standards.

Example chain:
`Objective → Mathematical definition → Physical interpretation → Engineering implementation → Test/evidence → Independent review → Decision`.

Each node retains its originating department, owner, revision, assumptions and evidence class. Cross-department synthesis creates a linked synthesis record; it does not rewrite the source records.

The synthesis layer should:
1. resolve identifiers and duplicate references;
2. compare definitions and units;
3. identify conflicting assumptions and model boundaries;
4. map dependency and evidence gaps;
5. generate candidate integrated claims;
6. route claims to relevant domain reviewers;
7. publish only accepted claims with scope and limitations.

## 12. Automation and AI controls

Safe automation candidates:
- add new issues to the portfolio project;
- set default department/type from approved labels or templates;
- detect missing parent, acceptance criteria, evidence link or owner;
- flag stale evidence and overdue gates;
- generate weekly snapshots from pinned queries;
- detect dependency cycles and duplicate IDs;
- draft, but never approve, change-impact assessments.

AI outputs must be labelled `ASSISTANT_PROPOSAL` until reviewed. AI cannot set E4/E5, APPROVED or RELEASED states. Human reviewer identity and decision timestamp are mandatory for those promotions.

## 13. Initial implementation sequence

1. Inventory existing repository issues, projects, fields, labels, milestones and workflows.
2. Map existing work items to the five levels without recreating them.
3. Adopt a minimal shared field set; avoid field sprawl.
4. Add the three independent state axes and evidence metadata.
5. Create views and saved filters.
6. Add JSON validation and duplicate/parent/dependency checks.
7. Pilot with Mathematics equation inventory and Physics equation-to-code lineage.
8. Extend to Technology, Engineering, Mathematical Evolution and Science Education only after pilot review.
9. Add scheduled analytics after source fields are reliable.
10. Conduct independent acceptance review before declaring the board system operational.

## 14. Acceptance criteria for Rev0.1

- [ ] One stable identity per work item; no duplicate ticket system.
- [ ] Every active work item has a level, owner, parent or explicit root rationale.
- [ ] Delivery, evidence and release states are independent.
- [ ] Every metric has a reproducible definition and denominator.
- [ ] Unknown/stale/incomplete data cannot be displayed as complete.
- [ ] Cross-department dependencies are traceable in both directions.
- [ ] AI cannot certify or release.
- [ ] Public/private and IP boundaries are explicit.
- [ ] Pilot equation and physics lineage workstreams can be tracked end-to-end.
- [ ] Export/replay test demonstrates that board data can be reconstructed from repository records.

## 15. References

- GitHub Projects overview: https://docs.github.com/en/issues/planning-and-tracking-with-projects/learning-about-projects/about-projects
- GitHub view layouts: https://docs.github.com/en/issues/planning-and-tracking-with-projects/customizing-views-in-your-project/changing-the-layout-of-a-view
- GitHub issue and project fields: https://docs.github.com/en/issues/planning-and-tracking-with-projects/understanding-fields
- NASA requirements management and bidirectional traceability: https://www.nasa.gov/reference/6-2-requirements-management/
- NIST AI RMF Core (Govern, Map, Measure, Manage): https://airc.nist.gov/airmf-resources/airmf/5-sec-core/

## Revision history

| Revision | Date | Change |
|---|---|---|
| 0.1 | 2026-12-01 | Initial proposed five-level board model, evidence-aware analytics, integration graph and governance controls. |
