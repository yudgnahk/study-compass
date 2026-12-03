"""Manaaki New Zealand Scholarships: five official pages feed one government scholarship record."""

from adapters import (nz_manaaki_eligibility_criteria, nz_manaaki_eligible_countries, nz_manaaki_scholar_benefits,
                      nz_manaaki_selection, nz_manaaki_tertiary_dates)
from harness import check_unchanged_and_changed, crawl_once, html_of, make_data_dir, parse, read

COUNTRIES, CRITERIA, BENEFITS, SELECTION, DATES = (
    nz_manaaki_eligible_countries, nz_manaaki_eligibility_criteria, nz_manaaki_scholar_benefits,
    nz_manaaki_selection, nz_manaaki_tertiary_dates)
FIXTURES = {COUNTRIES: "nz_manaaki_eligible_countries.html", CRITERIA: "nz_manaaki_eligibility_criteria.html",
            BENEFITS: "nz_manaaki_scholar_benefits.html", SELECTION: "nz_manaaki_selection.html",
            DATES: "nz_manaaki_tertiary_dates.html"}


def test_vietnam_is_on_the_eligible_list():
    fact = parse(COUNTRIES, FIXTURES[COUNTRIES])["scholarship.international_eligible"].fact.value
    assert "VN" in fact["eligible_nationalities"] and fact["international_eligible"] is True


def test_full_tuition_is_a_percentage_and_the_allowance_has_no_amount():
    fact = parse(BENEFITS, FIXTURES[BENEFITS])["scholarship.tuition_percent"].fact.value
    assert fact["tuition_percent"] == 100 and fact["award_type"] == "mixed"
    assert "stipend_amount" not in fact


def test_competitive_work_experience_and_deadline():
    assert parse(SELECTION, FIXTURES[SELECTION])["scholarship.competitive"].fact.value == {"competitive": True}
    text = parse(CRITERIA, FIXTURES[CRITERIA])["scholarship.eligibility_text"].fact.value["eligibility_text"]
    assert "one year of full-time" in text
    (row,) = parse(DATES, FIXTURES[DATES])["scholarship.deadlines.2027-03-31"].fact.value["deadlines"]
    assert row["date"] == "2027-03-31"


def test_pages_merge_into_one_government_scholarship(tmp_path):
    data = make_data_dir(tmp_path, [m.SOURCE_ID for m in FIXTURES])
    crawl_once(data, {m.SOURCE_ID: html_of(f) for m, f in FIXTURES.items()})
    (award,) = read(data, "scholarships")
    assert award["id"] == "nz-manaaki-scholarship" and award["competitive"] is True
    assert award["tuition_percent"] == 100 and award["stipend_amount"] is None
    assert award["scope_university"] is None and "VN" in award["eligible_nationalities"]


def test_unchanged_and_changed(tmp_path):
    companions = {m: f for m, f in FIXTURES.items() if m is not DATES}
    check_unchanged_and_changed(tmp_path, DATES, FIXTURES[DATES], "31 March 2027", "30 April 2027", "deadlines",
                                companions=companions)
