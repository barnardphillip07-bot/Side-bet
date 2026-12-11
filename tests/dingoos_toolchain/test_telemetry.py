import json
import re
import unittest
from pathlib import Path
from types import SimpleNamespace

from jsonschema import Draft202012Validator
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from opentelemetry.trace import StatusCode

from dingoos_toolchain.fmi import FMUInspection, to_verification_gate, to_fmpy_simulation_gate
from dingoos_toolchain.telemetry import (
    TelemetryPolicyError,
    attach_execution_context,
    extract_trace_context,
    inject_trace_context,
    start_operation,
)

ROOT_SCHEMA = "schemas/dingoos/verification-gate.schema.json"


class TelemetryTests(unittest.TestCase):
    def setUp(self):
        self.provider = TracerProvider()
        self.exporter = InMemorySpanExporter()
        self.provider.add_span_processor(SimpleSpanProcessor(self.exporter))
        self.tracer = self.provider.get_tracer("dingoos.telemetry.tests", "0.1.0")

    def tearDown(self):
        self.provider.shutdown()

    def test_attribute_allowlist_drops_prompts_secrets_and_unknown_fields(self):
        with start_operation(
            "dingoos.test.safe-attributes",
            tracer=self.tracer,
            attributes={
                "dingoos.tool.id": "fmi3-inspector",
                "dingoos.tool.version": "0.1.0",
                "user.prompt": "do not record this",
                "password": "never-record",
                "dingoos.raw.output": "private data",
            },
        ):
            pass
        span = self.exporter.get_finished_spans()[0]
        self.assertEqual(span.attributes["dingoos.tool.id"], "fmi3-inspector")
        self.assertNotIn("user.prompt", span.attributes)
        self.assertNotIn("password", span.attributes)
        self.assertNotIn("dingoos.raw.output", span.attributes)

    def test_w3c_trace_context_injects_and_extracts(self):
        with start_operation("dingoos.test.parent", tracer=self.tracer):
            current = trace.get_current_span().get_span_context()
            carrier = {}
            inject_trace_context(carrier)
            extracted = extract_trace_context(carrier)
            extracted_context = trace.get_current_span(extracted).get_span_context()
        self.assertIn("traceparent", carrier)
        self.assertEqual(extracted_context.trace_id, current.trace_id)
        self.assertEqual(extracted_context.span_id, current.span_id)

    def test_eis_gate_carries_trace_context_and_validates_against_schema(self):
        inspection = FMUInspection(
            fmi_version="3.0",
            model_name="TraceFixture",
            interfaces=("CoSimulation",),
            model_identifiers=("trace_fixture",),
            package_sha256="a" * 64,
            files=(),
            schema_bundle_sha256="b" * 64,
        )
        with start_operation(
            "dingoos.test.workflow",
            tracer=self.tracer,
            attributes={"dingoos.project.id": "side-bet", "dingoos.run.id": "run-001"},
        ):
            gate = to_verification_gate(inspection)
        context = gate["execution_context"]
        self.assertRegex(context["trace_id"], re.compile(r"^[a-f0-9]{32}$"))
        self.assertRegex(context["span_id"], re.compile(r"^[a-f0-9]{16}$"))
        schema = __import__("json").loads(open(ROOT_SCHEMA, encoding="utf-8").read())
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema).validate(gate)

    def test_fmpy_gate_carries_trace_context(self):
        class Series(list):
            def tolist(self):
                return list(self)

        class Result:
            dtype = SimpleNamespace(names=("time", "displacement"))

            def __getitem__(self, name):
                return Series([0.0, 1.0])

        inspection = FMUInspection(
            fmi_version="3.0",
            model_name="TraceFixture",
            interfaces=("CoSimulation",),
            model_identifiers=("trace_fixture",),
            package_sha256="c" * 64,
            files=(),
            schema_bundle_sha256="d" * 64,
        )
        with start_operation("dingoos.test.fmpy.workflow", tracer=self.tracer):
            gate = to_fmpy_simulation_gate(
                inspection,
                Result(),
                configuration={"fmi_type": "CoSimulation", "stop_time": 1.0},
                tool_version="0.3.32",
            )
        self.assertIn("execution_context", gate)
        schema = json.loads(Path(ROOT_SCHEMA).read_text(encoding="utf-8"))
        Draft202012Validator(schema).validate(gate)

    def test_gate_without_active_span_does_not_invent_trace_ids(self):
        result = attach_execution_context({"gate_id": "GATE-1"})
        self.assertNotIn("execution_context", result)

    def test_refuses_to_silently_overwrite_execution_context(self):
        with start_operation("dingoos.test.overwrite", tracer=self.tracer):
            with self.assertRaises(TelemetryPolicyError):
                attach_execution_context({
                    "gate_id": "GATE-1",
                    "execution_context": {"trace_id": "0" * 32},
                })

    def test_invalid_carriers_are_rejected(self):
        with self.assertRaises(TelemetryPolicyError):
            inject_trace_context([])
        with self.assertRaises(TelemetryPolicyError):
            extract_trace_context([])

    def test_exceptions_are_recorded_as_error_spans(self):
        with self.assertRaises(RuntimeError):
            with start_operation("dingoos.test.failure", tracer=self.tracer):
                raise RuntimeError("controlled test failure")
        span = self.exporter.get_finished_spans()[0]
        self.assertEqual(span.status.status_code, StatusCode.ERROR)
        self.assertTrue(any(event.name == "exception" for event in span.events))


if __name__ == "__main__":
    unittest.main()
