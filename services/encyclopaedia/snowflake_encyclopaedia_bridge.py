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
