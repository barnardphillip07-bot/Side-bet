# DingoOS Study Buddy MVP-001 — Rev 0.1

**Status:** Prototype implementation candidate; local verification pending. Not accepted as the DingoOS Study Buddy POC.

## Purpose
Deliver one inspectable teaching journey: learner selects a level, receives an objective and explanation, sees a worked example, answers a diagnostic question, receives rubric feedback, and chooses whether to record progress.

## Implemented scope
- Deterministic Newton's second law lesson at foundation, intermediate and advanced explanation levels.
- One diagnostic question with a two-part rubric: numerical magnitude (50%) and SI force unit (50%).
- Feedback and a next-step recommendation.
- Explicit user consent before progress is written to an in-memory demo adapter.
- Standard-library runtime and unittest test suite.

## Run
From the repository root:

~~~bash
PYTHONPATH=src python -m study_buddy
PYTHONPATH=src python -m unittest discover -s tests/study_buddy -v
~~~

## Integration truth table
| Capability | MVP status | Boundary |
|---|---|---|
| Teaching journey | Implemented as deterministic rules | One topic only; no generative model |
| Assessment | Implemented | Narrow two-item rubric; not a validated psychometric instrument |
| C4PO | Not integrated | No authenticated C4PO runtime/interface in this branch |
| Knowledge Snowflake | Not integrated | Demo adapter is process-local and volatile; not canonical persistence |
| Provenance | Limited | Source and rubric are in repository; no end-to-end evidence graph |
| User control | Consent gate for demo record | No durable retention/deletion controls |
| Sentience/consciousness | Not claimed | Behavioural software only |

## Acceptance still required
1. Run tests from a clean environment and retain native output.
2. Independently review scientific correctness and the scoring rubric.
3. Recover/authenticate original Study Buddy, C4PO and Knowledge Snowflake source/interfaces.
4. Replace the demo adapter only through an approved adapter to the canonical Snowflake; do not create a second persistent store.
5. Add replay, correction, restart, provenance, privacy, adversarial and teaching-quality tests.
6. Obtain independent replay and explicit owner acceptance under DINGOOS-SB-POC-BOARD-001.

## Non-claims
Not production software, a validated adaptive tutor, a C4PO integration, persistent cross-session memory, evidence of AI consciousness, or proof of general teaching competence. Mock/demo behaviour must never be reported as production integration.
