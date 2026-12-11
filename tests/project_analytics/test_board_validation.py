import unittest
from datetime import datetime, timezone

from dingoos_project_analytics.analytics import board_health_snapshot
from dingoos_project_analytics.validation import (
    audit_work_item_graph,
    validate_evidence_promotion,
)


def valid_hierarchy():
    return [
        {
            "id": "OBJ-001", "level": "L0_PORTFOLIO", "item_type": "objective",
            "parent_id": None, "department": "CROSS_DEPARTMENT",
            "delivery_state": "READY", "evidence_maturity": "E0_NONE",
            "decision_state": "NOT_REQUESTED", "acceptance_criteria": ["Portfolio objective accepted"],
            "dependencies": [], "updated_at": "2026-12-01T00:00:00Z",
        },
        {
            "id": "DEPT-MATH", "level": "L1_DEPARTMENT", "item_type": "department",
            "parent_id": "OBJ-001", "department": "MATHEMATICS",
            "delivery_state": "IN_PROGRESS", "evidence_maturity": "E0_NONE",
            "decision_state": "NOT_REQUESTED", "acceptance_criteria": ["Department outcomes mapped"],
            "dependencies": [], "updated_at": "2026-12-01T00:00:00Z",
        },
        {
            "id": "PG-MFR", "level": "L2_PROGRAMME", "item_type": "programme",
            "parent_id": "DEPT-MATH", "department": "MATHEMATICS", "programme": "MFR",
            "delivery_state": "IN_PROGRESS", "evidence_maturity": "E0_NONE",
            "decision_state": "NOT_REQUESTED", "acceptance_criteria": ["Equation inventory reconciled"],
            "dependencies": [], "updated_at": "2026-12-01T00:00:00Z",
        },
        {
            "id": "WS-EQ", "level": "L3_WORKSTREAM", "item_type": "workstream",
            "parent_id": "PG-MFR", "department": "MATHEMATICS", "programme": "MFR",
            "delivery_state": "IN_PROGRESS", "evidence_maturity": "E0_NONE",
            "decision_state": "NOT_REQUESTED", "acceptance_criteria": ["Source and symbol map produced"],
            "dependencies": [], "updated_at": "2026-12-01T00:00:00Z",
        },
        {
            "id": "TASK-EQ-001", "level": "L4_EXECUTION", "item_type": "task",
            "parent_id": "WS-EQ", "department": "MATHEMATICS", "programme": "MFR",
            "owner": "reviewer-to-be-assigned", "delivery_state": "DONE",
            "evidence_maturity": "E2_SOURCE_LINKED", "decision_state": "HOLD",
            "acceptance_criteria": ["Equation source identity and revision are recorded"],
            "source_refs": [{"uri": "https://example.org/equation", "revision_or_hash": "rev-1"}],
            "evidence_refs": [], "dependencies": [], "updated_at": "2026-12-01T00:00:00Z",
            "last_verified_at": "2026-11-30T00:00:00Z",
            "started_at": "2026-11-28T00:00:00Z", "target_at": "2026-12-10T00:00:00Z",
        },
    ]


class BoardGraphValidationTests(unittest.TestCase):
    def test_valid_five_level_hierarchy_passes(self):
        result = audit_work_item_graph(valid_hierarchy())
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["item_count"], 5)

    def test_wrong_parent_level_fails(self):
        items = valid_hierarchy()
        items[-1]["parent_id"] = "PG-MFR"
        result = audit_work_item_graph(items)
        self.assertEqual(result["status"], "FAIL")
        self.assertTrue(any("immediately above" in error for error in result["errors"]))

    def test_missing_parent_fails(self):
        items = valid_hierarchy()
        items[-1]["parent_id"] = "WS-MISSING"
        result = audit_work_item_graph(items)
        self.assertTrue(any("does not exist" in error for error in result["errors"]))

    def test_blocking_cycle_fails(self):
        items = valid_hierarchy()
        items[3]["dependencies"] = [{"target_id": "TASK-EQ-001", "relation": "BLOCKS"}]
        items[4]["dependencies"] = [{"target_id": "WS-EQ", "relation": "REQUIRES_EVIDENCE"}]
        result = audit_work_item_graph(items)
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["blocking_cycle_count"], 1)

    def test_lineage_cycle_is_not_a_blocking_cycle(self):
        items = valid_hierarchy()
        items[3]["dependencies"] = [{"target_id": "TASK-EQ-001", "relation": "DERIVES_FROM"}]
        items[4]["dependencies"] = [{"target_id": "WS-EQ", "relation": "DERIVES_FROM"}]
        result = audit_work_item_graph(items)
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["blocking_cycle_count"], 0)


