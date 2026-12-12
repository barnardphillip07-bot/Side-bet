"""Append-only writer for DingoOS Assurance Engine reports.

Supabase is a staging/outbox transport only. The existing Knowledge Snowflake
object store is the canonical authority. Operator metrics are always persisted
as PROPOSED / UNVERIFIED and can never authorise release.
"""
from __future__ import annotations

import hashlib
import json
import uuid
from dataclasses import dataclass
from typing import Any, Mapping, Protocol


class AssurancePayloadError(ValueError):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


class SnowflakeWriteAPI(Protocol):
    def metadata(self, object_id: str, version: int | None = None, *, principal: str = "local-system") -> Any: ...
    def get(self, object_id: str, version: int | None = None, *, principal: str = "local-system") -> bytes: ...
    def put(
        self, data: bytes, *, kind: str, classification: str = "PROPOSED",
        object_id: str | None = None, media_type: str = "application/json",
        provenance: dict[str, Any] | None = None,
        dependencies: list[dict[str, Any]] | None = None,
        protected: bool = False, principal: str = "local-system",
    ) -> Any: ...


@dataclass(frozen=True)
class AssuranceWriteReceipt:
    object_id: str
    version: int
    content_sha256: str
    classification: str
    created: bool


def _canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def _metadata_value(metadata: Any, key: str) -> Any:
    if isinstance(metadata, Mapping):
        return metadata.get(key)
    return getattr(metadata, key, None)


def _decode_json_field(value: Any) -> Any:
    if isinstance(value, str):
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return None
    return value


