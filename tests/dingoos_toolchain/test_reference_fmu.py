"""Integration tests against the pinned Modelica Association Reference FMU."""
import json
import os
from pathlib import Path
import unittest

from dingoos_toolchain.fmi import inspect_fmu, to_verification_gate, to_fmpy_simulation_gate

REFERENCE_FMU = os.environ.get("DINGOOS_REFERENCE_FMU")
EVIDENCE_DIR = os.environ.get("DINGOOS_EVIDENCE_DIR")
REFERENCE_RELEASE = {
    "repository": "modelica/Reference-FMUs",
    "tag": "v0.0.42",
    "asset": "Reference-FMUs.zip",
    "asset_sha256": "b6b4a195b9c0f6bdd3459cd949cbb35fc21ee2049d6dab4cb7a3ba7da63b1e97",
}


def write_evidence(name: str, record: dict) -> None:
    if not EVIDENCE_DIR:
        return
    target = Path(EVIDENCE_DIR)
    target.mkdir(parents=True, exist_ok=True)
    (target / name).write_text(json.dumps(record, indent=2, sort_keys=True) + "\\n", encoding="utf-8")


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
        write_evidence("fmi3-package-preflight.json", {
            "reference_release": REFERENCE_RELEASE,
            "fmu_filename": self.path.name,
            "inspection": inspection.to_dict(),
            "verification_gate": gate,
        })

    def test_fmpy_runs_reference_cosimulation(self):
        import numpy as np
        import fmpy
        from fmpy import simulate_fmu

        configuration = {
            "fmi_type": "CoSimulation",
            "start_time": 0.0,
            "stop_time": 1.0,
            "output_variables": ["h", "v"],
        }
        result = simulate_fmu(
            str(self.path),
            fmi_type=configuration["fmi_type"],
            start_time=configuration["start_time"],
            stop_time=configuration["stop_time"],
            output=configuration["output_variables"],
        )
        self.assertGreater(len(result), 2)
        self.assertTrue(np.isfinite(result["time"]).all())
        self.assertTrue(np.isfinite(result["h"]).all())
        self.assertTrue(np.isfinite(result["v"]).all())
        self.assertAlmostEqual(float(result["h"][0]), 1.0, places=6)
        self.assertGreater(float(result["time"][-1]), 0.99)
        inspection = inspect_fmu(self.path)
        gate = to_fmpy_simulation_gate(
            inspection,
            result,
            configuration=configuration,
            tool_version=fmpy.__version__,
        )
        self.assertEqual(gate["result"], "PASS")
        self.assertEqual(gate["toolchain"]["name"], "FMPy")
        self.assertEqual(len(gate["output_hashes"][0]), 64)
        write_evidence("fmi3-fmpy-cosimulation.json", {
            "reference_release": REFERENCE_RELEASE,
            "fmu_filename": self.path.name,
            "fmpy_version": fmpy.__version__,
            "configuration": configuration,
            "sample_count": len(result),
            "series": {name: [float(value) for value in result[name].tolist()] for name in result.dtype.names},
            "verification_gate": gate,
        })


if __name__ == "__main__":
    unittest.main()