class EvidencePromotionTests(unittest.TestCase):
    def test_e3_requires_reproducibility_bundle(self):
        self.assertTrue(validate_evidence_promotion("E3_REPRODUCIBLE", {}))
        packet = {
            "reproducibility": {
                "run_id": "RUN-001",
                "code_revision": "abc1234",
                "environment": "python-3.12-pinned",
                "inputs_hash": "sha256:1234",
                "result": "PASS",
            }
        }
        self.assertEqual(validate_evidence_promotion("E3_REPRODUCIBLE", packet), [])

    def test_e4_requires_accepted_independent_review(self):
        packet = {"review": {"review_ref": "review://1", "reviewer_id": "reviewer-2", "independent": False, "result": "ACCEPTED"}}
        self.assertTrue(validate_evidence_promotion("E4_INDEPENDENTLY_REVIEWED", packet))
        packet["review"]["independent"] = True
        self.assertEqual(validate_evidence_promotion("E4_INDEPENDENTLY_REVIEWED", packet), [])

    def test_e5_physical_requires_calibration_and_uncertainty(self):
        packet = {
            "validation_domain": "PHYSICAL",
            "validation_scope": "specific beam configuration and test envelope",
            "validation_method": "preregistered calibrated bench protocol",
            "limitations": ["single prototype; no production reliability claim"],
            "protocol_ref": "protocol://001",
            "raw_data_ref": "sha256:raw-data",
            "calibration_chain_ref": "calibration://001",
            "uncertainty_budget_ref": "uncertainty://001",
            "review": {"review_ref": "review://1", "reviewer_id": "independent-1", "independent": True, "result": "ACCEPTED"},
        }
        self.assertEqual(validate_evidence_promotion("E5_VALIDATED_IN_SCOPE", packet), [])

    def test_e5_subjective_experience_cannot_be_labelled_objective_external_validation(self):
        packet = {
            "validation_domain": "HUMAN_SUBJECTIVE",
            "validation_scope": "objective external perception claim",
            "validation_method": "session diary",
            "limitations": ["self-report only"],
            "session_log_ref": "session://1",
            "instrument_or_questionnaire_ref": "questionnaire://1",
            "consent_or_ethics_ref": "ethics://1",
            "claim_scope": "objective external event verification",
            "review": {"review_ref": "review://1", "reviewer_id": "independent-1", "independent": True, "result": "ACCEPTED"},
        }
        errors = validate_evidence_promotion("E5_VALIDATED_IN_SCOPE", packet)
        self.assertTrue(any("subjective/self-report" in error for error in errors))


class BoardAnalyticsTests(unittest.TestCase):
    def test_rollups_keep_delivery_evidence_and_decisions_separate(self):
        items = valid_hierarchy()
        report = board_health_snapshot(items, as_of=datetime(2026, 12, 1, tzinfo=timezone.utc), stale_after_days=14)
        self.assertEqual(report["scope"]["item_count"], 5)
        self.assertEqual(report["delivery"]["counts"]["DONE"], 1)
        self.assertEqual(report["evidence"]["maturity_counts"]["E2_SOURCE_LINKED"], 1)
        self.assertEqual(report["decisions"]["state_counts"]["HOLD"], 1)
        self.assertEqual(report["rollups"]["by_department"]["MATHEMATICS"]["item_count"], 4)
        self.assertIn("scope", report)
        self.assertNotIn("overall_completion_score", report)

    def test_naive_snapshot_time_rejected(self):
        with self.assertRaises(ValueError):
            board_health_snapshot(valid_hierarchy(), as_of=datetime(2026, 12, 1))


if __name__ == "__main__":
    unittest.main()
