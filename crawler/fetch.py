"""Polite HTTP fetching: robots.txt, per-domain serialisation, backoff, conditional GET. Never bypasses blocks."""

import asyncio
import io
import re
from collections import defaultdict
from collections.abc import Awaitable, Callable, Mapping, Sequence
from dataclasses import dataclass
from enum import StrEnum
from typing import Any
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

import httpx
from pypdf import PdfReader
from pypdf.errors import PyPdfError

from models import FetchMode, Source, SourceKind, SourceStatus

USER_AGENT = "StudyCompassBot/0.1 (+https://study.codience.tech)"
ROBOTS_TOKEN = "StudyCompassBot"
RETRY_STATUSES = frozenset({429, 500, 502, 503, 504})
REMOVED_STATUSES = frozenset({404, 410})
DENIED_STATUSES = frozenset({401, 403})
MAX_RETRY_AFTER = 30.0
PDF_KINDS = frozenset({SourceKind.scholarship, SourceKind.tuition, SourceKind.admission})
PDF_MAGIC = b"%PDF-"
HTML_ACCEPT = "text/html,application/xhtml+xml"
PDF_ACCEPT = f"{HTML_ACCEPT},application/pdf;q=0.9"
CHALLENGE_RE = re.compile(r"<title>\s*(just a moment|attention required|access denied|verify you are human)", re.I)
Sleep = Callable[[float], Awaitable[None]]


class FetchStatus(StrEnum):
    ok = "ok"
    not_modified = "not_modified"
    removed = "removed"
    failed = "failed"


@dataclass(frozen=True)
class FetchConfig:
    timeout: float = 20.0
    retries: int = 3
    backoff: float = 1.0
    domain_delay: float = 2.0
    max_concurrency: int = 4
    max_bytes: int = 5_000_000
    max_pdf_pages: int = 30
    browser_delay: float = 10.0  # between requests to one domain in browser mode
    browser_timeout: float = 30.0


@dataclass(frozen=True)
class FetchResult:
    source_id: str
    status: FetchStatus
    http_status: int | None = None
    html: str | None = None
    etag: str | None = None
    last_modified: str | None = None
    error: str | None = None
    pdf_text: str | None = None  # extracted text when the source is a PDF; html is then None
    note: str | None = None  # non-fatal fact for the report (e.g. robots.txt unreadable in browser mode)


def _failed(source_id: str, error: str, http_status: int | None = None) -> FetchResult:
    return FetchResult(source_id, FetchStatus.failed, http_status, error=error)


def _retry_after(resp: httpx.Response, attempt: int, base: float) -> float:
    header = resp.headers.get("retry-after", "")
    if header.isdigit():
        return min(float(header), MAX_RETRY_AFTER)
    return base * 2**attempt


async def _get(client: httpx.AsyncClient, url: str, headers: dict[str, str], cfg: FetchConfig,
               sleep: Sleep) -> httpx.Response | str:
    """Response, or a short error string once retries are exhausted."""
    error = "no attempt"
    for attempt in range(cfg.retries + 1):
        delay = cfg.backoff * 2**attempt
        try:
            resp = await client.get(url, headers=headers)
        except httpx.TimeoutException:
            error = "timeout"
        except httpx.TooManyRedirects:
            return "redirect loop"
        except (httpx.TransportError, httpx.InvalidURL, httpx.DecodingError) as exc:
            error = f"network error ({type(exc).__name__})"
        else:
            if resp.status_code not in RETRY_STATUSES:
                return resp
            error, delay = f"HTTP {resp.status_code}", _retry_after(resp, attempt, cfg.backoff)
        if attempt < cfg.retries:
            await sleep(delay)
    return error


async def _robots(client: httpx.AsyncClient, origin: str, cfg: FetchConfig, sleep: Sleep) -> RobotFileParser | None:
    """Parser for the domain, or None when robots.txt is unavailable in a way that forbids crawling."""
    parser = RobotFileParser()
    resp = await _get(client, f"{origin}/robots.txt", {}, cfg, sleep)
    if isinstance(resp, str) or resp.status_code in DENIED_STATUSES or resp.status_code >= 500:
        return None
    if resp.status_code == 200:
        parser.parse(resp.text.splitlines())
    else:
        parser.parse([])  # other 4xx: no robots.txt, everything allowed
    return parser


def pdf_text(content: bytes, max_pages: int) -> str:
    """Text of a PDF (pure Python, no rendering); raises ValueError with a short reason."""
    if not content.startswith(PDF_MAGIC):
        raise ValueError("not a PDF file")
    try:
        reader = PdfReader(io.BytesIO(content))
        if reader.is_encrypted:
            raise ValueError("PDF is encrypted")
        if len(reader.pages) > max_pages:
            raise ValueError("PDF has too many pages")
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
    except (PyPdfError, RecursionError, OSError) as exc:
        raise ValueError(f"PDF unreadable ({type(exc).__name__})") from exc
    if not text.strip():
        raise ValueError("PDF has no extractable text")
    return text


