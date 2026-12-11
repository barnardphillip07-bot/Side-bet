"""DingoOS replaceable engineering-tool adapters."""

from .fmi import FMUInspection, FMIInspectionError, inspect_fmu, to_verification_gate, to_fmpy_simulation_gate
from .ngspice import NGSpiceBridgeError, to_ngspice_verification_gate
from .telemetry import TelemetryPolicyError, attach_execution_context, current_execution_context, extract_trace_context, inject_trace_context, start_operation

__all__ = ["FMUInspection", "FMIInspectionError", "inspect_fmu", "to_verification_gate", "to_fmpy_simulation_gate", "NGSpiceBridgeError", "to_ngspice_verification_gate", "TelemetryPolicyError", "attach_execution_context", "current_execution_context", "extract_trace_context", "inject_trace_context", "start_operation"]
