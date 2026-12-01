# DingoOS Project Governance

This folder contains the proposed evidence-aware multi-level project-board operating model.

## Operating model
- [DINGOOS-MULTILEVEL-BOARD-OPERATING-MODEL-001 Rev0.1](DINGOOS-MULTILEVEL-BOARD-OPERATING-MODEL-001_Rev0.1.md)
- [DINGOOS-MULTILEVEL-BOARD-OPERATING-MODEL-001 Rev0.2](DINGOOS-MULTILEVEL-BOARD-OPERATING-MODEL-001_Rev0.2.md)
- [Board work-item JSON Schema](schemas/board-work-item.schema.json)
- [Board analytics metric contract](analytics/DINGOOS-BOARD-METRICS-001_Rev0.1.json)

## Analytics implementation

The package `src/dingoos_project_analytics/` contains:
- deterministic ratio and median cycle-time metrics;
- typed dependency-cycle detection;
- five-level parent/hierarchy integrity validation;
- evidence-maturity packet validation for mathematical, computational, physical, educational and human-subjective claims;
- portfolio, department, programme and level roll-up analytics.

Tests live in `tests/project_analytics/` and run through `.github/workflows/dingoos-project-analytics.yml`.

Latest verified test run at commit `18c476aa5dfd3cdaa7542ccc2134818c48ff32ab`:
- Python 3.12.16
- 19 tests executed
- 19 passed
- GitHub Actions run: https://github.com/barnardphillip07-bot/Side-bet/actions/runs/46587956044

These tests validate implemented software and metadata contracts only. They do not certify any DingoOS scientific claim.

## Current implementation boundary

The operating model and analytics primitives are version-controlled on branch `dingoos/multilevel-project-boards-001`. They do not mean GitHub Projects fields, saved views, live dashboards, scheduled workflows, native issue hierarchy or production automation have already been configured.

PR #21 remains a draft and requires authorised owner review. Issue #22 tracks subsequent live Projects inventory, configuration and acceptance. The live configuration phase must not bypass the PR review/merge precondition.

Public/private and protected-IP boundaries remain in force. Confidential BIF and private canonical DingoOS source material are not included in this public workspace.
