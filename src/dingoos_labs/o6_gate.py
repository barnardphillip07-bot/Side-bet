"""Evidence-gated O6 objective innovation decision policy.

This module evaluates a precomputed, independently produced statistical result
against a frozen O6 protocol. It does not calculate confidence intervals, prove
data provenance, authenticate reviewers, or establish scientific truth.

Every control is an assertion backed by one or more externally managed evidence
references. The calling system must independently validate those references.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Mapping


class O6GateInputError(ValueError):
    """Raised when the gate input is structurally invalid or incomplete."""


PASS = "PASS"
FAIL = "FAIL"
INCONCLUSIVE = "INCONCLUSIVE"
BLOCKED = "BLOCKED"
NOT_RUN = "NOT_RUN"
NOT_APPLICABLE = "NOT_APPLICABLE"

_CONTROL_STATUSES = {
    PASS,
    FAIL,
    INCONCLUSIVE,
    BLOCKED,
    NOT_RUN,
    NOT_APPLICABLE,
}

REQUIRED_CONTROLS = (
    "protocol_preregistered",
    "generalisation_scope",
    "baseline_comparability",
    "split_integrity",
    "locked_test_custody",
    "data_pedigree",
    "measurement_validity",
    "statistical_method",
    "multiplicity_control",
    "calibration",
    "complexity",
    "robustness",
    "hard_constraints",
    "independent_identity",
    "independent_conflict_review",
    "independent_competence",
    "independent_review_outcome",
    "reproducibility",
)


def _finite_number(value: object) -> bool:
    """Return True only for finite real numeric values (not bool or numeric strings)."""
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and isfinite(float(value))
    )


@dataclass(frozen=True)
class O6Protocol:
    """Frozen acceptance contract for one candidate/baseline comparison."""

    protocol_id: str
    candidate_id: str
    baseline_id: str
    primary_metric: str
    metric_unit: str
    evaluation_unit: str
    generalisation_scope: str
    target_population: str
    sampling_frame_ref: str
    multiplicity_family: str
    delta_min: float
    min_independent_units: int
    calibration_required: bool = True
    family_confidence_level: float = 0.95

    def __post_init__(self) -> None:
        string_fields = (
            "protocol_id",
            "candidate_id",
            "baseline_id",
            "primary_metric",
            "metric_unit",
            "evaluation_unit",
            "target_population",
            "sampling_frame_ref",
            "multiplicity_family",
        )
        for field_name in string_fields:
            value = getattr(self, field_name)
            if not isinstance(value, str) or not value.strip():
                raise O6GateInputError(f"{field_name} must be a non-empty string")

        if (
            not isinstance(self.generalisation_scope, str)
            or self.generalisation_scope not in {"FIXED_BENCHMARK", "TARGET_POPULATION"}
        ):
            raise O6GateInputError(
                "generalisation_scope must be FIXED_BENCHMARK or TARGET_POPULATION"
            )
        if self.candidate_id == self.baseline_id:
            raise O6GateInputError("candidate_id and baseline_id must differ")
        if not _finite_number(self.delta_min) or self.delta_min <= 0:
            raise O6GateInputError("delta_min must be finite and strictly positive")
        if (
            isinstance(self.min_independent_units, bool)
            or not isinstance(self.min_independent_units, int)
            or self.min_independent_units < 1
        ):
            raise O6GateInputError("min_independent_units must be a positive integer")
        if (
            not _finite_number(self.family_confidence_level)
            or self.family_confidence_level != 0.95
        ):
            raise O6GateInputError(
                "O6 requires a preregistered familywise 95% confidence bound"
            )
        if not isinstance(self.calibration_required, bool):
            raise O6GateInputError("calibration_required must be boolean")


@dataclass(frozen=True)
class GateControl:
    """A review/control disposition linked to external evidence."""

    status: str
    evidence_refs: tuple[str, ...]
    rationale: str = ""

    def __post_init__(self) -> None:
        if not isinstance(self.status, str) or self.status not in _CONTROL_STATUSES:
            raise O6GateInputError(f"unsupported control status: {self.status!r}")
        if not isinstance(self.evidence_refs, tuple) or not self.evidence_refs:
            raise O6GateInputError("each control requires at least one evidence reference")
        if any(not isinstance(ref, str) or not ref.strip() for ref in self.evidence_refs):
            raise O6GateInputError("evidence references must be non-empty strings")
        if not isinstance(self.rationale, str):
            raise O6GateInputError("rationale must be a string")


@dataclass(frozen=True)
class O6EvaluationEvidence:
    """Precomputed evaluation summary plus evidence-backed control dispositions."""

    protocol_id: str
    candidate_id: str
    baseline_id: str
    primary_metric: str
    metric_unit: str
    evaluation_unit: str
    generalisation_scope: str
    target_population: str
    sampling_frame_ref: str
    multiplicity_family: str
    family_confidence_level: float
    estimate_delta: float
    lower_confidence_bound: float
    upper_confidence_bound: float
    n_independent_units: int
    confidence_method: str
    familywise_adjusted: bool
    controls: Mapping[str, GateControl]

    def __post_init__(self) -> None:
        string_fields = (
            "protocol_id",
            "candidate_id",
            "baseline_id",
            "primary_metric",
            "metric_unit",
            "evaluation_unit",
            "target_population",
            "sampling_frame_ref",
            "multiplicity_family",
            "confidence_method",
        )
        for field_name in string_fields:
            value = getattr(self, field_name)
            if not isinstance(value, str) or not value.strip():
                raise O6GateInputError(f"{field_name} must be a non-empty string")

        values = (
            self.estimate_delta,
            self.lower_confidence_bound,
            self.upper_confidence_bound,
        )
        if any(not _finite_number(value) for value in values):
            raise O6GateInputError("effect estimate and confidence bounds must be finite numbers")
        if not (
            self.lower_confidence_bound
            <= self.estimate_delta
            <= self.upper_confidence_bound
        ):
            raise O6GateInputError("confidence bounds must contain the point estimate")
        if (
            not isinstance(self.generalisation_scope, str)
            or self.generalisation_scope not in {"FIXED_BENCHMARK", "TARGET_POPULATION"}
        ):
            raise O6GateInputError(
                "generalisation_scope must be FIXED_BENCHMARK or TARGET_POPULATION"
            )
        if not _finite_number(self.family_confidence_level):
            raise O6GateInputError("family_confidence_level must be a finite number")
        if not 0 < self.family_confidence_level < 1:
            raise O6GateInputError("family_confidence_level must be between 0 and 1")
        if (
            isinstance(self.n_independent_units, bool)
            or not isinstance(self.n_independent_units, int)
            or self.n_independent_units < 0
        ):
            raise O6GateInputError("n_independent_units must be a non-negative integer")
        if not isinstance(self.familywise_adjusted, bool):
            raise O6GateInputError("familywise_adjusted must be boolean")
        if not isinstance(self.controls, Mapping):
            raise O6GateInputError("controls must be a mapping")


@dataclass(frozen=True)
class O6Decision:
    status: str
    reasons: tuple[str, ...]
    evidence_refs: tuple[str, ...]
    delta_min: float
    estimate_delta: float
    lower_confidence_bound: float
    upper_confidence_bound: float
    n_independent_units: int
    protocol_id: str
    candidate_id: str
    baseline_id: str
    generalisation_scope: str
    target_population: str
    sampling_frame_ref: str


def _result(
    status: str,
    reasons: list[str],
    refs: list[str],
    protocol: O6Protocol,
    evidence: O6EvaluationEvidence,
) -> O6Decision:
    return O6Decision(
        status=status,
        reasons=tuple(reasons),
        evidence_refs=tuple(sorted(set(refs))),
        delta_min=protocol.delta_min,
        estimate_delta=float(evidence.estimate_delta),
        lower_confidence_bound=float(evidence.lower_confidence_bound),
        upper_confidence_bound=float(evidence.upper_confidence_bound),
        n_independent_units=evidence.n_independent_units,
        protocol_id=protocol.protocol_id,
        candidate_id=protocol.candidate_id,
        baseline_id=protocol.baseline_id,
        generalisation_scope=protocol.generalisation_scope,
        target_population=protocol.target_population,
        sampling_frame_ref=protocol.sampling_frame_ref,
    )


def evaluate_o6(
    protocol: O6Protocol,
    evidence: O6EvaluationEvidence,
) -> O6Decision:
    """Evaluate O6 policy without recomputing or authenticating upstream evidence.

    The frozen protocol distinguishes a fixed benchmark from target-population
    generalisation. A fixed-benchmark result is conditional on that named
    benchmark and must not be presented as an estimate over unseen learners or
    items. A target-population claim must define its population and sampling
    frame; the generalisation_scope and statistical_method controls must attest
    to an appropriate design, including clustering or crossed learner/item
    effects where required.

    PASS requires all mandatory controls to be PASS (except calibration may be
    NOT_APPLICABLE only when the frozen protocol declares no uncertainty claim),
    an adequate number of independent units, the exact preregistered metric,
    evaluation unit and multiplicity family, a familywise-adjusted 95% interval,
    and a lower confidence bound strictly greater than delta_min.

    An upper confidence bound at or below delta_min yields FAIL on the skill
    criterion. An interval that overlaps delta_min yields INCONCLUSIVE.
    """
    protocol_match = (
        ("protocol_id", protocol.protocol_id),
        ("candidate_id", protocol.candidate_id),
        ("baseline_id", protocol.baseline_id),
        ("primary_metric", protocol.primary_metric),
        ("metric_unit", protocol.metric_unit),
        ("evaluation_unit", protocol.evaluation_unit),
        ("generalisation_scope", protocol.generalisation_scope),
        ("target_population", protocol.target_population),
        ("sampling_frame_ref", protocol.sampling_frame_ref),
        ("multiplicity_family", protocol.multiplicity_family),
    )
    for field_name, expected in protocol_match:
        if getattr(evidence, field_name) != expected:
            raise O6GateInputError(
                f"evaluation {field_name} does not match frozen protocol"
            )

    if evidence.family_confidence_level != protocol.family_confidence_level:
        return _result(
            BLOCKED,
            ["Reported confidence level does not match the frozen 95% protocol."],
            [],
            protocol,
            evidence,
        )

    controls = dict(evidence.controls)
    missing = [name for name in REQUIRED_CONTROLS if name not in controls]
    unexpected = sorted(set(controls) - set(REQUIRED_CONTROLS))
    if missing:
        raise O6GateInputError(f"missing required controls: {', '.join(missing)}")
    if unexpected:
        raise O6GateInputError(f"unrecognised controls: {', '.join(unexpected)}")
    if any(not isinstance(control, GateControl) for control in controls.values()):
        raise O6GateInputError("every control value must be a GateControl")

    calibration = controls["calibration"].status
    if protocol.calibration_required and calibration == NOT_APPLICABLE:
        raise O6GateInputError("calibration cannot be NOT_APPLICABLE when required")
    if not protocol.calibration_required and calibration != NOT_APPLICABLE:
        raise O6GateInputError(
            "calibration must be NOT_APPLICABLE when protocol declares no uncertainty claim"
        )

    refs = [ref for control in controls.values() for ref in control.evidence_refs]
    refs.extend(
        (
            f"protocol:{protocol.protocol_id}",
            f"analysis:{evidence.confidence_method}",
        )
    )

    failed = [name for name, control in controls.items() if control.status == FAIL]
    if failed:
        return _result(
            FAIL,
            [f"Mandatory control failed: {name}" for name in failed],
            refs,
            protocol,
            evidence,
        )

    blocked = [
        name
        for name, control in controls.items()
        if control.status in {BLOCKED, NOT_RUN}
    ]
    if blocked:
        return _result(
            BLOCKED,
            [f"Mandatory control is blocked or not run: {name}" for name in blocked],
            refs,
            protocol,
            evidence,
        )

    inconclusive = [
        name for name, control in controls.items() if control.status == INCONCLUSIVE
    ]
    if inconclusive:
        return _result(
            INCONCLUSIVE,
            [f"Control is inconclusive: {name}" for name in inconclusive],
            refs,
            protocol,
            evidence,
        )

    not_applicable = [
        name
        for name, control in controls.items()
        if control.status == NOT_APPLICABLE and name != "calibration"
    ]
    if not_applicable:
        return _result(
            BLOCKED,
            [f"Required control was marked not applicable: {name}" for name in not_applicable],
            refs,
            protocol,
            evidence,
        )

    # A demonstrated mandatory-control failure (especially safety/privacy/legal)
    # remains FAIL even if a separate statistical prerequisite is also blocked.
    if not evidence.familywise_adjusted:
        return _result(
            BLOCKED,
            ["The reported confidence interval is not familywise adjusted."],
            refs,
            protocol,
            evidence,
        )

    if evidence.n_independent_units < protocol.min_independent_units:
        return _result(
            INCONCLUSIVE,
            [
                "Independent evaluation-unit count is below the preregistered minimum "
                f"({evidence.n_independent_units} < {protocol.min_independent_units})."
            ],
            refs,
            protocol,
            evidence,
        )

    if evidence.lower_confidence_bound > protocol.delta_min:
        return _result(
            PASS,
            [
                "All mandatory controls passed.",
                "Familywise-adjusted 95% lower confidence bound exceeds delta_min.",
            ],
            refs,
            protocol,
            evidence,
        )

    if evidence.upper_confidence_bound <= protocol.delta_min:
        return _result(
            FAIL,
            [
                "Upper confidence bound is at or below delta_min; the preregistered "
                "minimum practical improvement is not supported."
            ],
            refs,
            protocol,
            evidence,
        )

    return _result(
        INCONCLUSIVE,
        [
            "The familywise-adjusted confidence interval overlaps delta_min; "
            "the minimum practical improvement is not established or ruled out."
        ],
        refs,
        protocol,
        evidence,
    )
