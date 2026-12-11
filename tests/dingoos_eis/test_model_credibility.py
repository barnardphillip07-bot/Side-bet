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


if __name__ == "__main__":
    unittest.main()
