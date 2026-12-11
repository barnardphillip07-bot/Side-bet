# Study Buddy MVP — Objective Acceptance Specification

**Document:** STUDY-BUDDY-MVP-ACCEPTANCE-001  
**Revision:** 0.1  
**Status:** Draft for owner review; implementation and release are separate gates  
**Scope:** CommonGround-integrated Study Buddy POC  
**Classification:** Derived engineering specification; not an authenticated original DingoOS principle or legal compliance certification

## 1. Purpose

Define one narrow, reproducible learning workflow that can be objectively tested before expanding Study Buddy into a broader tutor or child-facing service.

The first vertical slice is a deterministic Year 10 mathematics exercise for one-variable linear equations. It must explain a solution, check learner reasoning, and identify supporting knowledge sources without inventing citations.

## 2. Current baseline — verified source status

The current PR #71 branch contains:
- Authored, deterministic lessons (including algebra, Newton's second law and density).
- A restricted linear-derivation evaluator that checks learner-declared operations on both sides of an equation.
- A deterministic exact-rational solver for the narrow grammar in Section 4, with step explanations and exact substitution verification; it rejects unsupported equations.
- Authenticated published-knowledge search through the existing `cg_encyclopaedia_search_snowflake` RPC.
- A source-only migration for optional, bounded learner progress persistence.
- Owner-scoped RLS and PostgreSQL 17 regression tests.

The current code is **not yet** a general free-form mathematics question solver or live AI tutor. A 100-case synthetic regression benchmark is included in `solver.test.js`; it is not an independent or held-out pedagogical benchmark. The connected Supabase project's published catalogue tables currently report zero rows, so populated live source retrieval has not been demonstrated.

## 3. In-scope user journey

1. Learner opens an approved algebra exercise.
2. Learner enters or selects a supported one-variable linear equation.
3. The application validates the expression against the documented grammar.
4. A deterministic solver produces a candidate solution and explicit transformation steps.
5. The evaluator checks each transformation and verifies the final solution by substitution.
6. The application searches the published, RLS-filtered knowledge projection for supporting sources.
7. Each displayed source carries its published item identity and exact Knowledge Snowflake object/version pointer. Projection hashes must remain labelled as projection hashes, not canonical blob digests.
8. If no valid supporting source is available, the application says so and does not fabricate a citation.
9. Learner may practise, retry, or reveal the worked solution.
10. Any persistence is optional, requires explicit in-session approval and an active, consented learner profile. Local export remains available independently.

## 4. Supported mathematical grammar

The initial solver is limited to equations of the form `a*x + b = c` or `c = a*x + b`, where:

- There is exactly one variable: `x`.
- Exactly one side contains the variable; the other side is a constant.
- Coefficients and constants are integers or finite decimal literals (for example, `3x + 0.5 = 2`); fraction notation in the input is not supported.
- The variable coefficient `a` is non-zero.
- There is exactly one equality sign and one unique solution.
- The implementation uses exact rational arithmetic internally, including for finite decimal inputs and fractional solutions.

Out of scope until separately specified and tested:
- Multiple variables, inequalities, simultaneous equations, powers, roots, logarithms, trigonometry, symbolic parameters, non-linear equations and ambiguous natural-language parsing.
- Unsupported or malformed inputs must fail closed with a clear explanation.

The implementation in `solver.js` uses exact rational arithmetic for parsing, transformations and substitution. Floating-point tolerance must not silently turn an incorrect derivation into a correct one.

## 5. Functional acceptance tests

| ID | Requirement | Pass condition |
|---|---|---|
| SB-MATH-001 | Parse supported equations | Every valid fixture parses; every out-of-grammar fixture is rejected |
| SB-MATH-002 | Solve in-scope equations | Exact expected solution for every locked benchmark case |
| SB-MATH-003 | Verify by substitution | Substituting the candidate solution satisfies both sides exactly |
| SB-MATH-004 | Check learner steps | Every valid transformation is accepted; invalid steps are rejected at the first failing step |
| SB-SRC-001 | Source integrity | Every displayed source has a valid published identity and exact Snowflake object/version pointer |
| SB-SRC-002 | No fabricated sources | Missing, unpublished or malformed provenance never produces a citation |
| SB-PRIV-001 | Data minimisation | Persist only approved lesson ID, explanation level and bounded outcome fields; never persist entered answers or free text |
| SB-PRIV-002 | Explicit approval | No cloud write occurs without explicit in-session approval |
| SB-AUTH-001 | Learner ownership | A learner can read only their own progress; educator/admin and unauthenticated access is denied |
| SB-AUTH-002 | Consent binding | Insert and read policies require the record's consent version to match the profile's current consent version |
| SB-AUTH-003 | Revocation | Role, active-status or consent changes immediately remove access under the policy |
| SB-REG-001 | Reproducibility | Locked tests, browser tests and migration/RLS tests pass on the exact proposed release commit |

## 6. Initial benchmark and quality thresholds

Before claiming objective performance beyond the deterministic code-level test, independently review and freeze a held-out 100-case benchmark with:
- In-scope equations across positive and negative coefficients, integer and finite-decimal literals, positive and negative constants, and integer and fractional solutions.
- Valid multi-step learner derivations.
- Invalid operations, sign errors, division by zero, malformed expressions and unsupported syntax.
- Cases designed to detect false acceptance and false rejection.

Proposed acceptance thresholds:
- **100%** exact solution correctness on the frozen in-scope deterministic benchmark.
- **100%** substitution verification on accepted solutions.
- **100%** rejection of deliberately invalid derivations in the locked negative set.
- **100%** provenance validity for displayed citations; otherwise display no citation.
- **0** critical/high unresolved security defects before any authenticated pilot.
- **100%** denial of the specified unauthorised database access cases.

These are project acceptance targets, not measured results, legal standards or claims about current performance. Report denominators, confidence limits where relevant, all failures and the exact commit tested. Do not generalise a fixed benchmark result to all Year 10 mathematics or all learners.

## 7. Privacy and safeguarding boundary

- Use synthetic accounts and synthetic learning data for development and CI.
- Use adult testers for the initial demonstrator.
- Do not recruit or involve minors until the operating entity, applicable legal obligations, child-safety policies, consent arrangements, staff screening, supervision, incident response, privacy notice, retention/deletion and independent review are complete.
- No mentor/guardian access, behavioural profiling, mastery certification, high-stakes educational decisions, counselling or emergency function is included.
- A learner's explicit save approval is separate from the organisation's legal basis, parental/guardian consent where required, and any applicable child-specific privacy requirements.

## 8. Release gates

| Gate | Required evidence | Current disposition |
|---|---|---|
| G1 — Source and build | Exact branch/commit, deterministic bundle and passing CI | Existing baseline CI passed; latest follow-up CI to be tracked per commit |
| G2 — Mathematical correctness | Synthetic 100-case CI regression present; independently reviewed held-out benchmark still required | Partially implemented; independent review outstanding |
| G3 — Source verification | Populated published source fixture/catalogue and pointer validation | Search code exists; live catalogue population not demonstrated |
| G4 — Database integration | Isolated Supabase environment, migration, Data API exposure and authenticated browser acceptance | Blocked: no isolated development branch |
| G5 — Privacy/security | Data inventory, threat model, retention/deletion tests, independent security review | Outstanding |
| G6 — Child safeguarding | Applicable Victorian/Australian requirements assessed and independent safeguarding review | Outstanding; no child-facing use |
| G7 — Release authority | Written owner approval and deployment plan | Not granted |

## 9. Non-goals and claims prohibited

Do not describe this version as:
- A general AI tutor or autonomous C4PO runtime.
- A mastery assessor or validated measure of student ability.
- A child-safe or legally certified product.
- A production-ready service.
- A live Knowledge Snowflake canonical archive browser.
- A system with verified source coverage when the published catalogue is empty.

## 10. Change control

Preserve existing source and original DingoOS materials. Any new equations, algorithms, assumptions or requirements must be labelled as derived, proposed or established science as appropriate. Changes to the supported grammar, benchmark, data fields, consent model or release criteria require a documented revision and regression tests.
