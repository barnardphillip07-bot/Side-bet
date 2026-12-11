# DINGOOS-FMI3-ADAPTER-001 — Read-only FMI package and evidence adapter

**Revision:** 0.1.0  
**Status:** IMPLEMENTED IN FEATURE BRANCH / CI AND INDEPENDENT REVIEW PENDING  
**Parent:** [#93 Platform Capability Integration](https://github.com/barnardphillip07-bot/Side-bet/issues/93)  
**Architecture parent:** [#91 Integrated Engineering Intelligence](https://github.com/barnardphillip07-bot/Side-bet/issues/91)  
**Baseline branch:** `dingoos/eis-002-verification-mastery-dag-001` at `f3b401be47a61c44ea871d992fcfb15fbfc4c61d`.

## 1. Purpose

Add the first concrete, replaceable engineering-tool adapter to DingoOS. The adapter performs read-only inspection of FMI 3.0, 3.0.1 and 3.0.2 FMU packages, validates `modelDescription.xml` against the official Modelica Association FMI 3.0.2 XSD bundle, hashes every package member, and maps the bounded result into the existing EIS-002 verification-gate envelope.

This is a format/interoperability and evidence-provenance pilot. It is not an FMI simulation runtime, solver, model validator or physical validation service.

## 2. Existing DingoOS integration reused

- EIS-002 `schemas/dingoos/verification-gate.schema.json` remains the verification record contract.
- EIS-002 toolchain, input/output hash, result and limitations fields are reused; no parallel verification schema or ledger is introduced.
- C5PO/SEARM and human authority remain responsible for independent challenge and acceptance.
- Knowledge Snowflake remains the canonical store for any accepted manifest/evidence object; this adapter does not create a database, ledger or memory store.
- Existing WLC-001 remains the first candidate model reference; no source model is altered by this package inspector.

## 3. Inspection behaviour

The adapter:
1. Requires an existing `.fmu` file and checks ZIP readability.
2. Rejects encrypted entries, unsupported compression, symbolic links, unsafe paths, duplicate normalised paths, excessive entry counts, configured uncompressed-size excess and suspicious compression ratios.
3. Requires one root `modelDescription.xml` and at least one implementation file beneath `binaries/` or `sources/`.
4. Streams every file, thereby checking ZIP CRCs and recording per-member SHA-256, byte size and normalised path.
5. Records the whole-package SHA-256.
6. Checks FMI version, model name, instantiation token and supported interface identifiers.
7. Validates the XML against the vendored official FMI 3.0.2 XSD bundle using pinned `xmlschema==4.3.2`. The integration test also uses pinned `FMPy==0.3.32` to validate and execute the Modelica Association's checksum-pinned FMI 3.0 BouncingBall reference FMU.
8. Hashes the complete local XSD bundle and records that digest with the inspection.
9. Runs FMPy's additional variable-name/model-structure checks and a bounded Co-Simulation of the checksum-pinned public BouncingBall reference FMU in ephemeral CI. This validates tool interoperability, not the DingoOS physical model.\n10. Produces an EIS verification-gate record with package and schema hashes as inputs, a deterministic inspection-record output hash, automated reviewer identity and explicit limitations.

No FMU content is extracted to disk or executed. No network access is required at inspection time; the XSD bundle is vendored and versioned in this repository.

## 4. Evidence meaning and limitations

A `PASS` means only: **the archive passed this adapter's bounded package checks and its modelDescription.xml validated against the pinned FMI 3.0.2 XSD bundle.**

It does not mean:
- FMU binaries are safe, trustworthy, ABI-compatible or executable;
- the FMU implements its declared equations correctly;
- the model is numerically verified or calibrated;
- coupled-model results are stable or convergent;
- the model is empirically or physically validated;
- the model is suitable for safety-critical use;
- licence or third-party rights have been approved.

The adapter does not execute binaries, compile source code, call an FMI runtime, run Model Exchange or Co-Simulation, validate solver tolerances, or qualify hardware.

## 5. Security boundaries

- Treat all FMU files and metadata as untrusted input.
- Do not extract or execute archive content.
- Apply configurable archive-entry, uncompressed-size, XML-size and compression-ratio limits.
- Reject traversal, encrypted content, symlinks and unsupported compression.
- Preserve the original FMU bytes; inspection is read-only.
- Use an external, separately approved sandbox for any future FMU execution. A Python subprocess timeout is not a sandbox.
- Do not pass credentials or production data into model packages or their execution environments.

## 6. Acceptance

- Positive FMI 3.0 fixture passes official XSD validation.
- Negative tests reject unsupported FMI version, absent interface, malformed package paths, duplicate paths, missing implementation, invalid identifier and XSD-invalid variables.
- Package and member hashes are reproducible for identical bytes.
- EIS gate mapping retains package and schema hashes plus limitations.
- CI passes on the exact PR head.
- Independent reviewer confirms that the PASS scope is not misrepresented as simulation or physical validation.

## 7. Next adapters

After this pilot passes, use the same EIS gate and tool-adapter pattern to assess:
- FMI importer/runtime adapter and SSP package inspection;
- native ngspice raw/netlist capture, reusing SW-ZPE-01 qualification work;
- Modelica/OpenModelica export and reproducible simulation manifests;
- STEP AP242 / CAD geometry inspection;
- SysML v2 requirements and model interchange.

Each is a separate adapter with a declared support matrix and real format tests. Do not advertise a format as supported until the relevant specification validation and import/export tests pass.

## 8. Upstream references

- FMI 3.0.2 specification and official schemas: https://fmi-standard.org/docs/3.0.2/
- Modelica Association Reference-FMUs v0.0.42 (BSD-2-Clause; SHA-256 pinned in CI): https://github.com/modelica/Reference-FMUs/releases/tag/v0.0.42\n- FMPy FMI 3.0 validation/simulation: https://pypi.org/project/FMPy/0.3.32/\n- FMI 3.0 implementers' guide: https://modelica.github.io/fmi-guides/main/fmi-guide/
- Official schema source tag: https://github.com/modelica/fmi-standard/tree/v3.0.2/schema
- `xmlschema` validator: https://pypi.org/project/xmlschema/4.3.2/

The vendored XSD files retain their upstream copyright and 2-Clause BSD notices. The specification prose is not copied into this document.
