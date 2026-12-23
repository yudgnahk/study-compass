# StudyCompass

Free public directory of international Master's and PhD programmes: tuition, scholarships and deadlines, each value linked to an official source. Live at https://study.codience.tech. `SPEC.md` is the source of truth; unknown values are `null`, never zero.

Stack: Astro (static) + React islands + TypeScript + Tailwind, Python 3.12 crawler, JSON in `data/`, GitHub Actions, Cloudflare Workers Static Assets.

## Local setup

Requirements: Node 22 (`.nvmrc`), pnpm, [uv](https://docs.astral.sh/uv/).

```sh
pnpm install --frozen-lockfile && (cd crawler && uv sync --frozen)
pnpm run dev          # http://localhost:4321
```

## Tests and checks

```sh
cd crawler && uv run pytest -q        # crawler, adapters, discovery
cd crawler && uv run python validate.py   # data/*.json against models and cross-file rules
pnpm test                              # finance and filter logic (vitest)
pnpm run check                         # astro/TypeScript
pnpm run build                         # static site into dist/
```

Models live in `crawler/models.py`. After changing them run `cd crawler && uv run python schema_export.py` (writes `schemas/`) and update `src/lib/types.ts`; a test fails if they drift.

## Crawler

```sh
cd crawler
uv run python main.py --dry-run               # fetch and report, write nothing
uv run python main.py --only SOURCE_ID        # restrict to one source (repeatable)
uv run python main.py                         # writes data/programmes.json, sources.json, changes.json
```

The crawler respects robots.txt, rate-limits per domain, never bypasses 403/WAF/challenge pages, and keeps last-known values when a fetch or extraction fails. Sources not verified for 7 days turn `stale`. Output is deterministic JSON, so re-runs produce no diff unless something changed.

### Adding a source and adapter

1. Add the official page to `data/sources.json` (`id`, `url`, `kind`, `related_ids`, `status: "pending"`). Check the site's robots.txt first.
2. Save the page as `crawler/tests/fixtures/pages/<name>.html` (for a PDF source, a short excerpt of its extracted text as `<name>.txt`; see PDF sources below).
3. Add `crawler/adapters/<name>.py` defining `SOURCE_ID`, `EXPECTED`, `extract(page)` and `IDENTITY` (programme), `SCHOLARSHIP` (scholarship, no programme needed) or both. Copy a similar adapter (for example `nl_rug_cs.py`, or `au_sydney_rtp_international.py` for scholarships) and use the helpers in `builders.py`; every fact needs an evidence excerpt from the page. Link `eligible_programme_ids` only when the page names the programme; leave `stacking_allowed` and eligibility `null` unless the page says so.
4. Add `crawler/tests/test_adapter_<name>.py` (parse test plus unchanged/changed test, see `harness.py`).
5. `uv run pytest`, then `uv run python main.py --only <SOURCE_ID> --dry-run`.

Adapters are picked up automatically; no registration step.

**One source, many programmes** (a faculty fee table): instead of `IDENTITY`/`EXPECTED`/`extract`, export `SOURCE_ID` and `PROGRAMMES = [ProgrammeEntry(identity, expected, extract), ...]` (`facts.py`). Each `extract(page)` returns facts for its own programme (use `functools.partial(row_facts, "<row label>")`). The source is fetched and hashed once; a row that fails is reported as `rejected <programme id>` and keeps its last-known values while the other rows update, and the source is retried next run. See `crawler/tests/test_multi_programme.py`.

**One source, several scholarships** (a page naming more than one award): export `SCHOLARSHIPS = [ScholarshipEntry(identity, ("scholarship",), extract), ...]` instead of `SCHOLARSHIP`; `PROGRAMMES` and `SCHOLARSHIPS` may sit in one adapter. Two sources may feed one record, but give each its own attributes: a later source overwrites a shared one.

**Durations, fee bases, scholarship caps and deadlines.** `duration_fact` stores "12-18 months" as `duration_months_min/max` with `duration_months` null (never the upper bound). A fee for N credits uses `tuition_fact(..., basis="per_credits", credits=N)`; the site scales it to the programme only when programme credits are explicit, as a labelled estimate. An "up to" amount sets `amount_is_cap=True`; `amount_levels` lists the levels (`master`, `phd`) the amount is documented for. A cap with no levels, or levels without the programme's, is shown but never counted in max scholarship. Deadlines are `deadlines=[deadline_entry(date, intake_label)]`, one fact per row, ISO date at the stated precision.

**PDF sources.** A source of kind `scholarship`, `tuition` or `admission` may be a PDF: fetch keeps the robots.txt check and the size cap, reads its text with the pinned pure-Python `pypdf`, and hashes the normalised text (blank lines dropped, whitespace squashed). Adapters see it as a page whose lines follow the PDF's own line breaks, so match clauses across `line..line+n`. Other kinds reject PDFs.

Programme ids: `<cc>-<uni-slug>-<master|phd>-<prog-slug>-<year>`, for example `nz-auckland-master-ds-2027`.

### Browser mode

Sources behind a WAF can set `fetch_mode: "browser"` in `data/sources.json` (default `"http"`). They are rendered
with real headless Chromium (Playwright, pinned): one browser per run, one page per domain at a time, at least 10 s
between requests to a domain, 30 s timeout, wait for network idle and the adapter's optional `SELECTOR`. The honest
`StudyCompassBot` user agent is the default; `browser_ua: "default"` uses Playwright's unmodified UA and nothing else
is allowed. Locally run `uv run playwright install chromium` once.

Limits (TASKS.md D11): no stealth plugins, fingerprint or navigator spoofing, CAPTCHA solving or proxy rotation.
robots.txt is honoured when readable (HTTP first, then through the browser); when unreadable the explicitly
browser-mode source is still fetched and the report says so. A CAPTCHA or interactive challenge marks the source
`failed` and is not retried; enter evidence manually instead. A failed browser source never fails the crawl.

### Discovery

Weekly, `crawler/discover.py` fetches the official index pages listed in `data/discovery.json` (hosts must already be in the registry), extracts links matching the subject and degree keywords, and appends new ones to `data/review_queue.json`. It never touches `programmes.json`. Review the queue, then add a source and adapter as above; a promoted URL drops out of the queue.

```sh
cd crawler && uv run python discover.py --dry-run
```

To add an index page, confirm robots.txt allows it and that a dry run lists sensible links.

## Deployment

Manual (needs `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` in the environment):

```sh
pnpm install --frozen-lockfile && pnpm run build && pnpm exec wrangler deploy
```

CI (`.github/workflows/`):

| Workflow | Trigger | What it does |
| --- | --- | --- |
| `ci.yml` | pull request | tests, validate, type check, build; read-only |
| `deploy.yml` | push to `master`, manual | tests, build, deploy; read-only |
| `monitor.yml` | daily 00:17 UTC, manual (`dry_run` input) | crawler tests, crawl, validate, site tests, build, commit meaningful data changes as `github-actions[bot]`, deploy |
| `discover.yml` | weekly, manual | update `data/review_queue.json` |

`monitor.yml` and `discover.yml` share the `data-writer` concurrency group so they never commit at the same time. Pushes made with `GITHUB_TOKEN` do not trigger other workflows, which is why `monitor.yml` deploys itself right after its commit. A failed crawl or build stops the job before any commit or deploy. Timestamp-only changes to `sources.json` are not committed, unless a source's `last_success_at` moved by 7 days or more.

## Secrets

Repository secrets (Settings, Secrets and variables, Actions):

- `CLOUDFLARE_API_TOKEN`: Workers Scripts edit plus zone Workers Routes edit for `codience.tech`.
- `CLOUDFLARE_ACCOUNT_ID`: also present in `wrangler.jsonc`.

If the token is absent, deploy steps are skipped with a notice and the data commit still lands. Secrets are never printed or written to JSON. Telegram alerts are deferred.

## Troubleshooting

- **HTTP 403 / "access denied (not bypassed)"**: the site's WAF blocks our bot (UQ is one). The source is marked `failed` and keeps old values; do not work around it. Use another official page or leave it.
- **"disallowed by robots.txt" or "robots.txt unavailable"**: we do not fetch. Pick a permitted page or drop the source.
- **Source `stale` / tuition `stale`**: no successful fetch for 7 days. Open the URL; if the page moved, update the URL in `sources.json`; if the layout changed, fix the adapter (the error says which field was rejected).
- **"extraction rejected" or "implausible tuition change, needs review"**: the update was refused and the previous value kept. Check the page, then fix the adapter or accept the change by editing data deliberately.
- **`removed`**: 404/410 or a "discontinued" page; the programme is flagged `needs_review`, not deleted.
- **Deploy skipped**: add the Cloudflare secrets, then run `deploy.yml` manually.
- **Schema/type test fails**: run `schema_export.py` and sync `src/lib/types.ts`.
