#!/usr/bin/env python3
"""Fail-closed DingoOS integrated release-readiness runner.

Execution order: G1 archive/bridge -> TAAP catalog evidence -> DingoOS math
kernels -> C5PO/O6 evidence -> human governance attestation.

This runner does not create canonical Knowledge Snowflake records or publish
Encyclopaedia entries. It emits a content-addressed readiness manifest only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from services.governance.dingoos_mathematics_gate import (
    ambient_coherence, dingo_information_current, probability_weaving,
    thermodynamic_circulation, spice_reciprocal_piezo_balance,
    evidence_manifest,
)

EXPECTED_V011 = "6672810b3874d1822a213ee838954566197808241212078473e79a1645bb4c58"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_openssl_signature(payload: Path, signature: Path, public_key: Path | None,
                              expected_key_sha256: str | None) -> tuple[bool, dict]:
    if public_key is None or expected_key_sha256 is None:
        return False, {"reason": "trusted public key and pinned SHA-256 are required"}
    if not payload.is_file() or not signature.is_file() or not public_key.is_file():
        return False, {"reason": "payload, signature or public key file missing"}
    actual_key_hash = sha256_file(public_key)
    if actual_key_hash != expected_key_sha256:
        return False, {"reason": "public key fingerprint mismatch",
                       "expected": expected_key_sha256, "actual": actual_key_hash}
    try:
        result = subprocess.run(
            ["openssl", "dgst", "-sha256", "-verify", str(public_key),
             "-signature", str(signature), str(payload)],
            text=True, capture_output=True, check=False,
        )
    except OSError as exc:
        return False, {"reason": f"OpenSSL unavailable: {exc}"}
    return result.returncode == 0, {
        "public_key_sha256": actual_key_hash,
        "verification_output": (result.stdout + result.stderr).strip(),
    }


def gate(gate_id: str, status: str, evidence_class: str, detail: str, evidence: dict | None = None) -> dict:
    evidence = evidence or {}
    canonical = json.dumps(evidence, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    return {
        "gate_id": gate_id, "status": status, "evidence_class": evidence_class,
        "detail": detail, "evidence": evidence,
        "evidence_sha256": hashlib.sha256(canonical).hexdigest(),
    }


def attach_gate_chain(results: list[dict]) -> str:
    """Link ordered gate evidence into a deterministic SHA-256 chain."""
    previous = "0" * 64
    for item in results:
        payload = {
            "previous_gate_chain_sha256": previous,
            "gate_id": item["gate_id"],
            "status": item["status"],
            "evidence_class": item["evidence_class"],
            "evidence_sha256": item["evidence_sha256"],
        }
        canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"),
                               ensure_ascii=False).encode("utf-8")
        digest = hashlib.sha256(canonical).hexdigest()
        item["previous_gate_chain_sha256"] = previous
        item["gate_chain_sha256"] = digest
        previous = digest
    return previous


def run_g1(archive: Path | None, source: Path | None, repo_root: Path) -> dict:
    if archive is None or source is None or not archive.is_file() or not source.is_dir():
        return gate("G1_ARCHIVE_BRIDGE", "BLOCKED", "UNV",
                    "Archive and extracted v0.11.0 source are both required.")
    actual = sha256_file(archive)
    if actual != EXPECTED_V011:
        return gate("G1_ARCHIVE_BRIDGE", "FAIL", "SRC",
                    "v0.11.0 source archive SHA-256 mismatch.",
                    {"expected": EXPECTED_V011, "actual": actual})
    script = repo_root / "services/encyclopaedia/verify_snowflake_bridge.py"
    proc = subprocess.run(
        [sys.executable, str(script), "--archive", str(archive),
         "--snowflake-source", str(source)],
        cwd=repo_root, text=True, capture_output=True, check=False,
    )
    if proc.returncode != 0:
        return gate("G1_ARCHIVE_BRIDGE", "FAIL", "REP",
                    "Archive-backed bridge replay failed.",
                    {"archive_sha256": actual, "returncode": proc.returncode,
                     "stdout": proc.stdout[-12000:], "stderr": proc.stderr[-12000:]})
    try:
        result = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return gate("G1_ARCHIVE_BRIDGE", "FAIL", "UNV",
                    "G1 verifier did not emit valid JSON.", {"stdout": proc.stdout[-12000:]})
    if result.get("result") != "PASS" or not result.get("orphan_blob_identity_sha256_unchanged"):
        return gate("G1_ARCHIVE_BRIDGE", "FAIL", "REP",
                    "G1 verifier output did not satisfy all expected invariants.", result)
    return gate("G1_ARCHIVE_BRIDGE", "PASS", "REP",
                "Exact v0.11.0 archive and temporary-copy G1 bridge invariants verified.", result)


def run_taap(path: Path | None) -> dict:
    if path is None or not path.is_file():
        return gate("TAAP_SECURITY", "BLOCKED", "UNV",
                    "A current live Supabase catalog-evidence JSON export is required.")
    try:
        data = json.loads(path.read_text())
        tables = data["private_tables"]
        functions = data["trigger_functions"]
        project = data["project_id"]
        observed = data["observed_at"]
        if not isinstance(tables, list) or not isinstance(functions, list):
            raise TypeError("private_tables and trigger_functions must be arrays")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return gate("TAAP_SECURITY", "BLOCKED", "UNV",
                    f"Malformed TAAP evidence: {exc}")

    expected_tables = {
        "cg_audit_head", "cg_audit_log", "cg_governance_state",
        "cg_invitations", "cg_privacy_consents",
    }
    expected_functions = {
        "cg_audit_emergent_version", "cg_audit_row_change",
        "cg_audit_safety_row", "cg_guard_source_linked_knowledge_publish",
        "cg_handle_new_auth_user", "cg_log_note_publish",
        "cg_preserve_emergent_authorship_origin",
        "cg_set_emergent_approval_metadata",
    }

    def table_name(row: dict) -> str | None:
        return row.get("table") or row.get("table_name")

    def function_name(row: dict) -> tuple[str | None, str | None]:
        identity = row.get("function") or row.get("function_identity")
        if not isinstance(identity, str):
            return None, row.get("schema_name") or row.get("schema")
        clean = identity.split("(", 1)[0]
        if "." in clean:
            schema, name = clean.rsplit(".", 1)
        else:
            schema, name = row.get("schema_name") or row.get("schema"), clean
        return name, row.get("schema_name") or row.get("schema") or schema

    table_map = {table_name(x): x for x in tables if isinstance(x, dict)}
    normalized_functions = []
    for row in functions:
        if isinstance(row, dict):
            name, schema = function_name(row)
            triggers = row.get("attached_triggers", row.get("trigger_bindings", 0))
            if isinstance(triggers, str):
                trigger_count = len([x for x in triggers.split(",") if x.strip()])
            elif isinstance(triggers, (list, tuple)):
                trigger_count = len(triggers)
            else:
                try:
                    trigger_count = int(triggers)
                except (TypeError, ValueError):
                    trigger_count = 0
            normalized_functions.append((name, schema, row, trigger_count))
    fn_map = {name: (schema, row, count)
              for name, schema, row, count in normalized_functions if name is not None}

    tables_ok = (
        len(table_map) == len(tables)
        and set(table_map) == expected_tables
        and all(
            table_map[name].get("schema_name", table_map[name].get("schema")) == "private"
            and table_map[name].get("rls_enabled") is True
            and table_map[name].get("policy_count") == 0
            and table_map[name].get("anon_select") is False
            and table_map[name].get("authenticated_select") is False
            and table_map[name].get("service_select") is False
            for name in expected_tables
        )
    )
    functions_ok = (
        len(fn_map) == len(functions)
        and set(fn_map) == expected_functions
        and all(
            schema == "private"
            and row.get("security_definer") is True
            and row.get("public_execute") is False
            and row.get("anon_execute") is False
            and row.get("authenticated_execute") is False
            and row.get("service_role_execute", row.get("service_execute")) is False
            and trigger_count > 0
            for schema, row, trigger_count in fn_map.values()
        )
    )
    ok = bool(project) and bool(observed) and tables_ok and functions_ok
    return gate(
        "TAAP_SECURITY", "PASS" if ok else "FAIL", "OBS",
        "Live catalogue export checked: five private RLS tables, no direct role SELECT grants or policies, and all eight private trigger-only SECURITY DEFINER functions."
        if ok else "Live catalogue evidence is incomplete or violates the private-table/trigger-only ACL contract.",
        {
            "project_id": project,
            "observed_at": observed,
            "private_tables": tables,
            "trigger_functions": functions,
            "expected_private_tables": sorted(expected_tables),
            "expected_trigger_functions": sorted(expected_functions),
            "tables_contract_pass": tables_ok,
            "trigger_acl_contract_pass": functions_ok,
            "catalog_export_sha256": sha256_file(path),
        },
    )

def run_o6(path: Path | None, public_key: Path | None = None,
            expected_key_sha256: str | None = None) -> dict:
    if path is None or not path.is_file():
        return gate("C5PO_O6", "BLOCKED", "UNV",
                    "Independent C5PO evidence envelope and raw evaluation dataset are required.")
    try:
        d = json.loads(path.read_text())
        raw_path = Path(d["raw_dataset_path"])
        envelope_path = Path(d["evidence_envelope_path"])
        signature_path = Path(d["signature_path"])
        metrics = d["metrics"]
        verifier = d["c5po_verifier_id"]
        permutation = d["permutation_surrogate_pass"]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return gate("C5PO_O6", "BLOCKED", "UNV", f"Malformed O6 evidence: {exc}")
    if not raw_path.is_file() or not envelope_path.is_file() or not signature_path.is_file():
        return gate("C5PO_O6", "BLOCKED", "UNV",
                    "Raw dataset, signed evidence envelope and detached signature are all required.")
    try:
        envelope = json.loads(envelope_path.read_text())
        lower = float(metrics["paired_bootstrap_skill_ci_025_lower"])
        ece90 = float(metrics["ece90"])
        sharpness = float(metrics["interval_sharpness_ratio"])
    except (OSError, ValueError, KeyError, TypeError):
        return gate("C5PO_O6", "BLOCKED", "UNV", "Required O6 metrics or signed envelope are invalid.")

    raw_hash = sha256_file(raw_path)
    signature_ok, signature_evidence = verify_openssl_signature(
        envelope_path, signature_path, public_key, expected_key_sha256
    )
    envelope_binds_data = envelope.get("raw_dataset_sha256") == raw_hash
    envelope_binds_metrics = envelope.get("metrics") == metrics
    evidence_authenticated = signature_ok and envelope_binds_data and envelope_binds_metrics
    thresholds_pass = (
        bool(verifier) and permutation is True and lower > 0.0
        and 0.0 <= ece90 <= 0.08 and 0.0 < sharpness <= 1.15
    )
    if not evidence_authenticated:
        status, evidence_class = "BLOCKED", "UNV"
        detail = "C5PO evidence signature, trusted-key fingerprint, raw-dataset binding or metric binding is missing/invalid."
    elif not thresholds_pass:
        status, evidence_class = "FAIL", "REP"
        detail = "Authenticated C5PO evidence fails one or more O6 statistical acceptance thresholds."
    else:
        status, evidence_class = "PASS", "REP"
        detail = "C5PO signed envelope, raw dataset binding, metric binding and O6 thresholds verified."

    return gate("C5PO_O6", status, evidence_class, detail,
                {"c5po_verifier_id": verifier, "metrics": metrics,
                 "permutation_surrogate_pass": permutation,
                 "raw_dataset_sha256": raw_hash,
                 "evidence_envelope_sha256": sha256_file(envelope_path),
                 "signature_verification": signature_evidence,
                 "evidence_authenticated": evidence_authenticated,
                 "envelope_binds_dataset": envelope_binds_data,
                 "envelope_binds_metrics": envelope_binds_metrics,
                 "thresholds": {"skill_ci_025_lower_gt": 0.0, "ece90_max": 0.08,
                                "interval_sharpness_ratio_max": 1.15}})

def run_math(path: Path | None) -> dict:
    if path is None or not path.is_file():
        return gate("DINGOOS_MATHEMATICS", "BLOCKED", "UNV",
                    "Equation input vectors absent; no mathematical checks executed.")
    try:
        d = json.loads(path.read_text())
        a = ambient_coherence(d["ambient_coherence"]["phases"])
        info = dict(d["information_current"])
        # JSON encodes complex values as [real, imag] pairs.
        info["psi"] = complex(*info["psi"]) if isinstance(info["psi"], list) else complex(info["psi"])
        info["alpha"] = complex(*info["alpha"]) if isinstance(info["alpha"], list) else complex(info["alpha"])
        info["grad_psi"] = [complex(*z) if isinstance(z, list) else complex(z) for z in info["grad_psi"]]
        b = dingo_information_current(**info)
        c = probability_weaving(**d["probability_weaving"])
        t = thermodynamic_circulation(**d["thermodynamic_circulation"])
        s = spice_reciprocal_piezo_balance(**d["spice_reciprocal_piezo"])
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return gate("DINGOOS_MATHEMATICS", "BLOCKED", "UNV",
                    f"Equation vector file invalid: {exc}")
    results = [a, b, c, t, s]
    manifest = evidence_manifest(results, source_hashes={"input_vectors": sha256_file(path)})
    # SIM math checks are explicitly not empirical O6 or physical SPICE evidence.
    statuses = [r.status for r in results]
    status = "PASS" if all(x == "PASS" for x in statuses) else (
        "FAIL" if "FAIL" in statuses else "BLOCKED")
    return gate("DINGOOS_MATHEMATICS", status, "SIM",
                "D1-D4 and reciprocal SW-ZPE/SPICE identities evaluated; simulation only.",
                {"math_manifest": manifest,
                 "note": "This gate cannot satisfy physical calibration, simulator execution, or empirical O6."})


def run_human_attestation(path: Path | None, prerequisites_pass: bool,
                          public_key: Path | None = None,
                          expected_key_sha256: str | None = None,
                          signature_path: Path | None = None) -> dict:
    if not prerequisites_pass:
        return gate("HUMAN_GOVERNANCE", "BLOCKED", "UNV",
                    "Human approval is not considered until all technical gates pass.")
    if path is None or signature_path is None or not path.is_file() or not signature_path.is_file():
        return gate("HUMAN_GOVERNANCE", "BLOCKED", "UNV",
                    "Signed human governance attestation and detached signature are required.")
    try:
        d = json.loads(path.read_text())
        fields_ok = (d.get("decision") == "APPROVE" and bool(d.get("signer"))
                     and bool(d.get("signed_at"))
                     and d.get("scope") == "CommonGround Encyclopaedia projection")
    except (OSError, ValueError):
        fields_ok, d = False, {}
    signature_ok, signature_evidence = verify_openssl_signature(
        path, signature_path, public_key, expected_key_sha256
    )
    ok = fields_ok and signature_ok
    return gate("HUMAN_GOVERNANCE", "PASS" if ok else "BLOCKED", "REP" if signature_ok else "UNV",
                "Human governance attestation signature verified against pinned governance key."
                if ok else "Human attestation fields or trusted-key signature verification are incomplete.",
                {"attestation": d, "attestation_file_sha256": sha256_file(path),
                 "signature_verification": signature_evidence})


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--snowflake-source", type=Path)
    parser.add_argument("--taap-evidence", type=Path)
    parser.add_argument("--math-vectors", type=Path)
    parser.add_argument("--o6-evidence", type=Path)
    parser.add_argument("--c5po-public-key", type=Path)
    parser.add_argument("--c5po-public-key-sha256")
    parser.add_argument("--human-attestation", type=Path)
    parser.add_argument("--human-signature", type=Path)
    parser.add_argument("--governance-public-key", type=Path)
    parser.add_argument("--governance-public-key-sha256")
    parser.add_argument("--output", type=Path, default=Path("dingoos_integrated_evidence.json"))
    args = parser.parse_args()

    # Deterministic stage order; no downstream stage can override an upstream failure.
    results = [
        run_g1(args.archive, args.snowflake_source, args.repo_root),
        run_taap(args.taap_evidence),
        run_math(args.math_vectors),
        run_o6(args.o6_evidence, args.c5po_public_key, args.c5po_public_key_sha256),
    ]
    tech_pass = all(r["status"] == "PASS" for r in results)
    results.append(run_human_attestation(
        args.human_attestation, tech_pass, args.governance_public_key,
        args.governance_public_key_sha256, args.human_signature
    ))
    promotion = all(r["status"] == "PASS" for r in results)
    gate_chain_root = attach_gate_chain(results)
    manifest = {
        "schema": "DINGOOS-INTEGRATED-POC-EVIDENCE-001",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "release_disposition": "READY_FOR_HUMAN_SIGNOFF" if tech_pass else "HOLD_BLOCKED",
        "canonical_projection_authorized": False,
        "promotion_eligible": promotion,
        "gate_chain_root_sha256": gate_chain_root,
        "gates": results,
        "invariant": "This runner never writes canonical Knowledge Snowflake objects or Encyclopaedia index entries.",
    }
    # Exclude wall-clock time so the same evidence has the same manifest digest.
    digest_payload = {k: v for k, v in manifest.items() if k != "generated_at_utc"}
    canonical_manifest = json.dumps(
        digest_payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")
    manifest["manifest_sha256"] = hashlib.sha256(canonical_manifest).hexdigest()
    args.output.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(json.dumps(manifest, indent=2, sort_keys=True))
    return 0 if promotion else 2


if __name__ == "__main__":
    raise SystemExit(main())
