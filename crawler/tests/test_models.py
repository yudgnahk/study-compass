import pytest
from pydantic import ValidationError

from models import (ChangeEvent, FxSnapshot, Intake, Programme, Scholarship, ScholarshipDeadline, Source,
                    change_event_id, date_precision)

BASE = {
    "id": "nz-x-master-ai-2027", "university": "Mockland University", "country": "NZ",
    "name": "Master of Mock", "degree_level": "master", "subjects": ["AI"], "academic_year": "2027",
}


def prog(**extra):
    return Programme.model_validate({**BASE, **extra})


def test_minimal_programme_defaults_unknown_to_none():
    p = prog()
    assert p.tuition_raw is None and p.verified_at is None and p.tuition_status == "unverified"


def test_degree_level_required_and_enumerated():
    with pytest.raises(ValidationError):
        Programme.model_validate({k: v for k, v in BASE.items() if k != "degree_level"})
    with pytest.raises(ValidationError):
        prog(degree_level="bachelor")


@pytest.mark.parametrize("country,currency", [("AU", "AUD"), ("NZ", "NZD")])
def test_au_and_aud_accepted(country, currency):
    p = prog(country=country, currency=currency, tuition_raw=10, tuition_basis="per_year")
    assert p.currency == currency


@pytest.mark.parametrize("extra", [
    {"country": "Australia"}, {"academic_year": "27"}, {"id": "Bad_ID"},
    {"currency": "XXX", "tuition_raw": 1, "tuition_basis": "per_year"},
    {"currency": "NZD", "tuition_raw": -1, "tuition_basis": "per_year"},
    {"tuition_raw": 5},
    {"currency": "NZD", "tuition_raw": 0, "tuition_basis": "per_year"},
    {"duration_months": 0}, {"subjects": []}, {"unknown_field": 1},
])
def test_invalid_programmes(extra):
    with pytest.raises(ValidationError):
        prog(**extra)


def test_confirmed_zero_tuition_is_allowed():
    p = prog(currency="AUD", tuition_raw=0, tuition_basis="full_programme", tuition_status="verified")
    assert p.tuition_raw == 0


@pytest.mark.parametrize("value,precision", [("2027-03", "month"), ("2027-03-15", "day")])
def test_partial_dates(value, precision):
    assert Intake(id="i", start_date=value).start_date == value
    assert date_precision(value) == precision


@pytest.mark.parametrize("value", ["2027", "2027-13", "2027-02-30", "27-03", "2027-3-1"])
def test_invalid_partial_dates(value):
    with pytest.raises(ValidationError):
        Intake(id="i", start_date=value)


def test_rolling_intake_has_no_deadline():
    assert Intake(id="i", status="rolling").application_deadline is None
    with pytest.raises(ValidationError):
        Intake(id="i", status="rolling", application_deadline="2027-01-01")


def test_bad_timezone_rejected():
    with pytest.raises(ValidationError):
        Intake(id="i", deadline_timezone="Mars/Base")


def test_source_requires_http_url():
    assert Source(id="s", url="https://a.example/x", kind="tuition").status == "pending"
    with pytest.raises(ValidationError):
        Source(id="s", url="ftp://a", kind="tuition")


def test_change_event_id_is_deterministic():
    a = change_event_id("p", "tuition_raw", 1, 2, "s")
    assert a == change_event_id("p", "tuition_raw", 1, 2, "s")
    assert a != change_event_id("p", "tuition_raw", 1, 3, "s")
    ChangeEvent(id=a, entity_id="p", field="tuition_raw", old_value=1, new_value=2,
                detected_at="2026-12-03T00:00:00Z", verification_status="verified", event_type="tuition_changed")


def test_fx_snapshot_rejects_nonpositive_and_bad_currency():
    ok = {"as_of": "2026-12-03", "status": "reference, not live", "target_currency": "VND", "rates": {"EUR": 1}}
    assert FxSnapshot.model_validate(ok).rates == {"EUR": 1}
    with pytest.raises(ValidationError):
        FxSnapshot.model_validate({**ok, "rates": {"EUR": 0}})
    with pytest.raises(ValidationError):
        FxSnapshot.model_validate({**ok, "rates": {"ZZZ": 1}})


def test_confirmed_zero_needs_no_currency_or_basis():
    assert prog(tuition_raw=0, tuition_status="verified").tuition_raw == 0


def test_range_needs_both_bounds_ordered_and_no_tuition_raw():
    ok = prog(currency="NZD", tuition_basis="per_year", tuition_range_min=9084, tuition_range_max=10940)
    assert ok.tuition_raw is None
    for extra in ({"tuition_range_min": 1}, {"tuition_range_min": 5, "tuition_range_max": 2},
                  {"tuition_range_min": 1, "tuition_range_max": 2, "tuition_raw": 1}):
        with pytest.raises(ValidationError):
            prog(currency="NZD", tuition_basis="per_year", **extra)


def test_other_fees_are_validated_and_unknown_basis_is_allowed():
    p = prog(currency="EUR", tuition_raw=100, tuition_basis="unknown",
             other_fees=[{"label": "Student levy", "amount": 104, "currency": "EUR"}])
    assert p.other_fees[0].amount == 104
    with pytest.raises(ValidationError):
        prog(other_fees=[{"label": "x", "amount": -1, "currency": "EUR"}])


def test_duration_is_a_single_value_or_a_range_never_both():
    assert prog(duration_months_min=12, duration_months_max=18).duration_months is None
    assert prog(duration_months=18).duration_months_min is None
    for bad in ({"duration_months_min": 12}, {"duration_months_min": 18, "duration_months_max": 12},
                {"duration_months_min": 12, "duration_months_max": 12},
                {"duration_months": 18, "duration_months_min": 12, "duration_months_max": 18}):
        with pytest.raises(ValidationError):
            prog(**bad)


def test_per_credits_basis_needs_its_credit_count_and_nothing_else_has_one():
    ok = prog(currency="NZD", tuition_raw=31327.2, tuition_basis="per_credits", tuition_basis_credits=120)
    assert ok.tuition_basis_credits == 120
    for bad in ({"tuition_basis": "per_credits"}, {"tuition_basis": "per_year", "tuition_basis_credits": 120},
                {"tuition_basis": "per_credits", "tuition_basis_credits": 0}):
        with pytest.raises(ValidationError):
            prog(currency="NZD", tuition_raw=1, **bad)


def test_scholarship_cap_levels_and_deadlines():
    s = Scholarship.model_validate({"id": "s", "name": "S", "amount_is_cap": True, "amount_levels": ["master"],
                                    "deadlines": [{"date": "2026-10-24", "intake": "S1 2027", "precision": "day"},
                                                  {"date": "2027-04", "precision": "month"}]})
    assert s.amount_is_cap and s.amount_levels == ["master"] and s.deadlines[1].intake is None
    assert Scholarship.model_validate({"id": "s", "name": "S"}).amount_is_cap is False
    for bad in ({"amount_levels": ["bachelor"]}, {"deadline": "2027-01"},
                {"deadlines": [{"date": "2027-04", "precision": "day"}]}):
        with pytest.raises(ValidationError):
            Scholarship.model_validate({"id": "s", "name": "S", **bad})
    assert ScholarshipDeadline(date="2027-04-30", precision="day").intake is None
