#!/usr/bin/env python3
"""Fail-closed native ngspice runner for SW-ZPE-01 revision-specific decks."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

ROOT = Path(__file__).resolve().parent
REVISIONS = {"rev0.7": ROOT / "rev0.7" / "manifest.json",
             "rev1.2": ROOT / "rev1.2" / "manifest.json"}
FIXTURE = ROOT / "fixtures" / "ngspice_rc_smoke.cir"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def parse_measures(log_text: str) -> dict[str, float]:
    found: dict[str, float] = {}
    for line in log_text.splitlines():
        match = re.match(r"\s*([A-Za-z][A-Za-z0-9_]*)\s*=\s*([-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?)", line)
        if match:
            found[match.group(1).lower()] = float(match.group(2))
    return found


def execute(deck: Path, output_dir: Path, raw_name: str, expectations: list[dict],
            revision_id: str, mode: str) -> dict:
    executable = shutil.which("ngspice")
    if not executable:
        raise RuntimeError("ngspice executable not found on PATH; no simulation was run")
    deck = deck.resolve()
    if not deck.is_file():
        raise RuntimeError(f"deck does not exist: {deck}")
    output_dir.mkdir(parents=True, exist_ok=True)
    deck_copy = output_dir / deck.name
    if deck != deck_copy.resolve():
        shutil.copy2(deck, deck_copy)
    log_path = output_dir / "ngspice.log"
    raw_path = output_dir / raw_name
    version = subprocess.run([executable, "--version"], text=True,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False)
    invocation = [executable, "-b", "-o", str(log_path), str(deck_copy)]
    proc = subprocess.run(invocation, cwd=output_dir, text=True,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False)
    log_text = log_path.read_text(errors="replace") if log_path.exists() else proc.stdout
    measures = parse_measures(log_text)
    failures = []
    if proc.returncode != 0:
        failures.append(f"ngspice exited with status {proc.returncode}")
    if not log_path.exists() or not log_text.strip():
        failures.append("simulator log missing or empty")
    if not raw_path.is_file() or raw_path.stat().st_size == 0:
        failures.append(f"simulator raw output missing or empty: {raw_name}")
    checked = {}
    for item in expectations:
        name = item["name"].lower()
        if name not in measures:
            failures.append(f"required .measure result missing: {name}")
            continue
        value = measures[name]
        target = float(item["expected"])
        tolerance = float(item["tolerance"])
        passed = abs(value - target) <= tolerance
        checked[name] = {"actual": value, "expected": target, "tolerance": tolerance,
                         "unit": item.get("unit"), "passed": passed}
        if not passed:
            failures.append(f"{name}={value} outside {target} +/- {tolerance}")
    report = {
        "schema": "SW-ZPE-01-NGSPICE-RUN-REPORT-1",
        "revision_id": revision_id,
        "mode": mode,
        "disposition": "FAIL" if failures else "PASS",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "run_id": uuid4().hex,
        "simulator": "ngspice",
        "simulator_version": (version.stdout or version.stderr).strip(),
        "invocation": ["ngspice", "-b", "-o", log_path.name, deck_copy.name],
        "deck": deck_copy.name,
        "deck_sha256": sha256(deck_copy),
        "log": log_path.name if log_path.exists() else None,
        "log_sha256": sha256(log_path) if log_path.exists() else None,
        "raw_output": raw_name if raw_path.exists() else None,
        "raw_sha256": sha256(raw_path) if raw_path.exists() else None,
        "measurements": checked,
        "failures": failures,
    }
    (output_dir / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--self-test", action="store_true",
                       help="run the isolated harness fixture, not the SW-ZPE-01 DUT")
    group.add_argument("--revision", choices=sorted(REVISIONS),
                       help="run an approved revision-specific DUT deck")
    args = parser.parse_args()

    if args.self_test:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        out = ROOT / "artifacts" / "HARNESS-SELF-TEST" / f"{stamp}_{uuid4().hex[:8]}"
        try:
            report = execute(FIXTURE, out, "output.raw",
                             [{"name": "vout_final", "expected": 1.0,
                               "tolerance": 0.005, "unit": "V"}],
                             "HARNESS-SELF-TEST-NOT-DUT", "FIXTURE_ONLY")
        except Exception as exc:
            print(f"BLOCKED: {exc}", file=sys.stderr)
            return 2
        print(json.dumps(report, indent=2))
        return 0 if report["disposition"] == "PASS" else 1

    manifest_path = REVISIONS[args.revision]
    manifest = json.loads(manifest_path.read_text())
    if manifest.get("record_status") != "READY_FOR_DUT_RUN":
        print(f"BLOCKED: {manifest['revision_id']} status is "
              f"{manifest.get('record_status')}; approved deck and limits are required.",
              file=sys.stderr)
        return 2
    deck_rel = manifest.get("dut_deck")
    if not deck_rel or not manifest.get("dut_deck_sha256"):
        print("BLOCKED: manifest must pin the approved DUT deck path and SHA-256", file=sys.stderr)
        return 2
    deck = (ROOT / deck_rel).resolve()
    if not deck.is_relative_to(ROOT.resolve()) or not deck.is_file():
        print("BLOCKED: DUT deck missing or outside revision directory", file=sys.stderr)
        return 2
    if sha256(deck) != manifest["dut_deck_sha256"]:
        print("BLOCKED: DUT deck SHA-256 does not match approved manifest", file=sys.stderr)
        return 2
    if not manifest.get("source_record") or not manifest.get("source_record_sha256") or not manifest.get("approval"):
        print("BLOCKED: source record, source hash and approval must be recorded", file=sys.stderr)
        return 2
    if not manifest.get("measurements"):
        print("BLOCKED: no revision-specific acceptance measurements defined", file=sys.stderr)
        return 2
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out = ROOT / "artifacts" / args.revision / f"{stamp}_{uuid4().hex[:8]}"
    report = execute(deck, out, manifest["raw_output"], manifest["measurements"],
                     manifest["revision_id"], "DUT_QUALIFICATION")
    print(json.dumps(report, indent=2))
    return 0 if report["disposition"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
