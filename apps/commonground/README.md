# DingoOS CommonGround — Education MVP preview

## Run
From repository root, start a static server with: python3 -m http.server 8000
Open /apps/commonground/ in the browser. The existing Study Buddy app is at /apps/study-buddy/.
Preview invitation code: CG-EDU-DEMO.

## Working flows
Enter the preview invitation; browse sample offers and requests; add an offer or request using an alias; view exact-topic matches; record a mutually agreed exchange; add a contributor-submitted learning note; export a structured C4PO design brief; export session evidence after explicit approval.

Matching is deterministic exact-topic matching after case and whitespace normalisation. It does not rank people, infer trust, profile learners or contact participants automatically.

## C4PO boundary
The app exports DINGOOS-COMMONGROUND-C4PO-HANDOFF-001. It is a structured design brief, not a live C4PO invocation or canonical source integration. The app remains usable through transparent deterministic matching.

## Deployment and safeguarding
The demo code is visible in client code and is not security. There is no backend, identity provider, private cohort boundary, messaging service or secure shared storage. Entries exist only in browser memory and disappear on reload. Do not enter real learner names, contact details, school identifiers or sensitive information. A real invited cohort requires server-side invitation enforcement, role-based educator moderation, safeguarding escalation, consent, retention and deletion controls, accessibility review and secure persistence before real learners are invited.

## Tests
Run node --test apps/commonground/app.test.js. These tests verify matching and data contracts only, not security, safeguarding or educational effectiveness.
