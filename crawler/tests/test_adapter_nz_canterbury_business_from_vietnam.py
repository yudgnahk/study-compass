from adapters import nz_canterbury_business_from_vietnam as m
from harness import parse, read

FIXTURE = "nz_canterbury_business_from_vietnam.html"


def test_parse_records_page_wording_and_leaves_stacking_null():
    facts = parse(m, FIXTURE)
    stacking = facts["scholarship.stacking_rules"].fact.value
    assert "concurrently" in stacking["stacking_rules"] and "stacking_allowed" not in stacking
    assert "GPA" in facts["scholarship.eligibility_text"].fact.value["eligibility_text"]
    assert not any(k.endswith(("tuition_amount", "stipend_amount")) for k in facts)  # page gives no award type


def test_unchanged_then_changed_updates_record_without_event(tmp_path):
    # eligibility_text and stacking_rules are not in diff.SCHOLARSHIP_TRACKED, so an edit emits no event.
    from datetime import UTC, datetime

    from harness import crawl_once, html_of, make_data_dir

    data = make_data_dir(tmp_path, [m.SOURCE_ID])
    html = html_of(FIXTURE)
    crawl_once(data, {m.SOURCE_ID: html})
    first = read(data, "changes")
    report = crawl_once(data, {m.SOURCE_ID: html})
    assert f"unchanged  {m.SOURCE_ID}: same content hash, extraction skipped" in report
    assert read(data, "changes") == first

    edited = html.replace("GPA of 7.0/10 or above", "GPA of 7.5/10 or above")
    assert edited != html
    crawl_once(data, {m.SOURCE_ID: edited}, now=datetime(2026, 12, 4, tzinfo=UTC))
    (record,) = read(data, "scholarships")
    assert "7.5/10" in record["eligibility_text"] and record["stacking_allowed"] is None
