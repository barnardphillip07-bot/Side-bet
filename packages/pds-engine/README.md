# DingoOS Product Design Studio — contract and deterministic engine POC

**Work item:** PDS contract/engine increment, stacked on canonical architecture PR #87  
**Status:** isolated implementation POC; not production-ready  
**Contract version:** 1.0.0

## Purpose
Versioned contracts and a deterministic, side-effect-free state-transition engine for the fourteen-stage Studio lifecycle.

## Included contracts
- Request and authority/consent events
- Research claim assessment
- Aggregate analytics snapshot
- Reproduction attempt
- Independent verification
- Human approval
- Workflow transition event

All schemas use JSON Schema Draft 2020-12. Top-level contract objects reject undeclared properties; nested maps are constrained where defined. The workflow-event evidence object remains open in this first POC and must receive a stricter versioned schema before durable persistence. These POC contracts do not replace or modify PR #24's Research Resource schema.

## Engine behaviour
- Fixed, append-only stage transitions in canonical order.
- No network, filesystem, database, analytics-provider or deployment integration.
- Analytics is optional; missing consent or property authorisation yields NOT_AVAILABLE and no query.
- Prototype, customer acceptance, pilot and production release require separate explicit human approvals.
- Reproduction evidence is distinct from self-reported results.
- Independent verification requires a distinct authenticated verifier, conflict check, competence evidence and independent replay.
- Youth-facing release is blocked until the registered Children’s Online Privacy Code and legal commencement are verified.
- Release approval records authority only; it does not deploy, publish, contact customers, write to Supabase or alter live data.

## Limits
- Runtime includes a fail-closed validator for the explicit JSON Schema subset used by these eight POC contracts (types, required, const/enum, object properties/additionalProperties, arrays/items, string/numeric bounds, patterns and date/date-time formats). Unsupported schema keywords are rejected. This is not a claim of complete JSON Schema Draft 2020-12 conformance; use a conformant validator in a production host.
- Actor authentication/roles, durable event storage, tenant isolation, consent revocation, privacy retention and verifier qualification require a trusted host.
- This POC does not certify legal compliance, child safety, accessibility, scientific validity or independent verifier competence.
- No connection to PR #24, Knowledge Snowflake, CommonGround, Supabase, GitHub runtime, GA4 or Supermetrics.
- No production migration, customer-data query, external analytics query, release or deployment.

## Run tests
Requires Node.js 22 or later; no third-party packages are required.

    node --test packages/pds-engine/test/engine.test.mjs

## Design decision
This is a pure policy/state-machine core. Host adapters must provide authenticated identity, validated payloads, durable append-only event storage, tenant enforcement, consent revocation and independent approval evidence. Those integrations need their own threat model and acceptance tests.
