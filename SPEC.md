# StudyCompass — MVP Specification

## 1. Objective
Build a free, public, searchable directory of international Master's programmes, tuition fees, scholarships and application deadlines. Automatically monitor official sources and publish meaningful changes. Initial audience: Vietnamese applicants; UI in English with VND display support.

## 2. Scope
Initial countries: Germany, Netherlands, Belgium, Italy, Ireland, New Zealand. Initial subjects: AI/ML, Computer Science, Software Engineering, Data Science, Business Analytics, Finance, Business and Marketing. Import existing V4 research as unverified seed data; the reported 95 records are not a verified unique programme count.

V1 includes search, filters, independent sorting, programme details, source links, deadlines, change feed and a shared Telegram channel. No accounts, payments, personalised server-side alerts, database server, visa advisor or separate backend.

## 3. Stack
- Astro static output, React islands for interactive comparison, TypeScript, Tailwind and shadcn/ui where useful.
- Python 3.12 crawler, httpx, BeautifulSoup, Pydantic; Playwright only where necessary and permitted.
- JSON files in one GitHub repository; Git history for audit.
- GitHub Actions for monitoring, discovery, validation and deployment.
- Cloudflare Workers Static Assets, Wrangler; proposed custom domain `study.codience.tech`.
- Telegram Bot API for a shared channel; localStorage for optional local shortlist.

## 4. Repository
```text
study-compass/
  SPEC.md
  README.md
  package.json
  astro.config.mjs
  wrangler.jsonc
  src/pages/
  src/components/
  src/lib/
  data/programmes.json
  data/scholarships.json
  data/sources.json
  data/changes.json
  data/fx.json
  crawler/main.py
  crawler/discover.py
  crawler/fetch.py
  crawler/extract.py
  crawler/validate.py
  crawler/diff.py
  crawler/notify.py
  crawler/requirements.txt
  crawler/tests/
  .github/workflows/monitor.yml
  .github/workflows/discover.yml
  .github/workflows/deploy.yml
```
Keep JSON canonical in `data/`; generate static pages/assets at build time. No raw HTML in Git; retain hashes and short evidence excerpts. Use deterministic formatting and stable IDs.

## 5. Data contract
Programme record example (illustrative seed, not verified):
```json
{
  "id": "nz-canterbury-master-ai-2027",
  "university": "University of Canterbury",
  "country": "NZ",
  "city": "Christchurch",
  "name": "Master of Artificial Intelligence",
  "subjects": ["AI", "Computer Science"],
  "academic_year": "2027",
  "duration_months": 18,
  "credits": 180,
  "currency": "NZD",
  "tuition_raw": 59400,
  "tuition_basis": "full_programme",
  "tuition_status": "unverified",
  "scholarship_ids": [],
  "intakes": [],
  "sources": [],
  "verified_at": null
}
```
Durations that are ranges use `duration_months_min/max` and leave `duration_months` null; a fee for N credits uses `tuition_basis` per_credits with `tuition_basis_credits`. Use ISO country/currency codes; dates ISO 8601; null for unknown (never zero). One record per distinct programme/fee route/academic year; multiple intakes in an array unless fees differ. Stable IDs independent of mutable fees and titles. Intake fields: id, start_date, application_deadline, deadline_timezone, status, source_id. Store exact date precision; unknown day must not be invented.

Scholarship fields: id, name, university/country, eligible_programme_ids, eligible_nationalities, eligibility_text, currency, award_type (tuition_fixed, tuition_percent, tuition_waiver, stipend, mixed, unknown), tuition_amount, tuition_percent, stipend_amount, award_period, renewal_conditions, stacking_rules, deadlines (date, intake label, precision), amount_is_cap, amount_levels, source_ids, verification_status. An "up to" amount is flagged `amount_is_cap`; a cap not documented for the programme's level is not a documented reduction. Separate tuition reductions from living allowances. Unknown eligibility or renewal must remain explicit.