def _classify_pdf(source: Source, resp: httpx.Response, cfg: FetchConfig) -> FetchResult:
    if source.kind not in PDF_KINDS:
        return _failed(source.id, "PDF not permitted for this source kind", resp.status_code)
    try:
        text = pdf_text(resp.content, cfg.max_pdf_pages)
    except ValueError as exc:
        return _failed(source.id, str(exc), resp.status_code)
    return FetchResult(source.id, FetchStatus.ok, resp.status_code, None, pdf_text=text, etag=resp.headers.get("etag"),
                       last_modified=resp.headers.get("last-modified"))


def _classify(source: Source, resp: httpx.Response, cfg: FetchConfig) -> FetchResult:
    code = resp.status_code
    if code == 304:
        return FetchResult(source.id, FetchStatus.not_modified, code, etag=source.etag, last_modified=source.last_modified)
    if code in REMOVED_STATUSES:
        return FetchResult(source.id, FetchStatus.removed, code, error=f"HTTP {code}")
    if code in DENIED_STATUSES:
        return _failed(source.id, f"HTTP {code} access denied (not bypassed)", code)
    if code != 200:
        return _failed(source.id, f"HTTP {code}", code)
    if len(resp.content) > cfg.max_bytes:
        return _failed(source.id, "response too large", code)
    content_type = resp.headers.get("content-type", "text/html").lower()
    if "application/pdf" in content_type:
        return _classify_pdf(source, resp, cfg)
    if "html" not in content_type:
        return _failed(source.id, "not an HTML page", code)
    if CHALLENGE_RE.search(resp.text[:4000]):
        return _failed(source.id, "access challenge page (not bypassed)", code)
    return FetchResult(source.id, FetchStatus.ok, code, resp.text, resp.headers.get("etag"),
                       resp.headers.get("last-modified"))


async def _fetch_source(client: httpx.AsyncClient, source: Source, robots: RobotFileParser | None,
                        cfg: FetchConfig, sleep: Sleep) -> FetchResult:
    if robots is None:
        return _failed(source.id, "robots.txt unavailable or access denied; not fetched")
    if not robots.can_fetch(ROBOTS_TOKEN, source.url):
        return _failed(source.id, "disallowed by robots.txt")
    headers: dict[str, str] = {"Accept": PDF_ACCEPT} if source.kind in PDF_KINDS else {}
    known_good = source.content_hash is not None and source.status == SourceStatus.ok  # recovery needs a full fetch
    if known_good and source.etag:
        headers["If-None-Match"] = source.etag
    if known_good and source.last_modified:
        headers["If-Modified-Since"] = source.last_modified
    resp = await _get(client, source.url, headers, cfg, sleep)
    if isinstance(resp, str):
        return _failed(source.id, resp)
    return _classify(source, resp, cfg)


async def _fetch_all(sources: Sequence[Source], cfg: FetchConfig, transport: httpx.AsyncBaseTransport | None,
                     sleep: Sleep, selectors: Mapping[str, str], opener: Any) -> dict[str, FetchResult]:
    browser_sources = [s for s in sources if s.fetch_mode == FetchMode.browser]
    results = await _fetch_http([s for s in sources if s.fetch_mode != FetchMode.browser], cfg, transport, sleep)
    if browser_sources:
        from browser_fetch import fetch_browser, open_chromium

        results |= await fetch_browser(browser_sources, cfg, selectors, transport, sleep, opener or open_chromium)
    return results


async def _fetch_http(sources: Sequence[Source], cfg: FetchConfig, transport: httpx.AsyncBaseTransport | None,
                      sleep: Sleep) -> dict[str, FetchResult]:
    by_domain: dict[str, list[Source]] = defaultdict(list)
    for source in sources:
        parts = urlsplit(source.url)
        by_domain[f"{parts.scheme}://{parts.netloc}"].append(source)
    results: dict[str, FetchResult] = {}
    gate = asyncio.Semaphore(cfg.max_concurrency)
    headers = {"User-Agent": USER_AGENT, "Accept": HTML_ACCEPT}
    async with httpx.AsyncClient(headers=headers, timeout=cfg.timeout, follow_redirects=True,
                                 max_redirects=5, transport=transport) as client:
        async def worker(origin: str, group: list[Source]) -> None:
            async with gate:  # one worker per domain: never more than one request in flight there
                robots = await _robots(client, origin, cfg, sleep)
                for source in group:
                    await sleep(cfg.domain_delay)
                    results[source.id] = await _fetch_source(client, source, robots, cfg, sleep)

        await asyncio.gather(*(worker(o, g) for o, g in by_domain.items()))
    return results


def fetch_all(sources: Sequence[Source], cfg: FetchConfig | None = None, *,
              transport: httpx.AsyncBaseTransport | None = None, sleep: Sleep = asyncio.sleep,
              selectors: Mapping[str, str] | None = None, browser_opener: Any = None) -> dict[str, FetchResult]:
    """HTTP sources via httpx, browser-mode sources via headless Chromium; selectors are per-source wait selectors."""
    return asyncio.run(_fetch_all(sources, cfg or FetchConfig(), transport, sleep, selectors or {}, browser_opener))
