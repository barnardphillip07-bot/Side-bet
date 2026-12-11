import copy
import hashlib
import json
from pathlib import Path
import unittest

from jsonschema import Draft202012Validator
from opentelemetry.sdk.trace import TracerProvider

from dingoos_toolchain.ngspice import NGSpiceBridgeError, to_ngspice_verification_gate
from dingoos_toolchain.telemetry import start_operation

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = ROOT / "tests" / "fixtures" / "ngspice" / "harness-self-test"


class NGSpiceEISBridgeTests(unittest.TestCase):
    def setUp(self):
        self.report_bytes = (FIXTURE / "report.json").read_bytes()
        self.evidence_files = {
            "ngspice_rc_smoke.cir": (FIXTURE / "ngspice_rc_smoke.cir").read_bytes(),
            "ngspice.log": (FIXTURE / "ngspice.log").read_bytes(),
        }

    def test_real_harness_fixture_maps_to_eis_gate(self):
        gate = to_ngspice_verification_gate(
            self.report_bytes,
            evidence_files=self.evidence_files,
        )
        self.assertEqual(gate["gate_id"], "SW-ZPE-01-NGSPICE-HARNESS-SELF-TEST")
        self.assertEqual(gate["subject_id"], "1cbf38ef39124eec8addafa85785df97")
        self.assertEqual(gate["toolchain"], {"name": "ngspice", "version": "45.2"})
        self.assertEqual(gate["result"], "PASS")
        self.assertEqual(
            hashlib.sha256(self.report_bytes).hexdigest(),
            "97a5fea53dc83d87097a17bea501950e9742b59dfbba4c33e760c9c077d7efdb",
        )
        self.assertIn(hashlib.sha256(self.report_bytes).hexdigest(), gate["input_hashes"])
        self.assertIn("aa0f7c735e9cf9bd4a8b155b5d3f68576d428bdfc2d34aee09e280a98072940c", gate["output_hashes"])
        self.assertTrue(any("raw-output digest" in item for item in gate["limitations"]))
        schema = json.loads((ROOT / "schemas/dingoos/verification-gate.schema.json").read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema).validate(gate)

    def test_deck_bytes_are_rehashed(self):
        evidence = dict(self.evidence_files)
        evidence["ngspice_rc_smoke.cir"] += b"* tampered\n"
        with self.assertRaisesRegex(NGSpiceBridgeError, "SHA-256 mismatch"):
            to_ngspice_verification_gate(self.report_bytes, evidence_files=evidence)

    def test_log_bytes_are_rehashed(self):
        evidence = dict(self.evidence_files)
        evidence["ngspice.log"] += b"tampered\n"
        with self.assertRaisesRegex(NGSpiceBridgeError, "SHA-256 mismatch"):
            to_ngspice_verification_gate(self.report_bytes, evidence_files=evidence)

    def test_dut_qualification_is_blocked_in_fixture_pilot(self):
        report = json.loads(self.report_bytes)
        report["mode"] = "DUT_QUALIFICATION"
        payload = json.dumps(report).encode("utf-8")
        with self.assertRaisesRegex(NGSpiceBridgeError, "DUT_QUALIFICATION is blocked"):
            to_ngspice_verification_gate(payload, evidence_files=self.evidence_files)

    def test_measurement_pass_flag_must_match_tolerance(self):
        report = json.loads(self.report_bytes)
        report["measurements"]["vout_final"]["passed"] = False
        payload = json.dumps(report).encode("utf-8")
        with self.assertRaisesRegex(NGSpiceBridgeError, "passed flag conflicts"):
            to_ngspice_verification_gate(payload, evidence_files=self.evidence_files)

    def test_report_disposition_must_match_measurement_and_failures(self):
        report = json.loads(self.report_bytes)
        report["disposition"] = "FAIL"
        payload = json.dumps(report).encode("utf-8")
        with self.assertRaisesRegex(NGSpiceBridgeError, "report disposition conflicts"):
            to_ngspice_verification_gate(payload, evidence_files=self.evidence_files)

    def test_path_traversal_filename_is_rejected(self):
        report = json.loads(self.report_bytes)
        report["deck"] = "../ngspice_rc_smoke.cir"
        payload = json.dumps(report).encode("utf-8")
        with self.assertRaisesRegex(NGSpiceBridgeError, "simple filename"):
            to_ngspice_verification_gate(payload, evidence_files=self.evidence_files)

    def test_raw_output_is_rehashed_when_supplied(self):
        report = json.loads(self.report_bytes)
        report["raw_sha256"] = "0" * 64
        payload = json.dumps(report).encode("utf-8")
        evidence = dict(self.evidence_files)
        evidence["output.raw"] = b"raw bytes supplied by caller"
        with self.assertRaisesRegex(NGSpiceBridgeError, "SHA-256 mismatch for output.raw"):
            to_ngspice_verification_gate(payload, evidence_files=evidence)

    def test_gate_is_linked_to_active_trace(self):
        provider = TracerProvider()
        tracer = provider.get_tracer("dingoos.ngspice.tests")
        try:
            with start_operation("dingoos.test.ngspice.workflow", tracer=tracer):
                gate = to_ngspice_verification_gate(
                    self.report_bytes,
                    evidence_files=self.evidence_files,
                )
            self.assertIn("execution_context", gate)
            self.assertEqual(len(gate["execution_context"]["trace_id"]), 32)
        finally:
            provider.shutdown()


if __name__ == "__main__":
    unittest.main()
