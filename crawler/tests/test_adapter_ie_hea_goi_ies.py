from datetime import UTC, datetime

from adapters import ie_hea_goi_ies as m
from harness import crawl_once, html_of, make_data_dir, parse, read

FIXTURE = "ie_hea_goi_ies.html"


def test_parse_has_eligibility_only():
    facts = parse(m, FIXTURE)
    assert set(facts) == {"scholarship.international_eligible", "scholarship.eligibility_text"}


def test_record_has_no_amount_and_no_programme_links(tmp_path):
    data = make_data_dir(tmp_path, [m.SOURCE_ID])
    crawl_once(data, {m.SOURCE_ID: html_of(FIXTURE)})
    (award,) = read(data, "scholarships")
    assert award["international_eligible"] is True and award["eligible_nationalities"] is None
    assert award["stipend_amount"] is None and award["tuition_amount"] is None and award["deadlines"] == []
    assert award["eligible_programme_ids"] == [] and award["stacking_allowed"] is None


def test_unchanged_skips_and_edit_without_new_facts_raises_no_event(tmp_path):
    data = make_data_dir(tmp_path, [m.SOURCE_ID])
    page = html_of(FIXTURE)
    crawl_once(data, {m.SOURCE_ID: page})
    first = read(data, "changes")
    report = crawl_once(data, {m.SOURCE_ID: page})
    assert f"unchanged  {m.SOURCE_ID}: same content hash, extraction skipped" in report
    # The adapter reads no figure from this page, so a wording change re-extracts but changes no value.
    edited = page.replace("2027 Call updates", "2027 Call news")
    report = crawl_once(data, {m.SOURCE_ID: edited}, now=datetime(2026, 12, 4, tzinfo=UTC))
    assert f"extracted  {m.SOURCE_ID}" in "\n".join(report)
    assert read(data, "changes") == first
