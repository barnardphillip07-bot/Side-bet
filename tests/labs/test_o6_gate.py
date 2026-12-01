"""Synthetic adversarial tests for the O6 policy gate.

These tests verify decision-policy behaviour only. They do not demonstrate
empirical innovation, validate statistical methods, authenticate evidence, or
establish C5PO independence.
"""
import pytest

from dingoos_labs.o6_gate import (
    BLOCKED,
    FAIL,
    INCONCLUSIVE,
    NOT_APPLICABLE,
    PASS,
    GateControl,
    O6EvaluationEvidence,
    O6GateInputError,
    O6Protocol,
    evaluate_o6,
    REQUIRED_CONTROLS,
)


def make_protocol(*, calibration_required=True, minimum_units=20):
    return O6Protocol(
        protocol_id="O6-PROT-001",
        candidate_id="candidate-A",
        baseline_id="baseline-B",
        primary_metric="paired_loss_improvement",
        metric_unit="loss_units",
        evaluation_unit="learner",
        generalisation_scope="TARGET_POPULATION",
        target_population="defined learner population age 10-12 in the specified use setting",
        sampling_frame_ref="frame://study-buddy/sample-frame-001",
        multiplicity_family="O6-CONFIRMATORY-FAMILY-001",
        delta_min=0.05,
        min_independent_units=minimum_units,
        calibration_required=calibration_required,
    )


def make_controls(overrides=None, *, calibration_required=True):
    overrides = overrides or {}
    controls = {}
    for name in REQUIRED_CONTROLS:
        status = PASS
        if name == "calibration" and not calibration_required:
            status = NOT_APPLICABLE
        status = overrides.get(name, status)
        controls[name] = GateControl(
            status=status,
            evidence_refs=(f"evidence://{name}/record-001",),
            rationale=f"Synthetic test fixture for {name}",
        )
    return controls


def make_evidence(
    *,
    estimate=0.10,
    lower=0.07,
    upper=0.13,
    n=40,
    controls=None,
    familywise_adjusted=True,
    family_confidence_level=0.95,
    multiplicity_family="O6-CONFIRMATORY-FAMILY-001",
    primary_metric="paired_loss_improvement",
    metric_unit="loss_units",
    evaluation_unit="learner",
    generalisation_scope="TARGET_POPULATION",
    target_population="defined learner population age 10-12 in the specified use setting",
    sampling_frame_ref="frame://study-buddy/sample-frame-001",
):
    return O6EvaluationEvidence(
        protocol_id="O6-PROT-001",
        candidate_id="candidate-A",
        baseline_id="baseline-B",
        primary_metric=primary_metric,
        metric_unit=metric_unit,
        evaluation_unit=evaluation_unit,
        generalisation_scope=generalisation_scope,
        target_population=target_population,
        sampling_frame_ref=sampling_frame_ref,
        multiplicity_family=multiplicity_family,
        family_confidence_level=family_confidence_level,
        estimate_delta=estimate,
        lower_confidence_bound=lower,
        upper_confidence_bound=upper,
        n_independent_units=n,
        confidence_method="synthetic-familywise-method-v1",
        familywise_adjusted=familywise_adjusted,
        controls=controls or make_controls(),
    )


def test_positive_control_passes_only_when_all_controls_and_lcb_pass():
    decision = evaluate_o6(make_protocol(), make_evidence())
    assert decision.status == PASS
    assert decision.lower_confidence_bound > decision.delta_min


# OIC-SYN-001: candidate exactly equals baseline.
def test_equal_candidate_and_baseline_fail_skill_gate():
    decision = evaluate_o6(
        make_protocol(),
        make_evidence(estimate=0.0, lower=0.0, upper=0.0),
    )
    assert decision.status == FAIL


# OIC-SYN-002: candidate is worse than baseline.
def test_worse_candidate_fails_skill_gate():
    decision = evaluate_o6(
        make_protocol(),
        make_evidence(estimate=-0.05, lower=-0.08, upper=-0.02),
    )
    assert decision.status == FAIL


# OIC-SYN-003: point estimate improves, but adjusted lower bound is not > delta_min.
def test_point_improvement_without_practical_lcb_is_inconclusive():
    decision = evaluate_o6(
        make_protocol(),
        make_evidence(estimate=0.08, lower=0.03, upper=0.12),
    )
    assert decision.status == INCONCLUSIVE


# OIC-SYN-004: repeated selection on the locked holdout is not acceptable.
def test_locked_holdout_selection_leak_fails():
    controls = make_controls({"locked_test_custody": FAIL})
    decision = evaluate_o6(make_protocol(), make_evidence(controls=controls))
    assert decision.status == FAIL


