# Study Buddy — isolated MVP vertical slice

This branch contains a deliberately small, deterministic teaching-loop demonstrator. It is **not** the canonical DingoOS/C4PO runtime and is not yet an accepted Study Buddy POC.

## Run

Requires Python 3.10+ and the standard library only.

```bash
PYTHONPATH=src python -m study_buddy.mvp
PYTHONPATH=src python -m study_buddy.mvp --answer "Net force causes acceleration; acceleration equals force divided by mass; units m/s^2."
PYTHONPATH=src python -m unittest discover -s tests -v
```

## Included journey

1. Display a lesson objective and short explanation.
2. Show a worked example.
3. Ask one diagnostic question.
4. Evaluate against a visible, explicit checklist rubric.
5. Return criterion-level feedback and a next step.

## Evidence and integration boundaries

- The demonstration lesson is a small authored Newton's second-law example, not a general subject curriculum.
- Assessment is **lexical term matching**, not semantic reasoning, verified correctness, or proof of learner mastery.
- Progress is not stored by default. An explicit approval request fails closed unless a caller supplies a persistence adapter.
- Any supplied adapter in tests is a test double. It is not Knowledge Snowflake and must not be represented as such.
- No C4PO source/runtime, CSRE1/CSRE2, SEARM, EvaluationObject, or canonical Knowledge Snowflake interfaces are imported or impersonated.
- No DingoOS original physics equation is altered or claimed as implemented.
- This branch is isolated from the existing divergent `study-buddy/poc-vertical-slice-001` branch. It does not merge or overwrite it.

## Exit criteria still outstanding

Authenticate the original Study Buddy/C4PO/Snowflake baselines; map the real contracts; replace test-only boundaries only after owner review; run clean-environment tests and independent replay; then record human acceptance. Until then, status remains **prototype demonstration / NOT ACCEPTED**.
