"""C4PO intelligent design engine: bounded, deterministic design orchestration.

This module is a derived public-safe POC slice. It does not claim to be the
recovered canonical C4PO implementation and does not persist or release designs.
"""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from typing import TYPE_CHECKING, Protocol, Sequence

if TYPE_CHECKING:
    from .oie import Candidate as OIECandidate
    from .oie import Comparison as OIEComparison
    from .oie import Report as OIEReport


class DesignError(ValueError):
    """Invalid design brief, candidate, assessment or evolution request."""


@dataclass(frozen=True, slots=True)
class DesignDimension:
    id: str
    description: str
    options: tuple[str, ...]
    baseline_value: str

    def __post_init__(self) -> None:
        if not self.id.strip() or not self.description.strip():
            raise DesignError("dimension id and description are required")
        if len(self.options) < 2 or len(set(self.options)) != len(self.options):
            raise DesignError("each dimension requires at least two unique options")
        if any(not item.strip() for item in self.options):
            raise DesignError("dimension options cannot be blank")
        if self.baseline_value not in self.options:
            raise DesignError("baseline value must be one of the declared options")


@dataclass(frozen=True, slots=True)
class Requirement:
    id: str
    statement: str
    dimension_id: str
    accepted_values: tuple[str, ...]
    priority: str  # HARD | PREFERENCE
    acceptance_test: str

    def __post_init__(self) -> None:
        if not all((self.id.strip(), self.statement.strip(), self.dimension_id.strip(),
                    self.acceptance_test.strip())):
            raise DesignError("requirement identity, statement, dimension and test are required")
        if self.priority not in {"HARD", "PREFERENCE"}:
            raise DesignError("requirement priority must be HARD or PREFERENCE")
        if not self.accepted_values or len(set(self.accepted_values)) != len(self.accepted_values):
            raise DesignError("requirements need unique accepted values")


@dataclass(frozen=True, slots=True)
class DesignBrief:
    id: str
    purpose: str
    dimensions: tuple[DesignDimension, ...]
    requirements: tuple[Requirement, ...]
    falsification_tests: tuple[str, ...]
    version: str = "1.0"

    def __post_init__(self) -> None:
        if not self.id.strip() or not self.purpose.strip() or not self.version.strip():
            raise DesignError("brief id, purpose and version are required")
        dimension_ids = [item.id for item in self.dimensions]
        requirement_ids = [item.id for item in self.requirements]
        if not dimension_ids or len(dimension_ids) != len(set(dimension_ids)):
            raise DesignError("design dimensions must be non-empty and uniquely identified")
        if len(requirement_ids) != len(set(requirement_ids)):
            raise DesignError("requirement ids must be unique")
        dimension_map = {item.id: item for item in self.dimensions}
        for requirement in self.requirements:
            dimension = dimension_map.get(requirement.dimension_id)
            if dimension is None:
                raise DesignError(f"{requirement.id}: unknown dimension {requirement.dimension_id}")
            if set(requirement.accepted_values) - set(dimension.options):
                raise DesignError(f"{requirement.id}: accepted values are not declared dimension options")
        if not self.falsification_tests or any(not test.strip() for test in self.falsification_tests):
            raise DesignError("at least one explicit falsification test is required")


@dataclass(frozen=True, slots=True)
class DesignCandidate:
    id: str
    brief_id: str
    decisions: tuple[tuple[str, str], ...]
    parent_id: str | None
    changed_dimensions: tuple[str, ...]
    rationale: str
    assumptions: tuple[str, ...]
    falsification_tests: tuple[str, ...]

    def __post_init__(self) -> None:
        if not self.id.strip() or not self.brief_id.strip() or not self.rationale.strip():
            raise DesignError("candidate id, brief id and rationale are required")
        keys = [key for key, _ in self.decisions]
        if len(keys) != len(set(keys)):
            raise DesignError("candidate decisions must have unique dimension ids")


@dataclass(frozen=True, slots=True)
class RequirementResult:
    requirement_id: str
    priority: str
    status: str  # SATISFIED | NOT_SATISFIED | UNKNOWN
    reason: str


@dataclass(frozen=True, slots=True)
class DesignAssessment:
    candidate_id: str
    disposition: str  # FEASIBLE | INFEASIBLE | INDETERMINATE
    requirement_results: tuple[RequirementResult, ...]
    hard_failures: tuple[str, ...]
    unresolved_hard_requirements: tuple[str, ...]
    preference_tradeoffs: tuple[str, ...]
    falsification_tests: tuple[str, ...]
    assessment_scope: str = "STRUCTURAL_ONLY_NOT_EMPIRICALLY_VALIDATED"


