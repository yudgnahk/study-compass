"""Polite fetching against httpx.MockTransport; nothing here touches the network."""

import asyncio
import inspect

import httpx

from fetch import USER_AGENT, FetchConfig, FetchStatus, fetch_all
from models import Source

CFG = FetchConfig(retries=2, backoff=0.0, domain_delay=0.0)
PAGE = "<html><head><title>Fees</title></head><body>fees</body></html>"
HTML = {"content-type": "text/html; charset=utf-8"}


def src(sid: str, url: str, **kw) -> Source:
    return Source(id=sid, url=url, kind="programme", **kw)


def run(handler, sources, cfg=CFG):
    seen: list[httpx.Request] = []

    async def awrapped(request):
        seen.append(request)
        return await handler(request)

    def wrapped(request):
        seen.append(request)
        return handler(request)

    async def nosleep(_):
        return None

    results = fetch_all(sources, cfg, transport=httpx.MockTransport(awrapped if inspect.iscoroutinefunction(handler) else wrapped), sleep=nosleep)
    return results, seen


def robots_then(page_response, robots="User-agent: *\nDisallow: /private/\n"):
    def handler(request):
        if request.url.path == "/robots.txt":
            return httpx.Response(200, text=robots)
        return page_response(request) if callable(page_response) else page_response
    return handler


def test_ok_fetch_sends_generic_user_agent_and_stores_validators():
    ok = httpx.Response(200, text=PAGE, headers={**HTML, "etag": '"v1"', "last-modified": "Wed, 01 Jan 2026 00:00:00 GMT"})
    results, seen = run(robots_then(ok), [src("src-a", "https://a.example/fees")])
    r = results["src-a"]
    assert (r.status, r.etag, r.last_modified) == (FetchStatus.ok, '"v1"', "Wed, 01 Jan 2026 00:00:00 GMT")
    assert {req.headers["user-agent"] for req in seen} == {USER_AGENT}
    assert "@" not in USER_AGENT


def test_conditional_request_and_304():
    s = src("src-a", "https://a.example/fees", content_hash="h", status="ok", etag='"v1"', last_modified="Wed, 01 Jan 2026 00:00:00 GMT")
    results, seen = run(robots_then(httpx.Response(304)), [s])
    page_req = next(r for r in seen if r.url.path == "/fees")
    assert page_req.headers["if-none-match"] == '"v1"'
    assert page_req.headers["if-modified-since"] == "Wed, 01 Jan 2026 00:00:00 GMT"
    assert results["src-a"].status == FetchStatus.not_modified


def test_no_conditional_headers_without_a_known_hash():
    _, seen = run(robots_then(httpx.Response(200, text=PAGE, headers=HTML)), [src("src-a", "https://a.example/fees", etag='"v1"')])
    assert "if-none-match" not in next(r for r in seen if r.url.path == "/fees").headers


def test_robots_disallow_blocks_without_requesting_the_page():
    results, seen = run(robots_then(httpx.Response(200, text=PAGE, headers=HTML)), [src("src-a", "https://a.example/private/x")])
    assert results["src-a"].status == FetchStatus.failed and "robots" in results["src-a"].error
    assert [r.url.path for r in seen] == ["/robots.txt"]


def test_robots_403_is_treated_as_denied_not_bypassed():
    def handler(request):
        return httpx.Response(403, text="forbidden")
    results, seen = run(handler, [src("src-a", "https://a.example/fees")])
    assert results["src-a"].status == FetchStatus.failed
    assert all(r.url.path == "/robots.txt" for r in seen)


def test_robots_404_allows_crawling():
    def handler(request):
        return httpx.Response(404) if request.url.path == "/robots.txt" else httpx.Response(200, text=PAGE, headers=HTML)
    assert run(handler, [src("src-a", "https://a.example/fees")])[0]["src-a"].status == FetchStatus.ok


