import re
from enum import StrEnum
from pathlib import Path

import models
from schema_export import SCHEMAS_DIR, render

TYPES = (Path(__file__).resolve().parents[2] / "src" / "lib" / "types.ts").read_text()
INTERFACES = {
    "Programme": models.Programme, "OtherFee": models.OtherFee,
    "ScholarshipDeadline": models.ScholarshipDeadline, "Intake": models.Intake, "Scholarship": models.Scholarship,
    "Source": models.Source, "FieldEvidence": models.FieldEvidence, "ChangeEvent": models.ChangeEvent,
    "FxSnapshot": models.FxSnapshot,
}
ENUMS = [e for e in vars(models).values() if isinstance(e, type) and issubclass(e, StrEnum) and e is not StrEnum]


def ts_fields(name: str) -> set[str]:
    body = re.search(rf"export interface {name} \{{(.*?)\n\}}", TYPES, re.S).group(1)
    return set(re.findall(r"^\s+(\w+):", body, re.M))


def test_interface_fields_match_models():
    for name, model in INTERFACES.items():
        assert ts_fields(name) == set(model.model_fields), name


def test_enum_values_match_models():
    for enum in ENUMS:
        match = re.search(rf"export type {enum.__name__} =(.*?);", TYPES, re.S)
        assert match, enum.__name__
        assert set(re.findall(r'"(\w+)"', match.group(1))) == {m.value for m in enum}, enum.__name__


def test_committed_schemas_are_current():
    for name in models.MODELS:
        assert (SCHEMAS_DIR / f"{name}.schema.json").read_text() == render(name), name
