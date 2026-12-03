"""Headless-Chromium fetching for WAF-protected official pages (TASKS.md D11). Never evades a challenge.

Hard limits: real Chromium only, honest or Playwright-default UA, no stealth, fingerprint spoofing, CAPTCHA
solving or proxy rotation. A challenge is recorded as a failed source and never retried within the run.
"""

import asyncio
import re
from collections import defaultdict
from collections.abc import AsyncIterator, Callable, Mapping, Sequence
from contextlib import AbstractAsyncContextManager, asynccontextmanager
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

import httpx

from fetch import REMOVED_STATUSES, ROBOTS_TOKEN, USER_AGENT, FetchConfig, FetchResult, FetchStatus, Sleep, _failed, _robots
from models import BrowserUA, Source

BROWSER_CONCURRENCY = 3  # domains in parallel; within a domain pages load strictly one after another
SETTLE_ROUNDS = 3  # bounded waits for a self-navigating (non-interactive) challenge page
SETTLE_PAUSE_MS = 2000
MIN_TEXT = 300  # a 202/4xx body shorter than this is a challenge or error page, not content
INTERACTIVE_RE = re.compile(r"<iframe[^>]+(challenges\.cloudflare\.com|turnstile|captcha)|class=[\"'][^\"']*cf-turnstile", re.I)
CHALLENGE_RE = re.compile(r"just a moment|checking your browser|performing security verification|attention required|"
                          r"verify you are human|verifying you are human|enable javascript and cookies", re.I)
THIN_STATUSES = frozenset({202, 401, 403, 429, 503})
Opener = Callable[[], AbstractAsyncContextManager[Any]]


@dataclass(frozen=True)
class Rendered:
    status: int | None
    html: str
    challenge: str | None = None  # "interactive" | "pending" | None
    selector_missing: bool = False


def challenge_kind(title: str, html: str, text_len: int, status: int | None, selector_ok: bool) -> str | None:
    """"interactive" (CAPTCHA/Turnstile), "pending" (may navigate on its own) or None."""
    if INTERACTIVE_RE.search(html) and (CHALLENGE_RE.search(title) or text_len < MIN_TEXT or not selector_ok):
        return "interactive"
    if CHALLENGE_RE.search(title) or (text_len < MIN_TEXT and CHALLENGE_RE.search(html[:6000])):
        return "pending"
    if status in THIN_STATUSES and not selector_ok and text_len < MIN_TEXT:
        return "pending"
    return None


async def _snapshot(page: Any, selector: str | None, status: int | None) -> tuple[str, str, int, bool]:
    html, title = await page.content(), await page.title()
    text_len = len(await page.evaluate("document.body ? document.body.innerText : ''"))
    found = bool(selector) and await page.query_selector(selector) is not None
    return html, title, text_len, found or (selector is None and text_len >= MIN_TEXT)


async def render(page: Any, url: str, selector: str | None, cfg: FetchConfig) -> Rendered:
    """Navigate, wait for network idle and the adapter's selector; never act on a challenge."""
    timeout_ms = int(cfg.browser_timeout * 1000)
    latest: list[int | None] = []
    page.on("response", lambda r: latest.append(r.status) if r.request.is_navigation_request() else None)
    first = await page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)
    status = first.status if first else None
    kind = None
    for _ in range(SETTLE_ROUNDS):
        try:
            await page.wait_for_load_state("networkidle", timeout=timeout_ms)
        except Exception:  # noqa: BLE001 - long-polling pages never idle; the snapshot decides
            pass
        try:
            html, title, text_len, ok = await _snapshot(page, selector, latest[-1] if latest else status)
        except Exception:  # noqa: BLE001 - mid-navigation (challenge hand-off): wait and look again
            await page.wait_for_timeout(SETTLE_PAUSE_MS)
            kind = "pending"
            continue
        kind = challenge_kind(title, html, text_len, latest[-1] if latest else status, ok)
        if kind != "pending":
            break
        await page.wait_for_timeout(SETTLE_PAUSE_MS)
    if kind is None and selector:
        try:
            await page.wait_for_selector(selector, timeout=timeout_ms)
        except Exception:  # noqa: BLE001
            return Rendered(status, "", selector_missing=True)
        html = await page.content()
    if kind is not None:
        return Rendered(status, "", challenge=kind)
    return Rendered(status, html)