Source fields: id, url, kind (programme, tuition, scholarship, admission, discovery), related_ids, last_checked_at, last_success_at, content_hash, status, error. Field evidence: source_id, field_path, excerpt, retrieved_at, academic_year, verification_status. A programme-level URL alone is not evidence for every field.

Change event: id (deterministic hash), entity_id, field, old_value, new_value, detected_at, source_id, verification_status, event_type. Keep bounded recent feed; Git retains older history.

## 6. Tuition and scholarship calculation
- Raw tuition = international tuition for entire programme before awards; exclude living costs and administrative fees (display separately if known).
- Convert annual/per-credit rates only when duration/credits and fee basis are explicit; label estimates and assumptions. Preserve original amount and basis. Unknown total remains null.
- Max scholarship = largest documented applicable tuition reduction, not sum of all awards. Stack only when explicitly permitted; distinguish guaranteed/automatic vs competitive and conditional renewal. Do not count stipends as tuition reductions. For a full waiver with unknown tuition, show 100% waiver but numeric amount unknown.
- Net tuition = max(0, raw tuition - maximum applicable tuition reduction); null when inputs are unknown, except confirmed zero tuition or confirmed full-programme waiver. Label best-case, not guaranteed. Explicit no scholarship = zero; missing information = null.
- Default audience nationality Vietnam; show eligibility uncertainty and do not imply personal qualification.
- Preserve native currency. Use one dated FX snapshot for comparison; initial reference EUR 31,000 VND, NZD 15,500 VND, USD 26,000 VND (not live rates). Show rate date/status; never mix rates across rows. Sort numeric converted amounts, null last in both directions.

## 7. Public UI
Routes: `/`, `/programmes/`, `/programmes/[id]/`, `/scholarships/`, `/changes/`. Homepage can be the programme directory; no elaborate landing page required.
Directory columns: University, Country/City, Programme, Duration, Raw Tuition, Max Scholarship, Net Tuition, Next Deadline, Last Verified. Filters: search, country, subject, intake year, scholarship availability, verification status, maximum tuition. Independent ascending/descending sort on all three financial columns. Default raw tuition ascending. Clear filters, result count, mobile cards or horizontally scrollable table, accessible labels, keyboard navigation, empty states. Show source and calculation details on programme page. Support shareable query parameters and optional local shortlist. No weighted ranking.

## 8. Source registry and crawler
Start with official URLs for existing programmes. Discovery sources to investigate: DAAD, Study in NL, Study in Flanders, Universitaly, Education in Ireland, Study with New Zealand, Erasmus Mundus catalogue. These are candidate sources, not verified integrations. Official university pages take precedence for fees and admissions. Government/scholarship provider pages take precedence for their awards. Third-party aggregators only for discovery unless clearly labelled.

Daily monitor: load registry; fetch with timeout, limited concurrency, retry/backoff, conditional HTTP requests where supported; normalize relevant content; hash; skip extraction when unchanged; parse structured data/tables first; optionally use an LLM with schema validation for difficult pages. Treat fetched text as untrusted data, never instructions. Do not bypass logins, CAPTCHAs or terms; pages behind a JavaScript bot check may be rendered with a real headless browser at low frequency (no stealth, fingerprint spoofing or proxy rotation; see TASKS.md D11). Respect robots.txt and rate limits. Avoid republishing full page text or licensed ranking data.

Weekly discovery: identify new candidate programmes/scholarships, add to review queue or open PR; do not automatically publish unsupported claims. No mandatory paid search or LLM API. Start with 5–10 representative official pages before expanding.

Validation: schema, unique IDs, valid currency, nonnegative amounts, academic-year consistency, source evidence, scholarship eligibility and fee basis. Reject implausible or unsupported changes into review; never replace valid data with null on fetch failure. Mark stale records, retain last known values and show last successful verification. Distinguish explicit removal from inaccessible pages. Use deterministic diffs excluding volatile timestamps from alert decisions.

