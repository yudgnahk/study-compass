from datetime import UTC, datetime

from adapters import nz_massey_admission_due_dates as due
from adapters import nz_massey_intl_tuition_fees as fees
from adapters import nz_massey_mfin_programme as mfin
from adapters import nz_massey_mmgt_programme as mmgt
from adapters import nz_massey_pg_intl_study_grants as grant
from extract import extract_source
from facts import ExtractionError
from harness import (NEW_EVENTS, NOW, REGISTRY, check_unchanged_and_changed, crawl_once, html_of, make_data_dir, parse, read)
from page import to_page

FEES, DUE = "nz_massey_intl_tuition_fees.html", "nz_massey_admission_due_dates.html"
PROGRAMMES = {mfin: "nz_massey_mfin_programme.html", mmgt: "nz_massey_mmgt_programme.html"}
FIN, MGT = mfin.IDENTITY.id, mmgt.IDENTITY.id


def facts_of(module, fixture, html=None):
    page = to_page(module.SOURCE_ID, REGISTRY[module.SOURCE_ID]["url"], html or html_of(fixture))
    return {pid: {e.evidence.field_path: e for e in evs} for pid, evs in extract_source(module, page, NOW).programmes.items()}


def test_fee_table_keeps_range_and_stated_total_apart():
    rows = facts_of(fees, FEES)
    value = rows[FIN]["tuition_range_min"].fact.value
    assert (value["tuition_range_min"], value["tuition_range_max"], value["tuition_basis"]) == (
        41040, 61560, "full_programme")
    assert "tuition_raw" not in rows[FIN]
    total = rows[MGT]["tuition_raw"]
    assert total.fact.value == {"tuition_raw": 61640, "currency": "NZD", "tuition_basis": "full_programme"}
    assert total.evidence.verification_status == "unverified"  # bare "$"


def test_deadlines_for_new_international_students():
    rows = facts_of(due, DUE)
    for pid in (FIN, MGT):
        assert rows[pid][f"intakes.{pid}-s1.application_deadline"].fact.value["application_deadline"] == "2026-10-31"
        assert rows[pid][f"intakes.{pid}-s2.application_deadline"].fact.value["application_deadline"] == "2027-05-01"


def test_selected_entry_programme_gets_no_standard_deadline():
    html = html_of(DUE).replace("<p>Master of Fine Arts</p>", "<p>Master of Finance</p>")
    page = to_page(due.SOURCE_ID, "https://example.test", html)
    out = extract_source(due, page, NOW)
    assert FIN not in out.programmes and "selected-entry" in out.errors[FIN] and MGT in out.programmes


def test_programme_pages():
    for module, fixture in PROGRAMMES.items():
        facts = parse(module, fixture)
        assert facts["credits"].fact.value == 180
        # "12-18 months" is a range: never stored as its upper bound
        assert facts["duration_months"].fact.field == "duration_range"
        assert facts["duration_months"].fact.value == {"duration_months_min": 12, "duration_months_max": 18}
    assert parse(mfin, PROGRAMMES[mfin])["name"].fact.value == "Master of Finance"
    fee = parse(mmgt, PROGRAMMES[mmgt])["other_fees.student-services-fee-on-campus-120-credits-full-time"]
    assert fee.fact.value["amount"] == 1236


def test_grant_lists_no_programme_of_ours(tmp_path):
    data = make_data_dir(tmp_path, [grant.SOURCE_ID])
    crawl_once(data, {grant.SOURCE_ID: html_of("nz_massey_pg_intl_study_grants.html")})
    (award,) = read(data, "scholarships")
    assert (award["tuition_amount"], award["currency"], award["stipend_amount"]) == (10000, "NZD", None)
    assert award["international_eligible"] is True and award["eligible_nationalities"] is None
    assert award["eligible_programme_ids"] == [] and award["stacking_allowed"] is None
    assert award["award_type"] == "tuition_fixed" and award["verification_status"] == "verified"


def test_sources_merge_into_two_programmes(tmp_path):
    mods = {fees: FEES, due: DUE, **PROGRAMMES}
    data = make_data_dir(tmp_path, [m.SOURCE_ID for m in mods])
    crawl_once(data, {m.SOURCE_ID: html_of(f) for m, f in mods.items()})
    records = {p["id"]: p for p in read(data, "programmes")}
    assert set(records) == {FIN, MGT}
    assert records[FIN]["tuition_range_min"] == 41040 and records[MGT]["tuition_raw"] == 61640
    assert len(records[FIN]["intakes"]) == 2 and records[MGT]["credits"] == 180
    for pid in (FIN, MGT):
        assert (records[pid]["duration_months"], records[pid]["duration_months_min"],
                records[pid]["duration_months_max"]) == (None, 12, 18)


COMPANIONS = {due: DUE, mfin: PROGRAMMES[mfin], mmgt: PROGRAMMES[mmgt]}


def test_fee_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, fees, FEES, "$61,640", "$62,000", "tuition_raw",
                                companions={m: f for m, f in COMPANIONS.items() if m is not due})


def test_deadline_change_is_reported_for_both_programmes(tmp_path):
    mods = {due: DUE, mfin: PROGRAMMES[mfin], mmgt: PROGRAMMES[mmgt]}
    data = make_data_dir(tmp_path, [m.SOURCE_ID for m in mods])
    pages = {m.SOURCE_ID: html_of(f) for m, f in mods.items()}
    crawl_once(data, pages)
    first = read(data, "changes")
    assert f"unchanged  {due.SOURCE_ID}: same content hash, extraction skipped" in crawl_once(data, pages)
    assert read(data, "changes") == first
    pages[due.SOURCE_ID] = pages[due.SOURCE_ID].replace("<p>1 May 2027*</p>", "<p>3 May 2027*</p>")
    crawl_once(data, pages, now=datetime(2026, 12, 4, tzinfo=UTC))
    events = [e for e in read(data, "changes") if e["event_type"] not in NEW_EVENTS]
    assert sorted(e["entity_id"] for e in events) == [FIN, MGT]
    assert {e["new_value"] for e in events} == {"2027-05-03"}


def test_programme_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, mfin, PROGRAMMES[mfin], "12-18 months", "12-24 months", "duration_months_max")


def test_grant_unchanged_and_changed(tmp_path):
    check_unchanged_and_changed(tmp_path, grant, "nz_massey_pg_intl_study_grants.html",
                                "<p>NZ$10,000 towards tuition fees</p>", "<p>NZ$12,000 towards tuition fees</p>",
                                "tuition_amount")
