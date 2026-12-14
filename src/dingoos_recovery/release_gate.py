"""Fail-closed response-release adapter for PETE-REPEATS.

The adapter owns no history, task state, receipt trust root, or persistence.
It consumes authoritative inputs through injected DingoOS-owned providers.
Until those providers are wired at the real release boundary, this module
is executable in tests but is not evidence of live platform enforcement.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Callable, Protocol

from .repetition import Exposure, RepetitionReport, evaluate_response


@dataclass(frozen=True)
class ReleaseContext:
    """Snapshot returned by the existing authoritative DingoOS context adapter."""

    exposures: tuple[Exposure, ...]
    task_id: str | None
    scope_id: str
    coverage_receipt_ref: str | None
    task_state_mismatch: bool = False
    explicit_repeat: bool = False
    correction_intent: bool = False
    correction_ref: str | None = None


@dataclass(frozen=True)
class CoverageVerification:
    """Result from the existing trusted RE-001 receipt verifier.

    This value is trusted only when returned by the injected verifier adapter;
    caller-supplied booleans or receipt strings are never accepted as proof.
    """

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


@dataclass(frozen=True)
class ReleaseGateResult:
    report: RepetitionReport | None
    release_allowed: bool
    decision: str
    reason: str


class ReleaseGateUnavailable(RuntimeError):
    """Raised when authoritative context or receipt verification is unavailable."""


class ResponseReleaseBlocked(RuntimeError):
    """Raised when PETE-REPEATS does not authorize release."""


def _coverage_is_verified(
    context: ReleaseContext,
    verifier: ReceiptVerifier,
) -> bool:
    ref = context.coverage_receipt_ref
    if not isinstance(ref, str) or not ref.strip() or not context.scope_id.strip():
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
    context_loader: ContextLoader,
    receipt_verifier: ReceiptVerifier,
) -> ReleaseGateResult:
    """Evaluate a candidate against authoritative context before release.

    Missing providers, malformed snapshots, verifier errors and incomplete
    receipts fail closed. Semantic retrieval remains advisory via the core
    evaluator; it can never independently authorize or suppress a response.
    """
    try:
        context = context_loader()
    except Exception as exc:
        raise ReleaseGateUnavailable("authoritative DingoOS context is unavailable") from exc
    if not isinstance(context, ReleaseContext):
        raise ReleaseGateUnavailable("context adapter returned an invalid snapshot")

    verified = False
    if not context.explicit_repeat and not context.correction_intent and not context.task_state_mismatch:
        verified = _coverage_is_verified(context, receipt_verifier)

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
    )

    # The core screening API deliberately treats caller coverage as unverified.
    # Only this adapter, after trusted receipt verification, can promote a
    # genuine no-match to R0. Matches and higher-priority controls are unchanged.
    if (
        verified
        and report.level == "R1"
        and not report.matches
        and not any("semantic" in item.lower() for item in report.limitations)
        and not context.explicit_repeat
        and not context.correction_intent
    ):
        report = replace(
            report,
            level="R0",
            decision="ALLOW",
            reason="No lexical duplicate found in an authenticated, complete, independently validated exposure inventory.",
            limitations=report.limitations + (
                "Coverage was authenticated by the injected DingoOS RE-001 verifier for the exact task scope.",
            ),
        )

    allowed = report.level == "R0" and report.decision == "ALLOW"
    return ReleaseGateResult(
        report=report,
        release_allowed=allowed,
        decision=report.decision,
        reason=report.reason,
    )


def assert_response_release_allowed(result: ReleaseGateResult) -> None:
    """Hard release guard: every non-R0 result must stop the release path."""
    if not isinstance(result, ReleaseGateResult) or not result.release_allowed:
        reason = result.reason if isinstance(result, ReleaseGateResult) else "invalid gate result"
        raise ResponseReleaseBlocked(reason)
