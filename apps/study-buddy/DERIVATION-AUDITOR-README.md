# Study Buddy derivation auditor prototype

**Status: experimental / restricted-domain prototype. Not a general-purpose CAS tutor and not an acceptance claim.**

## Scope

The first fixture differentiates:

`f(x) = x^2 sin(x^3)`

It separates three checks:

1. **Symbolic transition check:** Math.js parses the learner expression and simplifies the difference against the authored expected transition.
2. **Rule-tag check:** the learner must identify the rule being demonstrated at that step (product rule, chain rule, simplification).
3. **Comprehension status:** even a fully verified derivation returns `DERIVATION_VERIFIED_TRANSFER_REQUIRED`; it never marks comprehension as demonstrated.

The evaluator stops at the first failed step. It returns a diagnostic code, a short explanation and a scaffolded prompt. The scaffold does not disclose the missing final expression. The learner can submit a changed attempt; the caller reruns `auditDerivation` with the revised steps.

## Run

From the repository root:

```bash
npm install --no-save --package-lock=false mathjs@14.8.1
node --test apps/study-buddy/derivation-auditor.test.js
```

## Deliberate limitations

- This is one authored differentiation pathway, not arbitrary proof checking.
- The accepted rule sequence and intermediate forms are curated. A mathematically valid but differently structured proof may be rejected until its equivalence and pedagogy are independently reviewed.
- The symbolic grammar is restricted to a small safe subset; unsupported syntax is rejected.
- CAS equivalence does not establish that the learner understands why the rule applies.
- Rule tags are checked separately from algebraic equivalence. The tag is evidence about the claimed reasoning step, not a semantic explanation grader.
- No learner confidence, mastery or persistent learning record is generated.
- No Knowledge Snowflake, C4PO or canonical DingoOS integration is present.
- This prototype does not yet implement the transfer assessment required before recording demonstrated comprehension.

## Required next verification

1. Run exact-head CI and inspect native logs.
2. Add adversarial variants for omitted product terms, dropped chain factors, sign errors, invalid exponent handling, equivalent reordered expressions and unsupported syntax.
3. Have an independent mathematics reviewer verify every authored transition and the CAS simplification behaviour.
4. Extend the rubric to a second structurally different problem before any transfer KPI is claimed.
5. Keep the integrated Study Buddy POC on HOLD until the remaining board gates are satisfied.
