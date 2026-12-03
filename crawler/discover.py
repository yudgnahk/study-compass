"""Weekly discovery: configured official index pages -> new programme link candidates in data/review_queue.json.

Candidates are never published; a human reviews the queue and adds a source + adapter.
"""

import argparse
import hashlib
import json
import re
import sys
from collections.abc import Callable, Mapping
from datetime import UTC, date, datetime
from pathlib import Path
from urllib.parse import urldefrag, urljoin, urlsplit

from bs4 import BeautifulSoup
from pydantic import BaseModel, ConfigDict, Field, ValidationError

import jsonio
import validate
from fetch import FetchResult, FetchStatus, fetch_all
from models import HttpUrl, Id, Source, SourceKind

CONFIG_FILE = "discovery.json"
QUEUE_FILE = "review_queue.json"
TITLE_MAX = 160
Fetcher = Callable[[list[Source]], Mapping[str, FetchResult]]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Page(Strict):
    id: Id
    url: HttpUrl
    university: str = Field(min_length=1)


class Config(Strict):
    subject_keywords: list[str] = Field(min_length=1)
    degree_keywords: list[str] = Field(min_length=1)
    pages: list[Page]


class Candidate(Strict):
    id: str = Field(pattern=r"^cand-[0-9a-f]{12}$")
    url: HttpUrl
    title: str
    university: str
    discovered_from: Id
    matched: list[str]
    first_seen: date


def normalize_url(url: str) -> str:
    """Drops fragment, query and trailing slash so the same page never queues twice."""
    parts = urlsplit(urldefrag(url)[0])
    return f"{parts.scheme}://{parts.netloc.lower()}{parts.path.rstrip('/')}"


def _host(url: str) -> str:
    return urlsplit(url).netloc.lower()


def _keyword_re(words: list[str]) -> re.Pattern[str]:
    return re.compile(r"(?<![a-z0-9])(" + "|".join(re.escape(w.lower()) for w in sorted(words)) + r")(?![a-z0-9])")


def candidate_id(url: str) -> str:
    return "cand-" + hashlib.sha256(url.encode()).hexdigest()[:12]


def extract_candidates(html: str, page: Page, cfg: Config, known: set[str], allowed_hosts: set[str],
                       today: date) -> list[Candidate]:
    subject_re, degree_re = _keyword_re(cfg.subject_keywords), _keyword_re(cfg.degree_keywords)
    found: dict[str, Candidate] = {}
    for a in BeautifulSoup(html, "html.parser").find_all("a", href=True):
        url = normalize_url(urljoin(page.url, a["href"]))
        if urlsplit(url).scheme not in ("http", "https") or _host(url) not in allowed_hosts:
            continue
        if url in known or url == normalize_url(page.url) or url in found:
            continue
        text = " ".join(a.get_text(" ").split())
        haystack = f"{text} {urlsplit(url).path.replace('-', ' ').replace('/', ' ')}".lower()
        subjects, degrees = subject_re.findall(haystack), degree_re.findall(haystack)
        if not subjects or not degrees:
            continue
        found[url] = Candidate(id=candidate_id(url), url=url, title=text[:TITLE_MAX] or url,
                               university=page.university, discovered_from=page.id,
                               matched=sorted({*subjects, *degrees}), first_seen=today)
    return sorted(found.values(), key=lambda c: c.url)


def load_config(path: Path) -> Config:
    return Config.model_validate_json(path.read_text())


def load_queue(path: Path) -> list[Candidate]:
    if not path.exists():
        return []
    return [Candidate.model_validate(row) for row in json.loads(path.read_text())]


def discover(cfg: Config, sources: list[Source], queue: list[Candidate], results: Mapping[str, FetchResult],
             today: date) -> tuple[list[Candidate], list[str]]:
    known = {normalize_url(s.url) for s in sources}
    hosts = {_host(s.url) for s in sources}
    merged = {c.url: c for c in queue}
    report: list[str] = []
    for page in sorted(cfg.pages, key=lambda p: p.id):
        result = results.get(page.id)
        if result is None or result.status != FetchStatus.ok or result.html is None:
            report.append(f"skipped    {page.id}: {result.error if result else 'not fetched'}")
            continue
        new = extract_candidates(result.html, page, cfg, known | set(merged), hosts, today)
        merged.update({c.url: c for c in new})
        report.append(f"scanned    {page.id}: {len(new)} new candidates")
    queue_out = [c for c in merged.values() if c.url not in known]
    return sorted(queue_out, key=lambda c: c.url), report


def config_errors(cfg: Config, sources: list[Source]) -> list[str]:
    hosts = {_host(s.url) for s in sources}
    ids = [p.id for p in cfg.pages]
    errors = [f"{p.id}: host {_host(p.url)} is not a registry university domain" for p in cfg.pages
              if _host(p.url) not in hosts]
    return errors + [f"duplicate page id {i}" for i in sorted({i for i in ids if ids.count(i) > 1})]


def run(data_dir: Path, *, dry_run: bool = False, fetcher: Fetcher = fetch_all,
        today: date | None = None) -> tuple[int, list[str]]:
    errors: list[str] = []
    data = validate.load(data_dir, errors)
    try:
        cfg = load_config(data_dir / CONFIG_FILE)
        queue = load_queue(data_dir / QUEUE_FILE)
    except (OSError, ValueError, ValidationError) as exc:
        errors.append(f"discovery config or queue unreadable: {str(exc).splitlines()[0]}")
    if errors:
        return 1, errors
    errors = config_errors(cfg, data["sources"])
    if errors:
        return 1, errors
    pages = [Source(id=p.id, url=p.url, kind=SourceKind.discovery) for p in cfg.pages]
    new_queue, report = discover(cfg, data["sources"], queue, fetcher(pages), today or datetime.now(UTC).date())
    if not dry_run and new_queue != queue:
        jsonio.write(data_dir / QUEUE_FILE, [c.model_dump(mode="json") for c in new_queue])
    report.append(f"queue      {len(new_queue)} candidates ({len(new_queue) - len(queue):+d})")
    return 0, report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=validate.DATA_DIR)
    parser.add_argument("--dry-run", action="store_true", help="fetch and report, write nothing")
    args = parser.parse_args(argv)
    code, lines = run(args.data_dir, dry_run=args.dry_run)
    print("\n".join(lines), file=sys.stderr if code else sys.stdout)
    return code


if __name__ == "__main__":
    sys.exit(main())
