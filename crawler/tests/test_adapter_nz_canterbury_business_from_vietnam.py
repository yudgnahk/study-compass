from datetime import UTC, datetime

from adapters import nz_canterbury_business_from_vietnam as m
from extract import extract_source
from harness import NOW, crawl_once, html_of, make_data_dir, page_of, read

FIXTURE = "nz_canterbury_business_from_vietnam.html"
DEANS, SEA = m.DEANS.id, m.SEA.id


def facts():
    out = extract_source(m, page_of(m, FIXTURE), NOW)
    return {sid: {e.evidence.field_path: e for e in rows} for sid, rows in out.scholarships.items()}, out


def test_one_page_yields_the_deans_award_and_the_sea_scholarship():
    by_id, out = facts()
    assert set(by_id) == {DEANS, SEA} and not out.errors and not out.programmes
    text = by_id[DEANS]["scholarship.eligibility_text"].fact.value["eligibility_text"]
    assert "GPA of 7.0/10" in text and "concurrently" in text
    assert not any("stacking" in k or k.endswith("tuition_amount") for k in by_id[DEANS])  # the regulations own those
    amount = by_id[SEA]["scholarship.tuition_amount"]
    assert amount.fact.value == {"tuition_amount": 20000, "currency": "NZD"}
    assert amount.evidence.verification_status == "verified"  # "NZ$" prints the currency


def test_sea_row_failing_keeps_the_deans_row():
    html = html_of(FIXTURE).replace("UC Southeast Asia High Achievers Scholarship (valued NZ$20,000)", "another award")
    page = m_page(html)
    out = extract_source(m, page, NOW)
    assert set(out.scholarships) == {DEANS} and SEA in out.errors


def m_page(html):
    from page import to_page

    return to_page(m.SOURCE_ID, "https://example.test", html)


def test_unchanged_then_changed_updates_both_records(tmp_path):
    data = make_data_dir(tmp_path, [m.SOURCE_ID])
    html = html_of(FIXTURE)
    crawl_once(data, {m.SOURCE_ID: html})
    assert {s["id"] for s in read(data, "scholarships")} == {DEANS, SEA}
    first = read(data, "changes")
    report = crawl_once(data, {m.SOURCE_ID: html})
    assert f"unchanged  {m.SOURCE_ID}: same content hash, extraction skipped" in report
    assert read(data, "changes") == first

    edited = html.replace("GPA of 7.0/10 or above", "GPA of 7.5/10 or above").replace("NZ$20,000", "NZ$22,000")
    crawl_once(data, {m.SOURCE_ID: edited}, now=datetime(2026, 12, 4, tzinfo=UTC))
    records = {s["id"]: s for s in read(data, "scholarships")}
    assert "7.5/10" in records[DEANS]["eligibility_text"] and records[DEANS]["stacking_allowed"] is None
    assert records[SEA]["tuition_amount"] == 22000
    events = [e for e in read(data, "changes") if e["event_type"] not in {"new_programme", "new_scholarship"}]
    assert {(e["entity_id"], e["field"]) for e in events} == {(DEANS, "eligibility_text"), (SEA, "tuition_amount")}
