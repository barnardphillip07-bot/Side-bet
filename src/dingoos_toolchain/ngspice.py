"""Read-only bridge from the existing native ngspice harness report to EIS-002.

This adapter does not execute ngspice. The first pilot accepts FIXTURE_ONLY
harness evidence and deliberately blocks DUT_QUALIFICATION until an approved
manifest/source-record path is integrated.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import Path
from collections.abc import Mapping
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker
from jsonschema.exceptions import SchemaError

from .telemetry import attach_execution_context, start_operation


class NGSpiceBridgeError(ValueError):
    """Invalid or insufficient ngspice evidence for EIS gate creation."""


def _default_schema_path() -> Path:
    repository_root = Path(__file__).resolve().parents[2]
    return repository_root / "schemas" / "dingoos" / "ngspice-run-report.schema.json"


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _safe_filename(value: str, field: str) -> str:
    if not value or Path(value).name != value or "/" in value or "\\" in value or value in {".", ".."}:
        raise NGSpiceBridgeError(f"{field} must be a simple filename without path components")
    return value


def to_ngspice_verification_gate(
    report_bytes: bytes,
    *,
    evidence_files: Mapping[str, bytes],
    schema_path: str | Path | None = None,
) -> dict[str, Any]:
    """Validate an ngspice fixture report and map it to the existing EIS gate contract.

    Required evidence_files are the deck and log bytes named by the report.
    The raw output is optional in this pilot; if supplied, its digest is rechecked.
    """
    if not isinstance(report_bytes, bytes) or not report_bytes:
        raise NGSpiceBridgeError("report_bytes must be non-empty bytes")
    if not isinstance(evidence_files, Mapping):
        raise NGSpiceBridgeError("evidence_files must be a filename-to-bytes mapping")

    schema_file = Path(schema_path) if schema_path is not None else _default_schema_path()
    try:
        schema = json.loads(schema_file.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        report = json.loads(report_bytes.decode("utf-8"))
        errors = sorted(
            Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(report),
            key=lambda error: (list(map(str, error.absolute_path)), error.message),
        )
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError, SchemaError) as exc:
        raise NGSpiceBridgeError(f"cannot parse or load ngspice report/schema: {exc}") from exc
    if errors:
        detail = "; ".join(
            f"{'/'.join(map(str, error.absolute_path)) or '$'}: {error.message}"
            for error in errors
        )
        raise NGSpiceBridgeError(f"ngspice report schema validation failed: {detail}")

    if report["mode"] != "FIXTURE_ONLY" or report["revision_id"] != "HARNESS-SELF-TEST-NOT-DUT":
        raise NGSpiceBridgeError(
            "DUT_QUALIFICATION is blocked in this pilot; requires a READY manifest, "
            "authenticated source record, approved deck and authorised measurement limits"
        )

    version_match = re.search(r"ngspice-([0-9]+(?:\.[0-9]+)+)", report["simulator_version"])
    if not version_match:
        raise NGSpiceBridgeError("simulator_version does not contain a parseable ngspice version")
    simulator_version = version_match.group(1)

    deck_name = _safe_filename(report["deck"], "deck")
    log_name = _safe_filename(report["log"], "log")
    raw_name = _safe_filename(report["raw_output"], "raw_output")
    for name, digest_field in ((deck_name, "deck_sha256"), (log_name, "log_sha256")):
        payload = evidence_files.get(name)
        if not isinstance(payload, bytes):
            raise NGSpiceBridgeError(f"required evidence file is missing or not bytes: {name}")
        actual_hash = _sha256(payload)
        if actual_hash != report[digest_field]:
            raise NGSpiceBridgeError(f"SHA-256 mismatch for {name}")

    raw_payload = evidence_files.get(raw_name)
    if raw_name in evidence_files and not isinstance(raw_payload, bytes):
        raise NGSpiceBridgeError(f"raw evidence file is present but is not bytes: {raw_name}")
    raw_reverified = isinstance(raw_payload, bytes)
    if raw_reverified and _sha256(raw_payload) != report["raw_sha256"]:
        raise NGSpiceBridgeError(f"SHA-256 mismatch for {raw_name}")

    measurement_failures = []
    for name, measurement in report["measurements"].items():
        actual = float(measurement["actual"])
        expected = float(measurement["expected"])
        tolerance = float(measurement["tolerance"])
        if not all(math.isfinite(value) for value in (actual, expected, tolerance)) or tolerance < 0:
            raise NGSpiceBridgeError(f"measurement {name} contains non-finite values or negative tolerance")
        recomputed_pass = abs(actual - expected) <= tolerance
        if measurement["passed"] is not recomputed_pass:
            raise NGSpiceBridgeError(f"measurement {name} passed flag conflicts with its declared tolerance")
        if not recomputed_pass:
            measurement_failures.append(name)

    has_failures = bool(report["failures"]) or bool(measurement_failures)
    computed_disposition = "FAIL" if has_failures else "PASS"
    if report["disposition"] != computed_disposition:
        raise NGSpiceBridgeError("report disposition conflicts with failures or recomputed measurement limits")

    report_hash = _sha256(report_bytes)
    limitations = [
        "FIXTURE_ONLY harness smoke run; no SW-ZPE-01 DUT deck or DUT qualification occurred.",
        "This gate does not provide physical validation, hardware performance evidence, energy-source evidence or ZPE evidence.",
        "The bridge validates report structure, measurement tolerance and deck/log bytes; it does not execute ngspice.",
        "The raw-output digest is taken from the upstream run report and is not rechecked unless raw bytes are supplied.",
        "This automated gate does not replace model credibility assessment or independent engineering review.",
    ]
    if raw_reverified:
        limitations[3] = "The bridge independently rechecked deck, log and raw-output SHA-256 digests."
    else:
        limitations.append(f"Raw output {raw_name} remains in the source CI artifact and was not included in this bridge fixture.")

    with start_operation(
        "dingoos.eis.ngspice_report_bridge",
        attributes={
            "dingoos.tool.id": "ngspice-eis-report-bridge",
            "dingoos.tool.version": "0.1.0",
            "dingoos.evidence.gate_id": "SW-ZPE-01-NGSPICE-HARNESS-SELF-TEST",
            "dingoos.result.status": computed_disposition,
        },
    ):
        return attach_execution_context({
            "gate_id": "SW-ZPE-01-NGSPICE-HARNESS-SELF-TEST",
            "subject_id": report["run_id"],
            "domain": "engineering",
            "method": "Native ngspice fixture report import; strict schema validation; deck/log SHA-256 recheck; measurement tolerance recomputation",
            "toolchain": {"name": "ngspice", "version": simulator_version},
            "input_hashes": [report_hash, report["deck_sha256"]],
            "output_hashes": [report["log_sha256"], report["raw_sha256"]],
            "result": computed_disposition,
            "limitations": limitations,
            "reviewer_type": "automated",
            "reviewer_id": "dingoos-ngspice-eis-bridge/0.1.0",
        })
