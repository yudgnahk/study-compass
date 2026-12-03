"""A shared fee table feeds several programmes through one fetch and one content hash."""

import json
from functools import partial
from types import SimpleNamespace

import pytest

from adapters import load_adapters
from builders import name_fact, tuition_fact
from extract import extract_source
from facts import ExtractionError, Identity, ProgrammeEntry
from fetch import FetchResult
from harness import FIXTURES, NOW, FakeFetcher, html_of, read
from main import run
from page import to_page

SID = "src-nz-example-fees"
URL = "https://example.ac.nz/fees"
ROWS = {"nz-example-master-ds-2027": "Master of Data Science", "nz-example-master-fin-2027": "Master of Finance",
        "nz-example-master-eng-2027": "Master of Engineering"}
HTML = html_of("multi_fee_table.html")


def row_facts(label, page):
    i = page.index(rf"^{label}$")
    return [name_fact(page, i, label, None),
            tuition_fact(page, i + 1, basis="per_year", year="2027", first=i, last=i + 1)]


def entry(pid, label):
    identity = Identity(pid, "Example University", "NZ", "master", ("Data Science",), "2027")
    return ProgrammeEntry(identity, ("name", "tuition"), partial(row_facts, label))


ADAPTER = SimpleNamespace(SOURCE_ID=SID, PROGRAMMES=[entry(p, label) for p, label in ROWS.items()])


@pytest.fixture
def data(tmp_path):
    d = tmp_path / "data"
    d.mkdir()
    row = {"id": SID, "url": URL, "kind": "programme", "related_ids": list(ROWS), "status": "pending"}
    (d / "sources.json").write_text(json.dumps([row]))
    for name in ("programmes", "scholarships", "changes"):
        (d / f"{name}.json").write_text("[]")
    (d / "fx.json").write_bytes((FIXTURES.parents[3] / "data" / "fx.json").read_bytes())
    return d


def crawl(d, html, day=0):
    fetcher = FakeFetcher({SID: html})
    code, report = run(d, fetcher=fetcher, now=NOW.replace(day=3 + day), adapters={SID: ADAPTER})
    assert code == 0, report
    assert fetcher.calls == [[SID]]  # one fetch for all rows
    return "\n".join(report)


def tuitions(d):
    return {p["id"]: p["tuition_raw"] for p in read(d, "programmes")}


def tuitions_of(rows):
    return {k: v["tuition_raw"] for k, v in rows.items()}


def test_parse_yields_facts_per_programme():
    page = to_page(SID, URL, HTML)
    out = extract_source(ADAPTER, page, NOW)
    assert out.errors == {} and set(out.programmes) == set(ROWS)
    fees = {pid: next(e for e in ev if e.fact.field == "tuition").fact.value["tuition_raw"]
            for pid, ev in out.programmes.items()}
    assert fees == {"nz-example-master-ds-2027": 41000, "nz-example-master-fin-2027": 38500,
                    "nz-example-master-eng-2027": 44250}


def test_first_crawl_unchanged_then_one_fee_changed(data):
    crawl(data, HTML)
    assert tuitions(data)["nz-example-master-fin-2027"] == 38500
    first = read(data, "changes")
    assert len(first) == 3 and {e["event_type"] for e in first} == {"new_programme"}

    assert "same content hash, extraction skipped" in crawl(data, HTML, 1)
    assert read(data, "changes") == first

    crawl(data, HTML.replace("38,500", "40,000"), 2)
    (event,) = [e for e in read(data, "changes") if e["event_type"] != "new_programme"]
    assert (event["entity_id"], event["field"], event["old_value"], event["new_value"]) == (
        "nz-example-master-fin-2027", "tuition_raw", 38500, 40000)
    assert tuitions(data)["nz-example-master-ds-2027"] == 41000


def test_missing_row_is_reported_and_others_stay_intact(data):
    crawl(data, HTML)
    before = {p["id"]: p for p in read(data, "programmes")}
    gone = HTML.replace("<tr><td>Master of Finance</td><td>NZ$38,500</td></tr>", "")
    report = crawl(data, gone, 1)
    assert "rejected   nz-example-master-fin-2027" in report
    after = {p["id"]: p for p in read(data, "programmes")}
    assert after["nz-example-master-fin-2027"] == before["nz-example-master-fin-2027"]  # kept, not nulled
    assert {k: v["tuition_raw"] for k, v in after.items()} == tuitions_of(before)
    assert [e for e in read(data, "changes") if e["event_type"] != "new_programme"] == []
    assert read(data, "sources")[0]["status"] == "failed"  # retried until the row is back


def test_missing_row_does_not_block_other_rows_updating(data):
    crawl(data, HTML)
    edited = HTML.replace("<tr><td>Master of Finance</td><td>NZ$38,500</td></tr>", "").replace("41,000", "42,000")
    crawl(data, edited, 1)
    assert tuitions(data) == {"nz-example-master-ds-2027": 42000, "nz-example-master-fin-2027": 38500,
                              "nz-example-master-eng-2027": 44250}


def test_all_rows_failing_rejects_the_source(data):
    with pytest.raises(ExtractionError, match="nz-example-master-ds-2027"):
        extract_source(ADAPTER, to_page(SID, URL, "<title>T</title><p>nothing</p>"), NOW)


def test_registry_rejects_duplicate_programme_ids(monkeypatch):
    from adapters import _check_lists

    twin = SimpleNamespace(SOURCE_ID="s", PROGRAMMES=[entry("a-2027", "x"), entry("a-2027", "y")])
    with pytest.raises(ImportError):
        _check_lists("twin", twin)
    _check_lists("ok", ADAPTER)
    assert load_adapters()  # real adapters still load


def test_registry_accepts_scholarship_lists_and_rejects_mixing_with_single_row_names():
    from adapters import _check_lists
    from facts import ScholarshipEntry, ScholarshipIdentity

    def award(sid):
        return ScholarshipEntry(ScholarshipIdentity(sid, "Award", "U", "NZ"), ("scholarship",), lambda page: [])

    _check_lists("awards", SimpleNamespace(SOURCE_ID="s", SCHOLARSHIPS=[award("a"), award("b")]))
    for bad in (SimpleNamespace(SOURCE_ID="s", SCHOLARSHIPS=[award("a"), award("a")]),
                SimpleNamespace(SOURCE_ID="s", SCHOLARSHIPS=[award("a")], SCHOLARSHIP=object()),
                SimpleNamespace(SOURCE_ID="s", PROGRAMMES=ADAPTER.PROGRAMMES, SCHOLARSHIPS=[award("rows-2027")],
                                IDENTITY=object())):
        with pytest.raises(ImportError):
            _check_lists("bad", bad)


def test_adapter_gaining_a_row_re_extracts_an_unchanged_page(data):
    first_two = dict(list(ROWS.items())[:2])
    smaller = SimpleNamespace(SOURCE_ID=SID, PROGRAMMES=[entry(p, label) for p, label in first_two.items()])
    code, report = run(data, fetcher=FakeFetcher({SID: HTML}), now=NOW, adapters={SID: smaller})
    assert code == 0, report
    assert set(tuitions(data)) == set(first_two)

    report = crawl(data, HTML, 1)
    assert "extraction skipped" not in report
    assert tuitions(data)["nz-example-master-eng-2027"] == 44250
