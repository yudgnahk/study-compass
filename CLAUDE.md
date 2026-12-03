# Project: study-compass

Free public directory of international Master's programmes, tuition fees, scholarships
and deadlines. `SPEC.md` is the source of truth.

## Stack (planned, SPEC.md §3)
Astro static + React islands + TypeScript + Tailwind | Python 3.12 crawler |
JSON in `data/` | GitHub Actions | Cloudflare Workers Static Assets

## Rules
- Follow the implementation order (SPEC.md §12) and guardrails (§13).
- Never invent programme data or URLs; unknown is `null`, never zero.
- No database, auth, server runtime, paid APIs or subscriptions without approval.
- No production deploy or public alerts until credentials, domain permission and review are confirmed.
- No private family profiles or original private documents in this repo.
