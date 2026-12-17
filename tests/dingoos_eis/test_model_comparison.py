import unittest

from dingoos_eis.model_comparison import (
    AdapterStatus,
    ComparisonEngine,
    EvidenceKind,
    EvidenceRecord,
    EvidenceStatus,
    FormalismStatus,
    IndependentVerificationReceipt,
    ModelPrediction,
    ModelSpec,
    ProvenanceClass,
    SourceAuthentication,
    canonical_sha256,
    default_model_registry,
    verify_independent_receipt,
)

HASH_A = "a" * 64
HASH_B = "b" * 64
HASH_C = "c" * 64
HASH_D = "d" * 64


def executable_model(model_id, author):
    return ModelSpec(
        model_id=model_id,
        revision="test-1",
        name=model_id,
        family="software-test-fixture",
        provenance_class=ProvenanceClass.DERIVED,
        evidence_status=EvidenceStatus.UNVERIFIED_HYPOTHESIS,
        source_authentication=SourceAuthentication.AUTHENTICATED,
        source_locator=f"fixture://{model_id}/source",
        source_sha256=HASH_A,
        formalism_status=FormalismStatus.INDEPENDENTLY_REVIEWED,
        formalism_locator=f"fixture://{model_id}/formalism",
        formalism_sha256=HASH_B,
        adapter_status=AdapterStatus.VERIFIED,
        adapter_locator=f"fixture://{model_id}/adapter",
        adapter_sha256=HASH_C,
        adapter_id=f"adapter-{model_id}",
        adapter_revision="1",
        authors=(author,),
        assumptions=("Synthetic software-test fixture; not a scientific model.",),
        declared_scope="Unit tests only",
    )


def prediction(prediction_id, model_id, author, probs=None):
    return ModelPrediction(
        prediction_id=prediction_id,
        model_id=model_id,
        model_revision="test-1",
        adapter_id=f"adapter-{model_id}",
        adapter_revision="1",
        adapter_sha256=HASH_C,
        experiment_id="EXP-001",
        observable_id="OBS-OUTCOME",
        outcome_space_id="OUTCOMES-01",
        probabilities=probs or {"yes": 0.8, "no": 0.2},
        preregistration_uri="fixture://preregistration/001",
        preregistration_sha256=HASH_D,
        preregistered_at="2026-12-10T00:00:00Z",
        prediction_locked_at="2026-12-11T00:00:00Z",
        authors=(author,),
        assumptions=("Synthetic unit-test likelihoods only.",),
    )


def evidence(evidence_id="E-001", *, cluster="CLUSTER-001",
             kind=EvidenceKind.TEST_FIXTURE, independently_replicated=False,
             observed_at="2026-12-12T00:00:00Z", prereg_hash=HASH_D,
             preregistered=True, blinded=True):
    return EvidenceRecord(
        evidence_id=evidence_id,
        experiment_id="EXP-001",
        observable_id="OBS-OUTCOME",
        outcome_space_id="OUTCOMES-01",
        observed_outcome="yes",
        preregistration_uri="fixture://preregistration/001",
        preregistration_sha256=prereg_hash,
        protocol_uri="fixture://protocol/001",
        protocol_sha256=HASH_A,
        dataset_uri="fixture://dataset/001",
        dataset_sha256=HASH_B,
        analysis_code_uri="fixture://analysis/001",
        analysis_code_sha256=HASH_C,
        evidence_kind=kind,
        preregistered=preregistered,
        blinded=blinded,
        independent_replication=independently_replicated,
        independence_cluster_id=cluster,
        observed_at=observed_at,
    )