def write_assurance_run(
    store: SnowflakeWriteAPI,
    run: Mapping[str, Any],
    *,
    supabase_project_id: str,
    principal: str,
    policy_enforcer=None,
) -> AssuranceWriteReceipt:
    """Write one immutable assurance report as a PROPOSED canonical object."""
    try:
        run_id = str(uuid.UUID(str(run["run_id"])))
    except (KeyError, ValueError, TypeError, AttributeError) as exc:
        raise AssurancePayloadError("unsupported_report_schema", "run_id must be a UUID") from exc

    report_text = run.get("report_text")
    report_sha256 = run.get("report_sha256")
    if not isinstance(report_text, str) or not report_text:
        raise AssurancePayloadError("unsupported_report_schema", "staged report text is missing")
    report_bytes = report_text.encode("utf-8")
    actual_hash = hashlib.sha256(report_bytes).hexdigest()
    if not isinstance(report_sha256, str) or actual_hash != report_sha256:
        raise AssurancePayloadError("payload_hash_mismatch", "exact staged report bytes do not match the Supabase digest")

    try:
        report = json.loads(report_text)
    except json.JSONDecodeError as exc:
        raise AssurancePayloadError("unsupported_report_schema", "staged report is not valid JSON") from exc

    if not isinstance(report, dict) or report.get("schema") != "DINGOOS-ASSURANCE-RUN-001":
        raise AssurancePayloadError("unsupported_report_schema", "unsupported assurance report schema")
    if report.get("protocol") != "DINGOOS-FALSIFICATION-001":
        raise AssurancePayloadError("unsupported_report_schema", "unsupported assurance protocol")
    if report.get("evaluator_version") != "0.2.0":
        raise AssurancePayloadError("unsupported_report_schema", "unsupported evaluator version")
    if report.get("evidence_status") != "UNVERIFIED" or report.get("release_approval") is not False:
        raise AssurancePayloadError("unsupported_report_schema", "assurance report attempts unsupported evidence promotion or release approval")
    if report.get("evidence_origin") != "OPERATOR_SUPPLIED" or report.get("source_refs_status") != "DECLARED_NOT_AUTHENTICATED":
        raise AssurancePayloadError("unsupported_report_schema", "operator evidence provenance labels are missing")
    if report.get("evaluation_status") not in {"PASS", "FAIL", "BLOCKED"}:
        raise AssurancePayloadError("unsupported_report_schema", "invalid evaluation status")
    if not isinstance(report.get("criteria"), list) or len(report["criteria"]) != 12:
        raise AssurancePayloadError("unsupported_report_schema", "all 12 assurance criteria must be present")
    if not isinstance(report.get("source_refs"), list):
        raise AssurancePayloadError("unsupported_report_schema", "source_refs must be an array")
    if not isinstance(supabase_project_id, str) or not supabase_project_id.strip():
        raise AssurancePayloadError("unsupported_report_schema", "Supabase project identity is required")
    if not isinstance(principal, str) or not principal.strip():
        raise AssurancePayloadError("unsupported_report_schema", "trusted Snowflake principal is required")

    # Human release approval is a distinct owner decision, never a supplied metric.
    human_release = next((item for item in report["criteria"] if item.get("id") == "human_release_approval"), None)
    if not human_release or human_release.get("status") != "BLOCKED":
        raise AssurancePayloadError("unsupported_report_schema", "human release approval must remain BLOCKED in this record")

    actor = report.get("actor") if isinstance(report.get("actor"), dict) else {}
    source_refs_json = _canonical_json(report["source_refs"])
    provenance = {
        "origin": "DINGOOS_ASSURANCE_ENGINE_OPERATOR_SUPPLIED",
        "object_kind_status": "PROPOSED_UNADOPTED",
        "canonical_evidence_mapping": "UNRETRIEVED",
        "source_system": "DingoOS Study Buddy Acceptance Supabase",
        "supabase_project_id": supabase_project_id,
        "supabase_run_id": run_id,
        "actor_id": actor.get("id"),
        "actor_role": actor.get("role"),
        "protocol": report["protocol"],
        "evaluator_version": report["evaluator_version"],
        "evaluation_status": report["evaluation_status"],
        "evidence_status": "UNVERIFIED",
        "evidence_origin": "OPERATOR_SUPPLIED",
        "source_refs_status": "DECLARED_NOT_AUTHENTICATED",
        "source_refs_sha256": hashlib.sha256(source_refs_json.encode("utf-8")).hexdigest(),
        "source_refs_count": len(report["source_refs"]),
        "release_approval": False,
        "independent_verification": "NOT_RUN",
        "publication_status": "PENDING_SEPARATE_HUMAN_GOVERNANCE",
    }
    provenance_json = _canonical_json(provenance)
    object_id = f"ASR-{run_id}"

    if policy_enforcer is not None:
        try:
            allowed = bool(policy_enforcer(principal, "metadata", {"object_id": object_id, "kind": "DINGOOS_ASSURANCE_RUN", "kind_status": "PROPOSED_UNADOPTED", "classification": "PROPOSED", "protected": False}))
        except Exception:
            allowed = False
        if not allowed:
            raise AssurancePayloadError("configuration_missing", "trusted Snowflake policy denied metadata access")

    existing = store.metadata(object_id, principal=principal)
    if existing is not None:
        if policy_enforcer is not None:
            try:
                allowed = bool(policy_enforcer(principal, "read", existing))
            except Exception:
                allowed = False
            if not allowed:
                raise AssurancePayloadError("configuration_missing", "trusted Snowflake policy denied read-back")
        existing_provenance = _decode_json_field(_metadata_value(existing, "provenance_json"))
        if (
            _metadata_value(existing, "kind") == "DINGOOS_ASSURANCE_RUN"
            and _metadata_value(existing, "classification") == "PROPOSED"
            and _metadata_value(existing, "plaintext_sha256") == actual_hash
            and existing_provenance == provenance
            and _metadata_value(existing, "protected") in (False, 0)
        ):
            return AssuranceWriteReceipt(
                object_id=object_id,
                version=int(_metadata_value(existing, "version")),
                content_sha256=actual_hash,
                classification="PROPOSED",
                created=False,
            )
        raise AssurancePayloadError("canonical_receipt_mismatch", "immutable assurance object ID already exists with different content or provenance")

    if policy_enforcer is not None:
        try:
            allowed = bool(policy_enforcer(principal, "write", {"object_id": object_id, "version": 1, "kind": "DINGOOS_ASSURANCE_RUN", "kind_status": "PROPOSED_UNADOPTED", "classification": "PROPOSED", "protected": False}))
        except Exception:
            allowed = False
        if not allowed:
            raise AssurancePayloadError("configuration_missing", "trusted Snowflake policy denied canonical write")

    receipt = store.put(
        report_bytes,
        kind="DINGOOS_ASSURANCE_RUN",
        classification="PROPOSED",
        object_id=object_id,
        media_type="application/json; charset=utf-8",
        provenance=provenance,
        dependencies=[],
        protected=False,
        principal=principal,
    )
    version = int(_metadata_value(receipt, "version"))
    metadata = store.metadata(object_id, version, principal=principal)
    if policy_enforcer is not None:
        try:
            allowed = bool(policy_enforcer(principal, "read", metadata))
        except Exception:
            allowed = False
        if not allowed:
            raise AssurancePayloadError("configuration_missing", "trusted Snowflake policy denied canonical read-back")
    stored_bytes = store.get(object_id, version, principal=principal)
    if (
        hashlib.sha256(stored_bytes).hexdigest() != actual_hash
        or _metadata_value(metadata, "plaintext_sha256") != actual_hash
        or _metadata_value(metadata, "classification") != "PROPOSED"
        or _metadata_value(metadata, "protected") not in (False, 0)
        or _decode_json_field(_metadata_value(metadata, "provenance_json")) != provenance
    ):
        raise AssurancePayloadError("canonical_receipt_mismatch", "post-write canonical read-back did not match the exact staged report")

    return AssuranceWriteReceipt(
        object_id=object_id,
        version=version,
        content_sha256=actual_hash,
        classification="PROPOSED",
        created=True,
    )
