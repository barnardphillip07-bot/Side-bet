# DINGOOS-COMMONGROUND-EDU-MVP-001

Revision 0.1 · DERIVED CLIENT-SIDE MVP PREVIEW · NOT PRODUCTION

Deployment decision: Community=education; Priority=knowledge; Participation=invitation.

## Product role
CommonGround is the cooperative knowledge-sharing layer alongside Study Buddy. Study Buddy supports individual learning; CommonGround supports knowledge offers, requests, mutually agreed exchanges and reusable contributor-submitted notes.

## Reused assets
Existing Study Buddy browser application and tested workflow; existing C4PO Intelligent Design Engine draft PR #49 as intended design-review subsystem; existing OIE evaluator for later measured comparisons. No duplicate learner database, evidence ledger, trust score, evaluation engine or memory store is introduced.

## Measurable experiment
Primary hypothesis: topic-based matching increases completed knowledge exchanges per eligible request compared with a chronological noticeboard.
Null: no increase, or improvement below the pre-registered minimum meaningful effect.
Design: invite-only education cohort; randomise eligible requests to topic-match suggestions or chronological-board control. Keep cohort, time window, onboarding and moderator support comparable. If randomisation is infeasible, use a pre-registered stepped-wedge or matched-period design and report confounding.
Primary outcome: completed exchanges / eligible requests.
Secondary outcomes: contributor-submitted notes; later note reuse; repeat exchange rate; participant-reported usefulness; blinded note quality review.
Safety outcome: incidents triaged within agreed safeguarding SLA and unresolved severe incidents. Never optimise for low incident reporting.
Falsification: reject the matching hypothesis if the pre-specified interval fails to exceed the minimum meaningful improvement, results disappear under missing-data sensitivity analysis, or safeguarding burden materially increases.
Sample size and minimum effect must be chosen with the participating educator after baseline variance is known. No sample size or success target is invented.

## C4PO contract
The app exports DINGOOS-COMMONGROUND-C4PO-HANDOFF-001 containing deployment intent, baseline, candidate, constraints, measures and falsification tests. It is not a live C4PO invocation. C4PO remains advisory and cannot enrol learners, contact participants, publish notes, alter original DingoOS records or approve release.

## Release gates
1. Client tests pass.
2. Owner review of scope and participant experience.
3. Authenticated server-side invitation service and role-based access.
4. Educator moderation and safeguarding procedures.
5. Privacy impact review, consent, minimisation, retention and deletion.
6. Accessibility review and learner/educator co-design.
7. Authenticated C4PO adapter and canonical Knowledge Snowflake contract mapping.
8. Independent replay and explicit release approval.

Evidence classification: existing Study Buddy=REPOSITORY-SOURCE; CommonGround=DERIVED-POC; matching=DETERMINISTIC SOFTWARE BEHAVIOUR; educational benefit=HYPOTHESIS/UNTESTED; C4PO=HANDOFF CONTRACT ONLY; production invitation security=NOT IMPLEMENTED.
