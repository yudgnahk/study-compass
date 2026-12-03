import json
import shutil
from pathlib import Path

import pytest

from models import change_event_id
from validate import main, validate_dir

VALID = Path(__file__).parent / "fixtures" / "data_valid"


@pytest.fixture
def data(tmp_path):
    shutil.copytree(VALID, tmp_path / "d")
    return tmp_path / "d"


def edit(data: Path, name: str, fn):
    path = data / f"{name}.json"
    path.write_text(json.dumps(fn(json.loads(path.read_text()))))


def errors_of(data: Path) -> str:
    return "\n".join(validate_dir(data)[0])


def test_valid_fixture_passes(data):
    assert validate_dir(data) == ([], [])
    assert main(["--data-dir", str(data)]) == 0


def test_sources_file_optional_but_refs_then_fail(data):
    (data / "sources.json").unlink()
    assert "unknown source" in errors_of(data)


def test_missing_required_file(data):
    (data / "fx.json").unlink()
    assert "fx.json: file missing" in errors_of(data)


def test_invalid_json(data):
    (data / "programmes.json").write_text("{nope")
    assert "invalid JSON" in errors_of(data)


def test_duplicate_programme_ids(data):
    edit(data, "programmes", lambda r: r + [r[0]])
    assert "duplicate id" in errors_of(data)


def test_duplicate_intake_ids(data):
    edit(data, "programmes", lambda r: [{**r[0], "intakes": r[0]["intakes"] * 2}] + r[1:])
    assert "intakes: duplicate id" in errors_of(data)


def test_invalid_currency_and_negative_amount(data):
    edit(data, "programmes", lambda r: [{**r[0], "currency": "ZZZ", "tuition_raw": -5}] + r[1:])
    out = errors_of(data)
    assert "unsupported currency" in out and "greater than or equal to 0" in out


def test_evidence_academic_year_mismatch(data):
    def mutate(rows):
        rows[0]["evidence"][0]["academic_year"] = "2028"
        return rows
    edit(data, "programmes", mutate)
    assert "evidence academic_year" in errors_of(data)


def test_intake_outside_academic_year(data):
    def mutate(rows):
        rows[0]["intakes"][0]["start_date"] = "2030-02"
        return rows
    edit(data, "programmes", mutate)
    assert "outside academic_year" in errors_of(data)


@pytest.mark.parametrize("field,value,msg", [
    ("sources", ["src-missing"], "unknown source"),
    ("scholarship_ids", ["sch-missing"], "unknown scholarship"),
])
def test_missing_references_from_programme(data, field, value, msg):
    edit(data, "programmes", lambda r: [{**r[0], field: value}] + r[1:])
    assert msg in errors_of(data)


def test_scholarship_references(data):
    edit(data, "scholarships", lambda r: [{**r[0], "eligible_programme_ids": ["nope"], "source_ids": ["nope"]}])
    out = errors_of(data)
    assert "unknown programme" in out and "unknown source" in out


def test_verified_tuition_needs_evidence(data):
    edit(data, "programmes", lambda r: [{**r[0], "evidence": []}] + r[1:])
    out = errors_of(data)
    assert "no verified tuition evidence" in out and "verified_at set without" in out


def test_tuition_evidence_year_must_match_tuition_academic_year(data):
    edit(data, "programmes", lambda r: [{**r[0], "tuition_academic_year": "2026"}] + r[1:])
    assert "tuition evidence academic_year 2027 != tuition_academic_year 2026" in errors_of(data)


def test_record_year_may_differ_from_tuition_year(data):
    def shift(rows):
        evidence = [{**e, "academic_year": "2026"} for e in rows[0]["evidence"]]
        return [{**rows[0], "tuition_academic_year": "2026", "evidence": evidence}] + rows[1:]
    edit(data, "programmes", shift)
    assert errors_of(data) == ""


def test_verified_scholarship_needs_evidence(data):
    edit(data, "scholarships", lambda r: [{**r[0], "verification_status": "verified"}])
    assert "verified without verified field evidence" in errors_of(data)


def test_change_event_checks(data):
    event = {"entity_id": "nz-mockuni-master-ai-2027", "field": "tuition_raw", "old_value": 1, "new_value": 2,
             "detected_at": "2026-12-03T00:00:00Z", "source_id": "src-mock-uni-fees",
             "verification_status": "verified", "event_type": "tuition_changed"}
    good = {**event, "id": change_event_id("nz-mockuni-master-ai-2027", "tuition_raw", 1, 2, "src-mock-uni-fees")}
    edit(data, "changes", lambda _: [good])
    assert errors_of(data) == ""
    edit(data, "changes", lambda _: [{**good, "id": "0" * 16}, {**good, "source_id": "nope"}])
    out = errors_of(data)
    assert "deterministic hash" in out and "unknown source" in out


def test_unresolved_related_ids_only_warn(data):
    edit(data, "sources", lambda r: [{**r[0], "related_ids": ["nz-future-programme"]}] + r[1:])
    errors, warnings = validate_dir(data)
    assert errors == [] and len(warnings) == 1


def test_cli_exits_nonzero_on_error(data, capsys):
    edit(data, "programmes", lambda r: r + [r[0]])
    assert main(["--data-dir", str(data)]) == 1
    assert "ERROR" in capsys.readouterr().err


def test_repo_data_is_valid():
    errors, _ = validate_dir(Path(__file__).resolve().parents[2] / "data")
    assert errors == []
