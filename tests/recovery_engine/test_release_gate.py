import pytest

from dingoos_recovery.repetition import Exposure
from dingoos_recovery.release_gate import (
    CoverageVerification,
    ReleaseContext,
    ReleaseGateUnavailable,
    ResponseReleaseBlocked,
    assert_response_release_allowed,
    evaluate_before_release,
)


PRIOR = "DingoOS preserves source provenance and resumes from verified task state."


def context(**overrides):
    values = dict(
        exposures=(),
        task_id="task-1",
        scope_id="scope-1",
        coverage_receipt_ref="receipt:task-1",
    )
    values.update(overrides)
    return ReleaseContext(**values)


def verified_receipt(ref, scope):
    return CoverageVerification(
        receipt_ref=ref,
        scope_id=scope,
        authenticated=True,
        inventory_digest_valid=True,
        pagination_complete=True,
        omitted_surfaces=0,
        uninspected_surfaces=0,
        independently_validated=True,
    )


def test_authenticated_complete_no_match_is_allowed():
    result = evaluate_before_release(
        "A novel response.",
        context_loader=lambda: context(),
        receipt_verifier=verified_receipt,
    )
    assert (result.report.level, result.decision, result.release_allowed) == ("R0", "ALLOW", True)
    assert_response_release_allowed(result)


def test_unverified_receipt_fails_closed_even_if_reference_exists():
    result = evaluate_before_release(
        "A novel response.",
        context_loader=lambda: context(),
        receipt_verifier=lambda ref, scope: CoverageVerification(
            ref, scope, True, True, True, 0, 0, False
        ),
    )
    assert (result.report.level, result.decision, result.release_allowed) == ("R1", "REVIEW", False)


def test_wrong_scope_receipt_fails_closed():
    result = evaluate_before_release(
        "A novel response.",
        context_loader=lambda: context(),
        receipt_verifier=lambda ref, scope: verified_receipt(ref, "different-scope"),
    )
    assert (result.report.level, result.decision, result.release_allowed) == ("R1", "REVIEW", False)


def test_exact_duplicate_is_blocked_even_with_verified_coverage():
    result = evaluate_before_release(
        PRIOR,
        context_loader=lambda: context(exposures=(Exposure("prior-1", PRIOR, source_ref="snowflake:obj-1"),)),
        receipt_verifier=verified_receipt,
    )
    assert (result.report.level, result.decision, result.release_allowed) == ("R2", "REVISE", False)
    assert result.report.matches[0].source_ref == "snowflake:obj-1"


def test_completed_task_regression_routes_to_continuation():
    result = evaluate_before_release(
        PRIOR,
        context_loader=lambda: context(
            exposures=(Exposure("prior-1", PRIOR, task_id="task-1", status="ACCEPTED"),)
        ),
        receipt_verifier=verified_receipt,
    )
    assert (result.report.level, result.decision, result.release_allowed) == ("R3", "CONTINUE", False)


def test_scope_mismatch_has_priority_over_repeat_override():
    result = evaluate_before_release(
        PRIOR,
        context_loader=lambda: context(task_state_mismatch=True, explicit_repeat=True),
        receipt_verifier=verified_receipt,
    )
    assert (result.report.level, result.decision, result.release_allowed) == ("R4", "CONTINUE", False)


def test_explicit_repeat_is_allowed_without_duplicate_suppression():
    result = evaluate_before_release(
        PRIOR,
        context_loader=lambda: context(explicit_repeat=True),
        receipt_verifier=lambda *_: pytest.fail("receipt lookup is unnecessary for explicit repeat"),
    )
    assert (result.report.level, result.decision, result.release_allowed) == ("R0", "ALLOW", True)


def test_correction_requires_reference_and_can_repeat_prior_content():
    result = evaluate_before_release(
        PRIOR,
        context_loader=lambda: context(
            exposures=(Exposure("wrong-1", PRIOR),),
            correction_intent=True,
            correction_ref="correction:issue-1#event-2",
        ),
        receipt_verifier=lambda *_: pytest.fail("receipt lookup is unnecessary for sourced correction"),
    )
    assert (result.report.level, result.decision, result.release_allowed) == ("R0", "ALLOW", True)


def test_context_failure_is_a_hard_gate_failure():
    with pytest.raises(ReleaseGateUnavailable):
        evaluate_before_release(
            "Candidate",
            context_loader=lambda: (_ for _ in ()).throw(RuntimeError("offline")),
            receipt_verifier=verified_receipt,
        )


def test_verifier_failure_is_a_hard_gate_failure():
    with pytest.raises(ReleaseGateUnavailable):
        evaluate_before_release(
            "Candidate",
            context_loader=lambda: context(),
            receipt_verifier=lambda *_: (_ for _ in ()).throw(RuntimeError("offline")),
        )


def test_non_allow_decision_cannot_pass_release_guard():
    result = evaluate_before_release(
        "Candidate",
        context_loader=lambda: context(),
        receipt_verifier=lambda *_: CoverageVerification(
            "receipt:task-1", "scope-1", True, True, False, 0, 0, True
        ),
    )
    with pytest.raises(ResponseReleaseBlocked):
        assert_response_release_allowed(result)
