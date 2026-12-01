import pytest
from dataclasses import replace

from dingoos_labs.c4po_design_engine import (
    ApprovalEvidence, DesignBrief, DesignCandidate, DesignDimension, DesignError,
    ExpectedBenefit, Requirement, assess_candidate, authorize_evolution,
    baseline_candidate, generate_candidates, propose_evolution,
)


def brief():
    return DesignBrief(
        id="IDE-EXP-001",
        purpose="Compare safe, testable C4PO reasoning workflow designs.",
        dimensions=(
            DesignDimension("verification", "independent verification mode",
                            ("none", "deterministic", "independent-review"), "none"),
            DesignDimension("memory", "continuity mode",
                            ("session-only", "canonical-adapter"), "session-only"),
        ),
        requirements=(
            Requirement("R-HARD-01", "A candidate must include an independent check.",
                        "verification", ("deterministic", "independent-review"),
                        "HARD", "Inject known invalid reasoning and require rejection."),
            Requirement("R-PREF-01", "Prefer canonical continuity integration.",
                        "memory", ("canonical-adapter",), "PREFERENCE",
                        "Verify against authenticated Snowflake contract."),
        ),
        falsification_tests=(
            "Inject an invalid proof and check that the verifier rejects it.",
            "Replay the same brief and confirm deterministic candidate identities.",
        ),
    )


def test_generation_is_deterministic_one_factor_and_bounded():
    spec = brief()
    first = generate_candidates(spec)
    second = generate_candidates(spec)
    assert [item.id for item in first] == [item.id for item in second]
    assert len(first) == 3
    assert all(len(item.changed_dimensions) == 1 for item in first)
    assert all(item.parent_id == baseline_candidate(spec).id for item in first)
    assert len(generate_candidates(spec, max_candidates=2)) == 2


def test_hard_requirement_filters_candidate_without_weighted_score():
    spec = brief()
    candidates = generate_candidates(spec)
    assessments = {item.decisions[0][1]: assess_candidate(spec, item) for item in candidates}
    assert assessments["deterministic"].disposition == "FEASIBLE"
    assert assessments["independent-review"].disposition == "FEASIBLE"
    assert assessments["none"].disposition == "INFEASIBLE"
    assert assessments["none"].hard_failures == ("R-HARD-01",)
    assert assessments["deterministic"].preference_tradeoffs == ("R-PREF-01",)


def test_missing_hard_dimension_is_indeterminate_not_pass():
    spec = brief()
    candidate = DesignCandidate(
        id="partial", brief_id=spec.id, decisions=(("memory", "session-only"),),
        parent_id=None, changed_dimensions=(), rationale="partial fixture",
        assumptions=(), falsification_tests=spec.falsification_tests,
    )
    result = assess_candidate(spec, candidate)
    assert result.disposition == "INDETERMINATE"
    assert result.unresolved_hard_requirements == ("R-HARD-01",)


def test_unknown_dimensions_and_invalid_values_rejected():
    spec = brief()
    candidate = DesignCandidate(
        id="bad", brief_id=spec.id, decisions=(("unknown", "x"),), parent_id=None,
        changed_dimensions=("unknown",), rationale="bad fixture", assumptions=(),
        falsification_tests=spec.falsification_tests,
    )
    with pytest.raises(DesignError, match="undeclared"):
        assess_candidate(spec, candidate)


def test_evolution_proposal_requires_feasibility_and_measurable_hypothesis():
    spec = brief()
    baseline = baseline_candidate(spec)
    candidate = next(c for c in generate_candidates(spec)
                     if dict(c.decisions)["verification"] == "deterministic")
    assessment = assess_candidate(spec, candidate)
    benefit = ExpectedBenefit("invalid-proof-detection", "maximize",
                              "The candidate will reject more invalid proofs than baseline.",
                              "Blind seeded adversarial test suite; report false-accept rate.")
    proposal = propose_evolution(spec, baseline, candidate, assessment, (benefit,))
    assert proposal.state == "PROPOSED_NOT_APPLIED"
    assert proposal.changes == (("verification", "none", "deterministic"),)
    with pytest.raises(DesignError, match="measurable"):
        propose_evolution(spec, baseline, candidate, assessment, ())


def test_evolution_rejects_infeasible_candidate():
    spec = brief()
    baseline = baseline_candidate(spec)
    candidate = next(c for c in generate_candidates(spec)
                     if dict(c.decisions)["verification"] == "none")
    with pytest.raises(DesignError, match="feasible"):
        propose_evolution(spec, baseline, candidate, assess_candidate(spec, candidate),
                          (ExpectedBenefit("x", "maximize", "hypothesis", "test"),))


def test_evolution_rejects_tampered_change_set_metadata():
    spec = brief()
    baseline = baseline_candidate(spec)
    candidate = next(c for c in generate_candidates(spec)
                     if dict(c.decisions)["verification"] == "deterministic")
    assessment = assess_candidate(spec, candidate)
    tampered = replace(candidate, changed_dimensions=())
    benefit = ExpectedBenefit("invalid-proof-detection", "maximize", "hypothesis", "blind test")
    with pytest.raises(DesignError, match="changed_dimensions"):
        propose_evolution(spec, baseline, tampered, assessment, (benefit,))


class FakeAuthorizationVerifier:
    def __init__(self, accepted):
        self.accepted = accepted

    def verify(self, approval, proposal):
        return self.accepted and approval.proposal_id == proposal.id


def make_proposal():
    spec = brief()
    baseline = baseline_candidate(spec)
    candidate = next(c for c in generate_candidates(spec)
                     if dict(c.decisions)["verification"] == "deterministic")
    assessment = assess_candidate(spec, candidate)
    benefit = ExpectedBenefit("invalid-proof-detection", "maximize", "testable hypothesis", "blind test")
    return propose_evolution(spec, baseline, candidate, assessment, (benefit,))


def test_evolution_requires_external_verifier_and_is_not_applied():
    proposal = make_proposal()
    approval = ApprovalEvidence(proposal.id, "human-owner-ref", "approval-record-ref", "DESIGN_SPEC_ONLY")
    authorized = authorize_evolution(proposal, approval, FakeAuthorizationVerifier(True))
    assert authorized.state == "AUTHORIZED_FOR_EXTERNAL_REVIEW_OR_COMMIT"
    assert authorized.applied is False


def test_failed_verification_and_scope_mismatch_rejected():
    proposal = make_proposal()
    approval = ApprovalEvidence(proposal.id, "human-owner-ref", "approval-record-ref", "DESIGN_SPEC_ONLY")
    with pytest.raises(DesignError, match="verification failed"):
        authorize_evolution(proposal, approval, FakeAuthorizationVerifier(False))
    wrong_scope = ApprovalEvidence(proposal.id, "owner", "record", "PRODUCTION_RELEASE")
    with pytest.raises(DesignError, match="scope"):
        authorize_evolution(proposal, wrong_scope, FakeAuthorizationVerifier(True))


def test_approval_for_different_proposal_rejected():
    proposal = make_proposal()
    approval = ApprovalEvidence("other-proposal", "owner", "record", "DESIGN_SPEC_ONLY")
    with pytest.raises(DesignError, match="does not refer"):
        authorize_evolution(proposal, approval, FakeAuthorizationVerifier(True))