class ModelComparisonTests(unittest.TestCase):
    def setUp(self):
        self.engine = ComparisonEngine([
            executable_model("MODEL-A", "author-a"),
            executable_model("MODEL-B", "author-b"),
        ])
        self.engine.add_prediction(prediction("P-A", "MODEL-A", "author-a"))
        self.engine.add_prediction(prediction(
            "P-B", "MODEL-B", "author-b",
            probs={"yes": 0.4, "no": 0.6},
        ))

    def test_duplicate_model_ids_are_rejected(self):
        model = executable_model("DUPLICATE", "author-a")
        with self.assertRaisesRegex(ValueError, "duplicate model_id"):
            ComparisonEngine([model, model])

    def test_prediction_adapter_identity_and_revision_must_match_registry(self):
        bad_id = ModelPrediction(**{
            **prediction("P-BAD-ID", "MODEL-A", "author-a").__dict__,
            "adapter_id": "different-adapter",
        })
        with self.assertRaisesRegex(ValueError, "adapter_id"):
            self.engine.add_prediction(bad_id)
        bad_revision = ModelPrediction(**{
            **prediction("P-BAD-REV", "MODEL-A", "author-a").__dict__,
            "adapter_revision": "2",
        })
        with self.assertRaisesRegex(ValueError, "adapter_revision"):
            self.engine.add_prediction(bad_revision)

    def test_pairwise_log_bayes_factor_is_deterministic(self):
        self.engine.add_evidence(evidence())
        result = self.engine.compare("P-A", "P-B", "E-001")
        self.assertAlmostEqual(result.log_bayes_factor_a_over_b, 0.6931471805599453)
        self.assertEqual(result.interpretation, "predictive_support_for_model_a")
        self.assertFalse(result.scientific_inference_eligible)
        self.assertEqual(result.sha256, canonical_sha256(result.payload()))

    def test_default_scientific_catalogue_is_quarantined(self):
        registry = default_model_registry()
        self.assertEqual(len(registry), 13)
        self.assertTrue(all(not model.executable for model in registry))
        ac_kernel = next(m for m in registry if m.model_id == "DINGOOS-AC-KERNEL-003")
        self.assertEqual(ac_kernel.provenance_class, ProvenanceClass.DERIVED)
        self.assertEqual(ac_kernel.source_authentication, SourceAuthentication.UNVERIFIED)
        self.assertEqual(ac_kernel.adapter_status, AdapterStatus.NOT_IMPLEMENTED)
        self.assertFalse(ac_kernel.executable)
        bif = next(model for model in registry if model.model_id == "BIF-ORIGINAL")
        self.assertEqual(bif.provenance_class, ProvenanceClass.ORIGINAL)
        self.assertEqual(bif.source_authentication, SourceAuthentication.UNRETRIEVED)
        self.assertIsNone(bif.formalism_locator)
        reconstruction = next(
            model for model in registry
            if model.model_id == "BIF-RECONSTRUCTION-SANDBOX"
        )
        self.assertEqual(reconstruction.provenance_class, ProvenanceClass.RECONSTRUCTED)
        self.assertNotEqual(reconstruction.model_id, bif.model_id)

    def test_unexecutable_model_cannot_register_prediction(self):
        cat = next(m for m in default_model_registry() if m.model_id == "CAT-HOFFMAN")
        engine = ComparisonEngine([cat, executable_model("MODEL-B", "author-b")])
        p = prediction("P-CAT", "CAT-HOFFMAN", "author-cat")
        with self.assertRaisesRegex(ValueError, "not executable"):
            engine.add_prediction(p)

    def test_invalid_probability_vector_rejected(self):
        p = prediction("BAD", "MODEL-A", "author-a", {"yes": 0.8, "no": 0.3})
        with self.assertRaisesRegex(ValueError, "sum to 1"):
            p.validate()

    def test_zero_probability_rejected_to_avoid_unbounded_numeric_ratio(self):
        p = prediction("BAD", "MODEL-A", "author-a", {"yes": 1.0, "no": 0.0})
        with self.assertRaisesRegex(ValueError, "in"):
            p.validate()

    def test_preregistration_hash_must_match_evidence(self):
        self.engine.add_evidence(evidence(prereg_hash="e" * 64))
        with self.assertRaisesRegex(ValueError, "preregistration hash differs"):
            self.engine.compare("P-A", "P-B", "E-001")

    def test_preregistration_required(self):
        self.engine.add_evidence(evidence(preregistered=False))
        with self.assertRaisesRegex(ValueError, "not marked preregistered"):
            self.engine.compare("P-A", "P-B", "E-001")

    def test_blinding_required_for_confirmatory_comparison(self):
        self.engine.add_evidence(evidence(blinded=False))
        with self.assertRaisesRegex(ValueError, "not blinded"):
            self.engine.compare("P-A", "P-B", "E-001")

    def test_prediction_must_be_locked_before_outcome(self):
        self.engine.add_prediction(ModelPrediction(**{
            **prediction("P-LATE", "MODEL-A", "author-a").__dict__,
            "prediction_locked_at": "2026-12-13T00:00:00Z",
        }))
        self.engine.add_evidence(evidence())
        with self.assertRaisesRegex(ValueError, "locked after"):
            self.engine.compare("P-LATE", "P-B", "E-001")

    def test_simulation_never_eligible_for_scientific_inference(self):
        self.engine.add_evidence(evidence(kind=EvidenceKind.SIMULATED,
                                          independently_replicated=True))
        result = self.engine.compare("P-A", "P-B", "E-001")
        self.assertFalse(result.scientific_inference_eligible)

    def test_reproduced_independent_record_can_pass_software_eligibility_gate(self):
        self.engine.add_evidence(evidence(
            kind=EvidenceKind.REPRODUCED, independently_replicated=True,
        ))
        result = self.engine.compare("P-A", "P-B", "E-001")
        self.assertTrue(result.scientific_inference_eligible)
        self.assertIn("Independent reviewer sign-off remains mandatory.", result.limitations)

    def test_double_counting_same_independence_cluster_blocked(self):
        self.engine.add_evidence(evidence("E-001", cluster="SAME"))
        self.engine.add_evidence(evidence("E-002", cluster="SAME"))
        self.engine.compare("P-A", "P-B", "E-001")
        with self.assertRaisesRegex(ValueError, "already counted"):
            self.engine.compare("P-A", "P-B", "E-002")

    def test_aggregate_requires_independent_clusters(self):
        self.engine.add_evidence(evidence(
            "E-001", cluster="RUN-1", kind=EvidenceKind.REPRODUCED,
            independently_replicated=True,
        ))
        self.engine.add_evidence(evidence(
            "E-002", cluster="RUN-2", kind=EvidenceKind.REPRODUCED,
            independently_replicated=True,
        ))
        first = self.engine.compare("P-A", "P-B", "E-001")
        second = self.engine.compare("P-A", "P-B", "E-002")
        combined = ComparisonEngine.aggregate_independent([first, second])
        self.assertEqual(combined["independent_comparison_count"], 2)
        self.assertEqual(combined["experiment_ids"], ["EXP-001"])
        self.assertAlmostEqual(
            combined["aggregate_log_bayes_factor_a_over_b"],
            first.log_bayes_factor_a_over_b + second.log_bayes_factor_a_over_b,
        )

    def test_aggregate_allows_independent_replications_with_distinct_experiment_ids(self):
        self.engine.add_evidence(evidence(
            "E-REP-1", cluster="SITE-A", kind=EvidenceKind.REPRODUCED,
            independently_replicated=True,
        ))
        second_evidence = EvidenceRecord(**{
            **evidence("E-REP-2", cluster="SITE-B", kind=EvidenceKind.REPRODUCED,
                       independently_replicated=True).__dict__,
            "experiment_id": "EXP-002",
        })
        self.engine.add_evidence(second_evidence)
        self.engine.add_prediction(ModelPrediction(**{
            **prediction("P-A-REP2", "MODEL-A", "author-a").__dict__,
            "experiment_id": "EXP-002",
        }))
        self.engine.add_prediction(ModelPrediction(**{
            **prediction("P-B-REP2", "MODEL-B", "author-b",
                         probs={"yes": 0.4, "no": 0.6}).__dict__,
            "experiment_id": "EXP-002",
        }))
        second = self.engine.compare("P-A-REP2", "P-B-REP2", "E-REP-2")
        # Build the first result with predictions bound to the first experiment.
        self.engine.add_prediction(prediction("P-A-REP1", "MODEL-A", "author-a"))
        self.engine.add_prediction(prediction("P-B-REP1", "MODEL-B", "author-b",
                                              probs={"yes": 0.4, "no": 0.6}))
        first = self.engine.compare("P-A-REP1", "P-B-REP1", "E-REP-1")
        combined = ComparisonEngine.aggregate_independent([first, second])
        self.assertEqual(combined["experiment_ids"], ["EXP-001", "EXP-002"])
        self.assertEqual(combined["independent_comparison_count"], 2)

    def test_aggregate_rejects_test_fixtures(self):
        self.engine.add_evidence(evidence())
        result = self.engine.compare("P-A", "P-B", "E-001")
        with self.assertRaisesRegex(ValueError, "cannot be aggregated"):
            ComparisonEngine.aggregate_independent([result])

    def test_independent_receipt_rejects_model_author(self):
        self.engine.add_evidence(evidence())
        result = self.engine.compare("P-A", "P-B", "E-001")
        receipt = IndependentVerificationReceipt(
            verification_id="V-001", reviewer_id="author-a",
            reviewer_role="C5PO", reviewer_conflict_check_passed=True,
            independent_recomputation_passed=True,
            recomputed_result_sha256=result.sha256,
            report_locator="fixture://review/report",
            report_sha256=HASH_D, reviewed_at="2026-12-13T00:00:00Z",
        )
        checked = verify_independent_receipt(
            result, receipt,
            model_authors={"MODEL-A": ("author-a",), "MODEL-B": ("author-b",)},
        )
        self.assertFalse(checked["passed_receipt_validation"])
        self.assertFalse(checked["independent_research_review_completed"])
        self.assertIn("reviewer is an author of a compared model", checked["blockers"])

    def test_independent_receipt_requires_matching_result_digest(self):
        self.engine.add_evidence(evidence())
        result = self.engine.compare("P-A", "P-B", "E-001")
        receipt = IndependentVerificationReceipt(
            verification_id="V-002", reviewer_id="independent-reviewer",
            reviewer_role="C5PO", reviewer_conflict_check_passed=True,
            independent_recomputation_passed=True,
            recomputed_result_sha256="f" * 64,
            report_locator="fixture://review/report",
            report_sha256=HASH_D, reviewed_at="2026-12-13T00:00:00Z",
        )
        checked = verify_independent_receipt(
            result, receipt,
            model_authors={"MODEL-A": ("author-a",), "MODEL-B": ("author-b",)},
        )
        self.assertFalse(checked["passed_receipt_validation"])
        self.assertTrue(any("digest does not match" in x for x in checked["blockers"]))

    def test_receipt_is_not_itself_independent_scientific_acceptance(self):
        self.engine.add_evidence(evidence())
        result = self.engine.compare("P-A", "P-B", "E-001")
        receipt = IndependentVerificationReceipt(
            verification_id="V-003", reviewer_id="independent-reviewer",
            reviewer_role="C5PO", reviewer_conflict_check_passed=True,
            independent_recomputation_passed=True,
            recomputed_result_sha256=result.sha256,
            report_locator="fixture://review/report",
            report_sha256=HASH_D, reviewed_at="2026-12-13T00:00:00Z",
        )
        checked = verify_independent_receipt(
            result, receipt,
            model_authors={"MODEL-A": ("author-a",), "MODEL-B": ("author-b",)},
        )
        self.assertTrue(checked["passed_receipt_validation"])
        self.assertFalse(checked["independent_research_review_completed"])


if __name__ == "__main__":
    unittest.main()
