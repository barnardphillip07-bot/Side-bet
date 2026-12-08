import json
import unittest
from pathlib import Path

from run_ngspice import REVISIONS, parse_measures


class HarnessContractTests(unittest.TestCase):
    def test_revision_manifests_are_separate(self):
        a = json.loads(REVISIONS["rev0.7"].read_text())
        b = json.loads(REVISIONS["rev1.2"].read_text())
        self.assertNotEqual(a["revision_id"], b["revision_id"])
        self.assertNotEqual(a["track"], b["track"])
        self.assertEqual(a["record_status"], "BLOCKED_MISSING_APPROVED_DUT_DECK_AND_LIMITS")
        self.assertEqual(b["record_status"], "BLOCKED_MISSING_APPROVED_DUT_DECK_AND_LIMITS")
        self.assertEqual(a["measurements"], [])
        self.assertEqual(b["measurements"], [])

    def test_ngspice_measure_parser(self):
        parsed = parse_measures("vout_final = 9.999500e-01\npeak_i = -8.489e+00\n")
        self.assertAlmostEqual(parsed["vout_final"], 0.99995)
        self.assertAlmostEqual(parsed["peak_i"], -8.489)

    def test_fixture_is_explicitly_not_dut(self):
        fixture = (Path(__file__).parent / "fixtures" / "ngspice_rc_smoke.cir").read_text()
        self.assertIn("NOT the SW-ZPE-01 DUT", fixture)


if __name__ == "__main__":
    unittest.main()
