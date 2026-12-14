import hashlib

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
        caller_ref="ddep:response-boundary",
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


class AuditSink:
    def __init__(self):
        self.events = []

    def __call__(self, event):
        self.events.append(dict(event))
        return f"audit://event/{len(self.events)}"


def evaluate(candidate, ctx=None, verifier=verified_receipt, sink=None, **kwargs):
    audit = sink or AuditSink()
    result = evaluate_before_release(
        candidate,
        response_id="response-001",
        context_loader=lambda: ctx or context(),
        receipt_verifier=verifier,
        audit_writer=audit,
    )
    return result, audit, kwargs


def test_authenticated_complete_no_match_is_allowed_and_audited():
    result, sink, _ = evaluate("A novel response.")
    assert (result.report.level, result.decision, result.release_allowed) == ("R0", "ALLOW", True)
    assert result.coverage_verified is True
    assert result.audit_ref == "audit://event/1"
    assert len(sink.events) == 1
    assert_response_release_allowed(result)


def test_audit_event_contains_hash_and_references_but_not_candidate_text():
    candidate = "A novel response with private content."
    result, sink, _ = evaluate(candidate)
    event = sink.events[0]
    assert event["candidate_sha256"] == hashlib.sha256(candidate.encode("utf-8")).hexdigest()
    assert event["response_id"] == "response-001"
    assert event["task_id"] == "task-1"
    assert event["scope_id"] == "scope-1"
    assert event["caller_ref"] == "ddep:response-boundary"
    assert candidate not in repr(event)
    assert result.to_dict()["audit_ref"] == "audit://event/1"


def test_unverified_receipt_fails_closed_even_if_reference_exists():
    result, _, _ = evaluate(
        "A novel response.",
        verifier=lambda ref, scope: CoverageVerification(
            ref, scope, True, True, True, 0, 0, False
        ),
    )
    assert (result.report.level, result.decision, result.release_allowed) == ("R1", "REVIEW", False)
    with pytest.raises(ResponseReleaseBlocked):
        assert_response_release_allowed(result)


def test_wrong_scope_receipt_fails_closed():
    result, _, _ = evaluate(
        "A novel response.",
        verifier=lambda ref, scope: verified_receipt(ref, "different-scope"),
    )
    assert (result.report.level, result.decision, result.release_allowed) == ("R1", "REVIEW", False)


def test_exact_duplicate_is_blocked_even_with_verified_coverage():
    result, _, _ = evaluate(
        PRIOR,
        ctx=context(exposures=(Exposure("prior-1", PRIOR, source_ref="snowflake:obj-1"),)),
    )
    assert (result.report.level, result.decision, result.release_allowed) == ("R2", "REVISE", False)
    assert result.report.matches[0].source_ref == "snowflake:obj-1"


def test_completed_task_regression_routes_to_continuation():
    result, _, _ = evaluate(
        PRIOR,
        ctx=context(exposures=(Exposure("prior-1", PRIOR, task_id="task-1", status="ACCEPTED",
                                         source_ref="snowflake:obj-2"),)),
    )
    assert (result.report.level, result.decision, result.release_allowed) == ("R3", "CONTINUE", False)


def test_scope_mismatch_has_priority_over_repeat_override():
    result, _, _ = evaluate(
        PRIOR,
        ctx=context(task_state_mismatch=True, explicit_repeat=True),
    )
    assert (result.report.level, result.decision, result.release_allowed) == ("R4", "CONTINUE", False)


def test_explicit_repeat_is_allowed_without_receipt_lookup():
    result, _, _ = evaluate(
        PRIOR,
        ctx=context(explicit_repeat=True),
        verifier=lambda *_: pytest.fail("receipt lookup is unnecessary for explicit repeat"),
    )
    assert (result.report.level, result.decision, result.release_allowed) == ("R0", "ALLOW", True)


