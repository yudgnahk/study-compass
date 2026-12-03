"""Scholarship adapters (no programme identity): parse, merge into scholarships.json, change detection."""

from datetime import UTC, datetime

import pytest

from adapters import au_adelaide_research_scholarships as adelaide
from adapters import au_sydney_rtp_international as sydney
from adapters import nz_auckland_doctoral_scholarship_intl as auckland
from adapters import nz_auckland_phd, nz_canterbury_phd_fees
from adapters import nz_canterbury_doctoral_scholarships as canterbury
from harness import crawl_once, html_of, make_data_dir, parse, read

CASES = {
    sydney: "au_sydney_rtp_international.html",
    adelaide: "au_adelaide_research_scholarships.html",
    auckland: "nz_auckland_doctoral_scholarship_intl.html",
    canterbury: "nz_canterbury_doctoral_scholarships.html",
}


# Scholarships that name a programme need that programme's record to exist.
COMPANIONS = {auckland: (nz_auckland_phd, "nz_auckland_phd.html"),
              canterbury: (nz_canterbury_phd_fees, "nz_canterbury_phd_fees.html")}


def setup(tmp_path, module):
    companion = COMPANIONS.get(module)
    ids = [module.SOURCE_ID, *([companion[0].SOURCE_ID] if companion else [])]
    pages = {module.SOURCE_ID: html_of(CASES[module]),
             **({companion[0].SOURCE_ID: html_of(companion[1])} if companion else {})}
    return make_data_dir(tmp_path, ids), pages


def award_of(tmp_path, module):
    data, pages = setup(tmp_path, module)
    crawl_once(data, pages)
    (award,) = read(data, "scholarships")
    return data, award


def test_sydney_separates_stipend_from_tuition():
    facts = parse(sydney, CASES[sydney])
    assert facts["scholarship.stipend_amount"].fact.value == {"stipend_amount": 44293, "stipend_period": "year", "currency": "AUD"}
    assert facts["scholarship.stipend_amount"].evidence.verification_status == "unverified"  # bare "$"
    assert facts["scholarship.tuition_percent"].fact.value["tuition_percent"] == 100


def test_sydney_record(tmp_path):
    _, award = award_of(tmp_path, sydney)
    assert (award["award_type"], award["stipend_amount"], award["tuition_percent"]) == ("mixed", 44293, 100)
    assert award["tuition_amount"] is None and award["currency"] == "AUD"
    assert award["international_eligible"] is True and award["eligible_nationalities"] is None
    assert award["stacking_allowed"] is None and award["eligible_programme_ids"] == []
    assert award["verification_status"] == "unverified"
    assert {e["field_path"] for e in award["evidence"]} >= {"scholarship.stipend_amount",
                                                            "scholarship.tuition_percent"}


def test_adelaide_record_keeps_eligibility_conditional(tmp_path):
    _, award = award_of(tmp_path, adelaide)
    assert (award["award_type"], award["tuition_percent"], award["stipend_amount"]) == ("mixed", 100, None)
    assert award["international_eligible"] is None
    assert "Australian or New Zealand qualification" in award["eligibility_text"]
    assert award["verification_status"] == "verified"


def test_auckland_record(tmp_path):
    _, award = award_of(tmp_path, auckland)
    assert (award["award_type"], award["stipend_amount"], award["currency"]) == ("mixed", 35468, "NZD")
    assert award["tuition_percent"] is None  # the page says tuition is paid, not how much
    assert award["award_period"] == "Up to 42 months of full-time study"
    assert award["amount_is_cap"] is True  # "stipend of up to"
    assert award["stipend_period"] == "year"  # "pa"


def test_canterbury_record_has_no_invented_nationality(tmp_path):
    _, award = award_of(tmp_path, canterbury)
    assert (award["stipend_amount"], award["currency"], award["award_type"]) == (32650, "NZD", "mixed")
    assert award["international_eligible"] is None and award["eligible_nationalities"] is None
    assert award["stipend_period"] is None  # "per 120 points" is not a stated year
    assert award["deadlines"] == []


@pytest.mark.parametrize("module,old,new,field", [
    (sydney, "$44,293 p.a.", "$45,000 p.a.", "stipend_amount"),
    (adelaide, "a 100% tuition fee waiver", "a 50% tuition fee waiver", "tuition_percent"),
    (auckland, "$35,468", "$36,000", "stipend_amount"),
    (canterbury, "$32,650 per 120 points + tuition", "$33,000 per 120 points + tuition", "stipend_amount"),
])
def test_unchanged_then_changed(tmp_path, module, old, new, field):
    data, pages = setup(tmp_path, module)
    crawl_once(data, pages)
    first = read(data, "changes")
    assert {"new_scholarship"} <= {e["event_type"] for e in first}
    report = crawl_once(data, pages)
    assert read(data, "changes") == first
    assert f"unchanged  {module.SOURCE_ID}: same content hash, extraction skipped" in report
    assert old in pages[module.SOURCE_ID]
    pages[module.SOURCE_ID] = pages[module.SOURCE_ID].replace(old, new)
    crawl_once(data, pages, now=datetime(2026, 12, 4, tzinfo=UTC))
    events = [e for e in read(data, "changes") if not e["event_type"].startswith("new_")]
    assert [(e["field"], e["event_type"]) for e in events] == [(field, "award_changed")]
