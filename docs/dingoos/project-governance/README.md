# DingoOS Project Governance

This folder contains the proposed evidence-aware multi-level project-board operating model and its current POC delivery priority.

## Current POC delivery focus

- [DINGOOS-POC-DELIVERY-FOCUS-001 Rev0.1](DINGOOS-POC-DELIVERY-FOCUS-001_Rev0.1.md) — proposed POC-first portfolio priority.
- [Issue #54 — Knowledge Snowflake → Encyclopaedia → CommonGround working POC](https://github.com/barnardphillip07-bot/Side-bet/issues/54) — P0 delivery and acceptance spine.
- [PR #53 — G1 verifier hardening](https://github.com/barnardphillip07-bot/Side-bet/pull/53).
- [PR #51 — CommonGround / Encyclopaedia integration](https://github.com/barnardphillip07-bot/Side-bet/pull/51).

This focus update defers broad organisation/department Projects rollout and unrelated work from the immediate POC critical path. It preserves specialist boards and existing source authorities. Native GitHub Projects fields, views, workflows and item statuses are not claimed to have been configured.

## Multi-level operating model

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

The operating model and analytics primitives are version-controlled on branch `dingoos/multilevel-project-boards-001`. The POC-first priority update is proposed on branch `dingoos/poc-delivery-focus-001`. Neither document means GitHub Projects fields, saved views, live dashboards, scheduled workflows, native issue hierarchy or production automation have already been configured.

PR #21 remains a draft and requires authorised owner review. Issue #22 tracks subsequent live Projects inventory, configuration and acceptance. The live configuration phase must not bypass the PR review/merge and organisational preconditions.

Public/private and protected-IP boundaries remain in force. Confidential BIF and private canonical DingoOS source material are not included in this public workspace.
