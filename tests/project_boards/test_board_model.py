from __future__ import annotations

import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[2]
MODEL = ROOT / "docs" / "dingoos" / "project-boards" / "board-model-v0.1.json"
SCHEMA = ROOT / "docs" / "dingoos" / "project-boards" / "schemas" / "board-model.schema.json"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_board_model_matches_schema():
    model = load_json(MODEL)
    schema = load_json(SCHEMA)
    errors = sorted(
        Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(model),
        key=lambda error: list(error.path),
    )
    assert not errors, "\\n".join(error.message for error in errors)


def test_hierarchy_has_five_contiguous_levels():
    model = load_json(MODEL)
    levels = [entry["level"] for entry in model["hierarchy_levels"]]
    assert levels == [0, 1, 2, 3, 4]


def test_department_ids_are_unique():
    model = load_json(MODEL)
    ids = [department["id"] for department in model["departments"]]
    assert len(ids) == len(set(ids))


def test_programme_ids_are_unique_and_department_owned():
    model = load_json(MODEL)
    departments = {department["id"] for department in model["departments"]}
    programme_ids = [programme["id"] for programme in model["programme_candidates"]]
    assert len(programme_ids) == len(set(programme_ids))
    assert all(item["parent_department"] in departments for item in model["programme_candidates"])
    for item in model["programme_candidates"]:
        assert set(item.get("contributing_departments", [])).issubset(departments)


def test_shared_field_names_are_unique_and_under_platform_limit():
    model = load_json(MODEL)
    names = [field["name"] for field in model["shared_fields"]]
    assert len(names) == len(set(names))
    assert len(names) <= 50


def test_all_gate_ids_are_unique_and_complete():
    model = load_json(MODEL)
    ids = [gate["id"] for gate in model["gates"]]
    assert ids == [f"G{i}" for i in range(8)]


def test_all_programmes_have_workstreams():
    model = load_json(MODEL)
    assert all(programme["first_workstreams"] for programme in model["programme_candidates"])


WORK_ITEM = ROOT / "docs" / "dingoos" / "project-boards" / "templates" / "work-item.example.json"
WORK_ITEM_SCHEMA = ROOT / "docs" / "dingoos" / "project-boards" / "schemas" / "work-item.schema.json"


def test_work_item_fixture_matches_schema():
    item = load_json(WORK_ITEM)
    schema = load_json(WORK_ITEM_SCHEMA)
    errors = sorted(
        Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(item),
        key=lambda error: list(error.path),
    )
    assert not errors, "\\n".join(error.message for error in errors)


def test_delivery_completion_does_not_promote_evidence_status():
    item = load_json(WORK_ITEM)
    assert item["status"] == "Proposed"
    assert item["evidence_status"] == "Unassessed"