@dataclass(frozen=True, slots=True)
class ExpectedBenefit:
    metric_id: str
    direction: str  # minimize | maximize
    hypothesis: str
    measurement_method: str

    def __post_init__(self) -> None:
        if not all((self.metric_id.strip(), self.hypothesis.strip(), self.measurement_method.strip())):
            raise DesignError("benefit metric, hypothesis and measurement method are required")
        if self.direction not in {"minimize", "maximize"}:
            raise DesignError("benefit direction must be minimize or maximize")


@dataclass(frozen=True, slots=True)
class EvolutionProposal:
    id: str
    brief_id: str
    baseline_candidate_id: str
    candidate_id: str
    changes: tuple[tuple[str, str, str], ...]
    expected_benefits: tuple[ExpectedBenefit, ...]
    assumptions: tuple[str, ...]
    falsification_tests: tuple[str, ...]
    state: str = "PROPOSED_NOT_APPLIED"


@dataclass(frozen=True, slots=True)
class ApprovalEvidence:
    proposal_id: str
    approver_ref: str
    approval_record_ref: str
    approved_scope: str

    def __post_init__(self) -> None:
        if not all((self.proposal_id.strip(), self.approver_ref.strip(),
                    self.approval_record_ref.strip(), self.approved_scope.strip())):
            raise DesignError("approval must identify proposal, approver, record and scope")


class AuthorizationVerifier(Protocol):
    """Trusted external adapter; must authenticate the approval record and scope."""

    def verify(self, approval: ApprovalEvidence, proposal: EvolutionProposal) -> bool:
        """Return true only for a valid, authorized, in-scope human approval."""


@dataclass(frozen=True, slots=True)
class AuthorizedEvolution:
    proposal_id: str
    approval_record_ref: str
    approved_scope: str
    state: str = "AUTHORIZED_FOR_EXTERNAL_REVIEW_OR_COMMIT"
    applied: bool = False


def _stable_id(*parts: str) -> str:
    raw = "|".join(parts)
    digest = sha256(raw.encode("utf-8")).hexdigest()[:12]
    readable = "-".join("".join(ch.lower() if ch.isalnum() else "-" for ch in p).strip("-")
                        for p in parts[:3])
    return f"{readable[:48]}-{digest}"


def baseline_candidate(brief: DesignBrief) -> DesignCandidate:
    """Materialize the declared baseline as a design-only candidate."""
    decisions = tuple((dimension.id, dimension.baseline_value) for dimension in brief.dimensions)
    return DesignCandidate(
        id=_stable_id(brief.id, "baseline", brief.version), brief_id=brief.id,
        decisions=decisions, parent_id=None, changed_dimensions=(),
        rationale="Declared baseline; no improvement or validation is implied.",
        assumptions=("Baseline values are supplied design inputs, not verified facts.",),
        falsification_tests=brief.falsification_tests,
    )


def generate_candidates(brief: DesignBrief, *, max_candidates: int = 64) -> tuple[DesignCandidate, ...]:
    """Generate deterministic one-factor-at-a-time alternatives.

    This is bounded design-space exploration, not an optimizer or exhaustive
    search. All non-varied dimensions remain at their declared baseline.
    """
    if max_candidates < 1:
        raise DesignError("max_candidates must be positive")
    baseline = baseline_candidate(brief)
    base = dict(baseline.decisions)
    candidates: list[DesignCandidate] = []
    for dimension in brief.dimensions:
        for option in dimension.options:
            if option == dimension.baseline_value:
                continue
            if len(candidates) >= max_candidates:
                return tuple(candidates)
            decisions = dict(base)
            decisions[dimension.id] = option
            candidate_id = _stable_id(brief.id, brief.version, dimension.id, option)
            candidates.append(DesignCandidate(
                id=candidate_id, brief_id=brief.id,
                decisions=tuple((item.id, decisions[item.id]) for item in brief.dimensions),
                parent_id=baseline.id, changed_dimensions=(dimension.id,),
                rationale=(f"One-factor alternative: {dimension.description} changes from "
                           f"{dimension.baseline_value!r} to {option!r}; all other dimensions "
                           "remain at baseline to isolate this design choice."),
                assumptions=("One-factor-at-a-time comparison does not capture interactions.",),
                falsification_tests=brief.falsification_tests,
            ))
    return tuple(candidates)


