from adapters import nz_auckland_ises as m
from harness import check_unchanged_and_changed, parse

FIXTURE = "nz_auckland_ises.html"


def test_parse():
    facts = parse(m, FIXTURE)
    percent = facts["scholarship.tuition_percent"]
    assert percent.fact.value["tuition_percent"] == 25
    assert percent.fact.value["amount_levels"] == ["master"]
    scope = facts["scholarship.scope_university"].fact.value
    assert scope == {"scope_university": "nz-auckland", "scope_levels": ["master"], "scope_all_programmes": True}
    deadline = facts["scholarship.deadlines.2026-11-04"].fact.value["deadlines"]
    assert [d["date"] for d in deadline] == ["2026-11-04"]
    assert facts["scholarship.international_eligible"].fact.value == {"international_eligible": True}


def test_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, m, FIXTURE, "25% of the value", "30% of the value", "tuition_percent")
