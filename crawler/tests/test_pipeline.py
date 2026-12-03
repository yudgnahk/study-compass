"""Failure handling, rejection, staleness, removal and idempotence of the whole crawl."""

from datetime import UTC, datetime, timedelta

import pytest

from adapters import nz_auckland_phd as m
from fetch import FetchResult, FetchStatus
from harness import NOW, FakeFetcher, crawl_once, failed, html_of, make_data_dir, read
from main import STALE_AFTER_DAYS, run
from models import ChangeEvent, change_event_id

SID = m.SOURCE_ID
FIXTURE = "nz_auckland_phd.html"


@pytest.fixture
def seeded(tmp_path):
    data = make_data_dir(tmp_path, [SID])
    crawl_once(data, {SID: html_of(FIXTURE)})
    return data


def source_row(data):
    return read(data, "sources")[0]


def test_first_crawl_writes_verified_programme(seeded):
    (record,) = read(seeded, "programmes")
    assert (record["tuition_raw"], record["tuition_status"]) == (9378, "verified")
    assert record["verified_at"] == "2026-12-03T00:00:00Z"
    assert source_row(seeded)["status"] == "ok" and source_row(seeded)["content_hash"]


def test_fetch_failure_preserves_data(seeded):
    before = read(seeded, "programmes")
    crawl_once(seeded, {SID: failed(SID, "timeout")}, now=NOW + timedelta(days=1))
    assert read(seeded, "programmes") == before
    row = source_row(seeded)
    assert (row["status"], row["error"]) == ("failed", "timeout")
    assert row["content_hash"]  # last good hash kept


def test_source_turns_stale_after_n_days_and_keeps_values(seeded):
    later = NOW + timedelta(days=STALE_AFTER_DAYS + 1)
    crawl_once(seeded, {SID: failed(SID)}, now=later)
    assert source_row(seeded)["status"] == "stale"
    (record,) = read(seeded, "programmes")
    assert (record["tuition_status"], record["tuition_raw"]) == ("stale", 9378)
    assert record["verified_at"] == "2026-12-03T00:00:00Z"


def test_recovery_after_failure_restores_status(seeded):
    crawl_once(seeded, {SID: failed(SID)}, now=NOW + timedelta(days=STALE_AFTER_DAYS + 1))
    crawl_once(seeded, {SID: html_of(FIXTURE)}, now=NOW + timedelta(days=10))
    (record,) = read(seeded, "programmes")
    assert record["tuition_status"] == "verified"
    assert source_row(seeded)["status"] == "ok"


@pytest.mark.parametrize("edit", [
    lambda h: h.replace("9,378.00", "93,780.00"),                   # implausible 10x jump
    lambda h: h.replace("The 2027 PhD", "The 2028 PhD"),             # anchor year no longer matches the table
    lambda h: h.replace("Doctor of Philosophy (PhD)", "Doctor of Fine Arts"),
])
def test_invalid_update_is_rejected_and_data_kept(seeded, edit):
    before = read(seeded, "programmes")
    old_hash = source_row(seeded)["content_hash"]
    crawl_once(seeded, {SID: edit(html_of(FIXTURE))}, now=NOW + timedelta(days=1))
    assert read(seeded, "programmes") == before
    row = source_row(seeded)
    assert row["status"] == "failed" and row["content_hash"] == old_hash
    assert len(read(seeded, "changes")) == 1


def test_academic_year_mismatch_is_rejected(seeded):
    html = html_of(FIXTURE).replace("2027", "2028")
    before = read(seeded, "programmes")
    crawl_once(seeded, {SID: html}, now=NOW + timedelta(days=1))
    assert read(seeded, "programmes") == before
    assert "year" in source_row(seeded)["error"] or "anchor" in source_row(seeded)["error"]


def test_repeated_runs_create_no_duplicate_events(seeded):
    for day in range(1, 4):
        crawl_once(seeded, {SID: html_of(FIXTURE)}, now=NOW + timedelta(days=day))
    changes = read(seeded, "changes")
    assert len(changes) == 1 and len({c["id"] for c in changes}) == 1


