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


def gate(gate_id: str, status: str, evidence_class: str, detail: str, evidence: dict | None = None) -> dict:
    evidence = evidence or {}
    canonical = json.dumps(evidence, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    return {
        "gate_id": gate_id, "status": status, "evidence_class": evidence_class,
        "detail": detail, "evidence": evidence,
        "evidence_sha256": hashlib.sha256(canonical).hexdigest(),
    }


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
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return gate("TAAP_SECURITY", "BLOCKED", "UNV",
                    f"Malformed TAAP evidence: {exc}")
    expected_tables = {
        "cg_audit_head", "cg_audit_log", "cg_governance_state",
        "cg_invitations", "cg_privacy_consents",
    }
    expected_functions = {
        "cg_guard_source_linked_knowledge_publish",
        "cg_handle_new_auth_user",
        "cg_preserve_emergent_authorship_origin",
        "cg_set_emergent_approval_metadata",
    }
    table_map = {x.get("table"): x for x in tables}
    fn_map = {x.get("function"): x for x in functions}
    ok = (
        bool(project) and bool(observed)
        and set(table_map) == expected_tables
        and all(table_map[t].get("rls_enabled") is True for t in expected_tables)
        and set(fn_map) == expected_functions
        and all(
            fn_map[n].get("anon_execute") is False
            and fn_map[n].get("authenticated_execute") is False
            and fn_map[n].get("service_role_execute") is False
            and int(fn_map[n].get("trigger_bindings", 0)) > 0
            for n in expected_functions
        )
    )
    # No policy assumptions are made here; RLS without policies is deliberately closed.
    return gate("TAAP_SECURITY", "PASS" if ok else "FAIL", "OBS",
                "Live catalog export checked against five private RLS tables and four trigger-only ACLs."
                if ok else "Live catalog evidence does not satisfy the exact RLS/trigger ACL contract.",
                {"project_id": project, "observed_at": observed,
                 "private_tables": tables, "trigger_functions": functions,
                 "catalog_export_sha256": sha256_file(path)})


def run_o6(path: Path | None) -> dict:
    if path is None or not path.is_file():
        return gate("C5PO_O6", "BLOCKED", "UNV",
                    "Independent C5PO evidence envelope and raw evaluation dataset are required.")
    try:
        d = json.loads(path.read_text())
        raw_path = Path(d["raw_dataset_path"])
        metrics = d["metrics"]
        verifier = d["c5po_verifier_id"]
        permutation = d["permutation_surrogate_pass"]
        envelope_hash = d["evidence_envelope_sha256"]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return gate("C5PO_O6", "BLOCKED", "UNV", f"Malformed O6 evidence: {exc}")
    if not raw_path.is_file():
        return gate("C5PO_O6", "BLOCKED", "UNV", "Raw O6 evaluation dataset is missing.")
    try:
        lower = float(metrics["paired_bootstrap_skill_ci_025_lower"])
        ece90 = float(metrics["ece90"])
        sharpness = float(metrics["interval_sharpness_ratio"])
    except (KeyError, TypeError, ValueError):
        return gate("C5PO_O6", "BLOCKED", "UNV", "Required O6 metrics are missing or invalid.")
    hash_ok = isinstance(envelope_hash, str) and len(envelope_hash) == 64
    ok = (
        bool(verifier) and hash_ok and permutation is True
        and lower > 0.0 and 0.0 <= ece90 <= 0.08
        and 0.0 < sharpness <= 1.15
    )
    return gate("C5PO_O6", "PASS" if ok else "FAIL", "OBS",
                "O6 thresholds and independent evidence fields checked; no claim beyond supplied dataset."
                if ok else "O6 evidence failed one or more required thresholds or provenance checks.",
                {"c5po_verifier_id": verifier, "metrics": metrics,
                 "permutation_surrogate_pass": permutation,
                 "raw_dataset_sha256": sha256_file(raw_path),
                 "evidence_envelope_sha256": envelope_hash,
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


def run_human_attestation(path: Path | None, prerequisites_pass: bool) -> dict:
    if not prerequisites_pass:
        return gate("HUMAN_GOVERNANCE", "BLOCKED", "UNV",
                    "Human approval is not considered until all technical gates pass.")
    if path is None or not path.is_file():
        return gate("HUMAN_GOVERNANCE", "BLOCKED", "UNV",
                    "Explicit human governance attestation file is required.")
    try:
        d = json.loads(path.read_text())
        ok = (d.get("decision") == "APPROVE" and bool(d.get("signer"))
              and bool(d.get("signed_at")) and d.get("scope") == "CommonGround Encyclopaedia projection")
    except (OSError, ValueError):
        ok = False
        d = {}
    return gate("HUMAN_GOVERNANCE", "PASS" if ok else "BLOCKED", "UNV",
                "Human attestation fields present; signature authenticity must be verified by the configured identity system."
                if ok else "Human governance attestation absent or incomplete.",
                {"attestation": d, "attestation_file_sha256": sha256_file(path) if path.is_file() else None})


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--snowflake-source", type=Path)
    parser.add_argument("--taap-evidence", type=Path)
    parser.add_argument("--math-vectors", type=Path)
    parser.add_argument("--o6-evidence", type=Path)
    parser.add_argument("--human-attestation", type=Path)
    parser.add_argument("--output", type=Path, default=Path("dingoos_integrated_evidence.json"))
    args = parser.parse_args()

    # Deterministic stage order; no downstream stage can override an upstream failure.
    results = [
        run_g1(args.archive, args.snowflake_source, args.repo_root),
        run_taap(args.taap_evidence),
        run_math(args.math_vectors),
        run_o6(args.o6_evidence),
    ]
    tech_pass = all(r["status"] == "PASS" for r in results)
    results.append(run_human_attestation(args.human_attestation, tech_pass))
    promotion = all(r["status"] == "PASS" for r in results)
    manifest = {
        "schema": "DINGOOS-INTEGRATED-POC-EVIDENCE-001",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "release_disposition": "READY_FOR_HUMAN_SIGNOFF" if tech_pass else "HOLD_BLOCKED",
        "canonical_projection_authorized": False,
        "promotion_eligible": promotion,
        "gates": results,
        "invariant": "This runner never writes canonical Knowledge Snowflake objects or Encyclopaedia index entries.",
    }
    args.output.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(json.dumps(manifest, indent=2, sort_keys=True))
    return 0 if promotion else 2


if __name__ == "__main__":
    raise SystemExit(main())
