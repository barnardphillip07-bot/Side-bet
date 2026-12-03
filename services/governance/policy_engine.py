"""Fail-closed evaluation of the DingoOS cross-sector governance baseline.

A passing result validates evidence completeness against this policy schema only.
It does not certify legal compliance, operational safety or the truth of evidence.
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

POLICY_PATH = Path(__file__).with_name("critical_infrastructure_policy.json")


def load_policy(path: Path = POLICY_PATH) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _all_controls(policy: dict[str, Any], sector: str) -> list[dict[str, Any]]:
    if not isinstance(sector, str) or not sector.strip():
        raise ValueError("sector is required")
    overlay = next((item for item in policy["sectors"] if item["sector"] == sector), None)
    if overlay is None:
        raise ValueError(f"unsupported sector: {sector}")
    baseline = list(policy["baseline_controls"])
    ids = {item["control_id"] for item in baseline}
    additions = overlay["additional_controls"]
    if any(item["control_id"] in ids for item in additions):
        raise ValueError("sector overlay cannot override or weaken a baseline control")
    return baseline + list(additions)


def validate_policy(policy: dict[str, Any]) -> None:
    if policy.get("status") != "POC_BASELINE_NOT_LEGAL_CERTIFICATION":
        raise ValueError("policy status must remain explicitly non-certifying")
    baseline = policy.get("baseline_controls")
    sectors = policy.get("sectors")
    if not isinstance(baseline, list) or not baseline or not isinstance(sectors, list) or not sectors:
        raise ValueError("baseline controls and sector overlays are required")
    ids = [item.get("control_id") for item in baseline]
    if len(ids) != len(set(ids)) or any(not item.get("mandatory") for item in baseline):
        raise ValueError("baseline control IDs must be unique and all baseline controls mandatory")
    sector_ids = [item.get("sector") for item in sectors]
    if len(sector_ids) != len(set(sector_ids)):
        raise ValueError("sector identifiers must be unique")
    for sector in sector_ids:
        controls = _all_controls(policy, sector)
        control_ids = [item["control_id"] for item in controls]
        if len(control_ids) != len(set(control_ids)) or any(not item.get("mandatory") for item in controls):
            raise ValueError(f"invalid or weakened controls for sector {sector}")


def evaluate_evidence(sector: str, evidence: dict[str, Any], policy: dict[str, Any] | None = None) -> dict[str, Any]:
    policy = policy or load_policy()
    validate_policy(policy)
    controls = _all_controls(policy, sector)
    gaps = []
    for control in controls:
        record = evidence.get(control["control_id"]) if isinstance(evidence, dict) else None
        if not isinstance(record, dict):
            gaps.append({"control_id": control["control_id"], "reason": "missing evidence record"})
            continue
        if record.get("status") != "verified":
            gaps.append({"control_id": control["control_id"], "reason": "evidence is not independently verified"})
            continue
        ref = record.get("evidence_ref")
        verifier = record.get("verified_by")
        timestamp = record.get("verified_at")
        if not isinstance(ref, str) or not ref.strip() or not isinstance(verifier, str) or not verifier.strip():
            gaps.append({"control_id": control["control_id"], "reason": "evidence reference and independent verifier are required"})
            continue
        try:
            parsed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
            if parsed.tzinfo is None or parsed.utcoffset() is None:
                raise ValueError
        except (AttributeError, TypeError, ValueError):
            gaps.append({"control_id": control["control_id"], "reason": "timezone-aware verification timestamp required"})
    return {
        "policy_id": policy["policy_id"],
        "policy_version": policy["version"],
        "sector": sector,
        "result": "EVIDENCE_COMPLETE" if not gaps else "BLOCKED",
        "controls_required": len(controls),
        "controls_verified": len(controls) - len(gaps),
        "gaps": gaps,
        "certification": False,
        "note": "Evidence completeness only; not legal compliance or operational certification."
    }
