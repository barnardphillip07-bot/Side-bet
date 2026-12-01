"""Transparent roll-up analytics for multi-level DingoOS project boards."""
from __future__ import annotations

from collections import Counter, defaultdict
from datetime import datetime, timezone
from typing import Any, Mapping, Sequence

from .metrics import ratio_metric, dependency_cycles
from .validation import audit_work_item_graph


def _parse_datetime(value: str | None) -> datetime | None:
    if not value:
        return None
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("timestamps must include a timezone")
    return parsed.astimezone(timezone.utc)


def board_health_snapshot(
    items: Sequence[Mapping[str, Any]],
    *,
    as_of: datetime,
    stale_after_days: int = 30,
) -> dict[str, Any]:
    """Build roll-ups without combining delivery, evidence and release axes.

    The supplied item sequence is the complete report scope. This function
    never queries GitHub and never treats a missing item as zero progress.
    """
    if as_of.tzinfo is None:
        raise ValueError("as_of must be timezone-aware")
    if stale_after_days < 0:
        raise ValueError("stale_after_days must be non-negative")

    integrity = audit_work_item_graph(items)
    if integrity["status"] != "PASS":
        raise ValueError("board integrity failed: " + "; ".join(integrity["errors"]))

    delivery_counts = Counter(item.get("delivery_state", "UNSPECIFIED") for item in items)
    evidence_counts = Counter(item.get("evidence_maturity", "E0_NONE") for item in items)
    decision_counts = Counter(item.get("decision_state", "NOT_REQUESTED") for item in items)
    by_department: dict[str, list[Mapping[str, Any]]] = defaultdict(list)
    by_level: dict[str, list[Mapping[str, Any]]] = defaultdict(list)
    by_programme: dict[str, list[Mapping[str, Any]]] = defaultdict(list)
    blocked: list[dict[str, Any]] = []
    stale_evidence: list[str] = []
    unassigned: list[str] = []
    overdue: list[str] = []

    for item in items:
        wid = str(item["id"])
        department = str(item.get("department", "UNSPECIFIED"))
        level = str(item.get("level", "UNSPECIFIED"))
        programme = str(item.get("programme", "UNSPECIFIED"))
        by_department[department].append(item)
        by_level[level].append(item)
        by_programme[programme].append(item)

        if item.get("delivery_state") == "BLOCKED":
            blocked.append({
                "id": wid,
                "department": department,
                "programme": programme,
                "priority": item.get("priority"),
                "blocked_since": item.get("blocked_since"),
            })
        if item.get("delivery_state") not in {"DONE", "CANCELLED"} and not item.get("owner"):
            unassigned.append(wid)

        last_verified = _parse_datetime(item.get("last_verified_at"))
        if item.get("evidence_maturity") != "E0_NONE":
            if last_verified is None:
                stale_evidence.append(wid)
            else:
                age_days = (as_of.astimezone(timezone.utc) - last_verified).total_seconds() / 86400
                if age_days > stale_after_days:
                    stale_evidence.append(wid)

        target = _parse_datetime(item.get("target_at"))
        if target and target < as_of.astimezone(timezone.utc) and item.get("delivery_state") not in {"DONE", "CANCELLED"}:
            overdue.append(wid)

    def aggregate(group: Mapping[str, list[Mapping[str, Any]]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, records in sorted(group.items()):
            completed = sum(1 for record in records if record.get("delivery_state") == "DONE")
            eligible = sum(1 for record in records if record.get("delivery_state") != "CANCELLED")
            metric = ratio_metric("DEL-PLAN-COMPLETION", completed, eligible)
            result[key] = {
                "item_count": len(records),
                "delivery_counts": dict(sorted(Counter(x.get("delivery_state", "UNSPECIFIED") for x in records).items())),
                "evidence_counts": dict(sorted(Counter(x.get("evidence_maturity", "E0_NONE") for x in records).items())),
                "decision_counts": dict(sorted(Counter(x.get("decision_state", "NOT_REQUESTED") for x in records).items())),
                "delivery_ratio": metric.to_dict(),
            }
        return result

    cycles = dependency_cycles(items)
    completed = delivery_counts.get("DONE", 0)
    eligible = sum(1 for item in items if item.get("delivery_state") != "CANCELLED")
    return {
        "report_id": "DINGOOS-BOARD-HEALTH-001",
        "as_of": as_of.astimezone(timezone.utc).isoformat(),
        "scope": {
            "item_count": len(items),
            "source_query": None,
            "source_snapshot_id": None,
            "warning": "Caller must attach the source query, export timestamp and immutable snapshot identity before operational use.",
        },
        "integrity": integrity,
        "delivery": {
            "counts": dict(sorted(delivery_counts.items())),
            "completion_ratio": ratio_metric("DEL-PLAN-COMPLETION", completed, eligible).to_dict(),
            "blocked_items": sorted(blocked, key=lambda value: value["id"]),
            "overdue_item_ids": sorted(overdue),
            "unassigned_active_item_ids": sorted(unassigned),
        },
        "evidence": {
            "maturity_counts": dict(sorted(evidence_counts.items())),
            "stale_or_unverified_item_ids": sorted(stale_evidence),
        },
        "decisions": {"state_counts": dict(sorted(decision_counts.items()))},
        "rollups": {
            "by_department": aggregate(by_department),
            "by_level": aggregate(by_level),
            "by_programme": aggregate(by_programme),
        },
        "blocking_dependency_cycles": cycles,
        "interpretation": [
            "Delivery, evidence maturity and release/decision state are separate dimensions.",
            "Completion ratio describes only this supplied item cohort; it is not scientific maturity.",
            "Missing source query or snapshot identity means the report is not a verified live GitHub Projects export.",
            "Stale evidence is reported separately; it is not silently treated as current.",
        ],
    }
