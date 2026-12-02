"""Read-only Encyclopaedia adapter for the existing Knowledge Snowflake.

This module deliberately does not implement a staging database, promotion path, or
second ledger. CommonGround staging remains in its existing governed backend.
C5PO verification is evidence only; human governance controls publication.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Any, Mapping, Protocol, Sequence

V011_ARCHIVE_SHA256 = "6672810b3874d1822a213ee838954566197808241212078473e79a1645bb4c58"


class SnowflakeReadAPI(Protocol):
    """Subset of the recovered KnowledgeObjectStore public read API."""

    def get(self, object_id: str, version: int | None = None, *,
            key: bytes | None = None, principal: str = "local-system") -> bytes: ...
    def metadata(self, object_id: str, version: str | None = None, *,
                 principal: str = "local-system") -> Any: ...
    def list_objects(self, *, principal: str = "local-system") -> Sequence[Any]: ...
    def verify_audit_chain(self) -> Any: ...
    def dependency_integrity_report(self) -> Any: ...


@dataclass(frozen=True)
class CanonicalEntry:
    object_id: str
    version: int
    kind: str
    classification: str
    plaintext_sha256: str
    payload: bytes
    provenance: Any
    dependencies: tuple[Any, ...]

    def json_payload(self) -> Any:
        return json.loads(self.payload.decode("utf-8"))


@dataclass(frozen=True)
class ContributionEnvelope:
    """Transport envelope only; persist it through the existing CommonGround API."""
    contribution_id: str
    author_id: str
    target_node: str
    content_json: bytes
    c4po_handoff_sha256: str
    provenance_class: str = "COMMONGROUND_STAGED_PROPOSAL"
    status: str = "STAGED_PENDING_C5PO"
    source_version: int = 0
    content_sha256: str = ""
    c4po_brief_json: bytes = b""
    envelope_sha256: str = ""


@dataclass(frozen=True)
class VerificationEvidence:
    """C5PO result; never a publication authorization."""
    contribution_id: str
    verifier_id: str
    passed: bool
    evidence_sha256: str
    notes: str
    disposition: str = "VERIFIED_PENDING_HUMAN_GOVERNANCE"


class ReadOnlySnowflakeBridge:
    """Read-only facade over an already-open KnowledgeObjectStore instance.

    Object versions and blob bytes are never written by this bridge. The Snowflake
    v0.11.0 public get() API appends a normal read-access event to audit_events;
    this expected audit side effect is not a canonical object/version mutation.
    """

    def __init__(self, store: SnowflakeReadAPI, archive_bytes: bytes, *,
                 principal: str = "local-system") -> None:
        actual = hashlib.sha256(archive_bytes).hexdigest()
        if actual != V011_ARCHIVE_SHA256:
            raise ValueError(
                f"v0.11.0 archive mismatch: expected {V011_ARCHIVE_SHA256}, got {actual}"
            )
        self._store = store
        self._principal = principal
        self.archive_sha256 = actual

    def validate_contribution_handoff(self, envelope: ContributionEnvelope) -> dict[str, Any]:
        """Validate a CommonGround transport envelope without touching the store."""
        return validate_contribution_handoff(envelope)

    def integrity_report(self) -> dict[str, Any]:
        """Return existing store diagnostics; does not repair or mutate anything."""
        return {
            "audit_chain": self._store.verify_audit_chain(),
            "dependency_integrity": self._store.dependency_integrity_report(),
        }

    def list_entries(self) -> Sequence[Any]:
        return self._store.list_objects(principal=self._principal)

    def read_entry(self, object_id: str, version: int) -> CanonicalEntry:
        metadata = self._store.metadata(
            object_id, version, principal=self._principal
        )
        raw = self._store.get(
            object_id, version, principal=self._principal
        )
        # The Snowflake receipt's plaintext hash is the authority for exact bytes.
        expected = _metadata_value(metadata, "plaintext_sha256")
        actual = hashlib.sha256(raw).hexdigest()
        if not expected or actual != expected:
            raise ValueError(
                f"Snowflake payload hash mismatch for {object_id}@{version}"
            )
        provenance_raw = _metadata_value(metadata, "provenance_json")
        dependencies_raw = _metadata_value(metadata, "dependencies_json")
        provenance = json.loads(provenance_raw or "{}") if isinstance(provenance_raw, str) else provenance_raw
        dependencies = json.loads(dependencies_raw or "[]") if isinstance(dependencies_raw, str) else dependencies_raw
        return CanonicalEntry(
            object_id=object_id,
            version=version,
            kind=str(_metadata_value(metadata, "kind") or ""),
            classification=str(_metadata_value(metadata, "classification") or ""),
            plaintext_sha256=actual,
            payload=raw,
            provenance=provenance,
            dependencies=tuple(dependencies or ()),
        )

    @staticmethod
    def make_contribution_envelope(
        *, contribution_id: str, author_id: str, target_node: str,
        content: Mapping[str, Any], c4po_handoff_sha256: str,
    ) -> ContributionEnvelope:
        """Create a transport value; caller submits it to existing CG staging RPC."""
        if not _is_sha256(c4po_handoff_sha256):
            raise ValueError("C4PO handoff must be a full 64-character SHA-256 digest")
        if not contribution_id or not author_id or not target_node:
            raise ValueError("contribution_id, author_id and target_node are required")
        # Canonicalize into immutable bytes; no local queue or persistent write.
        copied = json.dumps(content, sort_keys=True, ensure_ascii=False,
                            separators=(",", ":")).encode("utf-8")
        if not isinstance(json.loads(copied.decode("utf-8")), dict):
            raise ValueError("contribution content must be a JSON object")
        return ContributionEnvelope(
            contribution_id=contribution_id,
            author_id=author_id,
            target_node=target_node,
            content_json=copied,
            c4po_handoff_sha256=c4po_handoff_sha256,
        )


def _metadata_value(metadata: Any, key: str) -> Any:
    if isinstance(metadata, Mapping):
        return metadata.get(key)
    return getattr(metadata, key, None)


def _is_sha256(value: str) -> bool:
    if len(value) != 64:
        return False
    try:
        int(value, 16)
        return True
    except ValueError:
        return False


def make_versioned_contribution_envelope(
    *,
    contribution_id: str,
    contributor_id: str,
    current_version: int,
    version_number: int,
    content: str,
    content_sha256: str,
    c4po_brief_json: str,
    c4po_brief_sha256: str,
    authenticated_actor_id: str,
    actor_role: str,
    profile_active: bool,
    contribution_status: str,
) -> ContributionEnvelope:
    """Build a version-pinned, authenticated CommonGround handoff value.

    The caller MUST obtain the version and profile from the authenticated
    CommonGround backend, not from client-submitted fields. This function
    performs local integrity and role/ownership checks; it does not authenticate
    a JWT, query Supabase, persist a queue item, or write to Knowledge Snowflake.
    The resulting value is transport-only and safe to pass to a read-only bridge.
    """
    required = (
        contribution_id, contributor_id, authenticated_actor_id,
        content, c4po_brief_json, content_sha256, c4po_brief_sha256,
    )
    if any(not isinstance(value, str) or not value for value in required):
        raise ValueError("handoff identity, content and digest fields are required")
    if not profile_active:
        raise PermissionError("active CommonGround profile required")
    if actor_role not in {"participant", "educator", "admin", "verifier_c5po"}:
        raise PermissionError("unsupported CommonGround role")
    if authenticated_actor_id != contributor_id and actor_role not in {"educator", "admin"}:
        raise PermissionError("only the contributor or an educator/administrator may hand off this version")
    if contribution_status == "archived":
        raise ValueError("archived contributions cannot be handed off")
    if not isinstance(current_version, int) or not isinstance(version_number, int):
        raise TypeError("contribution versions must be integers")
    if current_version < 1 or version_number != current_version:
        raise ValueError("handoff must pin the exact current contribution version")

    actual_content_hash = hashlib.sha256(content.encode("utf-8")).hexdigest()
    if not _is_sha256(content_sha256) or actual_content_hash != content_sha256:
        raise ValueError("contribution content SHA-256 does not match exact UTF-8 bytes")

    brief_bytes = c4po_brief_json.encode("utf-8")
    actual_brief_hash = hashlib.sha256(brief_bytes).hexdigest()
    if not _is_sha256(c4po_brief_sha256) or actual_brief_hash != c4po_brief_sha256:
        raise ValueError("C4PO brief SHA-256 does not match exact UTF-8 bytes")
    try:
        brief_value = json.loads(c4po_brief_json)
    except json.JSONDecodeError as exc:
        raise ValueError("C4PO brief snapshot must be valid JSON") from exc
    if not isinstance(brief_value, dict):
        raise ValueError("C4PO brief snapshot must be a JSON object")

    envelope_value = {
        "schema": "DINGOOS-COMMONGROUND-HANDOFF-001",
        "contribution_id": contribution_id,
        "contributor_id": contributor_id,
        "contribution_version": version_number,
        "contribution_status_at_handoff": contribution_status,
        "content": content,
        "content_sha256": actual_content_hash,
        "c4po_brief_json": c4po_brief_json,
        "c4po_brief_sha256": actual_brief_hash,
        "provenance_class": "COMMONGROUND_HUMAN_CONTRIBUTION",
        "handoff_status": "READY_FOR_READ_ONLY_BRIDGE",
    }
    envelope_bytes = json.dumps(
        envelope_value, sort_keys=True, ensure_ascii=False, separators=(",", ":")
    ).encode("utf-8")
    return ContributionEnvelope(
        contribution_id=contribution_id,
        author_id=contributor_id,
        target_node="dingoos.knowledge.snowflake",
        content_json=envelope_bytes,
        c4po_handoff_sha256=actual_brief_hash,
        provenance_class="COMMONGROUND_HUMAN_CONTRIBUTION",
        status="READY_FOR_READ_ONLY_BRIDGE",
        source_version=version_number,
        content_sha256=actual_content_hash,
        c4po_brief_json=brief_bytes,
        envelope_sha256=hashlib.sha256(envelope_bytes).hexdigest(),
    )


def validate_contribution_handoff(envelope: ContributionEnvelope) -> dict[str, Any]:
    """Verify a CommonGround envelope at the read-only bridge boundary.

    This is validation/preview only. It does not call the KnowledgeObjectStore,
    create a canonical object, append a store audit event, or persist the envelope.
    """
    if not isinstance(envelope, ContributionEnvelope):
        raise TypeError("expected a ContributionEnvelope")
    if envelope.status != "READY_FOR_READ_ONLY_BRIDGE":
        raise ValueError("handoff envelope is not in the ready state")
    if envelope.target_node != "dingoos.knowledge.snowflake":
        raise ValueError("handoff target does not identify the Knowledge Snowflake")
    try:
        value = json.loads(envelope.content_json.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("handoff envelope is not valid UTF-8 JSON") from exc
    if not isinstance(value, dict) or value.get("schema") != "DINGOOS-COMMONGROUND-HANDOFF-001":
        raise ValueError("unsupported CommonGround handoff schema")
    actual_envelope_hash = hashlib.sha256(envelope.content_json).hexdigest()
    if not _is_sha256(envelope.envelope_sha256) or actual_envelope_hash != envelope.envelope_sha256:
        raise ValueError("handoff envelope SHA-256 mismatch")
    content = value.get("content")
    brief_json = value.get("c4po_brief_json")
    if not isinstance(content, str) or not isinstance(brief_json, str):
        raise ValueError("handoff content and C4PO snapshot must be exact strings")
    content_hash = hashlib.sha256(content.encode("utf-8")).hexdigest()
    brief_bytes = brief_json.encode("utf-8")
    brief_hash = hashlib.sha256(brief_bytes).hexdigest()
    if content_hash != value.get("content_sha256") or content_hash != envelope.content_sha256:
        raise ValueError("contribution content SHA-256 mismatch at bridge boundary")
    if brief_hash != value.get("c4po_brief_sha256") or brief_hash != envelope.c4po_handoff_sha256:
        raise ValueError("C4PO brief SHA-256 mismatch at bridge boundary")
    if brief_bytes != envelope.c4po_brief_json:
        raise ValueError("C4PO brief snapshot bytes changed after envelope construction")
    if value.get("contribution_id") != envelope.contribution_id:
        raise ValueError("contribution identity mismatch at bridge boundary")
    if value.get("contributor_id") != envelope.author_id:
        raise ValueError("contributor identity mismatch at bridge boundary")
    if value.get("contribution_version") != envelope.source_version or not isinstance(envelope.source_version, int) or envelope.source_version < 1:
        raise ValueError("contribution version mismatch at bridge boundary")
    return {
        "result": "READ_ONLY_VALIDATED_NOT_INGESTED",
        "contribution_id": envelope.contribution_id,
        "contribution_version": envelope.source_version,
        "content_sha256": content_hash,
        "c4po_brief_sha256": brief_hash,
        "envelope_sha256": actual_envelope_hash,
        "canonical_write_performed": False,
        "store_audit_event_appended": False,
    }