def _result(source: Source, rendered: Rendered, cfg: FetchConfig, note: str | None) -> FetchResult:
    sid, status = source.id, rendered.status
    if rendered.challenge == "interactive":
        return _failed(sid, "CAPTCHA/interactive challenge (not solved, not retried)", status)
    if rendered.challenge:
        return _failed(sid, "access challenge page did not resolve (not bypassed)", status)
    if rendered.selector_missing:
        return _failed(sid, "expected content did not appear in rendered page", status)
    if status in REMOVED_STATUSES:
        return FetchResult(sid, FetchStatus.removed, status, error=f"HTTP {status}")
    if status is not None and status >= 400:
        return _failed(sid, f"HTTP {status} in browser (not bypassed)", status)
    if len(rendered.html.encode()) > cfg.max_bytes:
        return _failed(sid, "response too large", status)
    return FetchResult(sid, FetchStatus.ok, status, rendered.html, note=note)


async def _browser_robots(page: Any, origin: str, cfg: FetchConfig) -> RobotFileParser | None:
    """Parser from robots.txt read in the browser, or None when unreadable (challenge, 403, error)."""
    try:
        resp = await page.goto(f"{origin}/robots.txt", wait_until="domcontentloaded",
                               timeout=int(cfg.browser_timeout * 1000))
        status = resp.status if resp else None
        body = await page.inner_text("body") if status == 200 else ""
    except Exception:  # noqa: BLE001 - unreadable is a legitimate outcome here
        return None
    parser = RobotFileParser()
    if status == 200 and re.search(r"user-agent", body, re.I) and not CHALLENGE_RE.search(body[:500]):
        parser.parse(body.splitlines())
        return parser
    if status in REMOVED_STATUSES:
        parser.parse([])  # no robots.txt: everything allowed
        return parser
    return None


async def _fetch_domain(browser: Any, origin: str, group: list[Source], ua: BrowserUA, cfg: FetchConfig,
                        selectors: Mapping[str, str], client: httpx.AsyncClient, sleep: Sleep,
                        results: dict[str, FetchResult]) -> None:
    kwargs = {"user_agent": USER_AGENT} if ua == BrowserUA.honest else {}
    context = await browser.new_context(**kwargs)
    try:
        page = await context.new_page()
        robots = await _robots(client, origin, cfg, sleep)
        note = None
        if robots is None:
            await sleep(cfg.browser_delay)
            robots = await _browser_robots(page, origin, cfg)
            if robots is None:
                note = "robots.txt unreadable (HTTP and browser); fetched because the source is explicitly browser mode (D11)"
        for source in group:
            await sleep(cfg.browser_delay)  # >= browser_delay between any two requests to this domain
            if robots is not None and not robots.can_fetch(ROBOTS_TOKEN, str(source.url)):
                results[source.id] = _failed(source.id, "disallowed by robots.txt")
                continue
            try:
                rendered = await render(page, str(source.url), selectors.get(source.id), cfg)
            except Exception as exc:  # noqa: BLE001
                results[source.id] = _failed(source.id, f"browser error ({type(exc).__name__})")
                continue
            results[source.id] = _result(source, rendered, cfg, note)
    finally:
        await context.close()


@asynccontextmanager
async def open_chromium() -> AsyncIterator[Any]:
    from playwright.async_api import async_playwright

    async with async_playwright() as pw:
        browser = await pw.chromium.launch(headless=True)
        try:
            yield browser
        finally:
            await browser.close()


async def fetch_browser(sources: Sequence[Source], cfg: FetchConfig, selectors: Mapping[str, str],
                        transport: httpx.AsyncBaseTransport | None, sleep: Sleep,
                        opener: Opener = open_chromium) -> dict[str, FetchResult]:
    if not sources:
        return {}
    groups: dict[tuple[str, BrowserUA], list[Source]] = defaultdict(list)
    for source in sources:
        parts = urlsplit(str(source.url))
        groups[(f"{parts.scheme}://{parts.netloc}", source.browser_ua)].append(source)
    results: dict[str, FetchResult] = {}
    gate = asyncio.Semaphore(BROWSER_CONCURRENCY)
    headers = {"User-Agent": USER_AGENT}
    try:
        async with opener() as browser, httpx.AsyncClient(headers=headers, timeout=cfg.timeout, follow_redirects=True,
                                                          max_redirects=5, transport=transport) as client:
            async def worker(key: tuple[str, BrowserUA], group: list[Source]) -> None:
                async with gate:
                    await _fetch_domain(browser, key[0], group, key[1], cfg, selectors, client, sleep, results)

            await asyncio.gather(*(worker(k, g) for k, g in groups.items()), return_exceptions=True)
    except Exception as exc:  # noqa: BLE001 - e.g. Chromium not installed: sources fail, the crawl goes on
        error = f"browser unavailable ({type(exc).__name__})"
        return {**{s.id: _failed(s.id, error) for s in sources}, **results}
    return {s.id: results.get(s.id) or _failed(s.id, "browser fetch aborted") for s in sources}
