# DINGOOS-TELEMETRY-001 — OpenTelemetry execution tracing and evidence correlation

**Revision:** 0.1.0  
**Status:** IMPLEMENTED IN FEATURE BRANCH / CI VERIFIED ON EXACT CODE HEAD / INDEPENDENT REVIEW PENDING  
**Parent:** [#93 DingoOS Platform Capability Integration](https://github.com/barnardphillip07-bot/Side-bet/issues/93)  
**Depends on:** [PR #94 FMI 3.0.2 toolchain adapter](https://github.com/barnardphillip07-bot/Side-bet/pull/94)  
**Contract extended:** EIS-002 `verification-gate.schema.json`.

## 1. Purpose

Add vendor-neutral distributed tracing to DingoOS tool adapters and link EIS verification records to the execution trace that produced them.

OpenTelemetry is used as an instrumentation API and context-propagation standard. The host application owns the `TracerProvider`, sampling policy, exporter, collector endpoint, authentication and retention. DingoOS adapters do not silently configure global providers or send telemetry to a vendor.

## 2. Implemented capabilities

- Internal operation spans for FMI package inspection and EIS gate construction.
- W3C Trace Context propagation using `traceparent` and `tracestate`.
- Optional `execution_context` in the existing EIS verification-gate contract:
  - 32-hex trace ID;
  - 16-hex span ID;
  - trace flags;
  - optional bounded correlation ID.
- Gate builders attach the current valid trace context; they do not invent identifiers when no active span exists.
- Context overwrite is rejected rather than silently replacing an earlier trace.
- Exception events and ERROR span status on failed operations.
- Attribute allowlist and value-length limits to prevent accidental recording of prompts, secrets, file paths, raw measurements or model payloads.
- Optional dependency set in `requirements-telemetry.txt`; development CI installs it through `requirements-dev.txt`.

## 3. Data minimisation and security

Only these span attributes are accepted:
- `dingoos.project.id`
- `dingoos.run.id`
- `dingoos.tool.id`
- `dingoos.tool.version`
- `dingoos.model.id`
- `dingoos.evidence.gate_id`
- `dingoos.operation`
- `dingoos.result.status`

Unknown keys and long string values are dropped. Do not add prompt text, user content, credentials, local paths, source contents, raw instrument readings or personal data to span attributes or baggage. W3C trace context only is propagated; baggage is not enabled by this adapter.

Trace IDs are correlation metadata, not proof of integrity, identity or correctness. A trace does not replace the EIS gate, Knowledge Snowflake provenance, cryptographic object hashes or independent review.

## 4. Operational boundary

- The adapter uses the global OpenTelemetry API provider only when the host has configured one.
- No OTLP exporter, endpoint, API key, network connection, collector or retention policy is configured by this package.
- The no-op API provider remains safe when telemetry is not configured.
- The test suite uses an in-memory exporter; it does not transmit telemetry externally.
- Production deployment requires a separately approved host configuration, sampling policy, access controls, redaction review, retention policy and operational SLOs.

## 5. Verification

Tests cover:
- allowlisted attributes and redaction;
- W3C context injection/extraction;
- EIS gate trace linkage and schema validation;
- no fabricated trace IDs without an active span;
- no silent overwrite of execution context;
- invalid carrier rejection;
- exception-to-error-span behaviour.

The EIS verification-gate record remains the authoritative evidence decision. The trace is a navigational link to execution telemetry, not a second evidence ledger.

## 6. References

- OpenTelemetry Python documentation: https://opentelemetry.io/docs/languages/python/
- OpenTelemetry Python releases: https://github.com/open-telemetry/opentelemetry-python/releases
- W3C Trace Context: https://www.w3.org/TR/trace-context/
