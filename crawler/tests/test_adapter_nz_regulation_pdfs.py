"""Scholarship regulations published as PDFs; fixtures are the extracted text (see page.text_to_page)."""

from datetime import UTC, datetime

import pytest

from adapters import nz_canterbury_business_deans_award_regs as deans
from adapters import nz_canterbury_business_from_vietnam as vietnam
from adapters import nz_canterbury_sea_high_achievers_regs as sea
from adapters import nz_waikato_vcies_sea_regulations as vcies
from adapters import nz_waikato_vcies_sea_scholarship as vcies_page
from harness import FakeFetcher, crawl_once, html_of, make_data_dir, parse, read

DEANS, SEA, VCIES = "nz_canterbury_business_deans_award_regs.txt", "nz_canterbury_sea_high_achievers_regs.txt", \
    "nz_waikato_vcies_sea_regulations.txt"


def values(facts):
    merged = {}
    for item in facts.values():
        merged.update({k: v for k, v in item.fact.value.items() if k != "deadlines"})
    return merged


def test_deans_award_regulations():
    got = values(parse(deans, DEANS))
    assert got["international_eligible"] is True and got["award_period"].startswith("1-3 years")
    assert "selection committee specifies otherwise" in got["stacking_rules"] and "stacking_allowed" not in got
    assert "tuition_amount" not in got  # the value is set per offer; no figure to invent


def test_sea_regulations_give_the_postgraduate_value_nationalities_and_closing_dates():
    facts = parse(sea, SEA)
    got = values(facts)
    assert (got["tuition_amount"], got["currency"], got["amount_levels"]) == (20000, "NZD", ["master"])
    assert "amount_is_cap" not in got  # "a value of", not "up to"
    assert got["eligible_nationalities"] == ["ID", "KH", "MM", "MY", "PH", "SG", "TH", "VN"]
    assert facts["scholarship.tuition_amount"].evidence.verification_status == "unverified"  # bare "$"
    rows = [facts[k].fact.value["deadlines"][0] for k in sorted(facts) if k.startswith("scholarship.deadlines.")]
    assert rows == [{"date": "2026-10-24", "intake": "Semester 1 2027", "precision": "day"},
                    {"date": "2027-04-30", "intake": "Semester 2 2027", "precision": "day"}]


def test_vcies_regulations_state_the_postgraduate_cap_for_masters_only():
    got = values(parse(vcies, VCIES))
    assert (got["tuition_amount"], got["amount_is_cap"], got["amount_levels"]) == (10000, True, ["master"])
    assert "VN" in got["eligible_nationalities"] and got["stacking_allowed"] is False
    assert "120 points" in got["renewal_conditions"]


def test_pdf_sources_merge_with_their_web_pages_without_overwriting_each_other(tmp_path):
    mods = {vcies: VCIES, vcies_page: "nz_waikato_vcies_sea_scholarship.html", vietnam: "nz_canterbury_business_from_vietnam.html",
            sea: SEA, deans: DEANS}
    data = make_data_dir(tmp_path, [m.SOURCE_ID for m in mods])
    crawl_once(data, {m.SOURCE_ID: html_of(f) for m, f in mods.items()})
    by_id = {s["id"]: s for s in read(data, "scholarships")}
    assert set(by_id) == {"nz-waikato-vcies-sea", "nz-canterbury-sea-high-achievers", "nz-canterbury-business-deans-award"}

    waikato = by_id["nz-waikato-vcies-sea"]
    assert (waikato["tuition_amount"], waikato["amount_is_cap"], waikato["amount_levels"]) == (10000, True, ["master"])
    assert "Up to NZD$15,000" in waikato["eligibility_text"]  # the web page's all-levels headline, text only
    assert waikato["award_type"] == "tuition_fixed"

    uc_sea = by_id["nz-canterbury-sea-high-achievers"]
    assert (uc_sea["tuition_amount"], uc_sea["amount_levels"], len(uc_sea["deadlines"])) == (20000, ["master"], 2)
    assert {"src-nz-canterbury-business-from-vietnam", "src-nz-canterbury-sea-high-achievers-regs"} == set(uc_sea["source_ids"])

    dean = by_id["nz-canterbury-business-deans-award"]
    assert "GPA of 7.0/10" in dean["eligibility_text"] and "co-tenable" in dean["stacking_rules"]
    assert dean["international_eligible"] is True and dean["stacking_allowed"] is None


@pytest.mark.parametrize("module,fixture,old,new,field", [
    (deans, DEANS, "tenable for 1- 3 years", "tenable for 1- 2 years", "award_period"),
    (sea, SEA, "$20,000 for postgraduate", "$22,000 for postgraduate", "tuition_amount"),
    (vcies, VCIES, "up to $10,000.", "up to $9,000.", "tuition_amount"),
])
def test_pdf_text_unchanged_then_changed(tmp_path, module, fixture, old, new, field):
    data = make_data_dir(tmp_path, [module.SOURCE_ID])
    pages = {module.SOURCE_ID: html_of(fixture)}
    crawl_once(data, pages)
    first = read(data, "changes")
    report = crawl_once(data, pages)
    assert f"unchanged  {module.SOURCE_ID}: same content hash, extraction skipped" in report
    assert read(data, "changes") == first
    assert old in pages[module.SOURCE_ID]
    pages[module.SOURCE_ID] = pages[module.SOURCE_ID].replace(old, new)
    crawl_once(data, pages, now=datetime(2026, 12, 4, tzinfo=UTC))
    events = [e for e in read(data, "changes") if not e["event_type"].startswith("new_")]
    assert [e["field"] for e in events] == [field]


def test_a_closing_date_change_is_a_deadline_event(tmp_path):
    data = make_data_dir(tmp_path, [sea.SOURCE_ID])
    pages = {sea.SOURCE_ID: html_of(SEA)}
    crawl_once(data, pages)
    pages[sea.SOURCE_ID] = pages[sea.SOURCE_ID].replace("30 April 2027", "7 May 2027")
    crawl_once(data, pages, now=datetime(2026, 12, 4, tzinfo=UTC))
    (event,) = [e for e in read(data, "changes") if not e["event_type"].startswith("new_")]
    assert (event["field"], event["event_type"]) == ("deadlines", "deadline_changed")
    assert event["new_value"][1]["date"] == "2027-05-07"


def test_fake_fetcher_serves_pdf_urls_as_extracted_text(tmp_path):
    data = make_data_dir(tmp_path, [deans.SOURCE_ID])
    source = read(data, "sources")[0]
    assert source["url"].endswith(".pdf")
    fetched = FakeFetcher({deans.SOURCE_ID: html_of(DEANS)})([__import__("models").Source(**source)])
    assert fetched[deans.SOURCE_ID].pdf_text and fetched[deans.SOURCE_ID].html is None