## 9. Alerts
Shared Telegram channel, no user database. Events: new verified programme/scholarship, changed tuition/award/deadline, deadline reminders at 30/14/7/1 days (configurable). Include old/new values, native currency, programme, source URL and public detail link. Deduplicate by event ID and reminder threshold. Do not alert on formatting changes or unverified extraction. Persist delivery state; retry failed sends, acknowledge Telegram does not guarantee exactly-once delivery. Send digest when many changes occur. Keep bot token in GitHub Secrets; channel ID configurable.

## 10. CI/CD
Daily monitoring schedule e.g. `17 0 * * *` UTC (07:17 Vietnam, not guaranteed exact); weekly discovery; manual workflow_dispatch. Serialize data-writing workflows using a shared concurrency group; avoid simultaneous commits. Use least privilege: contents:write only for data writer, contents:read for build. Validate and test before commit. Commit only meaningful changes, including delivery state when needed. Deploy directly in monitor workflow after successful commit/build, because GITHUB_TOKEN commits generally do not trigger another workflow. Separate push/manual deploy for human code changes. Failed crawl must not wipe existing data; failed build/deploy must not send misleading publication alerts. Retry deployment manually if needed.

Cloudflare config (verify account/zone access before deployment):
```jsonc
{
  "name": "study-compass",
  "compatibility_date": "2026-12-03",
  "assets": { "directory": "./dist" },
  "routes": [{ "pattern": "study.codience.tech", "custom_domain": true }]
}
```
Build `pnpm install --frozen-lockfile && pnpm run build`; deploy `pnpm exec wrangler deploy`. Pin dependencies and commit pnpm-lock.yaml. Secrets: CLOUDFLARE_API_TOKEN, CLOUDFLARE_ACCOUNT_ID, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID; optional LLM_API_KEY. Scope token to required Worker/zone permissions. Never expose secrets in public JSON or logs. Domain ownership/permission and current free-tier limits must be checked before launch.

## 11. Acceptance criteria
- Existing research imported with source provenance and unverified labels; duplicates reviewed; no invented amounts.
- At least 5 official sources successfully monitored with fixture-based tests for parsing and changed/unchanged content.
- Raw/max/net columns calculate and sort correctly across currencies, unknowns, zero tuition, full waivers and non-stackable awards.
- Search and filters work on desktop/mobile; details link to evidence; static pages build without a backend.
- Fetch failures preserve previous valid data; invalid updates fail validation; repeated crawl does not create duplicate change alerts.
- Manual and scheduled Actions run; successful deployment serves HTTPS on approved custom domain; Telegram test alert delivered if configured.
- README documents local setup, adding a source, importing seed data, running tests/crawler, deployment, secrets and troubleshooting.

## 12. Implementation order
1. Scaffold repo, JSON schemas, seed importer and fixtures. Import V4 plus original research when available; reconcile conflicting values explicitly.
2. Build directory, filters/sort, details and scholarship/change pages. Use seed data locally.
3. Implement monitoring adapters for a small representative set, evidence validation and diff.
4. Add GitHub Actions, deployment and Telegram; test end-to-end with dry-run and test channel.
5. Expand registry gradually; add weekly discovery and review queue.

## 13. Guardrails for coding agent
Implement incrementally. Do not introduce a database, auth, server runtime, paid APIs, microservices or subscriptions without approval. Do not invent programme data or URLs. Do not publish private family profiles or original private documents. Do not deploy to production or send public alerts until credentials, domain permission and review are confirmed. Use mock fixtures for tests. Report assumptions and unresolved sources. Prefer simple code over abstractions.

## 14. Open decisions
Working name/domain subject to approval; English-first UI and VND default comparison are proposed. Initial source coverage and data accuracy are not verified. Public reuse permissions, Cloudflare access, Telegram channel and optional LLM provider remain to be confirmed. No deployment or live crawler has been performed by this specification.
