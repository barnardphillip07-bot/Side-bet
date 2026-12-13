import contextlib
import io
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import run_ngspice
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
        self.assertIsNone(a["dut_deck"])
        self.assertIsNone(b["dut_deck"])

    def test_blocked_revisions_fail_closed_before_simulator_invocation(self):
        for revision in ("rev0.7", "rev1.2"):
            stderr = io.StringIO()
            with self.subTest(revision=revision):
                with patch.object(sys, "argv", ["run_ngspice.py", "--revision", revision]):
                    with patch.object(run_ngspice.shutil, "which", side_effect=AssertionError("simulator must not be invoked")):
                        with contextlib.redirect_stderr(stderr):
                            self.assertEqual(run_ngspice.main(), 2)
            self.assertIn("BLOCKED:", stderr.getvalue())

    def test_ngspice_measure_parser(self):
        parsed = parse_measures("vout_final = 9.999500e-01\npeak_i = -8.489e+00\n")
        self.assertAlmostEqual(parsed["vout_final"], 0.99995)
        self.assertAlmostEqual(parsed["peak_i"], -8.489)

    def test_fixture_is_explicitly_not_dut(self):
        fixture = (Path(__file__).parent / "fixtures" / "ngspice_rc_smoke.cir").read_text()
        self.assertIn("NOT the SW-ZPE-01 DUT", fixture)


if __name__ == "__main__":
    unittest.main()
