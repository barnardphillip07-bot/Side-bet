import copy
import json
from pathlib import Path
import unittest

from dingoos_eis.model_credibility import validate_model_credibility_record

ROOT = Path(__file__).resolve().parents[2]
RECORD_PATH = ROOT / "examples" / "dingoos" / "WLC-001-MODEL-CREDIBILITY-RECORD-Rev0.1.json"


class ModelCredibilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(RECORD_PATH.read_text(encoding="utf-8"))

    def test_wlc001_record_is_structurally_valid_and_verification_only(self):
        self.assertEqual(validate_model_credibility_record(self.record), ())
        self.assertEqual(self.record["disposition"]["status"], "VERIFICATION_ONLY")
        self.assertEqual(self.record["validation"]["status"], "NOT_RUN")

    def test_cannot_promote_to_validated_without_empirical_validation(self):
        record = copy.deepcopy(self.record)
        record["disposition"]["status"] = "VALIDATED_WITHIN_DOMAIN"
        errors = validate_model_credibility_record(record)
        self.assertTrue(any("empirical validation PASS" in error for error in errors))

    def test_simulated_data_cannot_support_validation_pass(self):
        record = copy.deepcopy(self.record)
        record["validation"].update({
            "status": "PASS",
            "referent_evidence_class": "SIMULATED",
            "dataset_ref": "simulated://synthetic-reference",
            "validation_domain": "synthetic simulation only"
        })
        errors = validate_model_credibility_record(record)
        self.assertTrue(any("observed, reproduced or experimentally supported" in error for error in errors))

    def test_calibration_and_validation_data_must_be_separate(self):
        record = copy.deepcopy(self.record)
        record["calibration"].update({
            "status": "PASS",
            "dataset_ref": "dataset://same",
            "method": "parameter fitting"
        })
        record["validation"].update({
            "status": "PASS",
            "referent_evidence_class": "OBSERVED",
            "dataset_ref": "dataset://same",
            "validation_domain": "declared referent domain"
        })
        errors = validate_model_credibility_record(record)
        self.assertTrue(any("distinct datasets" in error for error in errors))

    def test_quantified_uncertainty_cannot_hide_unquantified_components(self):
        record = copy.deepcopy(self.record)
        record["uncertainty"].update({
            "status": "QUANTIFIED",
            "propagation_method": "Monte Carlo",
            "coverage_level": 0.95
        })
        errors = validate_model_credibility_record(record)
        self.assertTrue(any("QUANTIFIED cannot contain NOT_QUANTIFIED" in error for error in errors))

    def test_independent_reviewer_cannot_be_model_author(self):
        record = copy.deepcopy(self.record)
        record["calibration"].update({
            "status": "PASS",
            "dataset_ref": "dataset://calibration",
            "method": "parameter fitting"
        })
        record["independent_review"].update({
            "status": "ACCEPTED",
            "reviewer_id": record["model_identity"]["author_id"],
            "independent": True,
            "conflict_check": "PASS",
            "competence_check": "PASS",
            "evidence_refs": ["review://evidence"]
        })
        record["disposition"]["status"] = "CALIBRATED"
        errors = validate_model_credibility_record(record)
        self.assertTrue(any("reviewer must not be the model author" in error for error in errors))

    def test_operating_domain_nominal_must_be_within_bounds(self):
        record = copy.deepcopy(self.record)
        record["operating_domain"]["parameters"][0]["nominal_value"] = 6.0
        errors = validate_model_credibility_record(record)
        self.assertTrue(any("nominal value must lie within" in error for error in errors))

    def test_schema_rejects_unknown_fields(self):
        record = copy.deepcopy(self.record)
        record["unreviewed_shortcut"] = True
        errors = validate_model_credibility_record(record)
        self.assertTrue(any("Additional properties are not allowed" in error for error in errors))

    def _validated_candidate(self):
        record = copy.deepcopy(self.record)
        record["disposition"]["status"] = "VALIDATED_WITHIN_DOMAIN"
        record["validation"].update({
            "status": "PASS",
            "referent_evidence_class": "OBSERVED",
            "dataset_ref": "dataset://independent-validation",
            "dataset_pedigree_ref": None,
            "measurement_system_ref": "instrument://calibration-certificate",
            "protocol_ref": "protocol://pre-registered-validation",
            "validation_domain": "declared laboratory operating envelope",
            "metrics": [{
                "name": "frequency_error",
                "unit": "Hz",
                "acceptance_criterion": "predefined tolerance",
                "result": "within criterion"
            }]
        })
        record["uncertainty"].update({
            "status": "QUANTIFIED",
            "propagation_method": "Monte Carlo",
            "coverage_level": 0.95,
            "coverage_interpretation": "95% coverage interval under the declared input distributions"
        })
        for component in record["uncertainty"]["components"]:
            if component["type"] in {"EPISTEMIC", "NUMERICAL", "MODEL_FORM"}:
                component.update({
                    "status": "QUANTIFIED",
                    "method": "Monte Carlo",
                    "estimate": 0.01,
                    "unit": "Hz",
                    "evidence_ref": "evidence://uq-run"
                })
        record["sensitivity"].update({
            "status": "PASS",
            "method": "one-at-a-time plus global sensitivity",
            "parameter_refs": ["parameter://mass", "parameter://stiffness"],
            "evidence_refs": ["evidence://sensitivity"],
            "rationale": "Predeclared sensitivity acceptance criteria passed."
        })
        record["convergence"].update({
            "status": "PASS",
            "method": "time-step refinement",
            "refinement_parameter": "time_step_s",
            "levels": [
                {"value": 0.002, "output_value": 1.59, "unit": "Hz"},
                {"value": 0.001, "output_value": 1.591, "unit": "Hz"}
            ],
            "acceptance_criterion": "difference below predeclared tolerance",
            "evidence_ref": "evidence://convergence",
            "rationale": "Refinement criterion passed."
        })
        record["independent_review"].update({
            "status": "ACCEPTED",
            "reviewer_id": "independent-reviewer",
            "independent": True,
            "conflict_check": "PASS",
            "competence_check": "PASS",
            "evidence_refs": ["review://report"],
            "rationale": "Independent domain review accepted."
        })
        return record

    def test_validated_record_requires_data_pedigree(self):
        record = self._validated_candidate()
        errors = validate_model_credibility_record(record)
        self.assertTrue(any("data pedigree" in error for error in errors))

    def test_high_risk_validation_requires_sensitivity_and_convergence(self):
        record = self._validated_candidate()
        record["model_identity"]["risk_class"] = "HIGH"
        record["sensitivity"]["status"] = "NOT_RUN"
        record["convergence"]["status"] = "NOT_RUN"
        errors = validate_model_credibility_record(record)
        self.assertTrue(any("HIGH/CRITICAL risk requires" in error for error in errors))

    def test_quantified_components_require_method_estimate_unit_and_evidence(self):
        record = copy.deepcopy(self.record)
        record["uncertainty"].update({
            "status": "QUANTIFIED",
            "propagation_method": "Monte Carlo",
            "coverage_level": 0.95,
            "coverage_interpretation": "95% interval"
        })
        for component in record["uncertainty"]["components"]:
            if component["status"] == "NOT_QUANTIFIED":
                component.update({
                    "status": "QUANTIFIED",
                    "method": "Monte Carlo",
                    "estimate": 0.01,
                    "unit": "Hz",
                    "evidence_ref": None
                })
        errors = validate_model_credibility_record(record)
        self.assertTrue(any("requires method, estimate, unit and evidence reference" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
