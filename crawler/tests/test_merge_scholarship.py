from datetime import UTC, datetime

import pytest

from extract import Evidenced
from facts import ExtractionError, Fact, ScholarshipIdentity
from merge_scholarship import award_type, merge_scholarship
from models import FieldEvidence

IDENTITY = ScholarshipIdentity("u-award", "Award", "U", "NZ")
NOW = datetime(2026, 12, 3, tzinfo=UTC)


def evidenced(path, status="verified", **value):
    ev = FieldEvidence(source_id="src-a", field_path=f"scholarship.{path}", excerpt="x", retrieved_at=NOW,
                       verification_status=status)
    return Evidenced(Fact("scholarship", value, "x"), ev)


@pytest.mark.parametrize("data,expected", [
    ({"stipend_amount": 1}, "stipend"),
    ({"tuition_percent": 100}, "tuition_waiver"),
    ({"tuition_percent": 40}, "tuition_percent"),
    ({"tuition_amount": 5}, "tuition_fixed"),
    ({"tuition_percent": 100, "stipend_amount": 1}, "mixed"),
    ({}, "unknown"),
])
def test_award_type_keeps_tuition_and_stipend_apart(data, expected):
    assert award_type(data, explicit=False) == expected


def test_merge_keeps_known_values_and_derives_status():
    first = merge_scholarship(IDENTITY, None, {"src-a": [evidenced("stipend_amount", stipend_amount=10.0,
                                                                    currency="NZD")]})
    assert (first.award_type, first.verification_status) == ("stipend", "verified")
    second = merge_scholarship(IDENTITY, first, {"src-a": [evidenced("tuition_percent", status="unverified",
                                                                      tuition_percent=100.0)]})
    assert (second.stipend_amount, second.tuition_percent, second.award_type) == (10, 100, "mixed")
    assert second.verification_status == "unverified"
    assert second.stacking_allowed is None and second.international_eligible is None


def test_explicit_award_type_wins_and_no_facts_is_an_error():
    s = merge_scholarship(IDENTITY, None, {"src-a": [evidenced("award_type", award_type="mixed")]})
    assert s.award_type == "mixed"
    with pytest.raises(ExtractionError):
        merge_scholarship(IDENTITY, None, {})


def deadline_fact(date, intake, source="src-a"):
    row = {"date": date, "intake": intake, "precision": "day" if len(date) == 10 else "month"}
    ev = FieldEvidence(source_id=source, field_path=f"scholarship.deadlines.{date}", excerpt="x",
                       retrieved_at=NOW, verification_status="verified")
    return Evidenced(Fact("scholarship", {"deadlines": [row]}, "x"), ev)


def test_deadline_rows_accumulate_per_source_and_a_dropped_row_loses_its_evidence():
    first = merge_scholarship(IDENTITY, None, {"src-a": [deadline_fact("2027-04-26", "S2"),
                                                          deadline_fact("2026-11-18", "S1")]})
    assert [(d.date, d.intake) for d in first.deadlines] == [("2026-11-18", "S1"), ("2027-04-26", "S2")]
    assert {e.field_path for e in first.evidence} == {"scholarship.deadlines.2026-11-18",
                                                      "scholarship.deadlines.2027-04-26"}
    second = merge_scholarship(IDENTITY, first, {"src-a": [deadline_fact("2027-04-30", "S2")]})
    assert [d.date for d in second.deadlines] == ["2027-04-30"]
    assert {e.field_path for e in second.evidence} == {"scholarship.deadlines.2027-04-30"}


def test_other_attributes_survive_a_deadline_update():
    base = merge_scholarship(IDENTITY, None, {"src-a": [evidenced("tuition_amount", tuition_amount=5.0,
                                                                   currency="NZD")]})
    out = merge_scholarship(IDENTITY, base, {"src-b": [deadline_fact("2027-04", None, "src-b")]})
    assert out.tuition_amount == 5 and out.deadlines[0].precision == "month"


def test_deadlines_from_several_sources_union_and_dedupe():
    first = merge_scholarship(IDENTITY, None, {"src-a": [deadline_fact("2027-04-26", "S2", "src-a")],
                                               "src-b": [deadline_fact("2027-04-26", "S2", "src-b"),
                                                         deadline_fact("2026-11-18", "S1", "src-b")]})
    assert [(d.date, d.intake) for d in first.deadlines] == [("2026-11-18", "S1"), ("2027-04-26", "S2")]
    assert {(e.source_id, e.field_path) for e in first.evidence} == {
        ("src-a", "scholarship.deadlines.2027-04-26"), ("src-b", "scholarship.deadlines.2027-04-26"),
        ("src-b", "scholarship.deadlines.2026-11-18")}


def test_one_source_update_keeps_the_other_sources_rows():
    base = merge_scholarship(IDENTITY, None, {"src-a": [deadline_fact("2027-04-26", "S2", "src-a")],
                                              "src-b": [deadline_fact("2026-11-18", "S1", "src-b")]})
    out = merge_scholarship(IDENTITY, base, {"src-a": [deadline_fact("2027-05-03", "S2", "src-a")]})
    assert [d.date for d in out.deadlines] == ["2026-11-18", "2027-05-03"]
    shared = merge_scholarship(IDENTITY, None, {"src-a": [deadline_fact("2027-04-26", None, "src-a")],
                                                "src-b": [deadline_fact("2027-04-26", None, "src-b")]})
    moved = merge_scholarship(IDENTITY, shared, {"src-a": [deadline_fact("2027-05-03", None, "src-a")]})
    assert [d.date for d in moved.deadlines] == ["2027-04-26", "2027-05-03"]
