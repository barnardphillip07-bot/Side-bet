# SW-ZPE-01 ZPE-05 Rev1.0 Recovery and PR #78 Integration Map — 2027-01-01

**Status:** exact software source recovered and byte-verified; integration implementation still pending  
**Parent:** ZPE-05 Rev1.0 candidate; PR #78 harness lineage retained  
**No DUT qualification or hardware release is claimed.**

## 1. Recovery result

The Library's exact folder `/DingoOS-Mathematics/SW-ZPE-01/VERIFICATION/BATCH_RUNNER_TESTS/Rev1.0/` was listed and its source files and candidate ZIP materialized.

Candidate archive:
- `SWZPE01_ZPE05_batch_test_bundle_Rev1.0_candidate.zip`
- Size: 8,046,497 bytes
- Materialized SHA-256: `b16fafc52fec7ea671655b10329c153ab88535da187be95cb729f36d496ac644`
- ZIP CRC/integrity test: PASS
- Main `SHA256SUMS.txt`: 196 entries, 196 verified, 0 mismatches, 0 missing.

Exact source digests independently recomputed from the materialized files:
- `run_zpe05_batch.py`: `51152dbda8f047fdd028eee03e5b7da4e9a37672ffb0337444cf620cdfecf88d`
- `spice_os_sandbox.py`: `846e7ec5489845a49de9509091368340b24dd68bc35a7fe9bbb08609b227c580`
- `evidence_guard.py`: `9d8d5fa98abac256d9acf2bf86316f7f4a80af11930008802ef6ca3f4f3146af`

These match the Rev1.0 package's main checksum manifest. The package's recorded software test results remain historical package evidence (51/51 discovery, 217/217 compatibility, 233/233 Rev0.8 parent, 12/12 Rev0.9 parent and 48/48 static audit); they were not re-executed in this run.

## 2. Exact sandbox API recovered

The recovered `spice_os_sandbox.py` defines:

```python
run_sandboxed_command(
    argv,
    snapshot_root,
    runtime_root,
    host_output_dir,
    *,
    timeout_s=300.0,
    netlist_rel=None,
    cwd_in_sandbox=None,
    snapshot_descriptor_sha256=None,
    runtime_paths=(),
    max_output_bytes=...,
    max_file_bytes=...,
    max_output_files=...,
    tmpfs_bytes=...,
    input_tmpfs_bytes=...,
    cpu_seconds=...,
    address_space_bytes=...,
    open_files=...,
    processes=...,
    ready_marker=False,
)
```

The actual Rev1.0 `run_zpe05_batch.py` imports this function and calls it separately for the version probe and simulator execution. It also imports the dependency-closure builder, immutable input snapshot builder and schema-5 evidence guard. It checks that the version-probe executable is the same resolved binary as the simulator executable, and binds the sandbox attestation/runtime manifest and retained RAW evidence.

This resolves the earlier *source/API not recovered* blocker. It does not mean the PR #78 implementation has been integrated.

## 3. Integration mapping

The PR #78 direct runner is not to be extended with a hand-written approximation of the sandbox. The reviewed derivative must reuse the recovered Rev1.0 modules and preserve their exact lineage:

1. Copy the required Rev1.0 source modules and their dependency files byte-for-byte into a clearly namespaced integration candidate; record each source SHA-256 and parent archive identity.
2. Preserve PR #78's independent Rev0.7 and Rev1.2 manifests and blocked states.
3. Replace the PR runner's direct host subprocess path with the Rev1.0 batch-runner invocation path; do not add a fallback.
4. Supply a dedicated harness-only matrix using the existing RC fixture, clearly marked NOT_DUT. Use it solely to exercise the sandboxed invocation and evidence contract.
5. Add integration tests that assert both version probe and simulation route through the recovered sandbox API, same executable/runtime closure, schema-5 binding, dependency snapshot immutability and sandbox-output/retained-RAW digest equality.
6. Execute tests only in a host meeting the Rev1.0 namespace requirements. The historical candidate used host root and Linux user/mount/PID/network/IPC/UTS namespaces; rootless operation was not qualified.
7. Keep native simulator, RAW parser, DUT and physical hardware qualification as separate gates.

## 4. Important remaining boundaries

- PR #78's existing direct runner remains unintegrated; its successful GitHub Actions run #10 is the RC fixture only.
- The Rev1.0 candidate's software tests use deterministic shell fixtures; those are not native SPICE RAW output.
- The package record says ngspice, LTspice and Spicelib were unavailable in its test environment; native simulator and RAW-parser qualification remain open.
- The ZPE-05 host trust boundary remains: host kernel/administrator trusted; rootless namespace execution unqualified; Landlock unavailable; seccomp and cgroups not configured.
- Rev0.7 and Rev1.2 approved DUT bundles/limits remain missing from the inspected PR branch. No manifest may be promoted or populated from analytical candidate values.
- Physical operating envelope, selected components, PCB and fabrication remain independently gated.

## 5. Disposition

**ZPE-05 Rev1.0 exact source recovery: GREEN for the three checked source files and main package checksum manifest (196/196).**

**PR #78 sandbox integration: OPEN.** The next implementation can now be based on the exact recovered API and source rather than an invented interface.

**DUT native simulation: NOT_RUN. Physical prototype: NOT BUILT. Fabrication: HOLD.**
