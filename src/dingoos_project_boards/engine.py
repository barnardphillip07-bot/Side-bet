from __future__ import annotations

from collections import Counter, defaultdict
from datetime import date
from typing import Any, Iterable


class BoardIntegrityError(ValueError):
    """Raised when the proposed board model or work-item graph is inconsistent."""


def _duplicates(values: Iterable[str]) -> set[str]:
    seen: set[str] = set()
    duplicates: set[str] = set()
    for value in values:
        if value in seen:
            duplicates.add(value)
        seen.add(value)
    return duplicates


def _cycle_nodes(graph: dict[str, list[str]]) -> list[str]:
    """Return one dependency cycle, if present, using depth-first search."""
    state: dict[str, int] = {}
    stack: list[str] = []

    def visit(node: str) -> list[str]:
        state[node] = 1
        stack.append(node)
        for child in graph.get(node, []):
            if child not in graph:
                continue
            colour = state.get(child, 0)
            if colour == 0:
                found = visit(child)
                if found:
                    return found
            elif colour == 1:
                start = stack.index(child)
                return stack[start:] + [child]
        stack.pop()
        state[node] = 2
        return []

    for node in graph:
        if state.get(node, 0) == 0:
            found = visit(node)
            if found:
                return found
    return []


def validate_board_model(model: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    departments = model.get("departments", [])
    department_ids = [d.get("id", "") for d in departments]
    known_departments = set(department_ids)
    if _duplicates(department_ids):
        errors.append(f"duplicate department IDs: {sorted(_duplicates(department_ids))}")

    programmes = model.get("programme_candidates", [])
    programme_ids = [p.get("id", "") for p in programmes]
    known_programmes = set(programme_ids)
    if _duplicates(programme_ids):
        errors.append(f"duplicate programme IDs: {sorted(_duplicates(programme_ids))}")

    objectives = model.get("strategic_objectives", [])
    objective_ids = [o.get("id", "") for o in objectives]
    known_objectives = set(objective_ids)
    if _duplicates(objective_ids):
        errors.append(f"duplicate objective IDs: {sorted(_duplicates(objective_ids))}")

    for objective in objectives:
        if objective.get("owner_department") not in known_departments:
            errors.append(
                f"objective {objective.get('id')} has unknown owner department "
                f"{objective.get('owner_department')}"
            )

    graph: dict[str, list[str]] = {}
    for programme in programmes:
        pid = programme.get("id", "")
        owner = programme.get("parent_department")
        if owner not in known_departments:
            errors.append(f"programme {pid} has unknown parent department {owner}")
        contributors = set(programme.get("contributing_departments", []))
        unknown_contributors = contributors - known_departments
        if unknown_contributors:
            errors.append(f"programme {pid} has unknown contributors {sorted(unknown_contributors)}")
        linked_objectives = set(programme.get("objectives", []))
        unknown_objectives = linked_objectives - known_objectives
        if unknown_objectives:
            errors.append(f"programme {pid} links unknown objectives {sorted(unknown_objectives)}")
        dependencies = list(programme.get("dependencies", []))
        if pid in dependencies:
            errors.append(f"programme {pid} depends on itself")
        for dependency in dependencies:
            if dependency not in known_programmes:
                errors.append(f"programme {pid} has unknown dependency {dependency}")
        graph[pid] = dependencies

    cycle = _cycle_nodes(graph)
    if cycle:
        errors.append("programme dependency cycle: " + " -> ".join(cycle))

    field_names = [field.get("name", "") for field in model.get("shared_fields", [])]
    if _duplicates(field_names):
        errors.append(f"duplicate shared field names: {sorted(_duplicates(field_names))}")
    if len(field_names) > 50:
        errors.append(f"{len(field_names)} project fields exceeds GitHub's 50-field project limit")

    levels = [item.get("level") for item in model.get("hierarchy_levels", [])]
    if levels != [0, 1, 2, 3, 4]:
        errors.append(f"hierarchy levels must be ordered [0, 1, 2, 3, 4], got {levels}")

    return errors


def validate_work_items(model: dict[str, Any], work_items: list[dict[str, Any]]) -> list[str]:
    errors: list[str] = []
    programme_ids = {p["id"] for p in model.get("programme_candidates", [])}
    ids = [item.get("work_item_id", "") for item in work_items]
    duplicates = _duplicates(ids)
    if duplicates:
        errors.append(f"duplicate work-item IDs: {sorted(duplicates)}")

    known_items = set(ids)
    graph: dict[str, list[str]] = {item_id: [] for item_id in known_items}

    for item in work_items:
        wid = item.get("work_item_id", "")
        programme_id = item.get("programme_id")
        if programme_id not in programme_ids:
            errors.append(f"work item {wid} references unknown programme {programme_id}")

        parent = item.get("parent_id")
        if parent is not None and parent not in programme_ids and parent not in known_items:
            errors.append(f"work item {wid} has unknown parent {parent}")
        if parent == wid:
            errors.append(f"work item {wid} is its own parent")
        if parent in known_items:
            graph[wid].append(parent)
            parent_item = next((candidate for candidate in work_items if candidate.get("work_item_id") == parent), None)
            if parent_item and parent_item.get("programme_id") != programme_id:
                errors.append(f"work item {wid} and parent {parent} have different programme IDs")

        dependencies = list(item.get("dependencies", []))
        if wid in dependencies:
            errors.append(f"work item {wid} depends on itself")
        for dependency in dependencies:
            if dependency not in known_items and dependency not in programme_ids:
                errors.append(f"work item {wid} has unknown dependency {dependency}")
            if dependency in known_items:
                graph[wid].append(dependency)

        status = item.get("status")
        if status == "Blocked" and not str(item.get("blocker") or "").strip():
            errors.append(f"blocked work item {wid} has no blocker/unblock condition")
        if status == "Complete" and not item.get("evidence_refs"):
            errors.append(f"complete work item {wid} has no acceptance evidence reference")
        owner = str(item.get("owner", "")).strip().lower()
        if status in {"Ready", "In Progress", "In Review"} and owner in {"", "unassigned", "unassigned — owner allocation required"}:
            errors.append(f"active work item {wid} has no accountable owner")

    cycle = _cycle_nodes(graph)
    if cycle:
        errors.append("work-item dependency/parent cycle: " + " -> ".join(cycle))
    return errors


EVIDENCE_PACKET_REQUIREMENTS: dict[str, tuple[str, ...]] = {
    "Source-pinned": ("source_refs",),
    "Derived": ("source_refs", "derivation_ref", "transformation"),
    "Analytically checked": ("derivation_ref", "assumptions", "independent_check_ref"),
    "Numerically reproduced": ("run_ref", "test_ref", "environment_ref", "reference_solution_ref"),
    "Physically validated": ("protocol_ref", "raw_data_ref", "calibration_ref", "uncertainty_ref"),
    "Independently reviewed": ("review_ref", "reviewer_independent"),
    "Contradicted": ("evidence_refs", "contradiction_summary"),
    "Inconclusive": ("evidence_refs", "limitation_or_uncertainty"),
}


def validate_evidence_packet(target_state: str, packet: dict[str, Any]) -> list[str]:
    """Check evidence needed for an explicitly requested evidence-state update.

    Delivery status is intentionally not an argument: closing a task or merging a PR
    cannot promote the evidence state.
    """
    if target_state == "Unassessed":
        return []
    required = EVIDENCE_PACKET_REQUIREMENTS.get(target_state)
    if required is None:
        return [f"unknown evidence state: {target_state}"]
    missing = []
    for key in required:
        value = packet.get(key)
        if value is None or value == "" or value == []:
            missing.append(key)
    if target_state == "Independently reviewed" and packet.get("reviewer_independent") is not True:
        if "reviewer_independent" not in missing:
            missing.append("reviewer_independent must be true")
    return [f"{target_state} promotion missing/invalid: {', '.join(missing)}"] if missing else []


def build_board_analytics(
    model: dict[str, Any],
    work_items: list[dict[str, Any]],
    as_of: str,
    stale_after_days: int = 14,
) -> dict[str, Any]:
    """Build transparent count-based portfolio analytics from supplied work-item records."""
    model_errors = validate_board_model(model)
    item_errors = validate_work_items(model, work_items)
    errors = model_errors + item_errors
    if errors:
        raise BoardIntegrityError("; ".join(errors))

    snapshot_date = date.fromisoformat(as_of)
    status_counts = Counter(item.get("status", "Unspecified") for item in work_items)
    evidence_counts = Counter(item.get("evidence_status", "Unassessed") for item in work_items)
    department_counts: dict[str, Counter[str]] = defaultdict(Counter)
    programme_counts: dict[str, Counter[str]] = defaultdict(Counter)
    blocked: list[dict[str, Any]] = []
    overdue: list[str] = []
    stale_review: list[dict[str, Any]] = []
    unowned: list[str] = []
    high_risk: list[str] = []

    for item in work_items:
        wid = item["work_item_id"]
        department_counts[item["department"]][item["status"]] += 1
        programme_counts[item["programme_id"]][item["status"]] += 1
        if item["status"] == "Blocked":
            blocked.append({
                "work_item_id": wid,
                "department": item["department"],
                "programme_id": item["programme_id"],
                "priority": item["priority"],
                "risk": item["risk"],
                "blocker": item.get("blocker"),
            })
        if item.get("target_date") and item["status"] not in {"Complete", "Cancelled"}:
            if date.fromisoformat(item["target_date"]) < snapshot_date:
                overdue.append(wid)
        reviewed = item.get("last_reviewed")
        if reviewed:
            days = (snapshot_date - date.fromisoformat(reviewed)).days
            if days > stale_after_days and item["status"] not in {"Complete", "Cancelled"}:
                stale_review.append({"work_item_id": wid, "days_since_review": days})
        elif item["status"] not in {"Complete", "Cancelled"}:
            stale_review.append({"work_item_id": wid, "days_since_review": None})
        if item["status"] not in {"Complete", "Cancelled"} and str(item.get("owner", "")).strip().lower() in {"", "unassigned", "unassigned — owner allocation required"}:
            unowned.append(wid)
        if item["risk"] in {"High", "Critical"} and item["status"] not in {"Complete", "Cancelled"}:
            high_risk.append(wid)

    total = len(work_items)
    complete = status_counts.get("Complete", 0)
    department_report = {
        department: {
            "total": sum(counts.values()),
            "status_counts": dict(sorted(counts.items())),
            "complete_count": counts.get("Complete", 0),
            "open_count": sum(value for status, value in counts.items() if status not in {"Complete", "Cancelled"}),
        }
        for department, counts in sorted(department_counts.items())
    }
    programme_report = {
        programme: {
            "total": sum(counts.values()),
            "status_counts": dict(sorted(counts.items())),
            "complete_count": counts.get("Complete", 0),
            "open_count": sum(value for status, value in counts.items() if status not in {"Complete", "Cancelled"}),
        }
        for programme, counts in sorted(programme_counts.items())
    }

    return {
        "report_id": "DINGOOS-BOARD-ANALYTICS-001",
        "as_of": as_of,
        "scope": "Only the explicitly supplied work_items input; not a live GitHub Projects export unless provenance states otherwise.",
        "summary": {
            "total_items": total,
            "complete_count": complete,
            "open_count": sum(value for status, value in status_counts.items() if status not in {"Complete", "Cancelled"}),
            "completion_ratio": (complete / total) if total else None,
            "blocked_count": status_counts.get("Blocked", 0),
            "overdue_count": len(overdue),
            "stale_review_count": len(stale_review),
            "unowned_active_count": len(unowned),
            "high_or_critical_risk_active_count": len(high_risk),
        },
        "status_counts": dict(sorted(status_counts.items())),
        "evidence_state_counts": dict(sorted(evidence_counts.items())),
        "by_department": department_report,
        "by_programme": programme_report,
        "blocked_items": sorted(blocked, key=lambda item: (item["priority"], item["risk"], item["work_item_id"])),
        "overdue_items": sorted(overdue),
        "stale_review_items": sorted(stale_review, key=lambda item: item["work_item_id"]),
        "unowned_active_items": sorted(unowned),
        "high_or_critical_risk_items": sorted(high_risk),
        "integrity": {"model_validation": "passed", "work_item_validation": "passed", "validation_errors": []},
        "interpretation": [
            "Completion ratio is a delivery metric for this supplied item cohort only.",
            "Evidence-state counts are independent of delivery status.",
            "A live portfolio report requires a verified, timestamped export of canonical issues and Projects data.",
            "No maturity or scientific qualification claim is inferred from board counts.",
        ],
    }
