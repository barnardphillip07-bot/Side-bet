"""Integration tests against the pinned Modelica Association Reference FMU."""
import os
from pathlib import Path
import unittest

from dingoos_toolchain.fmi import inspect_fmu, to_verification_gate, to_fmpy_simulation_gate

REFERENCE_FMU = os.environ.get("DINGOOS_REFERENCE_FMU")


@unittest.skipUnless(REFERENCE_FMU, "CI downloads the checksum-pinned FMI Reference-FMUs release")
class ReferenceFMUIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.path = Path(REFERENCE_FMU)
        if not cls.path.is_file():
            raise FileNotFoundError(f"pinned reference FMU not found: {cls.path}")

    def test_real_reference_fmu_passes_dingoos_and_fmpy_validation(self):
        from fmpy.validation import validate_fmu

        inspection = inspect_fmu(self.path)
        self.assertEqual(inspection.fmi_version, "3.0")
        self.assertEqual(inspection.model_name, "BouncingBall")
        self.assertIn("CoSimulation", inspection.interfaces)
        self.assertEqual(validate_fmu(str(self.path)), [])
        gate = to_verification_gate(inspection)
        self.assertEqual(gate["result"], "PASS")
        self.assertEqual(self.path.name, "BouncingBall.fmu")

    def test_fmpy_runs_reference_cosimulation(self):
        import numpy as np
        from fmpy import simulate_fmu

        result = simulate_fmu(
            str(self.path),
            fmi_type="CoSimulation",
            stop_time=1.0,
            output=["h", "v"],
        )
        self.assertGreater(len(result), 2)
        self.assertTrue(np.isfinite(result["time"]).all())
        self.assertTrue(np.isfinite(result["h"]).all())
        self.assertTrue(np.isfinite(result["v"]).all())
        self.assertAlmostEqual(float(result["h"][0]), 1.0, places=6)
        self.assertGreater(float(result["time"][-1]), 0.99)\n        from fmpy import __version__ as fmpy_version\n        inspection = inspect_fmu(self.path)\n        gate = to_fmpy_simulation_gate(\n            inspection, result,\n            configuration={"fmi_type": "CoSimulation", "start_time": 0.0, "stop_time": 1.0, "output_variables": ["h", "v"]},\n            tool_version=fmpy_version,\n        )\n        self.assertEqual(gate["result"], "PASS")\n        self.assertEqual(gate["toolchain"]["name"], "FMPy")\n        self.assertEqual(len(gate["output_hashes"][0]), 64)


if __name__ == "__main__":
    unittest.main()
