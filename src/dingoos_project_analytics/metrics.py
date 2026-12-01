"""Small, deterministic analytics primitives for DingoOS project boards.

These functions calculate delivery/evidence indicators only. They do not
certify scientific claims, infer missing denominators, or approve releases.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime
from statistics import median
from typing import Iterable, Mapping, Sequence


@dataclass(frozen=True)
class MetricResult:
    metric_id: str
    status: str
    value: float | int | None
    numerator: int | None
    denominator: int | None
    sample_size: int
    caveat: str

    def to_dict(self) -> dict:
        return asdict(self)


def ratio_metric(
    metric_id: str,
    numerator: int | None,
    denominator: int | None,
    *,
    numerator_label: str = "qualifying records",
    denominator_label: str = "eligible records",
) -> MetricResult:
    """Return a ratio or explicitly mark it UNMEASURED.

    Counts must be non-negative integers. A zero denominator is not converted
    to 0% or 100%; it is UNMEASURED because no eligible population exists.
    """
    if numerator is None or denominator is None:
        return MetricResult(metric_id, "UNMEASURED", None, numerator,
                            denominator, 0, "Missing numerator or denominator.")
    if not isinstance(numerator, int) or not isinstance(denominator, int):
        raise TypeError("numerator and denominator must be integers")
    if numerator < 0 or denominator < 0:
        raise ValueError("counts must be non-negative")
    if numerator > denominator:
        raise ValueError("numerator cannot exceed denominator")
    if denominator == 0:
        return MetricResult(metric_id, "UNMEASURED", None, numerator,
                            denominator, 0, "No eligible records in scope.")
    return MetricResult(
        metric_id, "MEASURED", numerator / denominator, numerator,
        denominator, denominator,
        f"{numerator_label}: {numerator}; {denominator_label}: {denominator}."
    )


def cycle_time_median(
    started_at: Iterable[datetime],
    completed_at: Iterable[datetime],
) -> MetricResult:
    """Median elapsed cycle time in seconds for paired completed items."""
    starts, ends = list(started_at), list(completed_at)
    if len(starts) != len(ends):
        raise ValueError("started_at and completed_at must have equal lengths")
    if not starts:
        return MetricResult("DEL-CYCLE-MEDIAN", "UNMEASURED", None,
                            None, None, 0, "No completed items in scope.")
    durations = []
    for start, end in zip(starts, ends):
        if not isinstance(start, datetime) or not isinstance(end, datetime):
            raise TypeError("timestamps must be datetime instances")
        if start.tzinfo != end.tzinfo:
            raise ValueError("paired timestamps must use compatible timezones")
        seconds = (end - start).total_seconds()
        if seconds < 0:
            raise ValueError("completion cannot precede start")
        durations.append(seconds)
    return MetricResult(
        "DEL-CYCLE-MEDIAN", "MEASURED", float(median(durations)),
        len(durations), len(durations), len(durations),
        "Median elapsed seconds; inspect the distribution and sample size."
    )


def dependency_cycles(
    items: Sequence[Mapping],
    *,
    blocking_relations: tuple[str, ...] = ("BLOCKS", "REQUIRES_EVIDENCE"),
) -> list[list[str]]:
    """Find directed cycles in blocking/evidence dependency edges.

    Each item has an 'id' and optional 'dependencies' list with target_id and
    relation. Cycles are returned as closed paths. Non-blocking lineage edges
    such as DERIVES_FROM are intentionally excluded.
    """
    graph: dict[str, list[str]] = {}
    for item in items:
        item_id = item.get("id")
        if not item_id:
            raise ValueError("every item requires a non-empty id")
        graph.setdefault(item_id, [])
    for item in items:
        source = item["id"]
        for edge in item.get("dependencies", []):
            relation = edge.get("relation")
            target = edge.get("target_id")
            if relation in blocking_relations:
                if target not in graph:
                    raise ValueError(f"unknown dependency target: {target}")
                graph[source].append(target)

    visiting: list[str] = []
    visited: set[str] = set()
    cycles: list[list[str]] = []
    cycle_keys: set[tuple[str, ...]] = set()

    def visit(node: str) -> None:
        if node in visiting:
            start = visiting.index(node)
            cycle = visiting[start:] + [node]
            # Canonicalise rotation to avoid duplicate reports.
            ring = cycle[:-1]
            rotations = [tuple(ring[i:] + ring[:i]) for i in range(len(ring))]
            key = min(rotations)
            if key not in cycle_keys:
                cycle_keys.add(key)
                cycles.append(list(key) + [key[0]])
            return
        if node in visited:
            return
        visiting.append(node)
        for target in graph[node]:
            visit(target)
        visiting.pop()
        visited.add(node)

    for node in graph:
        if node not in visited:
            visit(node)
    return cycles
