from dingoos_recovery.repetition import Exposure, evaluate_response, normalize_text


PRIOR = (
    "DingoOS must preserve original source material, verify claims independently, "
    "and continue from the last verified task state."
)


def test_normalization_does_not_mutate_source_and_ignores_case_punctuation():
    assert normalize_text("DingoOS — VERIFY!") == "dingoos verify"


def test_new_response_is_allowed():
    report = evaluate_response(
        "The next action is to inspect the effecting call path.", [],
        coverage_complete=True,
        coverage_receipt_ref="coverage:conversation+library:2026-12-12T00:00Z",
    )
    assert (report.level, report.decision) == ("R1", "REVIEW")
    assert report.coverage_complete
    assert report.coverage_receipt_ref == "coverage:conversation+library:2026-12-12T00:00Z"
    assert any("UNVERIFIED" in item for item in report.limitations)


def test_exact_repeat_is_flagged_for_revision():
    report = evaluate_response(PRIOR, [Exposure("answer-1", PRIOR, source_ref="conversation:1")])
    assert (report.level, report.decision) == ("R2", "REVISE")
    assert report.matches[0].match_kind == "EXACT"
    assert report.matches[0].source_ref == "conversation:1"


def test_near_verbatim_repeat_is_flagged():
    candidate = PRIOR + " The original record remains unchanged."
    prior = PRIOR + " The original record remains unchanged and traceable."
    report = evaluate_response(candidate, [Exposure("answer-2", prior)])
    assert report.level in {"R1", "R2"}
    assert report.matches


def test_completed_same_task_repeat_routes_to_continuation():
    report = evaluate_response(
        PRIOR,
        [Exposure("deliverable-1", PRIOR, task_id="task-7", status="ACCEPTED")],
        current_task_id="task-7",
    )
    assert (report.level, report.decision) == ("R3", "CONTINUE")


def test_authoritative_scope_mismatch_has_highest_priority():
    report = evaluate_response(
        PRIOR, [Exposure("answer-1", PRIOR)],
        task_state_mismatch=True,
    )
    assert (report.level, report.decision) == ("R4", "CONTINUE")


def test_explicit_user_request_to_repeat_overrides_suppression():
    report = evaluate_response(
        PRIOR, [Exposure("answer-1", PRIOR)], explicit_repeat=True,
    )
    assert (report.level, report.decision) == ("R0", "ALLOW")
    assert report.explicit_repeat


def test_semantic_retrieval_signal_is_review_only_not_auto_blocked():
    report = evaluate_response(
        "A genuinely different answer with different wording and content.",
        [],
        semantic_candidates=[{"exposure_id": "maybe-1", "score": 0.94}],
    )
    assert (report.level, report.decision) == ("R1", "REVIEW")
    assert not report.matches


def test_incomplete_or_invalid_exposures_are_not_fabricated_into_matches():
    report = evaluate_response(
        "A new response.",
        [{"exposure_id": "", "content": "ignored"}, {"exposure_id": "x", "content": ""}],
    )
    assert (report.level, report.decision) == ("R1", "REVIEW")


def test_thresholds_are_validated():
    import pytest
    with pytest.raises(ValueError):
        evaluate_response("text", [], near_duplicate_threshold=1.1)


def test_report_is_machine_serializable_and_identifies_protocol():
    report = evaluate_response(PRIOR, [Exposure("answer-1", PRIOR)])
    encoded = report.to_dict()
    assert encoded["protocol_id"] == "PETE-REPEATS"
    assert encoded["protocol_version"] == "0.1.0"
    assert encoded["matches"][0]["exposure_id"] == "answer-1"



def test_delivered_exposure_is_not_mistaken_for_completed_task():
    report = evaluate_response(
        PRIOR,
        [Exposure("answer-1", PRIOR, task_id="task-7", status="DELIVERED")],
        current_task_id="task-7",
    )
    assert (report.level, report.decision) == ("R2", "REVISE")


def test_punctuation_only_candidate_is_rejected_after_normalization():
    import pytest
    with pytest.raises(ValueError, match="comparable text"):
        evaluate_response("!!! — …", [])


def test_correction_intent_allows_necessary_repetition_with_source_reference():
    report = evaluate_response(
        PRIOR,
        [Exposure("wrong-answer", PRIOR, task_id="task-7", status="ACCEPTED")],
        current_task_id="task-7",
        correction_intent=True,
        correction_ref="correction:issue-101#event-4",
    )
    assert (report.level, report.decision) == ("R0", "ALLOW")
    assert any("correction:issue-101#event-4" in item for item in report.limitations)


def test_correction_intent_requires_source_reference():
    import pytest
    with pytest.raises(ValueError, match="correction_ref"):
        evaluate_response(PRIOR, [], correction_intent=True)


def test_scope_mismatch_overrides_explicit_repeat_and_correction():
    report = evaluate_response(
        PRIOR,
        [Exposure("answer-1", PRIOR)],
        task_state_mismatch=True,
        explicit_repeat=True,
        correction_intent=True,
        correction_ref="correction:issue-101#event-5",
    )
    assert (report.level, report.decision) == ("R4", "CONTINUE")


def test_near_duplicate_threshold_cannot_be_looser_than_overlap_threshold():
    import pytest
    with pytest.raises(ValueError, match="greater than or equal"):
        evaluate_response(
            "candidate text", [],
            near_duplicate_threshold=0.60,
            overlap_threshold=0.70,
        )



def test_incomplete_exposure_coverage_cannot_return_no_repeat_allow():
    report = evaluate_response("A candidate with no matching supplied exposure.", [])
    assert (report.level, report.decision) == ("R1", "REVIEW")
    assert report.coverage_complete is False
    assert any("not evidence of no repetition" in item for item in report.limitations)


def test_complete_exposure_coverage_requires_a_receipt_reference():
    import pytest
    with pytest.raises(ValueError, match="coverage_receipt_ref"):
        evaluate_response("A candidate response.", [], coverage_complete=True)


def test_complete_coverage_is_bound_to_receipt_in_machine_report():
    report = evaluate_response(
        "A genuinely new answer.",
        [],
        coverage_complete=True,
        coverage_receipt_ref="coverage:inventory-001",
    )
    assert (report.level, report.decision) == ("R1", "REVIEW")
    assert report.coverage_complete
    assert report.coverage_receipt_ref == "coverage:inventory-001"
    assert any("does not authenticate receipt identity" in item for item in report.limitations)


def test_forged_looking_global_receipt_reference_cannot_authorize_allow():
    report = evaluate_response(
        "A candidate with no matching supplied exposure.",
        [],
        coverage_complete=True,
        coverage_receipt_ref="signed://globally-complete/attested/verified",
    )
    assert (report.level, report.decision) == ("R1", "REVIEW")
    assert "UNVERIFIED" in " ".join(report.limitations)