def test_formatting_only_change_makes_no_event(seeded):
    html = html_of(FIXTURE).replace("<td>NZ$9,378.00*</td>", "<td>  NZ$9,378.00*  </td>\n\n")
    crawl_once(seeded, {SID: html}, now=NOW + timedelta(days=1))
    assert len(read(seeded, "changes")) == 1


def test_http_404_is_removal_not_failure(seeded):
    gone = FetchResult(SID, FetchStatus.removed, 404, error="HTTP 404")
    crawl_once(seeded, {SID: gone}, now=NOW + timedelta(days=1))
    crawl_once(seeded, {SID: gone}, now=NOW + timedelta(days=2))
    assert source_row(seeded)["status"] == "removed"
    (record,) = read(seeded, "programmes")
    assert (record["tuition_status"], record["tuition_raw"]) == ("needs_review", 9378)
    assert [c["event_type"] for c in read(seeded, "changes")].count("removed") == 1


def test_discontinued_page_is_removal(seeded):
    html = html_of(FIXTURE).replace("<h2>International fees 2027</h2>",
                                    "<h1>This programme has been discontinued</h1><h2>International fees 2027</h2>")
    crawl_once(seeded, {SID: html}, now=NOW + timedelta(days=1))
    assert source_row(seeded)["status"] == "removed"


def test_dry_run_writes_nothing(tmp_path):
    data = make_data_dir(tmp_path, [SID])
    snapshot = {n: (data / f"{n}.json").read_text() for n in ("programmes", "sources", "changes")}
    code, report = run(data, only=[SID], dry_run=True, now=NOW,
                       fetcher=lambda sources: {SID: FetchResult(SID, FetchStatus.ok, 200, html_of(FIXTURE))})
    assert code == 0 and any("extracted" in line for line in report)
    assert {n: (data / f"{n}.json").read_text() for n in snapshot} == snapshot


def test_unknown_only_is_an_error(tmp_path):
    data = make_data_dir(tmp_path, [SID])
    assert run(data, only=["src-nope"], fetcher=lambda s: {})[0] == 2


def test_output_is_deterministic_json(seeded):
    text = (seeded / "programmes.json").read_text()
    assert text.endswith("]\n") and '\n  {\n    "academic_year"' in text
    assert "9378.0" not in text


def test_changes_feed_is_bounded_and_ids_are_deterministic(seeded):
    from diff import MAX_EVENTS, make_event, merge_events
    from models import ChangeEventType, VerificationStatus

    events = [make_event("p", "tuition_raw", i, i + 1, "src-x", VerificationStatus.verified,
                         ChangeEventType.tuition_changed, NOW + timedelta(minutes=i)) for i in range(MAX_EVENTS + 20)]
    feed = merge_events([], events)
    assert len(feed) == MAX_EVENTS and feed[0].old_value == MAX_EVENTS + 19
    again = make_event("p", "tuition_raw", 1, 2, "src-x", VerificationStatus.verified,
                       ChangeEventType.tuition_changed, NOW + timedelta(days=9))
    assert again.id == change_event_id("p", "tuition_raw", 1, 2, "src-x")
    assert merge_events(feed, [feed[0]]) == feed


def test_scholarship_naming_a_missing_programme_is_rejected_and_data_kept(tmp_path):
    from adapters import nz_canterbury_doctoral_scholarships as award

    sid = award.SOURCE_ID
    data = make_data_dir(tmp_path, [sid])
    pages = {sid: html_of("nz_canterbury_doctoral_scholarships.html")}
    code, report = run(data, fetcher=FakeFetcher(pages), now=NOW)
    assert code == 0 and any(line.startswith("rejected") for line in report)
    assert read(data, "scholarships") == [] and read(data, "sources")[0]["status"] == "failed"


def test_scholarship_failure_preserves_record_and_goes_stale(tmp_path):
    from adapters import au_sydney_rtp_international as award

    sid = award.SOURCE_ID
    data = make_data_dir(tmp_path, [sid])
    crawl_once(data, {sid: html_of("au_sydney_rtp_international.html")})
    before = read(data, "scholarships")
    crawl_once(data, {sid: failed(sid)}, now=NOW + timedelta(days=STALE_AFTER_DAYS + 1))
    (after,) = read(data, "scholarships")
    assert {**after, "verification_status": before[0]["verification_status"]} == before[0]
    assert after["verification_status"] == "stale"