# OIC-SYN-005: treating repeated learner rows as independent is rejected.
def test_iid_analysis_on_clustered_learners_fails_control():
    controls = make_controls({"statistical_method": FAIL})
    decision = evaluate_o6(make_protocol(), make_evidence(controls=controls))
    assert decision.status == FAIL


# OIC-SYN-006: test outcomes influence preprocessing or tuning.
def test_preprocessing_leak_fails_split_integrity():
    controls = make_controls({"split_integrity": FAIL})
    decision = evaluate_o6(make_protocol(), make_evidence(controls=controls))
    assert decision.status == FAIL


# OIC-SYN-007: excessive interval width is rejected by calibration/utility review.
def test_excessively_wide_prediction_intervals_fail_calibration_control():
    controls = make_controls({"calibration": FAIL})
    decision = evaluate_o6(make_protocol(), make_evidence(controls=controls))
    assert decision.status == FAIL


# OIC-SYN-008: under-covering or overconfident intervals fail.
def test_undercovering_intervals_fail_calibration_control():
    controls = make_controls({"calibration": FAIL})
    decision = evaluate_o6(make_protocol(), make_evidence(controls=controls))
    assert decision.status == FAIL


# OIC-SYN-009: uncertainty evidence missing when required blocks acceptance.
def test_missing_required_uncertainty_is_blocked():
    controls = make_controls({"calibration": BLOCKED})
    decision = evaluate_o6(make_protocol(), make_evidence(controls=controls))
    assert decision.status == BLOCKED


# OIC-SYN-010: complexity is not justified.
def test_unjustified_complexity_fails():
    controls = make_controls({"complexity": FAIL})
    decision = evaluate_o6(make_protocol(), make_evidence(controls=controls))
    assert decision.status == FAIL


# OIC-SYN-011: caller-supplied reviewer ID without independent identity assurance.
def test_missing_independent_identity_attestation_blocks():
    controls = make_controls({"independent_identity": BLOCKED})
    decision = evaluate_o6(make_protocol(), make_evidence(controls=controls))
    assert decision.status == BLOCKED


# OIC-SYN-012: candidate and baseline are not fairly comparable.
def test_incomparable_candidate_and_baseline_fail():
    controls = make_controls({"baseline_comparability": FAIL})
    decision = evaluate_o6(make_protocol(), make_evidence(controls=controls))
    assert decision.status == FAIL


# OIC-SYN-013: malformed or mismatched evaluation records are rejected.
def test_mismatched_protocol_identity_is_rejected():
    evidence = make_evidence()
    evidence = O6EvaluationEvidence(
        protocol_id="OTHER-PROTOCOL",
        candidate_id=evidence.candidate_id,
        baseline_id=evidence.baseline_id,
        primary_metric=evidence.primary_metric,
        metric_unit=evidence.metric_unit,
        evaluation_unit=evidence.evaluation_unit,
        generalisation_scope=evidence.generalisation_scope,
        target_population=evidence.target_population,
        sampling_frame_ref=evidence.sampling_frame_ref,
        multiplicity_family=evidence.multiplicity_family,
        family_confidence_level=evidence.family_confidence_level,
        estimate_delta=evidence.estimate_delta,
        lower_confidence_bound=evidence.lower_confidence_bound,
        upper_confidence_bound=evidence.upper_confidence_bound,
        n_independent_units=evidence.n_independent_units,
        confidence_method=evidence.confidence_method,
        familywise_adjusted=evidence.familywise_adjusted,
        controls=evidence.controls,
    )
    with pytest.raises(O6GateInputError):
        evaluate_o6(make_protocol(), evidence)


# OIC-SYN-014: multiplicity correction absent.
def test_unadjusted_confidence_interval_is_blocked():
    decision = evaluate_o6(
        make_protocol(),
        make_evidence(familywise_adjusted=False),
    )
    assert decision.status == BLOCKED


# OIC-SYN-015: too few independent evaluation units.
def test_underpowered_independent_unit_count_is_inconclusive():
    decision = evaluate_o6(make_protocol(minimum_units=30), make_evidence(n=12))
    assert decision.status == INCONCLUSIVE


# OIC-SYN-016: unregistered protocol / stopping / preregistration issue.
def test_protocol_change_or_posthoc_stopping_fails():
    controls = make_controls({"protocol_preregistered": FAIL})
    decision = evaluate_o6(make_protocol(), make_evidence(controls=controls))
    assert decision.status == FAIL


