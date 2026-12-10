# TASKS — study-compass

Goal: ship SPEC.md MVP. This file is the single checklist; agents update only their own items.

## Decisions
- D1 (2026-12-03): No V4 seed. All data is crawled from scratch from official pages; §11/§12 "import V4" is N/A.
- D2: Python 3.12 via uv; Node 22 + pnpm, pinned deps, lockfile committed.
- D3: No LLM extraction, no shadcn/ui (Tailwind only).
- D4: FX = fixed SPEC snapshot (EUR 31000, NZD 15500, USD 26000 VND); other currencies convert to null.
- D5: No real Telegram send (deferred). Superseded for GitHub/deploy by D8/D9.
- D6 (2026-12-03): Scope extends SPEC §2 to PhD (`degree_level`: master|phd) and Australia. Priority: AU, NZ, then Europe (original 6 + other EU countries with good official sources).
- D7: AUD has no approved reference rate yet → AUD converted values are null until Kelvin approves one.
- D8 (2026-12-03): Public GitHub repo `yudgnahk/study-compass`, branch `master`; commit per phase after review.
- D9 (2026-12-03): Deploy to Cloudflare approved: account `b6568720b132d6eeefd1dc869fec9ce1` (owns active zone `codience.tech`), domain `study.codience.tech`. Telegram deferred (notify.py dry-run only).

## Phase 1 — Scaffold, schemas, fixtures
- [x] Astro + React + TS + Tailwind scaffold builds (`pnpm run build`)
- [x] `wrangler.jsonc` per SPEC §10 (not deployed)
- [x] Crawler skeleton (`crawler/`, uv, py3.12), Pydantic models for §5 entities
- [x] JSON Schemas generated from models; `validate.py` + tests
- [x] `data/` files: programmes, scholarships, changes (empty), fx.json
- [x] Mock HTML fixtures for tests

## Phase 1b — Source research
- [x] `data/sources.json` (31 sources, 20 master / 11 PhD): verified official URLs (6 countries, §2 subjects), robots.txt checked
- [x] `research/source-candidates.md`: per-page fields available, page type (static/JS), notes

## Phase 2 — UI
- [x] Finance lib (raw/max/net, FX, null-last sort) + unit tests
- [x] Directory `/` + `/programmes/`: filters, 3 independent sorts, query params, mobile
- [x] `/programmes/[id]/` with evidence + calculation details
- [x] `/scholarships/`, `/changes/`, local shortlist

## Phase 3 — Monitoring
- [x] fetch.py (timeout, per-domain serial + delay, retry/backoff, conditional GET, robots; 403/WAF recorded as failed, never bypassed)
- [x] Per-source extract adapters: 8 programmes / 9 sources (`crawler/adapters/`, one module + fixture + test each)
  - AU: `au_uq_mds` (UQ MDS), `au_anu_mmlcv` (ANU MMLCV), `au_adelaide_maiml` (Adelaide MAIML)
  - NZ: `nz_auckland_mds` (Auckland MDataSc), `nz_auckland_phd` (Auckland PhD, doctoral fees)
  - NL/IE/DE: `nl_rug_cs` (Groningen CS), `ie_ucc_business_analytics` (UCC), `de_mannheim_mmds` + `de_mannheim_tuition` (Mannheim, two sources merged into one programme)
  - Not crawlable from httpx at last run: UQ (403 from its WAF on robots.txt/pages), ANU (site redirect loop to its error page)
- [x] Evidence validation; failure preserves data; stale marking (STALE_AFTER_DAYS=7); 404/410 and "discontinued" pages = removed, not failed
- [x] diff.py deterministic change events, no duplicates on re-run; bounded feed (200) in data/changes.json
- [x] main.py CLI (`--dry-run`, `--only`), SEK/DKK/NOK added to currency allowlist (no FX rates, converts to null)
- [x] Real crawl run once; `data/programmes.json` written (6 records)

## Phase 4 — CI/CD + alerts (code only, per D5)
- [x] monitor.yml / discover.yml / deploy.yml / ci.yml, shared concurrency, least privilege (YAML parsed only; first real run pending)
- [x] `CLOUDFLARE_ACCOUNT_ID` secret set; `CLOUDFLARE_API_TOKEN` set; CI deploy verified (run 47093389264)
- [x] First manual deploy live at https://study.codience.tech (2026-12-03, 6 programmes)
- [x] CI deploy with CLOUDFLARE_API_TOKEN/ACCOUNT_ID secrets
- [ ] (deferred) notify.py Telegram with dry-run, dedupe, delivery state, reminders, digest

## Wave in progress
- Adapters AU/NZ (9 sources), adapters Europe (13 sources), Phase 4 workflows + discovery + `stacking_allowed` + README

## Follow-ups (consolidation wave)
- [x] Scholarship pipeline: `scholarship` facts, `merge_scholarship.py`, `diff_scholarship`, `scholarships.json` write path; adapters need `SCHOLARSHIP` (or `IDENTITY`, or both). Adapters: Adelaide, Sydney RTP, Auckland doctoral, Canterbury doctoral, KU Leuven fee waiver
- [x] UNSW MIT: record id/academic_year now 2026 (registry related_ids updated)
- [x] Unchanged fetches age `last_success_at`: monitor.yml also commits sources.json when any last_success_at moved >= 7 days
- [x] Canterbury PhD range stored as `tuition_range_min/max`, `tuition_raw` null
- [x] Confirmed zero tuition (Aalto), `tuition_academic_year`, `other_fees` (UL levy), `tuition_note` (PoliMi max band), unknown fee basis (KU Leuven), shared Belgian-number/US-date parsers
- [x] Workflow actions bumped (checkout v7, setup-node v7, setup-uv v10.4.2; setup-uv has no floating major tag)
- [ ] TUM tuition stays unimplemented: the fee page gives only "usually 4,000 or 6,000 euros" for all master's programmes, no Informatics figure
- [ ] UQ MDS still blocked by its WAF (robots.txt 403)
- [ ] Other adapters with `assumed_basis` (UCC, RuG, UL) still need the basis from the page or "unknown"

