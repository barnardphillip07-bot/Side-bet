"""Preregistered, provenance-gated comparison of competing scientific models.

This module compares declared predictive likelihoods. It does not determine
metaphysical truth, supply missing equations, establish model priors, or certify
scientific claims. Candidate theories remain non-executable until their exact
formalism, source lineage and independent adapter verification are recorded.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime
from enum import Enum
import hashlib
import json
import math
from typing import Iterable, Mapping


class ProvenanceClass(str, Enum):
    ORIGINAL = "ORIGINAL"
    ESTABLISHED_SCIENCE = "ESTABLISHED_SCIENCE"
    DERIVED = "DERIVED"
    RECONSTRUCTED = "RECONSTRUCTED"
    PROPOSED = "PROPOSED"
    ASSUMPTION = "ASSUMPTION"
    UNKNOWN = "UNKNOWN"


class EvidenceStatus(str, Enum):
    ESTABLISHED_SCIENCE = "ESTABLISHED_SCIENCE"
    EVIDENCE_SUPPORTED = "EVIDENCE_SUPPORTED"
    MIXED_CONTESTED = "MIXED_CONTESTED"
    UNVERIFIED_HYPOTHESIS = "UNVERIFIED_HYPOTHESIS"
    NON_EMPIRICAL = "NON_EMPIRICAL"
    INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"
    CONTRADICTED = "CONTRADICTED"
    UNKNOWN = "UNKNOWN"


class FormalismStatus(str, Enum):
    NOT_RECOVERED = "NOT_RECOVERED"
    RECOVERED_UNREVIEWED = "RECOVERED_UNREVIEWED"
    INDEPENDENTLY_REVIEWED = "INDEPENDENTLY_REVIEWED"


class AdapterStatus(str, Enum):
    NOT_IMPLEMENTED = "NOT_IMPLEMENTED"
    PROTOTYPE = "PROTOTYPE"
    VERIFIED = "VERIFIED"


class SourceAuthentication(str, Enum):
    UNRETRIEVED = "UNRETRIEVED"
    UNVERIFIED = "UNVERIFIED"
    AUTHENTICATED = "AUTHENTICATED"
    RECONSTRUCTION_SOURCE_MAPPED = "RECONSTRUCTION_SOURCE_MAPPED"


class EvidenceKind(str, Enum):
    OBSERVED = "OBSERVED"
    REPRODUCED = "REPRODUCED"
    EXPERIMENTALLY_SUPPORTED = "EXPERIMENTALLY_SUPPORTED"
    SIMULATED = "SIMULATED"
    TEST_FIXTURE = "TEST_FIXTURE"


def _sha256(value: str, field: str) -> None:
    if len(value) != 64 or any(c not in "0123456789abcdef" for c in value.lower()):
        raise ValueError(f"{field} must be a 64-character SHA-256 hexadecimal digest")


def _aware_datetime(value: str, field: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} is required")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} must be ISO-8601") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field} must include a timezone")
    return parsed


def canonical_sha256(value: Mapping) -> str:
    """Hash a JSON-compatible record using deterministic canonical encoding."""
    payload = json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
        allow_nan=False,
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class ModelSpec:
    model_id: str
    revision: str
    name: str
    family: str
    provenance_class: ProvenanceClass
    evidence_status: EvidenceStatus
    source_authentication: SourceAuthentication
    source_locator: str | None
    source_sha256: str | None
    formalism_status: FormalismStatus
    formalism_locator: str | None
    formalism_sha256: str | None
    adapter_status: AdapterStatus
    adapter_locator: str | None
    adapter_sha256: str | None
    authors: tuple[str, ...]
    assumptions: tuple[str, ...]
    declared_scope: str
    limitations: tuple[str, ...] = ()
    adapter_id: str | None = None
    adapter_revision: str | None = None

    def validate(self) -> None:
        for field in ("model_id", "revision", "name", "family", "declared_scope"):
            if not getattr(self, field).strip():
                raise ValueError(f"{field} is required")
        if self.source_sha256 is not None:
            _sha256(self.source_sha256, "source_sha256")
        if self.formalism_sha256 is not None:
            _sha256(self.formalism_sha256, "formalism_sha256")
        if self.adapter_sha256 is not None:
            _sha256(self.adapter_sha256, "adapter_sha256")
        if self.formalism_status == FormalismStatus.INDEPENDENTLY_REVIEWED:
            if not self.formalism_locator or not self.formalism_sha256:
                raise ValueError("independently reviewed formalism requires locator and SHA-256")
        if self.adapter_status == AdapterStatus.VERIFIED:
            if not self.adapter_locator or not self.adapter_sha256:
                raise ValueError("verified adapter requires locator and SHA-256")
            if not self.adapter_id or not self.adapter_revision:
                raise ValueError("verified adapter requires adapter_id and adapter_revision")
        if self.provenance_class == ProvenanceClass.ORIGINAL:
            if self.source_authentication != SourceAuthentication.AUTHENTICATED:
                if self.formalism_status == FormalismStatus.INDEPENDENTLY_REVIEWED:
                    raise ValueError("original formalism cannot be independently reviewed before source authentication")
        if self.provenance_class == ProvenanceClass.RECONSTRUCTED:
            if self.source_authentication != SourceAuthentication.RECONSTRUCTION_SOURCE_MAPPED:
                if self.adapter_status == AdapterStatus.VERIFIED:
                    raise ValueError("reconstruction adapter cannot be verified before source mapping")

    @property
    def executable(self) -> bool:
        self.validate()
        source_ok = self.source_authentication in {
            SourceAuthentication.AUTHENTICATED,
            SourceAuthentication.RECONSTRUCTION_SOURCE_MAPPED,
        }
        return (
            source_ok
            and self.formalism_status == FormalismStatus.INDEPENDENTLY_REVIEWED
            and self.adapter_status == AdapterStatus.VERIFIED
            and bool(self.source_locator and self.source_sha256)
            and bool(self.formalism_locator and self.formalism_sha256)
            and bool(self.adapter_locator and self.adapter_sha256)
            and bool(self.adapter_id and self.adapter_revision)
        )

    def public_record(self) -> dict:
        record = asdict(self)
        record["provenance_class"] = self.provenance_class.value
        record["evidence_status"] = self.evidence_status.value
        record["source_authentication"] = self.source_authentication.value
        record["formalism_status"] = self.formalism_status.value
        record["adapter_status"] = self.adapter_status.value
        record["authors"] = list(self.authors)
        record["assumptions"] = list(self.assumptions)
        record["limitations"] = list(self.limitations)
        record["executable"] = self.executable
        return record


@dataclass(frozen=True)
class ModelPrediction:
    prediction_id: str
    model_id: str
    model_revision: str
    adapter_id: str
    adapter_revision: str
    adapter_sha256: str
    experiment_id: str
    observable_id: str
    outcome_space_id: str
    probabilities: Mapping[str, float]
    preregistration_uri: str
    preregistration_sha256: str
    preregistered_at: str
    prediction_locked_at: str
    authors: tuple[str, ...]
    assumptions: tuple[str, ...]

    def validate(self) -> None:
        for field in (
            "prediction_id", "model_id", "model_revision", "adapter_id",
            "adapter_revision", "experiment_id", "observable_id",
            "outcome_space_id", "preregistration_uri",
        ):
            if not getattr(self, field).strip():
                raise ValueError(f"{field} is required")
        _sha256(self.adapter_sha256, "adapter_sha256")
        _sha256(self.preregistration_sha256, "preregistration_sha256")
        if not self.probabilities:
            raise ValueError("probabilities must define a non-empty outcome space")
        values = list(self.probabilities.values())
        if any(not isinstance(v, (int, float)) or isinstance(v, bool)
               or not math.isfinite(v) or v <= 0 or v > 1 for v in values):
            raise ValueError("each outcome probability must be finite and in (0, 1]")
        if not math.isclose(sum(values), 1.0, rel_tol=0.0, abs_tol=1e-9):
            raise ValueError("outcome probabilities must sum to 1 within 1e-9")
        if any(not isinstance(k, str) or not k.strip() for k in self.probabilities):
            raise ValueError("outcome labels must be non-empty strings")
        registered = _aware_datetime(self.preregistered_at, "preregistered_at")
        locked = _aware_datetime(self.prediction_locked_at, "prediction_locked_at")
        if registered > locked:
            raise ValueError("preregistration must precede or equal prediction lock time")


@dataclass(frozen=True)
class EvidenceRecord:
    evidence_id: str
    experiment_id: str
    observable_id: str
    outcome_space_id: str
    observed_outcome: str
    preregistration_uri: str
    preregistration_sha256: str
    protocol_uri: str
    protocol_sha256: str
    dataset_uri: str
    dataset_sha256: str
    analysis_code_uri: str
    analysis_code_sha256: str
    evidence_kind: EvidenceKind
    preregistered: bool
    blinded: bool
    independent_replication: bool
    independence_cluster_id: str
    observed_at: str

    def validate(self) -> None:
        for field in (
            "evidence_id", "experiment_id", "observable_id", "outcome_space_id",
            "observed_outcome", "preregistration_uri", "protocol_uri",
            "dataset_uri", "analysis_code_uri", "independence_cluster_id",
        ):
            if not getattr(self, field).strip():
                raise ValueError(f"{field} is required")
        for field in (
            "preregistration_sha256", "protocol_sha256",
            "dataset_sha256", "analysis_code_sha256",
        ):
            _sha256(getattr(self, field), field)
        _aware_datetime(self.observed_at, "observed_at")


@dataclass(frozen=True)
class ComparisonResult:
    comparison_id: str
    model_a: str
    model_b: str
    experiment_id: str
    observable_id: str
    observed_outcome: str
    probability_a: float
    probability_b: float
    log_bayes_factor_a_over_b: float
    interpretation: str
    evidence_kind: str
    scientific_inference_eligible: bool
    independence_cluster_id: str
    preregistration_sha256: str
    outcome_space_id: str
    protocol_sha256: str
    limitations: tuple[str, ...]

    def payload(self) -> dict:
        value = asdict(self)
        value["limitations"] = list(self.limitations)
        return value

    @property
    def sha256(self) -> str:
        return canonical_sha256(self.payload())


@dataclass(frozen=True)
class IndependentVerificationReceipt:
    verification_id: str
    reviewer_id: str
    reviewer_role: str
    reviewer_conflict_check_passed: bool
    independent_recomputation_passed: bool
    recomputed_result_sha256: str
    report_locator: str
    report_sha256: str
    reviewed_at: str


class ComparisonEngine:
    """Pairwise preregistered prediction comparison with fail-closed provenance."""

    def __init__(self, models: Iterable[ModelSpec]):
        model_list = list(models)
        if not model_list:
            raise ValueError("at least one model is required")
        model_ids = [model.model_id for model in model_list]
        if len(model_ids) != len(set(model_ids)):
            raise ValueError("duplicate model_id")
        self.models = {m.model_id: m for m in model_list}
        for model in self.models.values():
            model.validate()
        self.predictions: dict[str, ModelPrediction] = {}
        self.evidence: dict[str, EvidenceRecord] = {}
        self._counted_groups: set[tuple[str, str, str, str]] = set()

    def add_prediction(self, prediction: ModelPrediction) -> None:
        prediction.validate()
        model = self.models.get(prediction.model_id)
        if model is None:
            raise ValueError(f"unknown model: {prediction.model_id}")
        if not model.executable:
            raise ValueError(f"model is not executable: provenance/formalism/adapter gate closed for {model.model_id}")
        if prediction.model_revision != model.revision:
            raise ValueError("prediction model revision does not match registered model")
        if prediction.adapter_id != model.adapter_id:
            raise ValueError("prediction adapter_id does not match registered adapter")
        if prediction.adapter_revision != model.adapter_revision:
            raise ValueError("prediction adapter_revision does not match registered adapter")
        if prediction.adapter_sha256 != model.adapter_sha256:
            raise ValueError("prediction adapter hash does not match registered adapter")
        if prediction.prediction_id in self.predictions:
            raise ValueError("duplicate prediction_id")
        self.predictions[prediction.prediction_id] = prediction

    def add_evidence(self, evidence: EvidenceRecord) -> None:
        evidence.validate()
        if evidence.evidence_id in self.evidence:
            raise ValueError("duplicate evidence_id")
        self.evidence[evidence.evidence_id] = evidence

    def compare(self, prediction_a_id: str, prediction_b_id: str,
                evidence_id: str) -> ComparisonResult:
        a = self.predictions[prediction_a_id]
        b = self.predictions[prediction_b_id]
        evidence = self.evidence[evidence_id]

        if a.model_id == b.model_id:
            raise ValueError("comparison requires two distinct models")
        for field in ("experiment_id", "observable_id", "outcome_space_id"):
            if getattr(a, field) != getattr(b, field) or getattr(a, field) != getattr(evidence, field):
                raise ValueError(f"model predictions and evidence must share {field}")
        if a.preregistration_sha256 != b.preregistration_sha256:
            raise ValueError("competing predictions must share the preregistration hash")
        if evidence.preregistration_sha256 != a.preregistration_sha256:
            raise ValueError("evidence preregistration hash differs from locked predictions")
        if evidence.preregistration_uri != a.preregistration_uri or evidence.preregistration_uri != b.preregistration_uri:
            raise ValueError("evidence and predictions must reference the same preregistration")
        outcomes_a = set(a.probabilities)
        outcomes_b = set(b.probabilities)
        if outcomes_a != outcomes_b:
            raise ValueError("competing models must predict the same declared outcome space")
        if evidence.observed_outcome not in outcomes_a:
            raise ValueError("observed outcome is outside the preregistered outcome space")

        observed_at = _aware_datetime(evidence.observed_at, "observed_at")
        if _aware_datetime(a.prediction_locked_at, "prediction_locked_at") > observed_at:
            raise ValueError("model A prediction was locked after outcome observation")
        if _aware_datetime(b.prediction_locked_at, "prediction_locked_at") > observed_at:
            raise ValueError("model B prediction was locked after outcome observation")
        if not evidence.preregistered:
            raise ValueError("evidence is not marked preregistered; comparison blocked")
        if not evidence.blinded:
            raise ValueError("evidence is not blinded; confirmatory comparison blocked")

        probability_a = float(a.probabilities[evidence.observed_outcome])
        probability_b = float(b.probabilities[evidence.observed_outcome])
        log_bf = math.log(probability_a) - math.log(probability_b)
        if log_bf > 0:
            interpretation = "predictive_support_for_model_a"
        elif log_bf < 0:
            interpretation = "predictive_support_for_model_b"
        else:
            interpretation = "equal_predictive_likelihood"

        eligible_kind = evidence.evidence_kind in {
            EvidenceKind.REPRODUCED, EvidenceKind.EXPERIMENTALLY_SUPPORTED,
        }
        eligible = bool(
            eligible_kind and evidence.independent_replication
            and evidence.preregistered and evidence.blinded
        )
        ordered_pair = f"{a.model_id}::{b.model_id}"
        group_key = (ordered_pair, a.observable_id, a.outcome_space_id,
                     evidence.independence_cluster_id)
        if group_key in self._counted_groups:
            raise ValueError("dependent evidence cluster already counted for this model pair")
        self._counted_groups.add(group_key)

        return ComparisonResult(
            comparison_id=f"{a.prediction_id}::{b.prediction_id}::{evidence.evidence_id}",
            model_a=a.model_id,
            model_b=b.model_id,
            experiment_id=a.experiment_id,
            observable_id=a.observable_id,
            observed_outcome=evidence.observed_outcome,
            probability_a=probability_a,
            probability_b=probability_b,
            log_bayes_factor_a_over_b=log_bf,
            interpretation=interpretation,
            evidence_kind=evidence.evidence_kind.value,
            scientific_inference_eligible=eligible,
            independence_cluster_id=evidence.independence_cluster_id,
            preregistration_sha256=evidence.preregistration_sha256,
            outcome_space_id=a.outcome_space_id,
            protocol_sha256=evidence.protocol_sha256,
            limitations=(
                "A pairwise likelihood ratio is not a posterior model probability.",
                "No prior model probabilities or complete model set are assumed.",
                "The comparison does not establish metaphysical truth or causal mechanism.",
                "Source, protocol, dataset and analysis hashes are recorded but their referenced bytes are not fetched or re-hashed by this module.",
                "Scientific inference eligibility is a software gate, not independent scientific acceptance.",
                "Independent reviewer sign-off remains mandatory.",
            ),
        )

    @staticmethod
    def aggregate_independent(results: Iterable[ComparisonResult]) -> dict:
        values = list(results)
        if not values:
            raise ValueError("at least one comparison result is required")
        first = values[0]
        comparison_basis = (
            first.model_a, first.model_b, first.observable_id,
            first.outcome_space_id, first.protocol_sha256,
            first.preregistration_sha256,
        )
        seen: set[str] = set()
        for result in values:
            candidate_basis = (
                result.model_a, result.model_b, result.observable_id,
                result.outcome_space_id, result.protocol_sha256,
                result.preregistration_sha256,
            )
            if candidate_basis != comparison_basis:
                raise ValueError(
                    "aggregation requires the same ordered model pair, observable, "
                    "outcome space, protocol and preregistration"
                )
            if not result.scientific_inference_eligible:
                raise ValueError("non-replicated, simulated or otherwise ineligible evidence cannot be aggregated")
            if result.independence_cluster_id in seen:
                raise ValueError("duplicate independence cluster would double-count dependent evidence")
            seen.add(result.independence_cluster_id)
        total = sum(item.log_bayes_factor_a_over_b for item in values)
        return {
            "model_a": first.model_a,
            "model_b": first.model_b,
            "independent_comparison_count": len(values),
            "independence_clusters": sorted(seen),
            "experiment_ids": sorted({item.experiment_id for item in values}),
            "observable_id": first.observable_id,
            "outcome_space_id": first.outcome_space_id,
            "protocol_sha256": first.protocol_sha256,
            "preregistration_sha256": first.preregistration_sha256,
            "aggregate_log_bayes_factor_a_over_b": total,
            "interpretation": (
                "aggregate_predictive_support_for_model_a" if total > 0 else
                "aggregate_predictive_support_for_model_b" if total < 0 else
                "equal_aggregate_predictive_likelihood"
            ),
            "limitations": [
                "Aggregation assumes evidence clusters are genuinely independent.",
                "Model priors are not specified; this is not a posterior probability.",
                "This aggregate is not scientific acceptance or a theory-level verdict.",
            ],
        }


def verify_independent_receipt(
    result: ComparisonResult,
    receipt: IndependentVerificationReceipt,
    *,
    model_authors: Mapping[str, tuple[str, ...]],
) -> dict:
    """Validate a separately supplied review receipt; does not conduct the review."""
    blockers: list[str] = []
    if not receipt.verification_id.strip() or not receipt.reviewer_id.strip():
        blockers.append("reviewer identity and verification id are required")
    authors = set(model_authors.get(result.model_a, ())) | set(model_authors.get(result.model_b, ()))
    if receipt.reviewer_id in authors:
        blockers.append("reviewer is an author of a compared model")
    if not receipt.reviewer_conflict_check_passed:
        blockers.append("reviewer conflict check did not pass")
    if not receipt.independent_recomputation_passed:
        blockers.append("independent recomputation was not recorded as passed")
    if receipt.recomputed_result_sha256 != result.sha256:
        blockers.append("independently recomputed result digest does not match")
    if not receipt.report_locator.strip():
        blockers.append("independent report locator is required")
    try:
        _sha256(receipt.report_sha256, "report_sha256")
        _aware_datetime(receipt.reviewed_at, "reviewed_at")
    except ValueError as exc:
        blockers.append(str(exc))
    return {
        "verification_id": receipt.verification_id,
        "passed_receipt_validation": not blockers,
        "independent_research_review_completed": False,
        "blockers": blockers,
        "note": "The engine validates receipt structure only; C5PO or a competent independent reviewer must perform the actual review.",
    }


def default_model_registry() -> list[ModelSpec]:
    """Conservative catalogue. No live scientific adapter is supplied or executable."""
    return [
        ModelSpec(
            "DINGOOS-AC-KERNEL-003", "0.1.0", "DingoOS four-equation AC research kernel",
            "OWNER_SUPPLIED_EQUATIONS_DERIVED_IMPLEMENTATION", ProvenanceClass.DERIVED,
            EvidenceStatus.INSUFFICIENT_EVIDENCE, SourceAuthentication.UNVERIFIED,
            None, None, FormalismStatus.RECOVERED_UNREVIEWED, None, None,
            AdapterStatus.NOT_IMPLEMENTED, None, None, (),
            (
                "Equations A-D are owner-supplied forms preserved in AC-KERNEL-003 Rev 0.1.0.",
                "The software implementation is derived and is not authenticated canonical Beta/Sigma source.",
                "Dimensional conventions are conditional engineering assumptions, not calibrated physical constants.",
            ),
            "Four-equation research kernel: ambient coherence, resource/information current, probability weaving, and thermodynamic circulation.",
            (
                "Physical field identity and amplitude unit remain unresolved.",
                "The B phase-current coefficient and transported quantity remain uncalibrated.",
                "C is an unnormalised weighted score, not a calibrated probability law.",
                "D is not a complete first-law or entropy balance.",
                "No empirical physical validation is claimed; adapter remains disabled.",
            ),
        ),
        ModelSpec(
            "BIF-ORIGINAL", "UNRETRIEVED", "BIF original foundational source",
            "BIF", ProvenanceClass.ORIGINAL, EvidenceStatus.UNKNOWN,
            SourceAuthentication.UNRETRIEVED, None, None,
            FormalismStatus.NOT_RECOVERED, None, None,
            AdapterStatus.NOT_IMPLEMENTED, None, None,
            (), ("Do not infer missing axioms or equations.",),
            "Reserved for authenticated original BIF source",
            ("Protected source remains external and immutable.",
             "Not executable until exact source, formalism and adapter are authenticated and reviewed."),
        ),
        ModelSpec(
            "BIF-RECONSTRUCTION-SANDBOX", "0.0.0", "BIF candidate reconstruction sandbox",
            "BIF_RECONSTRUCTION", ProvenanceClass.RECONSTRUCTED,
            EvidenceStatus.INSUFFICIENT_EVIDENCE,
            SourceAuthentication.UNVERIFIED, None, None,
            FormalismStatus.RECOVERED_UNREVIEWED, None, None,
            AdapterStatus.NOT_IMPLEMENTED, None, None,
            (), ("Reconstruction is not original BIF.",),
            "Isolated sandbox only; no canonical BIF attribution",
            ("No source-to-reconstruction mapping is authenticated.",
             "Must never be promoted into BIF-ORIGINAL."),
        ),
        ModelSpec(
            "CAT-HOFFMAN", "catalogue-0", "Hoffman Conscious Agent Theory",
            "CONSCIOUS_AGENT", ProvenanceClass.PROPOSED,
            EvidenceStatus.UNVERIFIED_HYPOTHESIS,
            SourceAuthentication.UNVERIFIED, None, None,
            FormalismStatus.RECOVERED_UNREVIEWED, None, None,
            AdapterStatus.NOT_IMPLEMENTED, None, None,
            ("Donald Hoffman and collaborators",),
            ("Conscious agents are fundamental.", "Spacetime may be derivative/emergent."),
            "Formal agent dynamics and proposed emergent spacetime interface",
            ("Theoretical proposal; exact primary formalism and adapter not integrated."),
        ),
        ModelSpec(
            "QM-OPERATIONAL-MEASUREMENT", "catalogue-0", "Operational quantum measurement baseline",
            "QUANTUM_FOUNDATIONS", ProvenanceClass.ESTABLISHED_SCIENCE,
            EvidenceStatus.ESTABLISHED_SCIENCE,
            SourceAuthentication.AUTHENTICATED, "Established quantum measurement formalism", None,
            FormalismStatus.RECOVERED_UNREVIEWED, None, None,
            AdapterStatus.NOT_IMPLEMENTED, None, None,
            (), ("Operational outcome probabilities are described by quantum formalism.",),
            "Preparation, measurement and outcome statistics",
            ("Operational formalism does not select one unique interpretation of measurement."),
        ),
        ModelSpec(
            "QM-CONSCIOUSNESS-COLLAPSE", "catalogue-0",
            "Consciousness-dependent collapse hypothesis", "QUANTUM_CONSCIOUSNESS",
            ProvenanceClass.PROPOSED, EvidenceStatus.UNVERIFIED_HYPOTHESIS,
            SourceAuthentication.UNVERIFIED, None, None,
            FormalismStatus.RECOVERED_UNREVIEWED, None, None,
            AdapterStatus.NOT_IMPLEMENTED, None, None, (),
            ("Conscious awareness causally modifies measurement dynamics.",),
            "A specific, mathematically parameterised consciousness-collapse model",
            ("A named formal model and discriminating experiment must be specified; no generic consciousness-collapse adapter is implied."),
        ),
        ModelSpec(
            "IIT", "catalogue-0", "Integrated Information Theory",
            "NEUROSCIENCE", ProvenanceClass.PROPOSED, EvidenceStatus.MIXED_CONTESTED,
            SourceAuthentication.UNVERIFIED, None, None,
            FormalismStatus.RECOVERED_UNREVIEWED, None, None,
            AdapterStatus.NOT_IMPLEMENTED, None, None, (),
            ("Consciousness is related to intrinsic causal/informational structure.",),
            "Theory-specific neural and phenomenological predictions",
            ("Specific version and operational predictions must be pinned."),
        ),
        ModelSpec(
            "GNWT", "catalogue-0", "Global Neuronal Workspace Theory",
            "NEUROSCIENCE", ProvenanceClass.PROPOSED, EvidenceStatus.MIXED_CONTESTED,
            SourceAuthentication.UNVERIFIED, None, None,
            FormalismStatus.RECOVERED_UNREVIEWED, None, None,
            AdapterStatus.NOT_IMPLEMENTED, None, None, (),
            ("Conscious access involves global availability/broadcasting.",),
            "Theory-specific neural and behavioural predictions",
            ("Specific version and operational predictions must be pinned."),
        ),
        ModelSpec(
            "ACTIVE-INFERENCE", "catalogue-0", "Active Inference accounts",
            "COMPUTATIONAL_COGNITION", ProvenanceClass.ESTABLISHED_SCIENCE,
            EvidenceStatus.EVIDENCE_SUPPORTED, SourceAuthentication.UNVERIFIED,
            None, None, FormalismStatus.RECOVERED_UNREVIEWED, None, None,
            AdapterStatus.NOT_IMPLEMENTED, None, None, (),
            ("Perception and action can be modelled through inference and control.",),
            "Computational perception, action and cognition",
            ("Active Inference alone is not a complete phenomenal consciousness theory."),
        ),
        ModelSpec(
            "PHYSICALIST-NEURAL", "catalogue-0", "Physicalist neural accounts",
            "PHYSICALIST", ProvenanceClass.PROPOSED, EvidenceStatus.MIXED_CONTESTED,
            SourceAuthentication.UNVERIFIED, None, None,
            FormalismStatus.NOT_RECOVERED, None, None,
            AdapterStatus.NOT_IMPLEMENTED, None, None, (),
            ("Consciousness depends on physical processes.",),
            "Neural and behavioural correlates of consciousness",
            ("A family label is not a single executable quantitative model."),
        ),
        ModelSpec(
            "EMERGENTIST", "catalogue-0", "Emergentist accounts",
            "EMERGENTIST", ProvenanceClass.PROPOSED, EvidenceStatus.UNVERIFIED_HYPOTHESIS,
            SourceAuthentication.UNVERIFIED, None, None,
            FormalismStatus.NOT_RECOVERED, None, None,
            AdapterStatus.NOT_IMPLEMENTED, None, None, (),
            ("Consciousness emerges from organised physical systems.",),
            "Emergence and explanatory bridge",
            ("Requires a specific formal model and discriminating predictions."),
        ),
        ModelSpec(
            "PANPSYCHISM", "catalogue-0", "Panpsychist accounts",
            "PANPSYCHISM", ProvenanceClass.PROPOSED, EvidenceStatus.NON_EMPIRICAL,
            SourceAuthentication.UNVERIFIED, None, None,
            FormalismStatus.NOT_RECOVERED, None, None,
            AdapterStatus.NOT_IMPLEMENTED, None, None, (),
            ("Consciousness or proto-conscious properties are fundamental or widespread.",),
            "Philosophical/metaphysical position",
            ("Not a single quantitative model; compare only once operational predictions are specified."),
        ),
        ModelSpec(
            "IDEALISM-COSMOPSYCHISM", "catalogue-0", "Idealist and cosmopsychist accounts",
            "IDEALISM", ProvenanceClass.PROPOSED, EvidenceStatus.NON_EMPIRICAL,
            SourceAuthentication.UNVERIFIED, None, None,
            FormalismStatus.NOT_RECOVERED, None, None,
            AdapterStatus.NOT_IMPLEMENTED, None, None, (),
            ("Consciousness or a universal mind is ontologically fundamental.",),
            "Philosophical/metaphysical position",
            ("Not a single quantitative model; do not infer empirical support from conceptual agreement."),
        ),
    ]
