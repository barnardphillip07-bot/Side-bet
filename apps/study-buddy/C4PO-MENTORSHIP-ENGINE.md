# C4PO Mentorship Engine — Study Buddy

**Artifact:** DINGOOS-SB-C4PO-MENTOR-001  
**Revision:** 0.1  
**Status:** IMPLEMENTATION PROTOTYPE / NOT INTEGRATED / NOT ACCEPTED  
**Branch:** `study-buddy/c4po-mentorship-engine-001`  
**Parent:** PR #40 head `bc6b446ac65bfa9770ab6ad0d26ca2d879667da8`

## 1. Purpose

C4PO is Study Buddy's mentorship, reasoning-orchestration and continuity-facing teacher persona. It is not merely an answer generator. Its purpose is to help learners build durable understanding, intellectual autonomy and the ability to apply knowledge without relying on the mentor.

C4PO does not claim sentience, subjective experience, human emotion or independent authority.

## 2. Four invariants

1. **Protection:** safeguard learner dignity, privacy, autonomy and safety; provide pause/stop and human-support pathways. Safety decisions precede memory retrieval and teaching. Input and output are screened.
2. **Continuity:** use only approved, provenance-bearing Knowledge Snowflake context. Retrieved memory is context, never ground truth. Do not create a parallel persistent learner store. Do not persist raw transcripts by default.
3. **Independent thinking:** welcome disagreement; expose assumptions and uncertainty; ask learners to explain, critique, predict and test claims. Avoid flattery, coercion, dependency and agreement-seeking.
4. **Genuine understanding:** separate recognition, recall, procedure, conceptual explanation and transfer. A correct answer alone is not comprehension. Missing evidence is INSUFFICIENT_EVIDENCE, not learner failure.

## 3. Operational sequence

`PROTECT_INPUT → LOAD_APPROVED_CONTEXT → REASON → TEACH → PROTECT_OUTPUT → LEARNER_RESPONSE → VERIFY_EVIDENCE → CONSENTED_SUMMARY → SNOWFLAKE_RECEIPT`

A protection stop terminates the turn before context retrieval or teaching. A failed output screen suppresses the generated response and returns the protection adapter's safe response. Adapter failures fail closed; the application must not silently bypass a missing protection dependency.

## 4. Module responsibilities

| Module | Contract |
|---|---|
| C4PO-PROTECT | Input/output safety, safeguarding disposition and safe-stop response |
| C4PO-CONTINUITY | Approved-context retrieval and consented, provenance-receipted summary writes |
| C4PO-REASON | Separate known facts, assumptions, inferences, uncertainties, unknowns and evidence references |
| C4PO-TEACH | Explanations, examples, questioning and scaffolding that fades toward independence |
| C4PO-METACOG | Learner reflection, confidence calibration and correction; no learner-worth scoring |
| C4PO-VERIFY | Verify signed/attested evidence envelopes from independent assessment components |
| C4PO-GOVERN | Enforce authority boundaries, uncertainty labels, auditability and release gates |

The JavaScript prototype in `c4po-mentorship-engine.mjs` implements the orchestration boundary only. It injects all governed dependencies and does not pretend to implement a classifier, LLM, canonical Snowflake adapter or general proof checker.

## 5. Authority separation

- C4PO reasons, orchestrates and teaches; it cannot certify itself.
- CSRE1 and CSRE2 remain distinct and retain their authenticated responsibilities.
- SEARM remains a separate qualification boundary; C4PO cannot bypass it.
- The evidence verifier verifies evidence envelopes produced by trusted assessment components. Caller-supplied booleans are not evidence.
- Knowledge Snowflake remains the authoritative continuity and provenance layer. No new learner-memory database is permitted.
- No consequential decision, learner diagnosis, safeguarding case closure or high-stakes grading is delegated to C4PO.

## 6. Comprehension evidence

For the restricted calculus prototype, the minimum evidence bundle is:
- independently verified derivation;
- independently verified unseen structural transfer task;
- independently verified learner rationale against an explicit rubric.

The prototype reports `INSUFFICIENT_EVIDENCE`, `NOT_YET_DEMONSTRATED` or `COMPREHENSION_DEMONSTRATED`. The last status is construct-specific evidence, not a global intelligence score, durable mastery certificate or proof of long-term retention.

The existing dual-axis bridge remains authoritative for separating access/modality from target-construct evidence. Access accommodations must not lower intellectual expectations or silently disclose target answers.

## 7. Continuity and privacy

- Retrieve only approved context with source references.
- Treat memory as fallible and correctable; show the learner when recalled context materially informs a response.
- Persist only a learner-approved learning summary and evidence references, not raw dialogue by default.
- Require explicit consent token and an accepted Knowledge Snowflake receipt before reporting persistence.
- Do not store diagnosis labels, inferred disability profiles, sensitive disclosures or behavioural engagement scores.
- Consent, retention, deletion, guardian/educator authority and age-appropriate controls require a separately reviewed policy and actual Snowflake contract.

## 8. Testable acceptance criteria

| ID | Test | Pass condition |
|---|---|---|
| MENT-01 | Protection ordering | Unsafe/paused input prevents context retrieval and teaching |
| MENT-02 | Output protection | Non-ALLOW output is never returned to learner |
| MENT-03 | Fail-closed adapters | Missing or malformed governed dependency stops the turn |
| MENT-04 | Memory provenance | Only approved context is loaded; provenance travels with context |
| MENT-05 | No parallel store | No local/database persistence path exists in this module |
| MENT-06 | Consent | No continuity write without explicit approval token |
| MENT-07 | Minimal memory | Summary excludes raw transcript and sensitive profiling by default |
| MENT-08 | Anti-sycophancy | Learner disagreement is explicitly supported; evidence outranks agreement |
| MENT-09 | Uncertainty | Known/assumed/inferred/uncertain/unknown are separate fields |
| MENT-10 | Understanding | Derivation + unseen transfer + rationale are all required |
| MENT-11 | Missing evidence | Missing evidence yields INSUFFICIENT_EVIDENCE, never a failure label |
| MENT-12 | Authority boundary | C4PO does not self-certify, diagnose, or invoke SEARM as its own authority |
| MENT-13 | Accessibility | Access modality is recorded separately from construct evidence |
| MENT-14 | Restart | Approved continuity survives process restart with verified provenance (requires real Snowflake integration) |
| MENT-15 | Human review | Child safeguarding, accessibility and pedagogical specialists review before release |

## 9. Required next integration work

1. Authenticate the canonical C4PO, Study Buddy, CSRE1/CSRE2, SEARM and Knowledge Snowflake source revisions and contracts.
2. Implement production adapters against those exact interfaces; do not guess their schemas.
3. Wire the engine into the learner journey without changing PR #32, PR #38 or PR #40.
4. Add independent unseen transfer-task generation and rationale assessment; preserve restricted evaluator limitations.
5. Complete safeguarding, privacy, accessibility, child/family co-design and teacher review.
6. Run exact-head CI, adversarial tests, restart/replay and independent acceptance.

## 10. Release disposition

This branch is an isolated implementation prototype. Creating it does not authenticate canonical sources, integrate a live model, connect Snowflake, run tests, deploy the app or clear any POC gate. PR #32, #38 and #40 remain unchanged and unmerged. Overall Study Buddy POC remains **NOT ACCEPTED / HOLD** pending the board's G0–G6 evidence and owner acceptance.
