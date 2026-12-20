"""Fail-closed response-release adapter for PETE-REPEATS.

This adapter owns no history, task state, receipt trust root, or persistence.
It consumes authoritative snapshots and trusted receipt verification through
DingoOS-owned providers, then records a redacted report through the existing
DR-01 / RE-005 audit writer. It must be called at the owned release boundary.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
import hashlib
from typing import Mapping, Protocol

from .repetition import Exposure, RepetitionReport, evaluate_response


@dataclass(frozen=True)
class ReleaseContext:
    """Snapshot returned by existing CC-01 / SC-01 / DW-01 services."""

    exposures: tuple[Exposure, ...]
    task_id: str | None
    scope_id: str
    coverage_receipt_ref: str | None
    task_state_mismatch: bool = False
    explicit_repeat: bool = False
    correction_intent: bool = False
    correction_ref: str | None = None
    caller_ref: str | None = None
    semantic_candidates: tuple[Mapping[str, object], ...] = ()


@dataclass(frozen=True)
class CoverageVerification:
    """Result returned by the trusted, existing RE-001 receipt verifier."""

    receipt_ref: str
    scope_id: str
    authenticated: bool
    inventory_digest_valid: bool
    pagination_complete: bool
    omitted_surfaces: int
    uninspected_surfaces: int
    independently_validated: bool


class ContextLoader(Protocol):
    def __call__(self) -> ReleaseContext: ...


class ReceiptVerifier(Protocol):
    def __call__(self, receipt_ref: str, expected_scope_id: str) -> CoverageVerification: ...


class AuditEventWriter(Protocol):
    """Adapter to the existing DR-01 / RE-005 / audit event writer."""

    def __call__(self, event: Mapping[str, object]) -> str: ...


@dataclass(frozen=True)
class ReleaseGateResult:
    response_id: str
    candidate_sha256: str
    task_id: str | None
    scope_id: str
    caller_ref: str | None
    coverage_verified: bool
    report: RepetitionReport
    release_allowed: bool
    decision: str
    reason: str
    audit_ref: str

    def to_dict(self) -> dict[str, object]:
        result = asdict(self)
        result["report"] = self.report.to_dict()
        return result


class ReleaseGateUnavailable(RuntimeError):
    """Raised when authoritative context, receipt verification, or audit is unavailable."""


class ResponseReleaseBlocked(RuntimeError):
    """Raised when PETE-REPEATS does not authorize response release."""


def _validate_context(context: object) -> ReleaseContext:
    if not isinstance(context, ReleaseContext):
        raise ReleaseGateUnavailable("context adapter returned an invalid snapshot")
    if not isinstance(context.scope_id, str) or not context.scope_id.strip():
        raise ReleaseGateUnavailable("authoritative scope identity is missing")
    if context.task_id is not None and (
        not isinstance(context.task_id, str) or not context.task_id.strip()
    ):
        raise ReleaseGateUnavailable("task identity is malformed")
    for flag in (
        context.task_state_mismatch,
        context.explicit_repeat,
        context.correction_intent,
    ):
        if not isinstance(flag, bool):
            raise ReleaseGateUnavailable("task/override state is not a verified boolean")
    if not isinstance(context.exposures, tuple):
        raise ReleaseGateUnavailable("exposure inventory must be an immutable tuple")

    seen: dict[str, tuple[str, str]] = {}
    for exposure in context.exposures:
        if not isinstance(exposure, Exposure):
            raise ReleaseGateUnavailable("exposure inventory contains an invalid record")
        if (
            not isinstance(exposure.exposure_id, str) or not exposure.exposure_id.strip()
            or not isinstance(exposure.content, str) or not exposure.content.strip()
            or not isinstance(exposure.source_ref, str) or not exposure.source_ref.strip()
            or not isinstance(exposure.status, str) or not exposure.status.strip()
        ):
            raise ReleaseGateUnavailable(
                "exposure inventory has a missing source identity, content, or status"
            )
        identity = exposure.exposure_id
        fingerprint = (exposure.source_ref, exposure.content)
        if identity in seen and seen[identity] != fingerprint:
            raise ReleaseGateUnavailable("conflicting records share one exposure identity")
        seen[identity] = fingerprint

    if context.correction_intent and (
        not isinstance(context.correction_ref, str) or not context.correction_ref.strip()
    ):
        raise ReleaseGateUnavailable("correction intent has no authoritative correction reference")
    if context.caller_ref is not None and (
        not isinstance(context.caller_ref, str) or not context.caller_ref.strip()
    ):
        raise ReleaseGateUnavailable("caller reference is malformed")
    if not isinstance(context.semantic_candidates, tuple):
        raise ReleaseGateUnavailable("semantic candidates must be an immutable tuple")
    return context


def _coverage_is_verified(
    context: ReleaseContext,
    verifier: ReceiptVerifier,
) -> bool:
    ref = context.coverage_receipt_ref
    if not isinstance(ref, str) or not ref.strip():
        return False
    try:
        result = verifier(ref, context.scope_id)
    except Exception as exc:
        raise ReleaseGateUnavailable("authoritative coverage verification failed") from exc
    return (
        isinstance(result, CoverageVerification)
        and result.receipt_ref == ref
        and result.scope_id == context.scope_id
        and result.authenticated is True
        and result.inventory_digest_valid is True
        and result.pagination_complete is True
        and result.omitted_surfaces == 0
        and result.uninspected_surfaces == 0
        and result.independently_validated is True
    )


def evaluate_before_release(
    candidate: str,
    *,
    response_id: str,
    context_loader: ContextLoader,
    receipt_verifier: ReceiptVerifier,
    audit_writer: AuditEventWriter,
) -> ReleaseGateResult:
    """Evaluate and durably report a candidate before it can be released.

    R0 is granted only for an explicit, valid repeat/correction override or a
    no-match result backed by an authenticated, complete, independently
    validated RE-001 coverage receipt. Any R1-R4 outcome remains blocked.
    """
    if not isinstance(response_id, str) or not response_id.strip():
        raise ReleaseGateUnavailable("stable response_id is required")
    if not isinstance(candidate, str) or not candidate.strip():
        raise ReleaseGateUnavailable("candidate response is empty or invalid")

    try:
        context = _validate_context(context_loader())
    except ReleaseGateUnavailable:
        raise
    except Exception as exc:
        raise ReleaseGateUnavailable("authoritative DingoOS context is unavailable") from exc

    verified = False
    if not context.explicit_repeat and not context.correction_intent and not context.task_state_mismatch:
        verified = _coverage_is_verified(context, receipt_verifier)

    try:
        report = evaluate_response(
            candidate,
            context.exposures,
            current_task_id=context.task_id,
            task_state_mismatch=context.task_state_mismatch,
            explicit_repeat=context.explicit_repeat,
            correction_intent=context.correction_intent,
            correction_ref=context.correction_ref,
            coverage_complete=verified,
            coverage_receipt_ref=context.coverage_receipt_ref if verified else None,
            semantic_candidates=context.semantic_candidates,
        )
    except Exception as exc:
        raise ReleaseGateUnavailable("deterministic repetition evaluation failed") from exc

    # The core evaluator deliberately never trusts caller-supplied coverage.
    # Only this adapter may promote a complete, authenticated no-match result.
    if (
        verified
        and report.level == "R1"
        and not report.matches
        and not context.semantic_candidates
        and not context.explicit_repeat
        and not context.correction_intent
        and not context.task_state_mismatch
    ):
        report = replace(
            report,
            level="R0",
            decision="ALLOW",
            reason=(
                "No lexical duplicate found in an authenticated, complete, "
                "independently validated exposure inventory."
            ),
            limitations=report.limitations + (
                "Coverage was authenticated by the injected DingoOS RE-001 verifier for the exact task scope.",
            ),
        )

    candidate_sha256 = hashlib.sha256(candidate.encode("utf-8")).hexdigest()
    event: dict[str, object] = {
        "protocol_id": report.protocol_id,
        "protocol_version": report.protocol_version,
        "response_id": response_id,
        "candidate_sha256": candidate_sha256,
        "task_id": context.task_id,
        "scope_id": context.scope_id,
        "caller_ref": context.caller_ref,
        "coverage_verified": verified,
        "coverage_receipt_ref": context.coverage_receipt_ref if verified else None,
        "level": report.level,
        "decision": report.decision,
        "report": report.to_dict(),
    }
    try:
        audit_ref = audit_writer(event)
    except Exception as exc:
        raise ReleaseGateUnavailable("existing DingoOS audit writer failed") from exc
    if not isinstance(audit_ref, str) or not audit_ref.strip():
        raise ReleaseGateUnavailable("existing DingoOS audit writer returned no evidence reference")

    allowed = report.level == "R0" and report.decision == "ALLOW"
    return ReleaseGateResult(
        response_id=response_id,
        candidate_sha256=candidate_sha256,
        task_id=context.task_id,
        scope_id=context.scope_id,
        caller_ref=context.caller_ref,
        coverage_verified=verified,
        report=report,
        release_allowed=allowed,
        decision=report.decision,
        reason=report.reason,
        audit_ref=audit_ref,
    )


def assert_response_release_allowed(result: ReleaseGateResult) -> None:
    """Hard release guard: only an audited R0/ALLOW result passes."""
    valid = (
        isinstance(result, ReleaseGateResult)
        and result.report.level == "R0"
        and result.report.decision == "ALLOW"
        and result.release_allowed is True
        and isinstance(result.audit_ref, str)
        and bool(result.audit_ref.strip())
    )
    if not valid:
        reason = result.reason if isinstance(result, ReleaseGateResult) else "invalid gate result"
        raise ResponseReleaseBlocked(reason)
