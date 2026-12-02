"""Governed, append-only CommonGround → Knowledge Snowflake writer.

This is a service adapter, not an authentication system. Production callers must
construct ApprovalEvidence only after independently verifying the Supabase JWT,
active profile/role, current C5PO evidence and human approval. The adapter writes
PROPOSED objects only; it never promotes or publishes canonical knowledge.
"""
from __future__ import annotations

import hashlib
import json
import uuid
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Mapping, Protocol, Sequence


class SnowflakeWriteAPI(Protocol):
    def metadata(self, object_id: str, version: int | None = None, *, principal: str = "local-system") -> Any: ...
    def put(
        self, data: bytes, *, kind: str, classification: str = "DERIVED",
        object_id: str | None = None, media_type: str = "application/octet-stream",
        provenance: dict[str, Any] | None = None,
        dependencies: Sequence[dict[str, Any] | str] = (),
        protected: bool = False, principal: str = "local-system",
    ) -> Any: ...


@dataclass(frozen=True)
class ApprovalEvidence:
    author_id: str
    approver_id: str
    approver_role: str
    approver_status: str
    approver_aal: str
    approver_mfa_verified: bool
    consent_granted: bool
    consent_scope: str
    consent_notice_status: str
    consent_version: str
    current_privacy_notice_version: str
    consented_at: str
    rights_confirmed: bool
    rights_basis: str
    approved_at: str
    approved_version: int
    contribution_status: str
    verifier_id: str
    verifier_role: str
    verifier_status: str
    verification_passed: bool
    verification_version: int
    verification_evidence_sha256: str


@dataclass(frozen=True)
class SnowflakeWriteReceipt:
    object_id: str
    version: int
    content_sha256: str
    classification: str
    publication_status: str
    created: bool


def _canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _valid_timestamp(value: str) -> bool:
    if not isinstance(value, str) or not value.strip():
        return False
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed.tzinfo is not None and parsed.utcoffset() is not None
    except ValueError:
        return False


def _validate_dependencies(store: SnowflakeWriteAPI, dependencies, principal: str):
    normalized = []
    seen = set()
    for dependency in dependencies or ():
        if not isinstance(dependency, Mapping):
            raise ValueError("each dependency must be an object_id/version mapping")
        object_id = dependency.get("object_id")
        version = dependency.get("version")
        if not isinstance(object_id, str) or not object_id.strip():
            raise ValueError("dependency object_id is required")
        if not isinstance(version, int) or isinstance(version, bool) or version < 1:
            raise ValueError("dependency version must be a positive integer")
        key = (object_id, version)
        if key in seen:
            raise ValueError("duplicate exact-version dependency")
        seen.add(key)
        metadata = store.metadata(object_id, version, principal=principal)
        if metadata is None:
            raise ValueError(f"pinned Snowflake dependency does not exist: {object_id}@{version}")
        if metadata.get("protected") or metadata.get("classification") == "ORIGINAL":
            raise ValueError("protected/original source material is outside the CommonGround writer scope")
        normalized.append({"object_id": object_id, "version": version})
    return sorted(normalized, key=lambda item: (item["object_id"], item["version"]))


