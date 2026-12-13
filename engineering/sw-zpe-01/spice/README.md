# SW-ZPE-01 Native SPICE Qualification Harness

**Status:** harness implementation; DUT qualification blocked pending approved revision-specific decks and limits.

## Authority and board links

- Programme authority: [ZPE programme board #5](https://github.com/barnardphillip07-bot/Side-bet/issues/5).
- Source-recovery execution item: [#79 SW-ZPE-01-SPICE-SOURCE-RECOVERY-001](https://github.com/barnardphillip07-bot/Side-bet/issues/79).
- Harness implementation/review: [draft PR #78](https://github.com/barnardphillip07-bot/Side-bet/pull/78).
- Portfolio coordination: [#41](https://github.com/barnardphillip07-bot/Side-bet/issues/41). Native GitHub Projects configuration remains separately gated by [#22](https://github.com/barnardphillip07-bot/Side-bet/issues/22); issue links do not imply that Projects views or fields have been configured.

## Revision separation

- `rev0.7/manifest.json` is the T2.4 analytical/switching-audit track.
- `rev1.2/manifest.json` is the independent simulator-qualification track.
- They have separate identifiers, provenance fields, deck paths, measurement acceptance limits and output folders. A result from one revision is never copied into the other.

## What this harness does

`run_ngspice.py` invokes the installed **native ngspice executable** in batch mode, captures the simulator version and full log, requires a simulator-generated raw file, hashes the input deck and output artifacts, parses named `.measure` results and compares them with revision-specific limits. It writes a JSON run report.

The included RC deck is a **harness self-test fixture only**. It proves the invocation, native output, raw-file capture and measurement parser work. It is not the SW-ZPE-01 circuit, not a surrogate DUT and not evidence for either project revision.

## Run the harness self-test

```sh
python3 engineering/sw-zpe-01/spice/run_ngspice.py --self-test
```

Requires ngspice on PATH. The GitHub Actions workflow installs ngspice and executes this test against the real simulator.

## Run a revision DUT deck

Do not enable a revision until its independent source-recovery work package [#79](https://github.com/barnardphillip07-bot/Side-bet/issues/79) is complete. For each revision, recover and authenticate:
- exact original deck, referenced models/subcircuits and dependency files;
- governing source record, revision identity, approval authority and approval record;
- SHA-256 for every source input;
- required named measurements, units, operating conditions, expected values and tolerances;
- required raw output filename and measurement protocol.

Then place the approved deck in that revision's directory and update only that revision's manifest. Do not infer topology from analytical resonance values or transfer limits between revisions.

```sh
python3 engineering/sw-zpe-01/spice/run_ngspice.py --revision rev0.7
python3 engineering/sw-zpe-01/spice/run_ngspice.py --revision rev1.2
```

The runner refuses DUT qualification while a manifest is marked blocked, lacks a deck, has no approved acceptance measurements, or the deck hash does not match. It never silently substitutes the fixture.

## Evidence and interpretation

Each run is stored under `artifacts/<revision>/<UTC timestamp>_<run-id>/` with:
- exact input deck copy and SHA-256;
- ngspice version and invocation;
- complete simulator log;
- simulator-generated raw data;
- parsed measurements;
- JSON run report and PASS/FAIL disposition.

A blocked manifest exits before simulation; it is NOT_RUN, not PASS or FAIL. A PASS means only that the declared circuit deck ran in ngspice and its declared numerical acceptance checks passed. It does **not** establish physical hardware performance, model-to-hardware correlation, energy gain, or zero-point-energy extraction.

## Current blockers (intentional)

The repository baseline inspected for this harness did not contain authenticated Rev 0.7 or Rev 1.2 native DUT decks, switching topology source files, approval records or revision-specific acceptance-limit manifests. Known project-context values (including analytical/FEM resonance figures and synthetic regression counts) are not substitutes for those sources or acceptance criteria. Recover the independent source bundles through [#79](https://github.com/barnardphillip07-bot/Side-bet/issues/79) before enabling either run.
