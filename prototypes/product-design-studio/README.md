# DingoOS Product Design & Research Studio — UI shell POC

**Work item:** [DPR-001 / Side-bet Issue #85](https://github.com/barnardphillip07-bot/Side-bet/issues/85)  
**Branch:** `dpr-001/studio-ui-shell-poc`  
**Status:** Prototype only; not production-ready.

## Run locally

Open `index.html` in a modern browser. No build tools, package installation, server, credentials or network calls are required.

## Included

- Responsive workspace shell and navigation.
- Canonical fourteen-stage lifecycle illustration aligned with DINGOOS-PDS-001; no workflow stage is executed or persisted.
- Synthetic Study Buddy English/LOTE request.
- Accessible request form with client-side product-brief preview.
- Seeded evidence cards referencing existing Side-bet assets.
- GA4 connection state explicitly shown as disconnected.
- Clear local-only/no-persistence/no-live-connection notices.

## Deliberate limits

- Form data exists only in the current page session; it is not persisted or transmitted.
- Evidence cards are seeded examples, not a live research retrieval pipeline.
- No GA4 OAuth, property access, analytics query or customer data.
- No authentication, tenant isolation, database, Knowledge Snowflake connection, AI generation or C4PO/C5PO execution.
- The lifecycle is a visual workflow only; it does not advance or approve work.
- No production deployment or Supabase changes.

## Acceptance checks for this shell

1. Open on desktop and mobile widths; content remains readable and does not require horizontal page scrolling.
2. Keyboard users can reach navigation and form controls; visible focus and skip link are present.
3. Screen readers receive page landmarks, form labels, live status and current page indication.
4. Submit valid form values; the local product brief updates without reload.
5. Reload; no user-entered form data is retained.
6. Confirm there are no external requests or analytics beacons in the source.

Automated and human accessibility/browser acceptance has **not yet been executed**. This document defines checks; it is not evidence they passed.

## Research evidence capture POC (incremental)

The Research & Evidence panel captures structured source records in the browser session using the existing PR #24 contract at `docs/dingoos/research-environments/schemas/research-resource.schema.json`. It collects the schema's required fields and supported metadata, validates absolute HTTP(S) URLs, generates a session-scoped resource ID and timestamp, sets every new record to `UNREVIEWED`, and fixes resource-level `reproduction_status` to `NOT_ATTEMPTED`. Reproduction claims are recorded only in the separate attempt-event workflow; this capture form cannot mark a resource as reproduced.

- Records are held in page memory only and disappear on reload.
- The JSON export is displayed locally for manual copying; no network upload or file persistence occurs.
- The prototype does not fetch source pages, verify claims/licences, reproduce results, or promote review status.
- `UNREVIEWED` is a capture state, not an assessment. Technical and independent review remain outside this POC.
- The resource ID sequence is session-scoped and is not a globally unique identifier service.
- Browser, keyboard, screen-reader, responsive and schema-validator tests remain **NOT_RUN** until executed in a real test environment.


## Separate source-review workflow (incremental)

A second step records a review event against a captured resource without modifying the PR #24 Research Resource object.

- Select a source captured in the current page session.
- Record a reviewer identifier and role. These are **self-attested labels only**; there is no authentication or identity assurance.
- Record an assessment outcome, the specific claim/evidence relationship, rationale, and open issues.
- Review events receive session-scoped IDs and timestamps and can be previewed/copied as a separate JSON export.
- The review-event structure is a **proposed local prototype model**, not part of the PR #24 schema and not yet a canonical governed contract.
- Recording an event does not promote the resource's `review_status`; the resource remains `UNREVIEWED`.
- Review events are held in page memory only and disappear on reload. There is no audit-grade persistence, immutable log, reviewer authentication, source-page retrieval, or transmission.
- C5PO independent verification is explicitly **NOT PERFORMED**. A self-attested local review cannot satisfy independent verification or customer release approval.
- Outcomes are reviewer assessments, not automated truth determinations or verified findings.

## Verification status for the review increment

Source files were committed and fetched back from the prototype branch. This confirms the source is present in GitHub, not that it executes correctly. Browser interaction, JavaScript runtime/syntax, keyboard-only, screen-reader, responsive visual, schema-validator, security, and independent-review tests remain **NOT_RUN**. The review-event model has not been approved as a canonical schema.

## Claim-to-evidence assessment (incremental)

The local source-review form now supports multiple structured claim/evidence items per review event. For each item the reviewer records:

- One precise claim being assessed.
- A manual source locator (page, section, table, figure, dataset row, code location or equivalent).
- Evidence type (text passage, table, figure/chart, dataset, code, method or other).
- A short excerpt or data/result description.
- Relationship to the claim: supports, partially supports, contradicts, context only, or not assessed/unclear.

Items can be staged, reviewed in the form, removed before submission, and then included in the separate review-event JSON. The overall review rationale, outcome, open issues, reviewer self-attestation and timestamp remain attached to that event. Claim/evidence entries are copied into the event; the original PR #24 resource remains unchanged and `UNREVIEWED`.

**Evidence boundary:** locators and excerpts are entered manually by the reviewer. The POC does not open or fetch the source, authenticate the quotation, validate data, execute code, reproduce results, infer whether a claim is true, or assess statistical validity. The relationship field records a human-entered assessment, not a verified finding. No automated scoring or C5PO sign-off is represented.

The claim/evidence event structure remains a proposed local prototype format, not an approved canonical schema. It is session-only, non-persistent and not an audit-grade record. Reviewers can stage multiple claim/evidence items, remove an item before submission, and include the resulting list in the review-event export.

## Verification update — claim/evidence increment

- GitHub source fetch-back: completed for all four PR files.
- JavaScript syntax parse: passed using the V8 `Function` constructor against the fetched source text. This is a parse-only check; it does **not** execute the DOM workflow or prove browser runtime correctness.
- Browser interaction, functional end-to-end, keyboard-only, screen-reader, responsive visual, security, and formal schema validation: **NOT_RUN**.
- The proposed review-event and claim-assessment structures remain non-canonical and session-only.

## Reproducibility and independent-verification workflow (incremental)

The prototype adds two separate session-only event types:

- Reproduction attempt, linked to one captured resource and its source-review event. It records the self-attested experimenter, protocol revision, execution environment, exact procedure/command, input and output hashes, expected criterion, observed result, unverified submitter-reported outcome (does not update the PR #24 resource status), raw artifact references, uncertainty, deviations and limitations.
- Independent verifier assessment, linked to the same resource, review and reproduction attempt. It requires a verifier identifier different from the self-attested source reviewer and experimenter, and records verifier role, challenge method, assessment, rationale and unresolved issues.

Identifier comparison is only a local consistency check. It does not authenticate identities, prove organisational independence, detect conflicts of interest or establish reviewer competence. Hashes and artifact references are manually entered and are not computed, fetched or checked. The prototype does not execute code or laboratory procedures, preserve raw artifacts, compare numerical outputs, validate uncertainty budgets or establish reproducibility.

Both event types use separate proposed JSON structures. They do not change the PR #24 Research Resource schema or update the resource reproduction_status or review_status. They do not invoke C5PO, certify scientific truth or approve a product/release. Records remain in browser memory and disappear on reload.

## Verification status — reproducibility / verifier increment

- Exact PR #24 head-branch schema retrieved and its enums and required fields inspected; no schema changes made.
- Existing Studio HTML, CSS and JavaScript fetched from the PR #86 branch before editing.
- Browser execution, DOM interaction, runtime, keyboard/screen-reader, responsive visual, security, event-model validation and independent review remain NOT_RUN.


## Canonical workflow and Youth Protection Layer alignment

The lifecycle strip now illustrates all fourteen canonical stages from DINGOOS-PDS-001: recover, intake/authority, classify risk, research/evidence, optional analytics, requirements, alternatives, governance/safety, prototype, reproducibility, independent verification, customer acceptance, pilot/release and improvement. This is a static map only; it is not an executable state machine and no stage completion or approval is asserted.

The DingoOS role note is corrected: C2PO is the authority/orchestration boundary, C3PO coordinates knowledge synthesis, C4PO is a conditional specialist reasoning role, and C5PO is the independent-verification role. C5PO cannot approve release.

A Youth Protection Layer panel now shows the shared prevent/detect/intervene/support/escalate-and-appeal controls and an Australian legal review gate. The panel is explanatory only; it does not moderate content, verify a service's legal scope or provide human safeguarding operations.

Reproduction records now capture a **submitter-reported outcome** rather than reusing PR #24's resource-level reproduction status enum. The event explicitly says the tool did not execute the experiment and did not verify the result. Manually entered hashes and artifact references remain unvalidated. The independent-verification form remains self-attested and cannot satisfy C5PO.

## Update verification

The HTML, CSS, JavaScript and README have been edited in the existing draft UI branch. These are source changes only. Browser execution, keyboard/screen-reader checks, responsive visual inspection, automated accessibility testing, schema validation, independent replay and security testing are still **NOT_RUN**. The POC remains local-only, session-only and not production-ready.