def write_approved_contribution(
    store: SnowflakeWriteAPI,
    *,
    contribution_id: str,
    contribution_version: int,
    title: str,
    content: str,
    c4po_brief_json: str,
    c4po_brief_sha256: str,
    approval: ApprovalEvidence,
    dependencies: Sequence[Mapping[str, Any]] = (),
    principal: str,
) -> SnowflakeWriteReceipt:
    """Persist an approved human contribution as PROPOSED; never publish it."""
    if not isinstance(approval, ApprovalEvidence):
        raise TypeError("verified ApprovalEvidence from the trusted service boundary is required")
    try:
        stable_id = str(uuid.UUID(contribution_id))
    except (ValueError, TypeError, AttributeError) as exc:
        raise ValueError("contribution_id must be a UUID") from exc
    if not isinstance(contribution_version, int) or isinstance(contribution_version, bool) or contribution_version < 1:
        raise ValueError("contribution_version must be a positive integer")
    if not isinstance(title, str) or not 3 <= len(title.strip()) <= 160:
        raise ValueError("title must contain 3..160 characters")
    if not isinstance(content, str):
        raise TypeError("contribution content must be UTF-8 text")
    if not content.strip():
        raise ValueError("contribution content cannot be blank")
    content_bytes = content.encode("utf-8")
    if not 10 <= len(content_bytes) <= 4000:
        raise ValueError("contribution content must be 10..4000 UTF-8 bytes")
    if not isinstance(c4po_brief_json, str) or len(c4po_brief_json.encode("utf-8")) > 100000:
        raise ValueError("C4PO handoff snapshot is missing or too large")
    try:
        brief_value = json.loads(c4po_brief_json)
    except json.JSONDecodeError as exc:
        raise ValueError("C4PO handoff snapshot must be valid JSON") from exc
    if not isinstance(brief_value, dict):
        raise ValueError("C4PO handoff snapshot must be a JSON object")

    content_hash = _sha256(content_bytes)
    brief_hash = _sha256(c4po_brief_json.encode("utf-8"))
    if c4po_brief_sha256 != brief_hash:
        raise ValueError("C4PO handoff digest does not match exact JSON bytes")
    if not isinstance(principal, str) or not principal.strip():
        raise ValueError("trusted service principal is required")

    identities = (approval.author_id, approval.approver_id, approval.verifier_id)
    if any(not isinstance(value, str) or not value.strip() or value != value.strip() for value in identities):
        raise ValueError("verified author, approver and verifier identities are required")
    try:
        for identity in identities:
            uuid.UUID(identity)
    except ValueError as exc:
        raise ValueError("author, approver and verifier identities must be Supabase UUIDs") from exc
    if approval.approver_id == approval.author_id:
        raise ValueError("human approver must be independent of the contribution author")
    if approval.approver_role not in {"admin", "educator"} or approval.approver_status != "active":
        raise ValueError("an active admin or educator must approve the contribution")
    if approval.approver_role == "admin" and (approval.approver_aal != "aal2" or approval.approver_mfa_verified is not True):
        raise ValueError("administrator approval requires verified AAL2/MFA")
    if approval.consent_granted is not True or approval.consent_scope not in {"public", "community"}:
        raise ValueError("explicit public/community sharing consent is required")
    if approval.consent_notice_status != "approved" or not approval.consent_version:
        raise ValueError("an approved, versioned privacy notice is required before Snowflake ingestion")
    if approval.consent_version != approval.current_privacy_notice_version:
        raise ValueError("consent must match the currently approved privacy-notice version")
    if not _valid_timestamp(approval.consented_at):
        raise ValueError("consent timestamp must be timezone-aware ISO-8601")
    if approval.rights_confirmed is not True or not isinstance(approval.rights_basis, str) or not approval.rights_basis.strip():
        raise ValueError("contributor rights/permission basis must be explicitly confirmed")
    if approval.contribution_status != "approved" or approval.approved_version != contribution_version:
        raise ValueError("human approval must apply to the exact current approved contribution version")
    if not _valid_timestamp(approval.approved_at):
        raise ValueError("human approval timestamp must be timezone-aware ISO-8601")
    if approval.verifier_role != "verifier_c5po" or approval.verifier_status != "active":
        raise ValueError("C5PO evidence must come from an active verifier_c5po")
    if approval.verifier_id in {approval.author_id, approval.approver_id}:
        raise ValueError("C5PO verifier must be independent of author and approver")
    if approval.verification_passed is not True:
        raise ValueError("passing independent C5PO evidence is required")
    if approval.verification_version != contribution_version:
        raise ValueError("C5PO evidence must match the exact contribution version")
    if approval.verification_evidence_sha256 != content_hash:
        raise ValueError("C5PO evidence digest must match exact contribution bytes")

    pinned_dependencies = _validate_dependencies(store, dependencies, principal)
    object_id = f"CG-{stable_id}"
    provenance = {
        "origin": "COMMONGROUND_HUMAN_CONTRIBUTION",
        "source_system": "DingoOS CommonGround",
        "contribution_id": stable_id,
        "contribution_version": contribution_version,
        "title": title.strip(),
        "author_id": approval.author_id,
        "content_sha256": content_hash,
        "c4po_handoff": {
            "sha256": brief_hash,
            "json": c4po_brief_json,
            "execution_status": "SNAPSHOT_ONLY_NOT_LIVE_C4PO_EXECUTION",
        },
        "c5po_verification": {
            "verifier_id": approval.verifier_id,
            "role": approval.verifier_role,
            "status": approval.verifier_status,
            "passed": True,
            "verified_version": approval.verification_version,
            "evidence_sha256": approval.verification_evidence_sha256,
        },
        "consent": {
            "granted": approval.consent_granted,
            "scope": approval.consent_scope,
            "notice_status": approval.consent_notice_status,
            "notice_version": approval.consent_version,
            "consented_at": approval.consented_at,
        },
        "rights": {
            "confirmed": approval.rights_confirmed,
            "basis": approval.rights_basis.strip(),
        },
        "human_approval": {
            "approved_by": approval.approver_id,
            "role": approval.approver_role,
            "status": approval.approver_status,
            "approved_at": approval.approved_at,
        },
        "dependencies": pinned_dependencies,
        "epistemic_classification": "PROPOSED",
        "publication_status": "PENDING_SEPARATE_HUMAN_GOVERNANCE",
        "is_orig_dingoos_principle": False,
        "protected_source_material_included": False,
    }
    provenance_json = _canonical_json(provenance)
    dependencies_json = _canonical_json(pinned_dependencies)

    existing = store.metadata(object_id, principal=principal)
    if existing is not None:
        if (
            existing.get("kind") == "COMMONGROUND_CONTRIBUTION"
            and existing.get("classification") == "PROPOSED"
            and existing.get("plaintext_sha256") == content_hash
            and existing.get("provenance_json") == provenance_json
            and existing.get("dependencies_json") == dependencies_json
        ):
            return SnowflakeWriteReceipt(
                object_id=object_id,
                version=int(existing["version"]),
                content_sha256=content_hash,
                classification="PROPOSED",
                publication_status="PENDING_SEPARATE_HUMAN_GOVERNANCE",
                created=False,
            )

    receipt = store.put(
        content_bytes,
        kind="COMMONGROUND_CONTRIBUTION",
        classification="PROPOSED",
        object_id=object_id,
        media_type="text/plain; charset=utf-8",
        provenance=provenance,
        dependencies=pinned_dependencies,
        protected=False,
        principal=principal,
    )
    return SnowflakeWriteReceipt(
        object_id=receipt.object_id,
        version=int(receipt.version),
        content_sha256=content_hash,
        classification="PROPOSED",
        publication_status="PENDING_SEPARATE_HUMAN_GOVERNANCE",
        created=True,
    )
