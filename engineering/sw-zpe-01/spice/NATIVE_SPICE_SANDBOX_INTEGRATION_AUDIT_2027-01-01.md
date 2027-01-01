# SW-ZPE-01 Native SPICE Harness Integration Audit — 2027-01-01

**Status:** REVIEW FINDINGS — NOT DUT QUALIFICATION  
**Scope:** Read-only inspection of PR #78 head `85c78deee921779d2b70be022e1d70548b536b1f`, runner `engineering/sw-zpe-01/spice/run_ngspice.py`, revision manifests and the PR workflow run associated with that exact head.

## 1. Verified repository state

- PR #78 is OPEN, DRAFT, unmerged; head branch `sw-zpe-01/native-spice-qualification-001-mainline`.
- Exact head: `85c78deee921779d2b70be022e1d70548b536b1f`.
- Actions run #10 for this head: completed / success.
- Workflow invokes the isolated RC smoke fixture. The PR README and workflow explicitly state this fixture is not the SW-ZPE-01 DUT.
- Rev0.7 manifest blob SHA: `23114c8d7b7851491b9cf4cbe63fd7ac1a788a1b`.
- Rev1.2 manifest blob SHA: `836a4682e860f122f9817311c2c5d91645749c75`.
- Both manifests remain `BLOCKED_MISSING_APPROVED_DUT_DECK_AND_LIMITS`, with null source record, approval, deck and empty measurements.

## 2. Runner inspection findings

The current runner is a useful fail-closed baseline for missing DUT inputs, but it is not yet the required ZPE-05 sandbox integration.

### F1 — Direct host subprocess execution

`execute()` calls `subprocess.run()` directly for both `ngspice --version` and the simulator batch invocation. This conflicts with the project requirement that version detection and execution both pass through the approved ZPE-05 `run_sandboxed_command` boundary.

**Disposition:** BLOCKER. Do not claim sandbox isolation or promote the harness to integrated status.

### F2 — Simulator version probe is not validated

The version subprocess return code is not checked, and an empty version response is not rejected. A later successful simulation could therefore carry missing or failed version evidence.

**Required correction:** sandbox result must include a successful version probe, non-empty normalized version identity, executable identity/hash, and runtime-manifest identity; any missing field fails closed.

### F3 — Input dependency closure is not enforced

The runner copies and hashes only the top-level deck. It does not demonstrate that referenced model files, subcircuits, libraries, include files or other dependencies are captured in an immutable dependency-closed snapshot.

**Required correction:** resolve every referenced input, reject undeclared or out-of-root dependencies, hash each file, and bind the complete ordered input manifest to the execution attestation.

### F4 — Output attestation is local, not sandbox-bound

The runner hashes the retained RAW file but has no sandbox-side output digest to compare against. It therefore cannot establish byte-for-byte equality between sandbox-produced output and retained evidence.

**Required correction:** obtain sandbox attestation and output digest from the approved adapter, copy outputs through the defined trusted boundary, and require exact digest equality before PASS.

### F5 — Process success is not sufficient numerical qualification

The runner checks required measurements against manifest expectations, but the manifests currently contain no accepted measurements. It must also validate finite values, units, duplicate/malformed measurement output, simulator warnings/errors, and any approved energy-residual calculations when those are part of the authenticated acceptance protocol.

**Disposition:** DUT execution remains blocked until revision-specific approved measurement definitions exist.

## 3. Immediate safe implementation sequence

1. Recover the exact ZPE-05 Rev1.1 sandbox source and its callable API from the repository's authenticated lineage.
2. Verify its source hash, parent revision and tests; do not invent an adapter signature.
3. Add an integration derivative on a separate branch, preserving PR #78 unchanged.
4. Route version detection and simulation through the recovered sandbox API.
5. Add tests for adapter invocation, runtime identity, dependency closure, network/namespace evidence, timeout, nonzero exit, missing RAW, digest mismatch and fail-closed behaviour.
6. Keep Rev0.7 and Rev1.2 manifests separate and blocked until their own authenticated source bundles and approved acceptance tables are recovered.
7. Run the isolated fixture only as harness regression; never label it DUT qualification.

## 4. Hardware and scientific boundary

No approved VRECT envelope, L1 operating envelope, Q1/S_VL part numbers, D_RET model, thermal limits or fabrication approval is supplied by this audit. Component selection and fabrication remain HOLD.

Inductor recovery is internal energy transfer. No net-positive external energy or zero-point-energy extraction result is established.

## 5. Acceptance for this audit

This document records source-level findings only. It does not claim that any simulator was executed in this run, that the sandbox integration was implemented, or that either DUT revision passed.
