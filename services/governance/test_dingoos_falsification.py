from __future__ import annotations
import hashlib, json, unittest
from services.governance.dingoos_falsification import ACCEPTANCE_CRITERIA, evaluate_acceptance, validate_evidence_record
from services.encyclopaedia.discovery import search_entries
from services.governance.dingoos_integrated_poc_runner import run_human_attestation
from src.study_buddy.mvp import demo_lesson, evaluate_answer, run_session

class Entry:
    def __init__(self, payload: bytes, digest: str | None = None):
        self.object_id, self.version, self.kind, self.classification = "fixture-001", 1, "ENCYCLOPAEDIA_ENTRY", "DERIVED"
        self.payload, self.plaintext_sha256 = payload, digest or hashlib.sha256(payload).hexdigest()
        self.provenance, self.dependencies = {"source": "synthetic-fixture"}, ()
    def json_payload(self):
        return json.loads(self.payload.decode("utf-8"))

class DingoOSFalsificationTests(unittest.TestCase):
    def test_verified_requires_independent_verifier_and_reference(self):
        record = {"claim_id":"c1","epistemic_class":"DERIVED","observation_class":"VERIFIED","source_ref":"PR#51",
            "test_command":"python -m unittest","artifact_sha256":"a"*64,"author_id":"same","verifier_id":"same","verification_ref":""}
        result = validate_evidence_record(record)
        self.assertEqual(result["status"], "FAIL")
        self.assertTrue(any("independent" in error for error in result["errors"]))
        self.assertFalse(result["promotion_performed"])
    def test_experimental_claim_requires_experiment_reference(self):
        record = {"claim_id":"c2","epistemic_class":"PROPOSED","observation_class":"EXPERIMENTALLY_SUPPORTED",
            "source_ref":"lab-record","test_command":"run experiment","artifact_sha256":"b"*64}
        self.assertEqual(validate_evidence_record(record)["status"], "FAIL")
    def test_assumed_simulated_evidence_is_not_promoted(self):
        record = {"claim_id":"c3","epistemic_class":"ASSUMED","observation_class":"SIMULATED",
            "source_ref":"fixture","test_command":"python simulation.py","artifact_sha256":"c"*64}
        result = validate_evidence_record(record)
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["epistemic_class"], "ASSUMED")
        self.assertEqual(result["observation_class"], "SIMULATED")
        self.assertFalse(result["promotion_performed"])
    def test_missing_acceptance_metrics_are_blocked(self):
        result = evaluate_acceptance({})
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["blocked"], len(ACCEPTANCE_CRITERIA))
        self.assertEqual(result["passed"], 0)
        self.assertFalse(result["release_approval"])
    def test_partial_pass_ratio_fails_strict_threshold(self):
        result = evaluate_acceptance({"g1_orphan_identity_and_digest_unchanged":{"passed":20,"total":21}})
        self.assertEqual(result["criteria"][0]["status"], "FAIL")
        self.assertAlmostEqual(result["criteria"][0]["observed_ratio"], 20/21)
        self.assertEqual(result["status"], "FAIL")
    def test_invalid_metric_shape_fails_closed(self):
        result = evaluate_acceptance({"g1_orphan_identity_and_digest_unchanged":{"passed":2,"total":0}})
        self.assertEqual(result["criteria"][0]["status"], "FAIL")
    def test_discovery_rejects_tampered_payload_digest(self):
        raw = json.dumps({"title":"Newton force","body":"net force causes acceleration"}).encode()
        with self.assertRaisesRegex(ValueError, "payload SHA-256"):
            search_entries([Entry(raw, digest="0"*64)], "Newton force")
    def test_study_buddy_keyword_stuffing_is_not_mastery(self):
        result = evaluate_answer(demo_lesson(), "net force force acceleration mass m/s^2 m/s2")
        self.assertEqual(result.score, result.total)
        self.assertIn("not proof of understanding", result.feedback)
        self.assertIn("not semantic grading", result.assessment_method)
    def test_study_buddy_persistence_without_authenticated_adapter_is_blocked(self):
        with self.assertRaisesRegex(RuntimeError, "authenticated Knowledge Snowflake adapter required"):
            run_session(demo_lesson(), "net force acceleration mass m/s^2", approve_progress=True)
    def test_missing_human_attestation_never_passes(self):
        result = run_human_attestation(None, prerequisites_pass=True)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["evidence_class"], "UNV")

if __name__ == "__main__":
    unittest.main()