def test_403_page_is_failed_with_no_retry_or_workaround():
    results, seen = run(robots_then(httpx.Response(403, text="nope")), [src("src-a", "https://a.example/fees")])
    assert results["src-a"].status == FetchStatus.failed and "403" in results["src-a"].error
    assert [r.url.path for r in seen].count("/fees") == 1


def test_challenge_page_is_failed():
    page = "<html><head><title>Just a moment...</title></head></html>"
    results, _ = run(robots_then(httpx.Response(200, text=page, headers=HTML)), [src("src-a", "https://a.example/fees")])
    assert results["src-a"].status == FetchStatus.failed and "challenge" in results["src-a"].error


def test_404_and_410_are_removed():
    for code in (404, 410):
        results, _ = run(robots_then(httpx.Response(code)), [src("src-a", "https://a.example/fees")])
        assert results["src-a"].status == FetchStatus.removed


def test_retries_5xx_with_backoff_then_succeeds():
    calls = {"n": 0}

    def page(request):
        calls["n"] += 1
        return httpx.Response(503) if calls["n"] < 3 else httpx.Response(200, text=PAGE, headers=HTML)

    results, _ = run(robots_then(page), [src("src-a", "https://a.example/fees")])
    assert results["src-a"].status == FetchStatus.ok and calls["n"] == 3


def test_retries_exhausted_is_failed():
    results, seen = run(robots_then(httpx.Response(503)), [src("src-a", "https://a.example/fees")])
    assert results["src-a"].status == FetchStatus.failed and "503" in results["src-a"].error
    assert [r.url.path for r in seen].count("/fees") == CFG.retries + 1


def test_timeout_is_failed():
    def page(request):
        raise httpx.ReadTimeout("slow")
    results, _ = run(robots_then(page), [src("src-a", "https://a.example/fees")])
    assert results["src-a"].error == "timeout"


def test_one_request_in_flight_per_domain_but_domains_run_together():
    state = {"now": {}, "peak": {}, "total": 0, "total_peak": 0}

    async def handler(request):
        host = request.url.host
        if request.url.path == "/robots.txt":
            return httpx.Response(404)
        state["now"][host] = state["now"].get(host, 0) + 1
        state["total"] += 1
        state["peak"][host] = max(state["peak"].get(host, 0), state["now"][host])
        state["total_peak"] = max(state["total_peak"], state["total"])
        await asyncio.sleep(0.01)
        state["now"][host] -= 1
        state["total"] -= 1
        return httpx.Response(200, text=PAGE, headers=HTML)

    sources = [src(f"src-a{i}", f"https://a.example/p{i}") for i in range(3)] + [
        src(f"src-b{i}", f"https://b.example/p{i}") for i in range(3)]
    results, _ = run(handler, sources)
    assert all(r.status == FetchStatus.ok for r in results.values())
    assert state["peak"] == {"a.example": 1, "b.example": 1}
    assert state["total_peak"] == 2


def test_non_html_and_oversized_are_failed():
    pdf = httpx.Response(200, content=b"%PDF", headers={"content-type": "application/pdf"})
    assert run(robots_then(pdf), [src("src-a", "https://a.example/f")])[0]["src-a"].error == "not an HTML page"
    big = httpx.Response(200, text="x" * 50)
    small = FetchConfig(retries=0, backoff=0.0, domain_delay=0.0, max_bytes=10)
    assert run(robots_then(big), [src("src-a", "https://a.example/f")], small)[0]["src-a"].error == "response too large"


def test_redirect_loop_is_a_failed_source_not_a_crash():
    def page(request):
        return httpx.Response(302, headers={"location": str(request.url)})
    results, _ = run(robots_then(page), [src("src-a", "https://a.example/fees")])
    assert (results["src-a"].status, results["src-a"].error) == (FetchStatus.failed, "redirect loop")


def test_no_conditional_headers_while_source_is_failed():
    s = src("src-a", "https://a.example/fees", content_hash="h", status="failed", etag='"v1"')
    _, seen = run(robots_then(httpx.Response(200, text=PAGE, headers=HTML)), [s])
    assert "if-none-match" not in next(r for r in seen if r.url.path == "/fees").headers