def assess_candidate(brief: DesignBrief, candidate: DesignCandidate) -> DesignAssessment:
    """Check requirement traceability and declared choices; no empirical claims."""
    if candidate.brief_id != brief.id:
        raise DesignError("candidate belongs to a different design brief")
    decisions = dict(candidate.decisions)
    if not set(brief.falsification_tests).issubset(candidate.falsification_tests):
        raise DesignError("candidate must retain every brief-level falsification test")
    declared = {item.id: item for item in brief.dimensions}
    if set(decisions) - set(declared):
        raise DesignError("candidate contains undeclared design dimensions")
    for key, value in decisions.items():
        if value not in declared[key].options:
            raise DesignError(f"{key}: candidate value is not an allowed option")

    results: list[RequirementResult] = []
    hard_failures: list[str] = []
    unresolved: list[str] = []
    preferences: list[str] = []
    for requirement in brief.requirements:
        value = decisions.get(requirement.dimension_id)
        if value is None:
            status, reason = "UNKNOWN", "candidate does not specify this required dimension"
        elif value in requirement.accepted_values:
            status, reason = "SATISFIED", f"{value!r} is within the declared accepted values"
        else:
            status, reason = "NOT_SATISFIED", f"{value!r} is outside the declared accepted values"
        results.append(RequirementResult(requirement.id, requirement.priority, status, reason))
        if requirement.priority == "HARD" and status == "NOT_SATISFIED":
            hard_failures.append(requirement.id)
        elif requirement.priority == "HARD" and status == "UNKNOWN":
            unresolved.append(requirement.id)
        elif requirement.priority == "PREFERENCE" and status != "SATISFIED":
            preferences.append(requirement.id)

    disposition = ("INFEASIBLE" if hard_failures else
                   "INDETERMINATE" if unresolved else "FEASIBLE")
    return DesignAssessment(candidate.id, disposition, tuple(results), tuple(hard_failures),
                            tuple(unresolved), tuple(preferences), candidate.falsification_tests)


def propose_evolution(
    brief: DesignBrief,
    baseline: DesignCandidate,
    candidate: DesignCandidate,
    assessment: DesignAssessment,
    expected_benefits: Sequence[ExpectedBenefit],
) -> EvolutionProposal:
    """Create a reviewable change proposal; never mutates the baseline or source."""
    if baseline.brief_id != brief.id or candidate.brief_id != brief.id:
        raise DesignError("baseline and candidate must belong to the supplied brief")
    expected_baseline = baseline_candidate(brief)
    if baseline.id != expected_baseline.id or baseline.decisions != expected_baseline.decisions:
        raise DesignError("evolution must be compared against the declared brief baseline")
    if candidate.parent_id != baseline.id:
        raise DesignError("candidate must identify the declared baseline as its parent")
    if assessment.candidate_id != candidate.id or assessment.disposition != "FEASIBLE":
        raise DesignError("only a structurally feasible, matching candidate can be proposed")
    if not expected_benefits:
        raise DesignError("at least one measurable, falsifiable benefit hypothesis is required")
    benefit_ids = [item.metric_id for item in expected_benefits]
    if len(benefit_ids) != len(set(benefit_ids)):
        raise DesignError("expected benefit metric ids must be unique")
    if not candidate.falsification_tests:
        raise DesignError("proposal requires explicit falsification tests")
    old, new = dict(baseline.decisions), dict(candidate.decisions)
    if set(new) != set(old):
        raise DesignError("evolution candidate must specify every baseline design dimension")
    changed_ids = tuple(key for key in old if old[key] != new[key])
    if candidate.changed_dimensions != changed_ids:
        raise DesignError("candidate changed_dimensions do not match its baseline differences")
    changes = tuple((key, old[key], new[key]) for key in changed_ids)
    if not changes:
        raise DesignError("candidate contains no change from the baseline")
    proposal_id = _stable_id(brief.id, baseline.id, candidate.id)
    return EvolutionProposal(
        id=proposal_id, brief_id=brief.id, baseline_candidate_id=baseline.id,
        candidate_id=candidate.id, changes=changes,
        expected_benefits=tuple(expected_benefits), assumptions=candidate.assumptions,
        falsification_tests=candidate.falsification_tests,
    )


def authorize_evolution(
    proposal: EvolutionProposal,
    approval: ApprovalEvidence,
    verifier: AuthorizationVerifier,
) -> AuthorizedEvolution:
    """Verify an external approval; this function does not apply or persist it.

    A production verifier must authenticate identity, authority, approval record,
    revocation state and exact scope. A fake verifier is suitable for unit tests
    only and is not an authorization control.
    """
    if approval.proposal_id != proposal.id:
        raise DesignError("approval does not refer to this proposal")
    if approval.approved_scope != "DESIGN_SPEC_ONLY":
        raise DesignError("this POC can authorize DESIGN_SPEC_ONLY scope only")
    if not verifier.verify(approval, proposal):
        raise DesignError("external authorization verification failed")
    return AuthorizedEvolution(proposal.id, approval.approval_record_ref,
                               approval.approved_scope)


def compare_measured_candidates(
    candidates: Sequence[OIECandidate], comparison: OIEComparison,
) -> OIEReport:
    """Delegate measured, evidence-referenced comparison to the existing OIE.

    C4PO deliberately does not duplicate OIE's uncertainty/Pareto evaluator.
    """
    from .oie import evaluate as evaluate_oie

    return evaluate_oie(candidates, comparison)
