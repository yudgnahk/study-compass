"""Browser fetch layer against fake Playwright objects; no real browser is started."""

import functools
import http.server
import os
import threading
from contextlib import asynccontextmanager

import httpx
import pytest

from browser_fetch import challenge_kind
from fetch import USER_AGENT, FetchConfig, FetchStatus, fetch_all
from models import Source

CFG = FetchConfig(retries=0, backoff=0.0, domain_delay=0.0, browser_delay=10.0)
URL = "https://uq.example/programs/mds"
GOOD = "<html><head><title>MDS</title></head><body>" + "Fees AUD $60,952 " * 40 + "</body></html>"
HTTP_ROBOTS = "User-agent: *\nDisallow: /private/\n"


def src(sid="src-a", url=URL, **kw):
    return Source(id=sid, url=url, kind="programme", fetch_mode="browser", **kw)


class Resp:
    def __init__(self, status, body=""):
        self.status, self.body = status, body


class FakePage:
    def __init__(self, script, log):
        self.script, self.log, self.url = script, log, None

    def on(self, *_):
        pass

    async def goto(self, url, **_):
        self.log.append(("goto", url))
        self.url = url
        step = self.script.get(url) or self.script["*"]
        self.step = step[0] if isinstance(step, list) and len(step) == 1 else step
        return Resp(self.step["status"])

    async def wait_for_load_state(self, *_, **__):
        pass

    async def wait_for_timeout(self, _):
        self.log.append(("settle",))
        if self.step.get("then"):
            self.step = self.step["then"]

    async def content(self):
        if self.step.get("navigating"):
            raise RuntimeError("page is navigating")
        return self.step["html"]

    async def title(self):
        return self.step.get("title", "")

    async def evaluate(self, _):
        return self.step["html"] if self.step["html"] else ""

    async def query_selector(self, sel):
        return object() if self.step.get("selector") == sel else None

    async def wait_for_selector(self, sel, **_):
        if self.step.get("selector") != sel:
            raise TimeoutError

    async def inner_text(self, _):
        return self.step["html"]


class FakeBrowser:
    def __init__(self, script):
        self.script, self.log, self.contexts, self.closed = script, [], [], False

    async def new_context(self, **kw):
        self.contexts.append(kw)
        browser = self

        class Ctx:
            async def new_page(self):
                return FakePage(browser.script, browser.log)

            async def close(self):
                pass

        return Ctx()


def run(script, sources, selectors=None, robots=HTTP_ROBOTS, robots_status=200):
    browser = FakeBrowser(script)
    sleeps: list[float] = []

    @asynccontextmanager
    async def opener():
        try:
            yield browser
        finally:
            browser.closed = True

    def handler(request):
        if request.url.path == "/robots.txt":
            return httpx.Response(robots_status, text=robots)
        raise AssertionError("page fetched over HTTP")

    async def sleep(seconds):
        sleeps.append(seconds)

    results = fetch_all(sources, CFG, transport=httpx.MockTransport(handler), sleep=sleep,
                        selectors=selectors, browser_opener=opener)
    return results, browser, sleeps


def test_ok_returns_html_with_honest_ua_and_spacing():
    s2 = src("src-b", "https://uq.example/programs/other")
    results, browser, sleeps = run({"*": {"status": 200, "html": GOOD}}, [src(), s2])
    assert results["src-a"].status == FetchStatus.ok and results["src-a"].html == GOOD
    assert browser.contexts == [{"user_agent": USER_AGENT}]
    assert sleeps.count(10.0) == 2  # one delay before each page request on the domain
    assert browser.closed


def test_default_ua_uses_unmodified_playwright_context():
    _, browser, _ = run({"*": {"status": 200, "html": GOOD}}, [src(browser_ua="default")])
    assert browser.contexts == [{}]


def test_robots_disallow_blocks_page():
    results, browser, _ = run({"*": {"status": 200, "html": GOOD}}, [src(url="https://uq.example/private/x")])
    assert results["src-a"].error == "disallowed by robots.txt"
    assert not any(e[0] == "goto" for e in browser.log)


def test_robots_unreadable_in_browser_proceeds_and_notes():
    script = {"*": {"status": 200, "html": GOOD}, "https://uq.example/robots.txt": {"status": 403, "html": "denied"}}
    results, _, _ = run(script, [src()], robots_status=403)
    assert results["src-a"].status == FetchStatus.ok
    assert "robots.txt unreadable" in results["src-a"].note


