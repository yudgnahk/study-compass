"""Change events for the fields added with duration ranges, fee bases and scholarship terms."""

from datetime import UTC, datetime

import pytest

from diff import SCHOLARSHIP_TRACKED, TRACKED, diff_programme, diff_scholarship
from models import Programme, Scholarship

NOW = datetime(2026, 12, 3, tzinfo=UTC)
PROGRAMME = {"id": "nz-x-master-a-2027", "university": "U", "country": "NZ", "name": "A", "degree_level": "master",
             "subjects": ["AI"], "academic_year": "2027"}


def award(**extra):
    return Scholarship.model_validate({"id": "s", "name": "S", **extra})


@pytest.mark.parametrize("field,old,new", [
    ("eligibility_text", "Old text", "New text"),
    ("stacking_rules", "Not combinable", "Combinable"),
    ("amount_is_cap", False, True),
    ("amount_levels", None, ["master"]),
])
def test_scholarship_terms_are_tracked(field, old, new):
    assert field in SCHOLARSHIP_TRACKED
    events = diff_scholarship(award(**{field: old}), award(**{field: new}), NOW)
    assert [(e.field, e.old_value, e.new_value, e.event_type) for e in events] == [(field, old, new, "award_changed")]


def test_unchanged_scholarship_has_no_events_and_deadline_rows_are_one_event():
    assert diff_scholarship(award(eligibility_text="x"), award(eligibility_text="x"), NOW) == []
    rows = [{"date": "2027-04-30", "intake": "S2", "precision": "day"}]
    (event,) = diff_scholarship(award(), award(deadlines=rows), NOW)
    assert (event.field, event.event_type, event.old_value, event.new_value) == ("deadlines", "deadline_changed", [], rows)


def test_duration_range_and_fee_credits_are_tracked_as_tuition_or_field_changes():
    old = Programme.model_validate({**PROGRAMME, "duration_months_min": 12, "duration_months_max": 18,
                                    "currency": "NZD", "tuition_raw": 100, "tuition_basis": "per_credits",
                                    "tuition_basis_credits": 120})
    new = Programme.model_validate({**PROGRAMME, "duration_months_min": 12, "duration_months_max": 24,
                                    "currency": "NZD", "tuition_raw": 100, "tuition_basis": "per_credits",
                                    "tuition_basis_credits": 60})
    got = {e.field: e.event_type for e in diff_programme(old, new, NOW)}
    assert got == {"duration_months_max": "field_changed", "tuition_basis_credits": "tuition_changed"}
    assert {"duration_months_min", "duration_months_max", "tuition_basis_credits"} <= set(TRACKED)
