import copy
import unittest
from services.governance.policy_engine import evaluate_evidence, load_policy, validate_policy


def full_evidence(policy, sector):
    overlay = next(x for x in policy["sectors"] if x["sector"] == sector)
    controls = policy["baseline_controls"] + overlay["additional_controls"]
    return {
        item["control_id"]: {
            "status": "verified",
            "evidence_ref": f"evidence://test/{item['control_id']}",
            "verified_by": "independent-reviewer",
            "verified_at": "2026-12-02T10:00:00+11:00",
        }
        for item in controls
    }


class CriticalInfrastructurePolicyTests(unittest.TestCase):
    def setUp(self):
        self.policy = load_policy()

    def test_policy_is_valid_and_covers_all_registered_sectors(self):
        validate_policy(self.policy)
        self.assertGreaterEqual(len(self.policy["sectors"]), 12)

    def test_education_first_poc_requires_baseline_and_education_controls(self):
        result = evaluate_evidence("education", {}, self.policy)
        self.assertEqual(result["result"], "BLOCKED")
        self.assertEqual(result["controls_required"], 22)
        ids = {gap["control_id"] for gap in result["gaps"]}
        self.assertIn("EDU-01", ids)
        self.assertIn("AI-01", ids)
        self.assertFalse(result["certification"])

    def test_complete_health_and_energy_evidence_only_means_schema_complete(self):
        for sector in ("health", "energy", "water", "finance", "emergency_services"):
            result = evaluate_evidence(sector, full_evidence(self.policy, sector), self.policy)
            self.assertEqual(result["result"], "EVIDENCE_COMPLETE")
            self.assertFalse(result["certification"])

    def test_unknown_sector_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "unsupported sector"):
            evaluate_evidence("space_mining", {}, self.policy)

    def test_unverified_or_undated_evidence_does_not_pass(self):
        evidence = full_evidence(self.policy, "education")
        evidence["AI-01"]["status"] = "self_asserted"
        evidence["SEC-01"]["verified_at"] = "2026-12-02T10:00:00"
        result = evaluate_evidence("education", evidence, self.policy)
        self.assertEqual(result["result"], "BLOCKED")
        self.assertEqual(len(result["gaps"]), 2)

    def test_sector_overlay_cannot_remove_or_override_baseline(self):
        altered = copy.deepcopy(self.policy)
        altered["sectors"][0]["additional_controls"][0]["control_id"] = "AI-01"
        with self.assertRaisesRegex(ValueError, "cannot override"):
            validate_policy(altered)

    def test_duplicate_baseline_control_fails(self):
        altered = copy.deepcopy(self.policy)
        altered["baseline_controls"].append(copy.deepcopy(altered["baseline_controls"][0]))
        with self.assertRaisesRegex(ValueError, "unique"):
            validate_policy(altered)


if __name__ == "__main__":
    unittest.main()