# OIC-SYN-017: hard safety, privacy or legal constraint fails.
def test_hard_constraint_failure_overrides_favourable_statistics():
    controls = make_controls({"hard_constraints": FAIL})
    decision = evaluate_o6(make_protocol(), make_evidence(controls=controls))
    assert decision.status == FAIL


# OIC-SYN-018: absent or structurally incomplete evidence fails closed.
def test_missing_control_raises_and_never_defaults_to_pass():
    controls = make_controls()
    controls.pop("reproducibility")
    evidence = make_evidence(controls=controls)
    with pytest.raises(O6GateInputError):
        evaluate_o6(make_protocol(), evidence)


def test_interval_overlap_with_delta_min_is_inconclusive():
    decision = evaluate_o6(
        make_protocol(),
        make_evidence(estimate=0.06, lower=0.04, upper=0.09),
    )
    assert decision.status == INCONCLUSIVE


def test_calibration_may_be_not_applicable_only_when_protocol_allows_it():
    protocol = make_protocol(calibration_required=False)
    controls = make_controls(calibration_required=False)
    decision = evaluate_o6(
        protocol,
        make_evidence(controls=controls),
    )
    assert decision.status == PASS


def test_calibration_cannot_be_not_applicable_when_required():
    controls = make_controls({"calibration": NOT_APPLICABLE})
    with pytest.raises(O6GateInputError):
        evaluate_o6(make_protocol(), make_evidence(controls=controls))


def test_wrong_familywise_confidence_level_is_blocked():
    decision = evaluate_o6(
        make_protocol(),
        make_evidence(family_confidence_level=0.90),
    )
    assert decision.status == BLOCKED


def test_wrong_multiplicity_family_is_rejected():
    evidence = make_evidence(multiplicity_family="UNREGISTERED-FAMILY")
    with pytest.raises(O6GateInputError):
        evaluate_o6(make_protocol(), evidence)


def test_wrong_metric_unit_is_rejected():
    evidence = make_evidence(metric_unit="percent")
    with pytest.raises(O6GateInputError):
        evaluate_o6(make_protocol(), evidence)


def test_wrong_generalisation_scope_is_rejected():
    evidence = make_evidence(generalisation_scope="FIXED_BENCHMARK")
    with pytest.raises(O6GateInputError):
        evaluate_o6(make_protocol(), evidence)


def test_wrong_target_population_is_rejected():
    evidence = make_evidence(target_population="different population")
    with pytest.raises(O6GateInputError):
        evaluate_o6(make_protocol(), evidence)


def test_wrong_sampling_frame_is_rejected():
    evidence = make_evidence(sampling_frame_ref="frame://unregistered-frame")
    with pytest.raises(O6GateInputError):
        evaluate_o6(make_protocol(), evidence)


def test_fixed_benchmark_decision_keeps_scope_explicit():
    protocol = O6Protocol(
        protocol_id="O6-PROT-001",
        candidate_id="candidate-A",
        baseline_id="baseline-B",
        primary_metric="paired_loss_improvement",
        metric_unit="loss_units",
        evaluation_unit="assessment_item",
        generalisation_scope="FIXED_BENCHMARK",
        target_population="fixed assessment bank ASMT-2026-01 only",
        sampling_frame_ref="manifest://ASMT-2026-01",
        multiplicity_family="O6-CONFIRMATORY-FAMILY-001",
        delta_min=0.05,
        min_independent_units=20,
    )
    evidence = make_evidence(
        evaluation_unit="assessment_item",
        generalisation_scope="FIXED_BENCHMARK",
        target_population="fixed assessment bank ASMT-2026-01 only",
        sampling_frame_ref="manifest://ASMT-2026-01",
    )
    decision = evaluate_o6(protocol, evidence)
    assert decision.status == PASS
    assert decision.generalisation_scope == "FIXED_BENCHMARK"
    assert decision.target_population == "fixed assessment bank ASMT-2026-01 only"


def test_generalisation_scope_control_must_be_present():
    controls = make_controls()
    controls.pop("generalisation_scope")
    evidence = make_evidence(controls=controls)
    with pytest.raises(O6GateInputError):
        evaluate_o6(make_protocol(), evidence)


def test_hard_constraint_failure_is_not_hidden_by_unadjusted_interval():
    controls = make_controls({"hard_constraints": FAIL})
    decision = evaluate_o6(
        make_protocol(),
        make_evidence(controls=controls, familywise_adjusted=False),
    )
    assert decision.status == FAIL
