"""DINGOOS-FALSIFICATION-001 evidence classification and acceptance gates."""
from __future__ import annotations
import re
from typing import Any, Mapping

EPISTEMIC_CLASSES = frozenset({"ORIGINAL", "ESTABLISHED", "DERIVED", "PROPOSED", "ASSUMED"})
OBSERVATION_CLASSES = frozenset({"SIMULATED", "OBSERVED", "REPRODUCED", "EXPERIMENTALLY_SUPPORTED", "VERIFIED"})
ACCEPTANCE_CRITERIA = {
    "g1_orphan_identity_and_digest_unchanged": "All orphan identities and SHA-256 digests match before/after bridge reads.",
    "g1_canonical_rows_and_audit_prefix_unchanged": "Canonical object-version/dependency rows and historical audit prefix are byte-identical.",
    "g1_exactly_one_successful_read_event": "A successful bridge get appends exactly one correctly bound read event.",
    "discovery_exact_pointer_and_payload_hash": "Every hit resolves to an existing exact object/version and its digest matches payload bytes.",
    "discovery_deterministic_replay": "Identical pinned inputs produce byte-identical ordered result manifests.",
    "writer_unauthorised_and_consent_negative_controls": "All unauthorised, stale-consent, self-approval, non-independent-verifier and digest-mismatch cases are rejected.",
    "study_buddy_no_mastery_overclaim": "Keyword/rubric matches are labelled checklist evidence and never represented as proof of understanding.",
    "c4po_c5po_independent_boundary": "C4PO proposals cannot self-certify; missing or mismatched C5PO evidence blocks the handoff.",
    "taap_private_access_negative_controls": "Any prohibited direct private-table or trigger-function grant fails the security gate.",
    "synthetic_invitation_journey": "Distinct synthetic roles complete invite, consent, contribution, verification, discovery and revocation checks.",
    "clean_ci_archive_backed_replay": "A clean CI workspace reproduces the pinned archive-backed G1 and writer-to-discovery replay.",
    "human_release_approval": "A named human owner explicitly approves the exact release scope after all technical gates pass.",
}

def _sha256(value: Any) -> bool:
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None

def validate_evidence_record(record: Mapping[str, Any]) -> dict:
    """Validate labels and minimum provenance without inferring or upgrading a class."""
    errors = []
    epistemic, observation = record.get("epistemic_class"), record.get("observation_class")
    if epistemic not in EPISTEMIC_CLASSES:
        errors.append("epistemic_class must be ORIGINAL/ESTABLISHED/DERIVED/PROPOSED/ASSUMED")
    if observation not in OBSERVATION_CLASSES:
        errors.append("observation_class must be SIMULATED/OBSERVED/REPRODUCED/EXPERIMENTALLY_SUPPORTED/VERIFIED")
    for field in ("claim_id", "source_ref", "test_command"):
        if not str(record.get(field, "")).strip():
            errors.append(f"{field} is required")
    if not _sha256(record.get("artifact_sha256")):
        errors.append("artifact_sha256 must be a lowercase SHA-256 digest")
    if observation == "VERIFIED":
        verifier, author = str(record.get("verifier_id", "")).strip(), str(record.get("author_id", "")).strip()
        if not verifier or verifier == author:
            errors.append("VERIFIED requires an identified verifier independent of the author")
        if not str(record.get("verification_ref", "")).strip():
            errors.append("VERIFIED requires a reproducible verification_ref")
    if observation == "EXPERIMENTALLY_SUPPORTED" and not str(record.get("experiment_ref", "")).strip():
        errors.append("EXPERIMENTALLY_SUPPORTED requires an experiment_ref")
    return {"valid": not errors, "status": "PASS" if not errors else "FAIL", "errors": errors,
            "epistemic_class": epistemic if epistemic in EPISTEMIC_CLASSES else None,
            "observation_class": observation if observation in OBSERVATION_CLASSES else None,
            "promotion_performed": False}

def evaluate_acceptance(metrics: Mapping[str, Any]) -> dict:
    """Evaluate exact 0..1 pass ratios; missing evidence remains BLOCKED, never PASS."""
    results = []
    for metric_id, description in ACCEPTANCE_CRITERIA.items():
        raw = metrics.get(metric_id)
        if raw is None:
            results.append({"criterion_id": metric_id, "description": description, "status": "BLOCKED",
                "observed_ratio": None, "required_ratio": 1.0, "detail": "No admissible metric supplied; NOT_RUN is not PASS."})
            continue
        if isinstance(raw, Mapping):
            passed, total = raw.get("passed"), raw.get("total")
            if (not isinstance(passed, int) or isinstance(passed, bool) or not isinstance(total, int)
                    or isinstance(total, bool) or total <= 0 or passed < 0 or passed > total):
                results.append({"criterion_id": metric_id, "description": description, "status": "FAIL",
                    "observed_ratio": None, "required_ratio": 1.0, "detail": "Metric requires integer passed/total with 0 <= passed <= total and total > 0."})
                continue
            ratio = passed / total
        else:
            try:
                ratio = float(raw)
            except (TypeError, ValueError):
                ratio = -1.0
        valid = 0.0 <= ratio <= 1.0
        status = "PASS" if valid and ratio == 1.0 else "FAIL"
        results.append({"criterion_id": metric_id, "description": description, "status": status,
            "observed_ratio": ratio if valid else None, "required_ratio": 1.0,
            "detail": "All required cases passed." if status == "PASS" else "Acceptance requires a 1.0 pass ratio; partial success is a failure."})
    statuses = [item["status"] for item in results]
    overall = "FAIL" if "FAIL" in statuses else ("BLOCKED" if "BLOCKED" in statuses else "PASS")
    return {"protocol": "DINGOOS-FALSIFICATION-001", "status": overall, "criteria_total": len(results),
        "passed": statuses.count("PASS"), "failed": statuses.count("FAIL"), "blocked": statuses.count("BLOCKED"),
        "criteria": results, "release_approval": False,
        "invariant": "This evaluator classifies supplied evidence only; it never upgrades evidence or authorises release."}
