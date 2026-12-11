"""Fail-closed validation for DingoOS model credibility dossiers.

The JSON Schema checks record structure. Cross-field rules prevent a model from
being labelled calibrated or validated unless the required evidence classes,
uncertainty treatment, operating domain and independent review are present.
This module does not calculate VVUQ metrics or authenticate referenced evidence.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping

from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError


class ModelCredibilityError(ValueError):
    """Invalid model credibility record or inconsistent evidence disposition."""


def _default_schema_path() -> Path:
    repository_root = Path(__file__).resolve().parents[2]
    return repository_root / "schemas" / "dingoos" / "model-credibility-record.schema.json"


def validate_model_credibility_record(
    record: Mapping[str, Any],
    *,
    schema_path: str | Path | None = None,
) -> tuple[str, ...]:
    """Return structural and evidence-state errors; never mutate or promote a record."""
    if not isinstance(record, Mapping):
        return ("record must be a mapping/object",)
    schema_file = Path(schema_path) if schema_path is not None else _default_schema_path()
    if not schema_file.is_file():
        return (f"model credibility schema not found: {schema_file}",)
    try:
        import json
        schema = json.loads(schema_file.read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        validator = Draft202012Validator(schema)
        structural = sorted(
            validator.iter_errors(record),
            key=lambda error: (list(map(str, error.absolute_path)), error.message),
        )
    except (OSError, ValueError, SchemaError) as exc:
        return (f"cannot load model credibility schema: {exc}",)
    errors = [
        f"{'/'.join(map(str, error.absolute_path)) or '$'}: {error.message}"
        for error in structural
    ]
    if errors:
        return tuple(errors)

    model = record["model_identity"]
    lineage = record["source_lineage"]
    domain = record["operating_domain"]
    verification = record["verification"]
    calibration = record["calibration"]
    validation = record["validation"]
    uncertainty = record["uncertainty"]
    sensitivity = record["sensitivity"]
    convergence = record["convergence"]
    review = record["independent_review"]
    disposition = record["disposition"]
    status = disposition["status"]

    for index, parameter in enumerate(domain["parameters"]):
        if not parameter["lower_bound"] <= parameter["nominal_value"] <= parameter["upper_bound"]:
            errors.append(
                f"operating_domain.parameters[{index}]: nominal value must lie within declared bounds"
            )

    component_types = [component["type"] for component in uncertainty["components"]]
    expected_types = {"ALEATORY", "EPISTEMIC", "MEASUREMENT", "NUMERICAL", "MODEL_FORM"}
    if set(component_types) != expected_types or len(component_types) != len(expected_types):
        errors.append("uncertainty.components: each uncertainty type must appear exactly once")
    component_statuses = {component["status"] for component in uncertainty["components"]}
    if uncertainty["status"] == "QUANTIFIED":
        if "NOT_QUANTIFIED" in component_statuses:
            errors.append("uncertainty: QUANTIFIED cannot contain NOT_QUANTIFIED components")
        if not any(item["status"] == "QUANTIFIED" for item in uncertainty["components"]):
            errors.append("uncertainty: QUANTIFIED requires at least one quantified component")
        if not uncertainty["propagation_method"] or uncertainty["coverage_level"] is None or not uncertainty["coverage_interpretation"]:
            errors.append("uncertainty: QUANTIFIED requires propagation method, coverage level and interpretation")
    for component in uncertainty["components"]:
        if component["status"] == "QUANTIFIED" and not all(
            component.get(field) is not None and component.get(field) != ""
            for field in ("method", "estimate", "unit", "evidence_ref")
        ):
            errors.append(f"uncertainty.{component['type']}: QUANTIFIED requires method, estimate, unit and evidence reference")
    if uncertainty["status"] == "NOT_ASSESSED" and "QUANTIFIED" in component_statuses:
        errors.append("uncertainty: NOT_ASSESSED cannot contain quantified components")

    if lineage["model_source_class"] == "AUTHENTICATED_SOURCE" and lineage["source_authentication_status"] != "AUTHENTICATED":
        errors.append("source_lineage: AUTHENTICATED_SOURCE requires AUTHENTICATED source status")
    if lineage["source_authentication_status"] == "AUTHENTICATED" and lineage["model_source_class"] != "AUTHENTICATED_SOURCE":
        errors.append("source_lineage: AUTHENTICATED status conflicts with non-authenticated model source class")

    if verification["status"] == "PASS" and verification["tests"]:
        failed = [item["test_id"] for item in verification["tests"] if item["result"] != "PASS"]
        if failed:
            errors.append(f"verification: PASS conflicts with non-passing tests: {', '.join(failed)}")

    if calibration["status"] == "PASS":
        if not all(calibration.get(field) for field in ("dataset_ref", "dataset_pedigree_ref", "method", "parameter_set_ref")):
            errors.append("calibration: PASS requires dataset, pedigree, method and calibrated parameter-set references")
    if validation["status"] == "PASS":
        if validation["referent_evidence_class"] not in {"OBSERVED", "REPRODUCED", "EXPERIMENTALLY_SUPPORTED"}:
            errors.append("validation: PASS requires observed, reproduced or experimentally supported referent evidence")
        if not all(validation.get(field) for field in ("dataset_ref", "dataset_pedigree_ref", "protocol_ref", "validation_domain")):
            errors.append("validation: PASS requires dataset, data pedigree, protocol and explicit validation domain")
        if validation["referent_evidence_class"] in {"OBSERVED", "EXPERIMENTALLY_SUPPORTED"} and not validation["measurement_system_ref"]:
            errors.append("validation: measured referent evidence requires a measurement-system/calibration reference")
        if not validation["metrics"]:
            errors.append("validation: PASS requires at least one predeclared comparison metric")
    if calibration["dataset_ref"] and validation["dataset_ref"] and calibration["dataset_ref"] == validation["dataset_ref"]:
        errors.append("calibration and validation must use distinct datasets or separately evidenced disjoint partitions")

    if review["status"] == "ACCEPTED":
        if not review["reviewer_id"] or not review["independent"]:
            errors.append("independent_review: ACCEPTED requires an identified independent reviewer")
        if review["conflict_check"] != "PASS" or review["competence_check"] != "PASS" or not review["evidence_refs"]:
            errors.append("independent_review: ACCEPTED requires passed conflict/competence checks and evidence")
        if review["reviewer_id"] == model["author_id"]:
            errors.append("independent_review: reviewer must not be the model author")

    if sensitivity["status"] == "PASS" and not (
        sensitivity["method"] and sensitivity["parameter_refs"] and sensitivity["evidence_refs"]
    ):
        errors.append("sensitivity: PASS requires method, parameter references and evidence references")
    if convergence["status"] == "PASS" and not (
        convergence["method"] and convergence["refinement_parameter"]
        and len(convergence["levels"]) >= 2 and convergence["acceptance_criterion"]
        and convergence["evidence_ref"]
    ):
        errors.append("convergence: PASS requires method, refinement parameter, at least two levels, criterion and evidence")
    if status == "VERIFICATION_ONLY":
        if verification["status"] != "PASS":
            errors.append("disposition: VERIFICATION_ONLY requires verification PASS")
        if validation["status"] == "PASS" or calibration["status"] == "PASS":
            errors.append("disposition: use CALIBRATED or VALIDATED_WITHIN_DOMAIN when those gates pass")
    elif status == "CALIBRATED":
        if verification["status"] != "PASS" or calibration["status"] != "PASS":
            errors.append("disposition: CALIBRATED requires verification PASS and calibration PASS")
        if validation["status"] == "PASS":
            errors.append("disposition: use VALIDATED_WITHIN_DOMAIN when empirical validation also passes")
        if review["status"] != "ACCEPTED":
            errors.append("disposition: CALIBRATED requires accepted independent review")
    elif status == "VALIDATED_WITHIN_DOMAIN":
        if verification["status"] != "PASS" or validation["status"] != "PASS":
            errors.append("disposition: VALIDATED_WITHIN_DOMAIN requires verification and empirical validation PASS")
        if uncertainty["status"] != "QUANTIFIED":
            errors.append("disposition: VALIDATED_WITHIN_DOMAIN requires quantified uncertainty")
        if sensitivity["status"] not in {"PASS", "NOT_APPLICABLE"}:
            errors.append("disposition: VALIDATED_WITHIN_DOMAIN requires sensitivity PASS or justified NOT_APPLICABLE")
        if convergence["status"] not in {"PASS", "NOT_APPLICABLE"}:
            errors.append("disposition: VALIDATED_WITHIN_DOMAIN requires convergence PASS or justified NOT_APPLICABLE")
        if review["status"] != "ACCEPTED":
            errors.append("disposition: VALIDATED_WITHIN_DOMAIN requires accepted independent review")
        if record["intended_use"]["risk_class"] in {"HIGH", "CRITICAL"} and (
            sensitivity["status"] != "PASS" or convergence["status"] != "PASS"
        ):
            errors.append("disposition: HIGH/CRITICAL risk requires completed sensitivity and convergence PASS")
        if domain["extrapolation_permitted"]:
            errors.append("disposition: extrapolation beyond the evidenced validation domain is not permitted by this record")
    elif status == "UNASSESSED":
        if verification["status"] == "PASS" or calibration["status"] == "PASS" or validation["status"] == "PASS":
            errors.append("disposition: UNASSESSED conflicts with one or more completed PASS gates")
    elif status == "REJECTED":
        if not (
            verification["status"] == "FAIL"
            or calibration["status"] == "FAIL"
            or validation["status"] == "FAIL"
            or review["status"] == "REJECTED"
        ):
            errors.append("disposition: REJECTED requires a failed gate or rejected review")

    if status in {"CALIBRATED", "VALIDATED_WITHIN_DOMAIN"} and review["status"] != "ACCEPTED":
        errors.append("disposition: higher credibility states require independent acceptance")
    if status == "VALIDATED_WITHIN_DOMAIN" and validation["dataset_ref"] == calibration["dataset_ref"] and calibration["dataset_ref"] is not None:
        errors.append("disposition: calibration and validation data leakage is not permitted")

    return tuple(errors)


def assert_valid_model_credibility_record(
    record: Mapping[str, Any],
    *,
    schema_path: str | Path | None = None,
) -> None:
    errors = validate_model_credibility_record(record, schema_path=schema_path)
    if errors:
        raise ModelCredibilityError("; ".join(errors))