def test_correction_requires_reference_and_can_repeat_prior_content():
    result, _, _ = evaluate(
        PRIOR,
        ctx=context(
            exposures=(Exposure("wrong-1", PRIOR, source_ref="snowflake:wrong-1"),),
            correction_intent=True,
            correction_ref="correction:issue-1#event-2",
        ),
        verifier=lambda *_: pytest.fail("receipt lookup is unnecessary for sourced correction"),
    )
    assert (result.report.level, result.decision, result.release_allowed) == ("R0", "ALLOW", True)


def test_context_failure_is_a_hard_gate_failure():
    with pytest.raises(ReleaseGateUnavailable):
        evaluate_before_release(
            "Candidate",
            response_id="response-001",
            context_loader=lambda: (_ for _ in ()).throw(RuntimeError("offline")),
            receipt_verifier=verified_receipt,
            audit_writer=AuditSink(),
        )


def test_verifier_failure_is_a_hard_gate_failure():
    with pytest.raises(ReleaseGateUnavailable):
        evaluate_before_release(
            "Candidate",
            response_id="response-001",
            context_loader=lambda: context(),
            receipt_verifier=lambda *_: (_ for _ in ()).throw(RuntimeError("offline")),
            audit_writer=AuditSink(),
        )


def test_audit_writer_failure_prevents_release():
    with pytest.raises(ReleaseGateUnavailable):
        evaluate_before_release(
            "Candidate",
            response_id="response-001",
            context_loader=lambda: context(),
            receipt_verifier=verified_receipt,
            audit_writer=lambda _: (_ for _ in ()).throw(RuntimeError("audit unavailable")),
        )


def test_audit_writer_must_return_an_evidence_reference():
    with pytest.raises(ReleaseGateUnavailable):
        evaluate_before_release(
            "Candidate",
            response_id="response-001",
            context_loader=lambda: context(),
            receipt_verifier=verified_receipt,
            audit_writer=lambda _: "",
        )


def test_missing_exposure_source_ref_fails_closed():
    with pytest.raises(ReleaseGateUnavailable, match="missing source identity"):
        evaluate_before_release(
            "Candidate",
            response_id="response-001",
            context_loader=lambda: context(exposures=(Exposure("prior-1", PRIOR),)),
            receipt_verifier=verified_receipt,
            audit_writer=AuditSink(),
        )


def test_conflicting_exposure_ids_fail_closed():
    with pytest.raises(ReleaseGateUnavailable, match="conflicting records"):
        evaluate_before_release(
            "Candidate",
            response_id="response-001",
            context_loader=lambda: context(exposures=(
                Exposure("prior-1", PRIOR, source_ref="source:a"),
                Exposure("prior-1", "different", source_ref="source:b"),
            )),
            receipt_verifier=verified_receipt,
            audit_writer=AuditSink(),
        )


def test_semantic_candidate_is_advisory_and_never_auto_allows():
    result, _, _ = evaluate(
        "Different wording, different answer.",
        ctx=context(semantic_candidates=({"exposure_id": "maybe-1", "score": 0.99},)),
    )
    assert (result.report.level, result.decision, result.release_allowed) == ("R1", "REVIEW", False)


def test_stable_inputs_produce_stable_gate_decision_and_report():
    result_a, _, _ = evaluate("A novel response.")
    result_b, _, _ = evaluate("A novel response.")
    assert result_a.candidate_sha256 == result_b.candidate_sha256
    assert result_a.report.to_dict() == result_b.report.to_dict()
    assert (result_a.decision, result_a.release_allowed) == (result_b.decision, result_b.release_allowed)


def test_empty_or_missing_stable_response_id_fails_closed():
    with pytest.raises(ReleaseGateUnavailable, match="response_id"):
        evaluate_before_release(
            "Candidate",
            response_id="",
            context_loader=lambda: context(),
            receipt_verifier=verified_receipt,
            audit_writer=AuditSink(),
        )


def test_non_allow_decision_cannot_pass_release_guard():
    result, _, _ = evaluate(
        "Candidate",
        verifier=lambda *_: CoverageVerification(
            "receipt:task-1", "scope-1", True, True, False, 0, 0, True
        ),
    )
    with pytest.raises(ResponseReleaseBlocked):
        assert_response_release_allowed(result)
