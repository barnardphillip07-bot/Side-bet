"""Integrity and evidence-contract checks for DingoOS board items."""
from __future__ import annotations

from collections import defaultdict
from typing import Any, Mapping, Sequence

from .metrics import dependency_cycles

LEVEL_ORDER = {
    "L0_PORTFOLIO": 0,
    "L1_DEPARTMENT": 1,
    "L2_PROGRAMME": 2,
    "L3_WORKSTREAM": 3,
    "L4_EXECUTION": 4,
}
BLOCKING_RELATIONS = ("BLOCKS", "REQUIRES_EVIDENCE")
VALID_RELATIONS = {
    "BLOCKS",
    "REQUIRES_EVIDENCE",
    "DERIVES_FROM",
    "IMPLEMENTS",
    "VERIFIES",
    "SUPERSEDES",
    "INTERFACES_WITH",
}


def audit_work_item_graph(items: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Audit identity, hierarchy and dependency integrity without changing records.

    Parent edges must form the declared five-level hierarchy. Only BLOCKS and
    REQUIRES_EVIDENCE edges are cycle-blocking; lineage/interface cycles are
    preserved for semantic review rather than treated as scheduler deadlocks.
    """
    errors: list[str] = []
    warnings: list[str] = []
    ids = [str(item.get("id", "")) for item in items]
    if any(not value for value in ids):
        errors.append("every work item requires a non-empty id")
    duplicates = sorted({value for value in ids if ids.count(value) > 1})
    if duplicates:
        errors.append(f"duplicate work-item IDs: {duplicates}")

    by_id = {str(item.get("id")): item for item in items if item.get("id")}
    for item in items:
        item_id = str(item.get("id", "<missing>"))
        level = item.get("level")
        if level not in LEVEL_ORDER:
            errors.append(f"{item_id}: unknown level {level}")
            continue

        parent_id = item.get("parent_id")
        if level == "L0_PORTFOLIO":
            if parent_id not in (None, ""):
                errors.append(f"{item_id}: portfolio root cannot have a parent")
        else:
            if not parent_id:
                errors.append(f"{item_id}: non-root item requires parent_id")
            elif parent_id not in by_id:
                errors.append(f"{item_id}: parent {parent_id} does not exist")
            else:
                parent = by_id[parent_id]
                parent_level = parent.get("level")
                if parent_level not in LEVEL_ORDER:
                    errors.append(f"{item_id}: parent {parent_id} has unknown level")
                elif LEVEL_ORDER[parent_level] != LEVEL_ORDER[level] - 1:
                    errors.append(
                        f"{item_id}: parent level must be immediately above child "
                        f"({parent_level} -> {level})"
                    )

        if item.get("delivery_state") in {"READY", "IN_PROGRESS", "BLOCKED", "IN_REVIEW"}:
            if not item.get("owner"):
                warnings.append(f"{item_id}: active item has no accountable owner")
        if item.get("delivery_state") == "BLOCKED" and not item.get("blocked_since"):
            warnings.append(f"{item_id}: blocked_since is missing; blocked age is UNMEASURED")
        if item.get("evidence_maturity") in {"E2_SOURCE_LINKED", "E3_REPRODUCIBLE", "E4_INDEPENDENTLY_REVIEWED", "E5_VALIDATED_IN_SCOPE"} and not item.get("source_refs"):
            errors.append(f"{item_id}: evidence maturity requires source_refs")

        seen_edges: set[tuple[str, str]] = set()
        for edge in item.get("dependencies", []):
            target = edge.get("target_id")
            relation = edge.get("relation")
            if relation not in VALID_RELATIONS:
                errors.append(f"{item_id}: invalid dependency relation {relation}")
            if target not in by_id:
                errors.append(f"{item_id}: dependency target {target} does not exist")
            if target == item_id:
                errors.append(f"{item_id}: self-dependency is not allowed")
            pair = (str(target), str(relation))
            if pair in seen_edges:
                errors.append(f"{item_id}: duplicate dependency edge {pair}")
            seen_edges.add(pair)

    cycles: list[list[str]] = []
    try:
        cycles = dependency_cycles(items, blocking_relations=BLOCKING_RELATIONS)
    except (TypeError, ValueError, KeyError) as exc:
        errors.append(f"dependency graph invalid: {exc}")
    if cycles:
        errors.append(f"blocking dependency cycles: {cycles}")

    return {
        "status": "FAIL" if errors else "PASS",
        "errors": errors,
        "warnings": warnings,
        "item_count": len(items),
        "unique_item_count": len(by_id),
        "blocking_cycle_count": len(cycles),
        "blocking_cycles": cycles,
    }


_EVIDENCE_REQUIREMENTS: dict[str, tuple[str, ...]] = {
    "E0_NONE": (),
    "E1_ASSERTED": ("claim_text",),
    "E2_SOURCE_LINKED": ("source_refs",),
    "E3_REPRODUCIBLE": (
        "reproducibility.run_id",
        "reproducibility.code_revision",
        "reproducibility.environment",
        "reproducibility.inputs_hash",
        "reproducibility.result",
    ),
    "E4_INDEPENDENTLY_REVIEWED": (
        "review.review_ref",
        "review.reviewer_id",
        "review.result",
        "review.independent",
    ),
}


_DOMAIN_REQUIREMENTS: dict[str, tuple[str, ...]] = {
    "MATHEMATICAL": ("formal_or_derivation_ref", "assumptions", "limitation_scope"),
    "COMPUTATIONAL": ("reproducibility.run_id", "reproducibility.environment", "reproducibility.inputs_hash"),
    "PHYSICAL": ("protocol_ref", "raw_data_ref", "calibration_chain_ref", "uncertainty_budget_ref"),
    "EDUCATIONAL": ("assessment_instrument_ref", "cohort_definition", "assessment_result_ref", "privacy_review_ref"),
    "HUMAN_SUBJECTIVE": ("session_log_ref", "instrument_or_questionnaire_ref", "consent_or_ethics_ref", "claim_scope"),
}


def _read_path(obj: Mapping[str, Any], path: str) -> Any:
    value: Any = obj
    for part in path.split("."):
        if not isinstance(value, Mapping):
            return None
        value = value.get(part)
    return value


def validate_evidence_promotion(
    target_maturity: str,
    packet: Mapping[str, Any],
) -> list[str]:
    """Validate minimum evidence metadata for a requested maturity state.

    This function does not mutate an item or assign a maturity state. The
    caller must preserve human approval and release-decision authority.
    """
    if target_maturity in {"E0_NONE"}:
        return []
    required = _EVIDENCE_REQUIREMENTS.get(target_maturity)
    if required is None and target_maturity != "E5_VALIDATED_IN_SCOPE":
        return [f"unknown evidence maturity: {target_maturity}"]

    errors: list[str] = []
    for path in required or ():
        value = _read_path(packet, path)
        if value is None or value == "" or value == []:
            errors.append(f"missing required evidence field: {path}")

    if target_maturity == "E4_INDEPENDENTLY_REVIEWED":
        review = packet.get("review", {})
        if isinstance(review, Mapping) and review.get("independent") is not True:
            errors.append("review.independent must be true")
        if isinstance(review, Mapping) and review.get("result") != "ACCEPTED":
            errors.append("review.result must be ACCEPTED")

    if target_maturity == "E5_VALIDATED_IN_SCOPE":
        domain = packet.get("validation_domain")
        if domain not in _DOMAIN_REQUIREMENTS:
            errors.append(f"unsupported or missing validation_domain: {domain}")
        else:
            for path in _DOMAIN_REQUIREMENTS[domain]:
                value = _read_path(packet, path)
                if value is None or value == "" or value == []:
                    errors.append(f"missing {domain} validation field: {path}")
        if not packet.get("validation_scope"):
            errors.append("validation_scope is required")
        if not packet.get("validation_method"):
            errors.append("validation_method is required")
        if not packet.get("limitations"):
            errors.append("limitations must be explicit for in-scope validation")
        review = packet.get("review", {})
        if not isinstance(review, Mapping) or review.get("independent") is not True or review.get("result") != "ACCEPTED":
            errors.append("E5 requires an accepted independent review record")
        if domain == "HUMAN_SUBJECTIVE":
            claim_scope = str(packet.get("claim_scope", "")).lower()
            if "subjective" not in claim_scope and "self-report" not in claim_scope:
                errors.append("human subjective validation must be explicitly limited to subjective/self-report claims")
    return errors
