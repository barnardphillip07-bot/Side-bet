# DingoOS Product Design & Research Studio — UI shell POC

**Work item:** [DPR-001 / Side-bet Issue #85](https://github.com/barnardphillip07-bot/Side-bet/issues/85)  
**Branch:** `dpr-001/studio-ui-shell-poc`  
**Status:** Prototype only; not production-ready.

## Run locally

Open `index.html` in a modern browser. No build tools, package installation, server, credentials or network calls are required.

## Included

- Responsive workspace shell and navigation.
- Eight-stage product lifecycle view.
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
