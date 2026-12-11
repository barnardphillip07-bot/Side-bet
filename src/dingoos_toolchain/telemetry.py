"""OpenTelemetry tracing and EIS evidence correlation for DingoOS tool adapters.

The host application owns the TracerProvider/exporter. This module never
configures a network exporter or records prompts, secrets, payload contents,
local file paths or raw measurement values as span attributes.
"""
from __future__ import annotations

from contextlib import contextmanager
from copy import deepcopy
from collections.abc import MutableMapping, Mapping
from typing import Any, Iterator

from opentelemetry import trace
from opentelemetry.trace import SpanKind, Status, StatusCode
from opentelemetry.trace.propagation.tracecontext import TraceContextTextMapPropagator


SAFE_ATTRIBUTE_KEYS = frozenset({
    "dingoos.project.id",
    "dingoos.run.id",
    "dingoos.tool.id",
    "dingoos.tool.version",
    "dingoos.model.id",
    "dingoos.evidence.gate_id",
    "dingoos.operation",
    "dingoos.result.status",
})
PROPAGATOR = TraceContextTextMapPropagator()


class TelemetryPolicyError(ValueError):
    """Invalid trace metadata or an attempt to overwrite an existing context."""


def _safe_attributes(attributes: Mapping[str, Any] | None) -> dict[str, str | int | float | bool]:
    safe: dict[str, str | int | float | bool] = {}
    for key, value in (attributes or {}).items():
        if key not in SAFE_ATTRIBUTE_KEYS:
            continue
        if isinstance(value, str):
            if value and len(value) <= 128:
                safe[key] = value
        elif isinstance(value, (bool, int, float)):
            safe[key] = value
    return safe


@contextmanager
def start_operation(
    name: str,
    *,
    attributes: Mapping[str, Any] | None = None,
    tracer=None,
) -> Iterator[Any]:
    """Create a bounded internal span using the host-configured provider."""
    if not isinstance(name, str) or not name or len(name) > 128:
        raise TelemetryPolicyError("span name must be a non-empty string of at most 128 characters")
    active_tracer = tracer or trace.get_tracer("dingoos.toolchain", "0.1.0")
    safe = _safe_attributes(attributes)
    with active_tracer.start_as_current_span(
        name,
        kind=SpanKind.INTERNAL,
        attributes=safe,
    ) as span:
        try:
            yield span
        except Exception as exc:
            span.record_exception(exc)
            span.set_status(Status(StatusCode.ERROR, description=type(exc).__name__))
            raise
        else:
            span.set_status(Status(StatusCode.OK))


def current_execution_context(*, correlation_id: str | None = None) -> dict | None:
    """Return W3C trace identifiers for the current valid span, never payload data."""
    span_context = trace.get_current_span().get_span_context()
    if not span_context.is_valid:
        return None
    result = {
        "trace_id": f"{span_context.trace_id:032x}",
        "span_id": f"{span_context.span_id:016x}",
        "trace_flags": int(span_context.trace_flags),
    }
    if correlation_id is not None:
        if not isinstance(correlation_id, str) or not correlation_id or len(correlation_id) > 128:
            raise TelemetryPolicyError("correlation_id must be a non-empty string of at most 128 characters")
        result["correlation_id"] = correlation_id
    return result


def attach_execution_context(
    record: Mapping[str, Any],
    *,
    correlation_id: str | None = None,
) -> dict:
    """Copy an EIS record and attach current trace IDs when a valid span exists."""
    result = deepcopy(dict(record))
    context = current_execution_context(correlation_id=correlation_id)
    if context is None:
        return result
    if "execution_context" in result:
        raise TelemetryPolicyError("record already contains execution_context; refusing silent overwrite")
    result["execution_context"] = context
    return result


def inject_trace_context(carrier: MutableMapping[str, str]) -> MutableMapping[str, str]:
    """Inject only W3C traceparent/tracestate into an outbound carrier."""
    if not isinstance(carrier, MutableMapping):
        raise TelemetryPolicyError("trace carrier must be a mutable mapping")
    PROPAGATOR.inject(carrier)
    return carrier


def extract_trace_context(carrier: Mapping[str, str]):
    """Extract W3C trace context; baggage and application payload are not propagated."""
    if not isinstance(carrier, Mapping):
        raise TelemetryPolicyError("trace carrier must be a mapping")
    return PROPAGATOR.extract(carrier)
