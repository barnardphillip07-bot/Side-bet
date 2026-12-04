import json
import math
import tempfile
import unittest
from pathlib import Path

from services.governance.dingoos_mathematics_gate import (
    ambient_coherence,
    dingo_information_current,
    probability_weaving,
    thermodynamic_circulation,
    spice_reciprocal_piezo_balance,
    evidence_manifest,
)
from services.governance.dingoos_integrated_poc_runner import (
    run_taap, run_o6, run_math, run_human_attestation, gate, attach_gate_chain, validate_o6_evidence,
)


class TestDingoOSMathematicsGate(unittest.TestCase):
    def test_ambient_coherence_bounds_and_phase_invariance(self):
        aligned = ambient_coherence([0.0, 0.0, 0.0])
        rotated = ambient_coherence([1.2, 1.2, 1.2])
        self.assertEqual(aligned.status, "PASS")
        self.assertAlmostEqual(aligned.values["coherence"], 1.0)
        self.assertAlmostEqual(rotated.values["coherence"], 1.0)

    def test_information_current_preserves_complex_channel(self):
        # Psi=rho*exp(i theta), dPsi/dx=i*Psi for rho=1 and theta=x.
        psi = complex(1.0, 0.0)
        result = dingo_information_current(
            psi, [1j], [0.0], 1.0, 0.2 + 0.0j
        )
        self.assertEqual(result.status, "BLOCKED")
        self.assertAlmostEqual(result.values["phase_bracket"][0][1], 2.0)
        self.assertFalse(result.values["real_current_condition_met"])
        qualified = dingo_information_current(
            psi, [1j], [0.0], 1.0, 0.0 + 0.5j
        )
        self.assertEqual(qualified.status, "PASS")
        self.assertAlmostEqual(qualified.values["phase_channel"][0][0], -1.0)


    def test_information_current_phase_reversal_amplitude_and_alpha_scaling(self):
        psi = 2.0 + 0.0j
        grad = 1j * psi
        forward = dingo_information_current(psi, [grad], [0.0], 0.0, 0.0 + 0.5j)
        reverse = dingo_information_current(psi, [-grad], [0.0], 0.0, 0.0 + 0.5j)
        doubled_alpha = dingo_information_current(psi, [grad], [0.0], 0.0, 1.0j)
        doubled_amplitude = dingo_information_current(2.0 * psi, [2.0 * grad], [0.0], 0.0, 0.0 + 0.5j)
        self.assertEqual(forward.status, "PASS")
        self.assertAlmostEqual(forward.values["phase_channel"][0][0],
                               -reverse.values["phase_channel"][0][0])
        self.assertAlmostEqual(doubled_alpha.values["phase_channel"][0][0],
                               2.0 * forward.values["phase_channel"][0][0])
        self.assertAlmostEqual(doubled_amplitude.values["phase_channel"][0][0],
                               4.0 * forward.values["phase_channel"][0][0])

    def test_information_current_alpha_sweep_and_zero_bracket_degeneracy(self):
        psi = 1.0 + 0.0j
        for alpha_real in (0.0, 0.1, 0.5, 1.0):
            nonzero = dingo_information_current(
                psi, [1j], [0.0], 0.0, complex(alpha_real, 0.25)
            )
            self.assertEqual(nonzero.status, "PASS" if alpha_real == 0.0 else "BLOCKED")
        zero_bracket = dingo_information_current(
            psi, [0.0j], [0.0], 0.0, 0.5 + 0.25j
        )
        self.assertEqual(zero_bracket.status, "PASS")
        self.assertEqual(zero_bracket.values["phase_channel_max_imaginary_residual"], 0.0)

    def test_probability_weaving_blocks_exponential_overflow(self):
        result = probability_weaving([1.0], [1.0], 1000.0)
        self.assertEqual(result.status, "BLOCKED")
        self.assertIn("overflow", result.limitations[0])

    def test_probability_weaving_normalizes_only_separately(self):
        result = probability_weaving([0.25, 0.75], [0.0, 0.0], 0.0)
        self.assertEqual(result.status, "PASS")
        self.assertAlmostEqual(result.values["unnormalized_score"], 1.0)
        self.assertAlmostEqual(sum(result.values["normalized_comparative_weights"]), 1.0)

    def test_thermodynamic_circulation_is_model_rate(self):
        result = thermodynamic_circulation(
            [(0, 1, 0.5)], [2.0, 4.0], [0.25, 0.25], 1.0, 2.0
        )
        self.assertEqual(result.status, "PASS")
        self.assertAlmostEqual(result.values["dV_sys_dt"], 2.0)

    def test_reciprocal_spice_energy_identity(self):
        # Choose state and derive forcing/current from the reciprocal equations.
        m, c, k, theta, C0, Gp = 2.0, 0.3, 5.0, 0.4, 0.02, 0.001
        x, xdot, xddot, v, vdot = 0.1, -0.2, 0.3, 1.5, -0.4
        force = m*xddot + c*xdot + k*x - theta*v
        current = C0*vdot + theta*xdot + Gp*v
        result = spice_reciprocal_piezo_balance(
            m=m, c=c, k=k, theta=theta, C0=C0, Gp=Gp,
            x=x, xdot=xdot, xddot=xddot, v=v, vdot=vdot,
            Fext=force, i_into=current, tolerance=1e-10,
        )
        self.assertEqual(result.status, "PASS")
        self.assertAlmostEqual(result.values["energy_identity_residual_w"], 0.0, places=12)

    def test_spice_one_sided_coupling_fault_fails(self):
        result = spice_reciprocal_piezo_balance(
            m=2, c=0.3, k=5, theta=0.4, C0=0.02, Gp=0.001,
            x=0.1, xdot=-0.2, xddot=0.3, v=1.5, vdot=-0.4,
            Fext=1.0, i_into=0.0, tolerance=1e-10,
        )
        self.assertEqual(result.status, "FAIL")

    def test_taap_catalogue_accepts_all_live_private_trigger_functions(self):
        table_names = [
            "cg_audit_head", "cg_audit_log", "cg_governance_state",
            "cg_invitations", "cg_privacy_consents",
        ]
        tables = [{
            "schema_name": "private", "table_name": name, "rls_enabled": True,
            "policy_count": 0, "anon_select": False,
            "authenticated_select": False, "service_select": False,
        } for name in table_names]
        function_names = [
            "cg_audit_emergent_version", "cg_audit_row_change",
            "cg_audit_safety_row", "cg_guard_source_linked_knowledge_publish",
            "cg_handle_new_auth_user", "cg_log_note_publish",
            "cg_preserve_emergent_authorship_origin",
            "cg_set_emergent_approval_metadata",
        ]
        functions = [{
            "schema_name": "private", "function_identity": f"private.{name}()",
            "security_definer": True, "public_execute": False,
            "anon_execute": False, "authenticated_execute": False,
            "service_execute": False, "attached_triggers": "trigger_a,trigger_b",
        } for name in function_names]
        evidence = {"project_id": "test-project", "observed_at": "2026-12-03T00:00:00Z",
                    "private_tables": tables, "trigger_functions": functions}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "taap_catalog.json"
            path.write_text(json.dumps(evidence))
            result = run_taap(path)
        self.assertEqual(result["status"], "PASS")
        self.assertTrue(result["evidence"]["tables_contract_pass"])
        self.assertTrue(result["evidence"]["trigger_acl_contract_pass"])

    def test_taap_catalogue_blocks_direct_private_table_grants(self):
        evidence = {
            "project_id": "test-project", "observed_at": "2026-12-03T00:00:00Z",
            "private_tables": [{
                "schema_name": "private", "table_name": name, "rls_enabled": True,
                "policy_count": 0, "anon_select": False,
                "authenticated_select": (name == "cg_audit_log"),
                "service_select": False,
            } for name in [
                "cg_audit_head", "cg_audit_log", "cg_governance_state",
                "cg_invitations", "cg_privacy_consents",
            ]],
            "trigger_functions": [],
        }
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "taap_catalog.json"
            path.write_text(json.dumps(evidence))
            result = run_taap(path)
        self.assertEqual(result["status"], "FAIL")

    def test_spice_reports_charge_and_owner_enthalpy_separately(self):
        m, c, k, theta, C0, Gp = 2.0, 0.3, 5.0, 0.4, 0.02, 0.001
        x, xdot, xddot, v, vdot = 0.1, -0.2, 0.3, 1.5, -0.4
        force = m*xddot + c*xdot + k*x - theta*v
        current = C0*vdot + theta*xdot + Gp*v
        result = spice_reciprocal_piezo_balance(
            m=m, c=c, k=k, theta=theta, C0=C0, Gp=Gp,
            x=x, xdot=xdot, xddot=xddot, v=v, vdot=vdot,
            Fext=force, i_into=current, tolerance=1e-10,
        )
        self.assertEqual(result.status, "PASS")
        self.assertAlmostEqual(result.values["charge_c"], C0*v + theta*x)
        self.assertAlmostEqual(
            result.values["constitutive_enthalpy_j"],
            0.5*k*x*x - theta*x*v - 0.5*C0*v*v,
        )
        self.assertAlmostEqual(result.values["equivalent_leakage_resistance_ohm"], 1000.0)
        self.assertLessEqual(max(result.values["relative_residuals"].values()), 1e-10)

    def test_spice_detects_one_sided_theta_reciprocity_fault(self):
        m, c, k, theta_m, theta_e, C0, Gp = 2.0, 0.3, 5.0, 0.4, 0.5, 0.02, 0.001
        x, xdot, xddot, v, vdot = 0.1, -0.2, 0.3, 1.5, -0.4
        force = m*xddot + c*xdot + k*x - theta_m*v
        current = C0*vdot + theta_e*xdot + Gp*v
        result = spice_reciprocal_piezo_balance(
            m=m, c=c, k=k, theta=theta_m, theta_electrical=theta_e,
            C0=C0, Gp=Gp, x=x, xdot=xdot, xddot=xddot, v=v, vdot=vdot,
            Fext=force, i_into=current, tolerance=1e-10,
        )
        self.assertEqual(result.status, "FAIL")
        self.assertGreater(result.values["relative_residuals"]["reciprocity"], 0.0)

    def test_gate_evidence_chain_is_ordered_and_content_addressed(self):
        gates = [
            gate("G1", "PASS", "REP", "archive verified", {"archive": "a" * 64}),
            gate("TAAP", "PASS", "OBS", "catalogue verified", {"rls": True}),
            gate("O6", "BLOCKED", "UNV", "no signed envelope", {}),
        ]
        root = attach_gate_chain(gates)
        self.assertEqual(gates[0]["previous_gate_chain_sha256"], "0" * 64)
        self.assertEqual(gates[1]["previous_gate_chain_sha256"], gates[0]["gate_chain_sha256"])
        self.assertEqual(gates[2]["previous_gate_chain_sha256"], gates[1]["gate_chain_sha256"])
        self.assertEqual(root, gates[2]["gate_chain_sha256"])
        changed = [
            gate("G1", "PASS", "REP", "archive verified", {"archive": "b" * 64}),
            gate("TAAP", "PASS", "OBS", "catalogue verified", {"rls": True}),
            gate("O6", "BLOCKED", "UNV", "no signed envelope", {}),
        ]
        changed_root = attach_gate_chain(changed)
        self.assertNotEqual(root, changed_root)

    def test_o6_requires_signed_structured_permutation_and_calibration_evidence(self):
        metrics = {
            "paired_bootstrap_skill_ci_025_lower": 0.03,
            "ece90": 0.04,
            "interval_sharpness_ratio": 1.10,
        }
        incomplete = {
            "schema": "DINGOOS-C5PO-O6-ENVELOPE-001",
            "verifier_id": "c5po-independent-01",
            "verifier_role": "verifier_c5po",
            "raw_dataset_sha256": "a" * 64,
            "metrics": metrics,
            "permutation_surrogate_pass": True,
        }
        result = validate_o6_evidence(incomplete, metrics, "a" * 64, "c5po-independent-01")
        self.assertFalse(result["complete"])
        self.assertFalse(result["thresholds_pass"])
        self.assertIn("permutation_method", result["checks"])
        self.assertFalse(result["checks"]["permutation_method"])

    def test_o6_structured_signed_evidence_validates_consistent_metrics(self):
        metrics = {
            "paired_bootstrap_skill_ci_025_lower": 0.03,
            "ece90": 0.04,
            "interval_sharpness_ratio": 1.10,
        }
        raw_hash = "a" * 64
        envelope = {
            "schema": "DINGOOS-C5PO-O6-ENVELOPE-001",
            "verifier_id": "c5po-independent-01",
            "verifier_role": "verifier_c5po",
            "raw_dataset_sha256": raw_hash,
            "metric_spec_id": "DINGOOS-O6-METRIC-SPEC-001",
            "metric_spec_sha256": "b" * 64,
            "metrics": metrics,
            "paired_bootstrap": {
                "method": "paired_percentile_bootstrap",
                "paired": True,
                "resampling_unit": "participant_id",
                "n_pairs": 120,
                "replicates": 10000,
                "seed": 20261203,
                "lower_quantile": 0.025,
                "lower_bound": 0.03,
            },
            "calibration_90": {
                "method": "empirical_90_percent_interval_coverage",
                "definition": "absolute deviation between empirical and nominal 90% interval coverage",
                "nominal_coverage": 0.90,
                "sample_count": 120,
                "bin_count": 10,
                "ece90": 0.04,
                "raw_dataset_sha256": raw_hash,
            },
            "interval_sharpness": {
                "method": "mean_prediction_interval_width",
                "unit": "normalised_score",
                "nominal_coverage": 0.90,
                "candidate_mean_width": 0.88,
                "baseline_mean_width": 0.80,
                "ratio": 1.10,
            },
            "permutation_surrogate": {
                "method": "paired_sign_flip_permutation",
                "null_hypothesis": "candidate and baseline have equal expected paired skill",
                "paired": True,
                "sample_count": 120,
                "n_permutations": 10000,
                "random_seed": 20261203,
                "p_value": 0.02,
                "alpha": 0.05,
                "passed": True,
                "raw_dataset_sha256": raw_hash,
                "surrogate_dataset_sha256": "c" * 64,
            },
        }
        result = validate_o6_evidence(envelope, metrics, raw_hash, "c5po-independent-01")
        self.assertTrue(result["complete"], result["reasons"])
        self.assertTrue(result["thresholds_pass"], result["checks"])

    def test_o6_permutation_boolean_cannot_override_failed_p_value(self):
        metrics = {
            "paired_bootstrap_skill_ci_025_lower": 0.03,
            "ece90": 0.04,
            "interval_sharpness_ratio": 1.10,
        }
        raw_hash = "a" * 64
        envelope = {
            "schema": "DINGOOS-C5PO-O6-ENVELOPE-001",
            "verifier_id": "c5po-independent-01",
            "verifier_role": "verifier_c5po",
            "raw_dataset_sha256": raw_hash,
            "metric_spec_id": "DINGOOS-O6-METRIC-SPEC-001",
            "metric_spec_sha256": "b" * 64,
            "metrics": metrics,
            "paired_bootstrap": {
                "method": "paired_percentile_bootstrap", "paired": True,
                "resampling_unit": "participant_id", "n_pairs": 120,
                "replicates": 10000, "seed": 1, "lower_quantile": 0.025,
                "lower_bound": 0.03,
            },
            "calibration_90": {
                "method": "empirical_90_percent_interval_coverage",
                "definition": "absolute coverage error at 90% nominal coverage",
                "nominal_coverage": 0.90, "sample_count": 120,
                "bin_count": 10, "ece90": 0.04, "raw_dataset_sha256": raw_hash,
            },
            "interval_sharpness": {
                "method": "mean_prediction_interval_width", "unit": "score",
                "nominal_coverage": 0.90, "candidate_mean_width": 0.88,
                "baseline_mean_width": 0.80, "ratio": 1.10,
            },
            "permutation_surrogate": {
                "method": "paired_sign_flip_permutation",
                "null_hypothesis": "equal paired skill", "paired": True,
                "sample_count": 120, "n_permutations": 10000, "random_seed": 1,
                "p_value": 0.30, "alpha": 0.05, "passed": False,
                "raw_dataset_sha256": raw_hash, "surrogate_dataset_sha256": "c" * 64,
            },
        }
        result = validate_o6_evidence(envelope, metrics, raw_hash, "c5po-independent-01")
        self.assertTrue(result["complete"], result["reasons"])
        self.assertFalse(result["thresholds_pass"])


    def test_simulation_manifest_never_authorizes_physical_promotion(self):
        passed_sim = ambient_coherence([0.0, 0.0])
        manifest = evidence_manifest(
            [passed_sim],
            source_hashes={"math_gate": "a" * 64, "runner": "b" * 64},
        )
        self.assertTrue(manifest["computational_checks_pass"])
        self.assertFalse(manifest["promotion_eligible"])
        self.assertEqual(manifest["owner_equation_source"]["status"], "UNRETRIEVED")
        self.assertIsNone(manifest["owner_equation_source"]["sha256"])

    def test_math_manifest_binds_optional_owner_equation_source_digest(self):
        passed_sim = ambient_coherence([0.0])
        manifest = evidence_manifest(
            [passed_sim], source_hashes={"math_gate": "a" * 64},
            equation_source_sha256="c" * 64,
        )
        self.assertEqual(manifest["owner_equation_source"]["status"], "HASHED_UNVERIFIED")
        self.assertEqual(manifest["owner_equation_source"]["sha256"], "c" * 64)
        with self.assertRaises(ValueError):
            evidence_manifest([passed_sim], source_hashes={"math_gate": "not-a-digest"})

    def test_run_math_binds_input_runner_and_implementation_sources(self):
        vectors = {
            "ambient_coherence": {"phases": [0.0, 0.0]},
            "information_current": {
                "psi": [1.0, 0.0], "grad_psi": [[0.0, 1.0]], "grad_mu": [0.0],
                "sigma_res": 1.0, "alpha": [0.0, 0.5],
            },
            "probability_weaving": {
                "p0": [0.5], "coherence": [0.2], "beta": 1.0, "weights": [1.0],
            },
            "thermodynamic_circulation": {
                "edges": [[0, 0, 0.5]], "energies": [1.0],
                "isolated_rates": [0.1], "eta_circ": 1.0, "gamma_hoard": 1.0,
            },
            "spice_reciprocal_piezo": {
                "m": 1.0, "c": 0.0, "k": 1.0, "theta": 0.0, "C0": 1.0, "Gp": 0.0,
                "x": 0.0, "xdot": 0.0, "xddot": 0.0, "v": 0.0, "vdot": 0.0,
                "Fext": 0.0, "i_into": 0.0,
            },
        }
        with tempfile.TemporaryDirectory() as tmp:
            vector_path = Path(tmp) / "vectors.json"
            equation_path = Path(tmp) / "owner-equations.md"
            vector_path.write_text(json.dumps(vectors))
            equation_path.write_text("Owner equation source fixture; not the user's canonical original.")
            result = run_math(vector_path, equation_path)
        self.assertEqual(result["status"], "PASS")
        manifest = result["evidence"]["math_manifest"]
        self.assertEqual(set(manifest["source_hashes"]),
                         {"input_vectors", "integrated_runner", "mathematics_gate"})
        self.assertEqual(manifest["owner_equation_source"]["status"], "HASHED_UNVERIFIED")
        self.assertFalse(manifest["promotion_eligible"])
        self.assertTrue(result["evidence"]["owner_equation_source_digest_present"])

    def test_manifest_hash_is_deterministic_and_not_empty_pass(self):
        blocked = ambient_coherence([])
        manifest = evidence_manifest([blocked], source_hashes={"equation": "a" * 64})
        self.assertFalse(manifest["promotion_eligible"])
        self.assertEqual(len(manifest["manifest_sha256"]), 64)

    def test_integrated_runner_fails_closed_without_upstream_evidence(self):
        self.assertEqual(run_taap(None)["status"], "BLOCKED")
        self.assertEqual(run_o6(None)["status"], "BLOCKED")
        self.assertEqual(run_math(None)["status"], "BLOCKED")
        self.assertEqual(run_human_attestation(None, False)["status"], "BLOCKED")


if __name__ == "__main__":
    unittest.main()
