"""Shared helpers for adapter and pipeline tests. No network: pages come from fixtures."""

import json
import shutil
from datetime import UTC, datetime
from pathlib import Path
from types import ModuleType

from extract import Evidenced, run_adapter
from fetch import FetchResult, FetchStatus
from main import run
from models import Source
from page import text_to_page, to_page

FIXTURES = Path(__file__).parent / "fixtures" / "pages"
DATA = Path(__file__).resolve().parents[2] / "data"
REGISTRY = {s["id"]: s for s in json.loads((DATA / "sources.json").read_text())}
NOW = datetime(2026, 12, 3, tzinfo=UTC)
NEW_EVENTS = {"new_programme", "new_scholarship"}


def html_of(fixture: str) -> str:
    return (FIXTURES / fixture).read_text()


def page_of(module: ModuleType, fixture: str):
    """A fixture as the crawler sees it: .txt is a PDF's extracted text, anything else is HTML."""
    make = text_to_page if fixture.endswith(".txt") else to_page
    return make(module.SOURCE_ID, REGISTRY[module.SOURCE_ID]["url"], html_of(fixture))


def parse(module: ModuleType, fixture: str) -> dict[str, Evidenced]:
    """Evidenced facts keyed by evidence field_path."""
    page = page_of(module, fixture)
    return {e.evidence.field_path: e for e in run_adapter(module, page, NOW)}


def make_data_dir(tmp_path: Path, source_ids: list[str]) -> Path:
    data = tmp_path / "data"
    data.mkdir()
    rows = [{**REGISTRY[sid], "status": "pending"} for sid in source_ids]
    (data / "sources.json").write_text(json.dumps(rows))
    for name in ("programmes", "scholarships", "changes"):
        (data / f"{name}.json").write_text("[]")
    shutil.copy(DATA / "fx.json", data / "fx.json")
    return data


class FakeFetcher:
    """Maps source id to html (ok), a FetchResult, or an HTTP-ish failure; records every call."""

    def __init__(self, pages: dict[str, str | FetchResult]):
        self.pages = pages
        self.calls: list[list[str]] = []

    def __call__(self, sources: list[Source]) -> dict[str, FetchResult]:
        self.calls.append([s.id for s in sources])
        out = {}
        for s in sources:
            page = self.pages[s.id]
            if isinstance(page, FetchResult):
                out[s.id] = page
            elif s.url.endswith(".pdf"):  # fixture text stands in for the PDF's extracted text
                out[s.id] = FetchResult(s.id, FetchStatus.ok, 200, pdf_text=page)
            else:
                out[s.id] = FetchResult(s.id, FetchStatus.ok, 200, page)
        return out


def failed(source_id: str, error: str = "HTTP 503") -> FetchResult:
    return FetchResult(source_id, FetchStatus.failed, None, error=error)


def read(data: Path, name: str):
    return json.loads((data / f"{name}.json").read_text())


def crawl_once(data: Path, pages: dict[str, str | FetchResult], now: datetime = NOW, **kw):
    code, report = run(data, fetcher=FakeFetcher(pages), now=now, **kw)
    assert code == 0, report
    return report


def check_unchanged_and_changed(tmp_path: Path, module: ModuleType, fixture: str, old: str, new: str, field: str,
                                companions: dict[ModuleType, str] | None = None) -> None:
    """Same hash: no extraction, no events. Edited page: exactly one change event on `field`."""
    mods = {**(companions or {}), module: fixture}
    data = make_data_dir(tmp_path, [m.SOURCE_ID for m in mods])
    pages = {m.SOURCE_ID: html_of(f) for m, f in mods.items()}
    crawl_once(data, pages)
    first = read(data, "changes")
    assert {e["event_type"] for e in first} <= NEW_EVENTS

    report = crawl_once(data, pages)
    assert read(data, "changes") == first
    assert f"unchanged  {module.SOURCE_ID}: same content hash, extraction skipped" in report

    assert old in pages[module.SOURCE_ID]
    pages[module.SOURCE_ID] = pages[module.SOURCE_ID].replace(old, new)
    report = crawl_once(data, pages, now=datetime(2026, 12, 4, tzinfo=UTC))
    assert f"extracted  {module.SOURCE_ID}" in "\n".join(report)
    events = [e for e in read(data, "changes") if e["event_type"] not in NEW_EVENTS]
    assert [e["field"] for e in events] == [field]