def test_robots_read_through_browser_when_http_denied_and_honoured():
    script = {"*": {"status": 200, "html": GOOD},
              "https://uq.example/robots.txt": {"status": 200, "html": "User-agent: *\nDisallow: /programs/\n"}}
    results, _, _ = run(script, [src()], robots_status=403)
    assert results["src-a"].error == "disallowed by robots.txt"


def test_interactive_challenge_fails_without_retry():
    page = {"status": 403, "title": "Just a moment...", "selector": None,
            "html": '<iframe src="https://challenges.cloudflare.com/cdn-cgi/turnstile"></iframe>'}
    results, browser, _ = run({"*": page}, [src()])
    r = results["src-a"]
    assert r.status == FetchStatus.failed and "CAPTCHA" in r.error and r.html is None
    assert [e for e in browser.log if e[0] == "goto" and e[1] == URL] == [("goto", URL)]


def test_self_navigating_challenge_waits_then_reads_final_page():
    final = {"status": 200, "html": GOOD, "title": "Fees"}
    challenge = {"status": 202, "html": "<p>Just a moment</p>", "title": "Just a moment...", "then": final}
    results, browser, _ = run({"*": challenge}, [src()])
    assert results["src-a"].status == FetchStatus.ok and results["src-a"].html == GOOD
    assert ("settle",) in browser.log


def test_mid_navigation_read_is_retried_not_returned():
    page = {"status": 202, "html": "x", "navigating": True, "then": {"status": 200, "html": GOOD}}
    results, _, _ = run({"*": page}, [src()])
    assert results["src-a"].html == GOOD


def test_unresolved_challenge_fails():
    page = {"status": 202, "html": "<p>Just a moment</p>", "title": "Just a moment..."}
    results, _, _ = run({"*": page}, [src()])
    assert results["src-a"].status == FetchStatus.failed and "challenge" in results["src-a"].error


def test_thin_403_body_fails_with_http_error():
    results, _, _ = run({"*": {"status": 403, "html": "Forbidden"}}, [src()])
    assert results["src-a"].status == FetchStatus.failed


def test_selector_waited_for_and_missing_selector_fails():
    page = {"status": 200, "html": GOOD, "selector": "main"}
    ok, _, _ = run({"*": page}, [src()], selectors={"src-a": "main"})
    assert ok["src-a"].status == FetchStatus.ok
    bad, _, _ = run({"*": page}, [src()], selectors={"src-a": "#absent"})
    assert "expected content" in bad["src-a"].error


def test_404_is_removed():
    results, _, _ = run({"*": {"status": 404, "html": GOOD}}, [src()])
    assert results["src-a"].status == FetchStatus.removed


def test_launch_failure_fails_sources_and_http_sources_unaffected():
    @asynccontextmanager
    async def broken():
        raise RuntimeError("Executable doesn't exist")
        yield

    plain = Source(id="src-h", url="https://h.example/p", kind="programme")

    def handler(request):
        if request.url.path == "/robots.txt":
            return httpx.Response(200, text="")
        return httpx.Response(200, text=GOOD, headers={"content-type": "text/html"})

    async def nosleep(_):
        return None

    results = fetch_all([src(), plain], CFG, transport=httpx.MockTransport(handler), sleep=nosleep,
                        browser_opener=broken)
    assert results["src-a"].status == FetchStatus.failed and "browser unavailable" in results["src-a"].error
    assert results["src-h"].status == FetchStatus.ok


@pytest.mark.parametrize("title,html,length,status,selector_ok,expected", [
    ("Just a moment...", "", 100, 403, False, "pending"),
    ("Fees", '<iframe src="https://www.google.com/recaptcha/x"></iframe>', 5000, 200, True, None),
    ("x", '<iframe src="https://challenges.cloudflare.com/t"></iframe>', 50, 200, False, "interactive"),
    ("Fees", "", 5000, 200, True, None),
])
def test_challenge_kind(title, html, length, status, selector_ok, expected):
    assert challenge_kind(title, html, length, status, selector_ok) == expected


@pytest.mark.skipif(not os.environ.get("SC_BROWSER_INTEGRATION"), reason="set SC_BROWSER_INTEGRATION=1 (needs Chromium)")
def test_real_chromium_renders_local_page(tmp_path):
    (tmp_path / "p.html").write_text("<html><title>t</title><body><main>" + "hello " * 80 + "</main></body></html>")
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(tmp_path))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        cfg = FetchConfig(browser_delay=0.0, browser_timeout=15.0)
        url = f"http://127.0.0.1:{server.server_port}/p.html"
        result = fetch_all([src(url=url)], cfg, selectors={"src-a": "main"})["src-a"]
    finally:
        server.shutdown()
    assert result.status == FetchStatus.ok and "hello" in result.html
