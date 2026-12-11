from dingoos_recovery.repetition import Exposure, evaluate_response, normalize_text


PRIOR = (
    "DingoOS must preserve original source material, verify claims independently, "
    "and continue from the last verified task state."
)


def test_normalization_does_not_mutate_source_and_ignores_case_punctuation():
    assert normalize_text("DingoOS — VERIFY!") == "dingoos verify"


def test_new_response_is_allowed():
    report = evaluate_response("The next action is to inspect the effecting call path.", [])
    assert (report.level, report.decision) == ("R0", "ALLOW")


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
    assert (report.level, report.decision) == ("R0", "ALLOW")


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
