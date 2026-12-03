"""Discovery against mocked HTML and fetch results; nothing here touches the network."""

import json
from datetime import date

import pytest

import discover
from discover import Config, Page, extract_candidates, normalize_url
from fetch import FetchResult, FetchStatus
from models import Scholarship, Source

TODAY = date(2026, 12, 3)
INDEX = "https://www.example.edu/study/masters"
CFG = Config(subject_keywords=["data science", "machine learning"], degree_keywords=["master", "msc", "phd"],
             pages=[Page(id="disc-example", url=INDEX, university="Example University")])
HOSTS = {"www.example.edu"}
HTML = """
<a href="/study/masters/msc-data-science/">MSc Data Science</a>
<a href="/study/masters/msc-data-science?utm=x#top">MSc Data Science (dup)</a>
<a href="/programmes/ml">Master of Machine Learning</a>
<a href="/study/masters/history">Master of History</a>
<a href="/study/data-science-news">Data science news</a>
<a href="https://other.org/msc-data-science">MSc Data Science elsewhere</a>
<a href="mailto:a@b.c">Master data science</a>
<a href="/known/master-data-science">Master of Data Science</a>
"""


def page() -> Page:
    return CFG.pages[0]


def test_extracts_matching_registry_host_links_only():
    got = extract_candidates(HTML, page(), CFG, {"https://www.example.edu/known/master-data-science"}, HOSTS, TODAY)
    assert [c.url for c in got] == ["https://www.example.edu/programmes/ml",
                                    "https://www.example.edu/study/masters/msc-data-science"]
    assert got[1].matched == ["data science", "msc"]
    assert got[0].university == "Example University" and got[0].discovered_from == "disc-example"


def test_normalize_url():
    assert normalize_url("https://WWW.Example.edu/a/b/?q=1#x") == "https://www.example.edu/a/b"


def ok(html: str) -> FetchResult:
    return FetchResult("disc-example", FetchStatus.ok, 200, html)


def test_discover_dedupes_keeps_first_seen_and_skips_failures():
    known = [Source(id="src-known", url="https://www.example.edu/known/master-data-science/", kind="programme")]
    first, _ = discover.discover(CFG, known, [], {"disc-example": ok(HTML)}, TODAY)
    later, report = discover.discover(CFG, known, first, {"disc-example": ok(HTML)}, date(2027, 1, 1))
    assert later == first and {c.first_seen for c in later} == {TODAY}
    assert report == ["scanned    disc-example: 0 new candidates"]
    failed = FetchResult("disc-example", FetchStatus.failed, 403, error="HTTP 403 access denied (not bypassed)")
    kept, report = discover.discover(CFG, known, first, {"disc-example": failed}, TODAY)
    assert kept == first and report[0].startswith("skipped")


def test_candidate_promoted_to_sources_leaves_queue():
    first, _ = discover.discover(CFG, [Source(id="s", url="https://www.example.edu/x", kind="programme")], [],
                                 {"disc-example": ok(HTML)}, TODAY)
    promoted = [Source(id="s2", url=first[0].url, kind="programme")]
    after, _ = discover.discover(CFG, promoted, first, {}, TODAY)
    assert first[0].url not in [c.url for c in after]


def make_data(tmp_path, pages_url=INDEX):
    for name in ("programmes", "scholarships", "changes"):
        (tmp_path / f"{name}.json").write_text("[]")
    (tmp_path / "fx.json").write_text(json.dumps({"as_of": "2026-12-03", "status": "x", "target_currency": "VND",
                                                  "rates": {"EUR": 1}}))
    (tmp_path / "sources.json").write_text(json.dumps([{"id": "src-a", "url": "https://www.example.edu/a",
                                                         "kind": "programme"}]))
    cfg = json.loads(CFG.model_dump_json())
    cfg["pages"][0]["url"] = pages_url
    (tmp_path / "discovery.json").write_text(json.dumps(cfg))


def test_run_writes_deterministic_queue_and_dry_run_writes_nothing(tmp_path):
    make_data(tmp_path)
    fetcher = lambda pages: {p.id: ok(HTML) for p in pages}  # noqa: E731
    code, _ = discover.run(tmp_path, dry_run=True, fetcher=fetcher, today=TODAY)
    assert code == 0 and not (tmp_path / "review_queue.json").exists()
    assert discover.run(tmp_path, fetcher=fetcher, today=TODAY)[0] == 0
    first = (tmp_path / "review_queue.json").read_text()
    assert discover.run(tmp_path, fetcher=fetcher, today=date(2027, 1, 1))[0] == 0
    assert (tmp_path / "review_queue.json").read_text() == first
    assert (tmp_path / "programmes.json").read_text() == "[]"


def test_run_rejects_page_outside_registry_domains(tmp_path):
    make_data(tmp_path, "https://unknown.example.org/masters")
    code, lines = discover.run(tmp_path, fetcher=lambda pages: pytest.fail("must not fetch"), today=TODAY)
    assert code == 1 and "not a registry university domain" in lines[0]


def test_shipped_config_is_valid_for_shipped_registry():
    data_dir = discover.validate.DATA_DIR
    cfg = discover.load_config(data_dir / discover.CONFIG_FILE)
    errors: list[str] = []
    sources = discover.validate.load(data_dir, errors)["sources"]
    assert not errors and not discover.config_errors(cfg, sources)


def test_scholarship_stacking_allowed_defaults_to_unknown():
    assert Scholarship(id="s", name="S").stacking_allowed is None
    assert Scholarship(id="s", name="S", stacking_allowed=False).stacking_allowed is False