## Status 2026-12-03
- Live: 20 programmes (14 master / 6 PhD), 5 scholarships; auto-deploy on push verified; monitor dry-run on CI verified (sources unchanged → no extraction).
- Not done: visual QA desktop/mobile, independent code review, registry expansion (7 queued candidates), Telegram (deferred), AUD/SEK FX rates.

## Wave: consultant leads (2026-12-03)
- D11 (2026-12-03): Kelvin approved rendering WAF-protected official pages with a real headless Chromium (no stealth/fingerprint spoofing, no CAPTCHA solving, no proxy rotation), low frequency, robots.txt honoured when readable. CAPTCHA → manual evidence entry.
- D10: Kelvin's consultant files (NZ business PDF, AI/ML EU+NZ docx) live in gitignored `research/private/`; used as leads + cross-check only, never published or used as evidence.
- [ ] Core: multi-programme adapters (one source → many programmes)
- [ ] Research NZ business leads → research/new-sources-nz-business.json
- [ ] Research AI/ML EU+NZ leads → research/new-sources-ai-ml.json
- [x] Core follow-ups from NZ business adapters (2026-12-03): PDF fetch (robots-respecting, size-capped, pinned pypdf; adapters for UC Dean's Award, UC SEA High Achievers, Waikato VCIES regulations); several scholarships per source (`SCHOLARSHIPS`; UC Vietnam page also yields SEA High Achievers); diff tracks eligibility_text/stacking_rules; fee basis per N credits (`per_credits` + `tuition_basis_credits`; Unitec 31,327.20 per 120 cr, estimate only when programme credits are explicit); scholarship multi-deadlines (`deadlines`; Unitec grant intakes, UC SEA closing dates); duration ranges (`duration_months_min/max`; Massey, UC MAFE/MCom); "up to" caps (`amount_is_cap`, `amount_levels`; Waikato VCIES web page 15,000 is text only, regulations give up to 10,000 for postgraduate)
- [ ] Open from that wave: Waikato VCIES trimester cut-offs (30 Nov / 31 May ...) print no year, so no `deadlines` yet; Unitec fee basis stays unverified (basis is on the programme page, fee table prints a bare "$"); SEA/VCIES scholarships are not linked to programmes (pages name no programme)
- [ ] Blocked by WAF (no bypass): AUT, VUW, Lincoln, Otago (+ UQ, TCD, Monash, Melbourne, Bocconi) — Kelvin to choose: alt official sources / manual evidence entries / skip
- [x] NL follow-ups (2026-12-03): Dutch dot-thousands in the shared money parser (TU Delft hand-built Fact removed); merge_scholarship unions deadlines across sources (dedupe by date + label); src-nl-rug-nl-scholarship related_ids -> nl-nl-scholarship (also Canterbury equity page -> nz-canterbury-sea-high-achievers)
- [ ] Open from NL: UU/TU Delft/Radboud deadline pages print no year (no adapter); UvA/VU/Sydney/Adelaide related_ids name programmes with no adapter yet (validate warnings)
- [x] DE/IE follow-ups (2026-12-03): Galway tuition 29,300 + EUR 150 student levy as other_fee (programme page itemises; fee-table total is a note only); `stipend_period` (month|year|total|null) set from pages: Deutschlandstipendium month; Sydney RTP, Auckland doctoral, PoliMi year; Antwerp Master Mind, NL Scholarship total; null where the page states no basis (Canterbury doctoral "per 120 points", UvA AMS, Lazio)
- [x] UCLouvain (2026-12-03): official SINF2M page added (name, 120 credits, 24 months); EU fee 1,194 no longer stored; the page states no non-EU tuition total, so tuition stays null with the 4,175 contribution as other_fee and a note
- [ ] UCLouvain: non-EU tuition total (1,194 + 4,175 = 5,369 per year) is arithmetic the page does not state; confirm with Kelvin before storing it
- [ ] Merge registries, fan out adapters, real crawl, cross-check vs consultant values

## Known assumptions (accepted, labelled unverified)
- UCC/RuG/UL fee basis inferred (12-month programme / single academic-year row / 1-year MSc); stored unverified via `assumed_basis`.

## Phase 5 — Expansion
- [x] discover.py weekly → data/review_queue.json (3 index pages, 7 candidates queued)
- [ ] Expand registry
- [x] README (setup, add source, tests, crawler, deploy, secrets, troubleshooting)

## Blockers (need Kelvin)
- Telegram bot token + channel ID (deferred)
- AUD→VND reference rate (and SEK/DKK/NOK/CHF etc. if those countries are added)

## Feedback 2026-12-03
- [x] Scholarship eligibility scope (`scope_university`/`scope_levels`/`scope_all_programmes`/`competitive`, set by 11 adapters only where the page says it; Massey grant lists degrees so no scope), finance applies explicit ids + scope, "may apply" vs "none found" wording, "Scholarships that may apply" detail section, full country names in the UI, subject chips in table and cards; real crawl, vitest and pytest added
