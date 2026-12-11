# DINGOOS-NGSPICE-EIS-BRIDGE-001 — Native ngspice report to EIS-002

**Revision:** 0.1.0  
**Status:** IMPLEMENTED IN FEATURE BRANCH / CI VERIFIED ON EXACT HEAD / INDEPENDENT REVIEW PENDING  
**Parent:** [#93 DingoOS Platform Capability Integration](https://github.com/barnardphillip07-bot/Side-bet/issues/93)  
**Source harness:** [PR #78 native ngspice harness](https://github.com/barnardphillip07-bot/Side-bet/pull/78)  
**Depends on:** [PR #96 OpenTelemetry toolchain tracing](https://github.com/barnardphillip07-bot/Side-bet/pull/96) and the EIS-002 verification-gate contract.

## 1. Objective

Connect the existing native ngspice harness to the existing DingoOS EIS-002 evidence-gate format without replacing or duplicating the simulator, its run script or its SW-ZPE-01 manifest.

The adapter is read-only: it consumes a native run report and evidence bytes, validates them, and emits an EIS-002 gate record. It does not execute ngspice.

## 2. Existing source evidence used

The test fixture is copied byte-for-byte from the actual harness artifact:

- Source workflow run: [47975210071](https://github.com/barnardphillip07-bot/Side-bet/actions/runs/47975210071)
- Artifact ID: `16130570008`
- Source branch commit: `85c78deee921779d2b70be022e1d70548b536b1f`
- Mode: `FIXTURE_ONLY`
- Revision: `HARNESS-SELF-TEST-NOT-DUT`
- Simulator: ngspice 45.2
- Original report SHA-256: `97a5fea53dc83d87097a17bea501950e9742b59dfbba4c33e760c9c077d7efdb`

The report, deck and log are committed under `tests/fixtures/ngspice/harness-self-test/`; the binary raw output remains in the source workflow artifact and is not duplicated.

## 3. Implemented adapter

- Report schema: `schemas/dingoos/ngspice-run-report.schema.json`.
- Adapter: `src/dingoos_toolchain/ngspice.py`.
- Tests: `tests/dingoos_toolchain/test_ngspice_bridge.py`.
- Public API: `to_ngspice_verification_gate(report_bytes, evidence_files=...)`.

The adapter:
1. validates the strict native report schema and timestamp;
2. accepts only the fixture-only mode in this pilot;
3. parses the ngspice version;
4. rejects path traversal and missing evidence files;
5. independently re-hashes deck and log bytes;
6. re-computes every declared measurement pass/fail from actual, expected and tolerance values;
7. checks the report disposition against failures and recomputed limits;
8. records the report digest, deck digest, log digest and upstream raw-output digest in the existing EIS gate;
9. links the gate to the current OpenTelemetry trace when one exists.

If raw bytes are supplied, the adapter re-hashes them too. In this fixture test, raw bytes remain in the source artifact, so the bridge records the report's raw digest and states explicitly that it was not rechecked in the committed fixture.

## 4. Strict scope boundary

This is a **harness smoke-test gate**, not a DUT gate.

It does not:
- qualify the SW-ZPE-01 hardware or DUT deck;
- establish physical validation or correlation with measured hardware;
- establish performance, energy gain, energy-source or ZPE claims;
- replace the existing SW-ZPE-01 source record, manifest or approval gates;
- replace EIS model credibility, VVUQ or independent review.

The current SW-ZPE-01 manifest remains `BLOCKED`. Any `DUT_QUALIFICATION` report is rejected by this pilot. A future DUT bridge requires a `READY` manifest, authenticated source record, explicit user/engineering approval, exact deck hash, approved measurement limits and complete raw/log/report evidence.

## 5. EIS and telemetry integration

The emitted gate uses the existing EIS schema and attaches OpenTelemetry execution context if the host has an active trace. The EIS gate and Knowledge Snowflake remain the authoritative evidence/provenance path. Trace identifiers are correlation metadata only.

## 6. References

- Existing native harness: [PR #78](https://github.com/barnardphillip07-bot/Side-bet/pull/78)
- Source CI run: [47975210071](https://github.com/barnardphillip07-bot/Side-bet/actions/runs/47975210071)
- NASA-STD-7009B / model credibility method: see `DINGOOS-MODEL-CREDIBILITY-001`.
- OpenTelemetry: https://opentelemetry.io/docs/
