from __future__ import annotations

import copy
import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

from dingoos_project_boards.engine import (
    BoardIntegrityError,
    build_board_analytics,
    validate_board_model,
    validate_evidence_packet,
    validate_work_items,
)

ROOT = Path(__file__).resolve().parents[2]
MODEL = ROOT / "docs" / "dingoos" / "project-boards" / "board-model-v0.1.json"
MODEL_SCHEMA = ROOT / "docs" / "dingoos" / "project-boards" / "schemas" / "board-model-v0.2.schema.json"
WORK_ITEM = ROOT / "docs" / "dingoos" / "project-boards" / "templates" / "work-item.example.json"
WORK_ITEM_SCHEMA = ROOT / "docs" / "dingoos" / "project-boards" / "schemas" / "work-item.schema.json"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_inputs():
    return load_json(MODEL), load_json(WORK_ITEM)


def assert_schema_valid(instance, schema_path: Path):
    schema = load_json(schema_path)
    errors = sorted(
        Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(instance),
        key=lambda error: list(error.path),
    )
    assert not errors, "\\n".join(
        f"{list(error.path)}: {error.message}" for error in errors
    )


def test_v02_board_model_matches_schema():
    model = load_json(MODEL)
    assert model["revision"] == "0.2"
    assert_schema_valid(model, MODEL_SCHEMA)


def test_work_item_fixture_matches_schema():
    item = load_json(WORK_ITEM)
    assert_schema_valid(item, WORK_ITEM_SCHEMA)


def test_model_has_unique_hierarchy_departments_programmes_and_fields():
    model = load_json(MODEL)
    assert [item["level"] for item in model["hierarchy_levels"]] == [0, 1, 2, 3, 4]
    department_ids = [item["id"] for item in model["departments"]]
    programme_ids = [item["id"] for item in model["programme_candidates"]]
    field_names = [item["name"] for item in model["shared_fields"]]
    assert len(department_ids) == len(set(department_ids))
    assert len(programme_ids) == len(set(programme_ids))
    assert len(field_names) == len(set(field_names))
    assert len(field_names) <= 50


def test_programme_dependencies_are_known_and_acyclic():
    model = load_json(MODEL)
    assert validate_board_model(model) == []


def test_programme_dependency_cycle_is_rejected():
    model = load_json(MODEL)
    model = copy.deepcopy(model)
    programmes = {item["id"]: item for item in model["programme_candidates"]}
    programmes["PG-MFR-001"]["dependencies"] = ["PG-AC-KERNEL-003"]
    assert any("dependency cycle" in error for error in validate_board_model(model))


def test_unknown_objective_reference_is_rejected():
    model = load_json(MODEL)
    model = copy.deepcopy(model)
    model["programme_candidates"][0]["objectives"].append("OBJ-99")
    assert any("unknown objectives" in error for error in validate_board_model(model))


def test_work_item_has_valid_parent_and_programme():
    model, item = load_inputs()
    assert validate_work_items(model, [item]) == []


def test_missing_parent_and_programme_are_rejected():
    model, item = load_inputs()
    item = copy.deepcopy(item)
    item["parent_id"] = "PG-DOES-NOT-EXIST"
    item["programme_id"] = "PG-DOES-NOT-EXIST"
    errors = validate_work_items(model, [item])
    assert any("unknown parent" in error for error in errors)
    assert any("unknown programme" in error for error in errors)


def test_work_item_dependency_cycle_is_rejected():
    model, item = load_inputs()
    left = copy.deepcopy(item)
    right = copy.deepcopy(item)
    left["work_item_id"] = "WI-LEFT"
    right["work_item_id"] = "WI-RIGHT"
    left["dependencies"] = ["WI-RIGHT"]
    right["dependencies"] = ["WI-LEFT"]
    assert any("cycle" in error for error in validate_work_items(model, [left, right]))


def test_blocked_work_item_requires_a_blocker():
    model, item = load_inputs()
    item = copy.deepcopy(item)
    item["status"] = "Blocked"
    item["blocker"] = None
    assert any("no blocker" in error for error in validate_work_items(model, [item]))


def test_complete_work_item_requires_acceptance_evidence():
    model, item = load_inputs()
    item = copy.deepcopy(item)
    item["status"] = "Complete"
    item["evidence_refs"] = []
    assert any("no acceptance evidence" in error for error in validate_work_items(model, [item]))


def test_delivery_status_does_not_promote_evidence_state():
    model, item = load_inputs()
    item = copy.deepcopy(item)
    item["status"] = "Complete"
    item["evidence_refs"] = ["fixture://acceptance-record"]
    item["evidence_status"] = "Unassessed"
    assert validate_work_items(model, [item]) == []
    assert item["evidence_status"] == "Unassessed"


def test_evidence_promotion_requires_state_specific_packet():
    assert validate_evidence_packet("Physically validated", {}) == [
        "Physically validated promotion missing/invalid: protocol_ref, raw_data_ref, calibration_ref, uncertainty_ref"
    ]
    packet = {
        "protocol_ref": "protocol://001",
        "raw_data_ref": "sha256:raw-data",
        "calibration_ref": "calibration://001",
        "uncertainty_ref": "uncertainty://001",
    }
    assert validate_evidence_packet("Physically validated", packet) == []


def test_independent_review_requires_independent_reviewer():
    packet = {"review_ref": "review://001", "reviewer_independent": False}
    assert validate_evidence_packet("Independently reviewed", packet)


def test_portfolio_analytics_are_transparent_and_scoped():
    model, first = load_inputs()
    first = copy.deepcopy(first)
    first["risk"] = "Low"
    second = copy.deepcopy(first)
    second["work_item_id"] = "WI-PHYS-OSC-SECOND"
    second["department"] = "PHYS"
    second["programme_id"] = "PG-PHYS-LINEAGE-001"
    second["parent_id"] = "PG-PHYS-LINEAGE-001"
    second["status"] = "Blocked"
    second["blocker"] = "Awaiting source equation and owner-approved retrieval."
    second["priority"] = "P0"
    second["risk"] = "High"
    second["target_date"] = "2026-11-30"
    second["last_reviewed"] = "2026-11-01"
    report = build_board_analytics(model, [first, second], "2026-12-01", stale_after_days=14)
    assert report["summary"]["total_items"] == 2
    assert report["summary"]["blocked_count"] == 1
    assert report["summary"]["overdue_count"] == 1
    assert report["summary"]["stale_review_count"] == 1
    assert report["summary"]["high_or_critical_risk_active_count"] == 1
    assert report["scope"].startswith("Only the explicitly supplied")
    assert report["evidence_state_counts"]["Unassessed"] == 2


def test_invalid_board_state_fails_closed():
    model, item = load_inputs()
    item = copy.deepcopy(item)
    item["status"] = "Blocked"
    item["blocker"] = None
    try:
        build_board_analytics(model, [item], "2026-12-01")
    except BoardIntegrityError as exc:
        assert "no blocker" in str(exc)
    else:
        raise AssertionError("invalid board state should fail closed")
