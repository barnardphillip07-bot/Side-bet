# DingoOS multi-level project boards

**Current architecture:** [DINGOOS-PROJECT-BOARD-ARCH-001 Rev0.2](DINGOOS-PROJECT-BOARD-ARCH-001_Rev0.2.md)  
**Implementation plan:** [DINGOOS-PROJECT-BOARD-IMPLEMENTATION-ROADMAP-001 Rev0.1](DINGOOS-PROJECT-BOARD-IMPLEMENTATION-ROADMAP-001_Rev0.1.md)

## Five-level structure

Portfolio → Department → Programme → Workstream → Execution.

GitHub Issues/PRs provide canonical work identities and parent/child decomposition. GitHub Projects provide saved table, board and roadmap views. The model explicitly separates delivery status from evidence state.

## Machine-readable assets

- [Board model v0.2](board-model-v0.1.json)
- [Board model v0.2 schema](schemas/board-model-v0.2.schema.json)
- [Canonical work-item schema](schemas/work-item.schema.json)
- [Example work item](templates/work-item.example.json)
- [Canonical work-item template](templates/WORK-ITEM.md)

## Analytics implementation

- Python package: src/dingoos_project_boards/
- Validator: programme/objective references, cycles, parents, dependencies, blockers, owners and completed-item evidence.
- Evidence packet validator: requires claim-specific evidence before evidence-state promotion.
- Analytics: scoped portfolio, department and programme counts, blockers, overdue/stale review, ownership and risk.
- CLI: python -m dingoos_project_boards.cli --model docs/dingoos/project-boards/board-model-v0.1.json --items board-export.json --as-of YYYY-MM-DD
- Tests: tests/project_boards/
- CI: .github/workflows/dingoos-project-board-model.yml

The input export must identify its own provenance. A file hash proves only file integrity, not authenticity or that the data came from a live GitHub Project.

## Critical operating rules

1. One canonical work item can appear in many views; do not duplicate tickets.
2. Delivery completion never upgrades scientific evidence.
3. A Complete item needs acceptance evidence references.
4. A Physically validated claim needs protocol, raw data, calibration and uncertainty references.
5. Dependency cycles, orphaned links and duplicate IDs fail validation.
6. Metrics require a defined cohort, denominator, time window, snapshot date and source.
7. WIP limits and review-age thresholds require a measured baseline and owner approval.

## Current boundary

Repository architecture, model, schema, validation/analytics package, CLI and CI are being developed on the dedicated branch. Live GitHub Projects, saved views, native issue fields and live export integration are **not yet configured or verified**. This repository package is not owner-ratified policy.
