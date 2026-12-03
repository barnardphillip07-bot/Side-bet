import math
import unittest

from services.governance.dingoos_mathematics_gate import (
    ambient_coherence,
    dingo_information_current,
    probability_weaving,
    thermodynamic_circulation,
    spice_reciprocal_piezo_balance,
    evidence_manifest,
)
from services.governance.dingoos_integrated_poc_runner import (
    run_taap, run_o6, run_math, run_human_attestation,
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
