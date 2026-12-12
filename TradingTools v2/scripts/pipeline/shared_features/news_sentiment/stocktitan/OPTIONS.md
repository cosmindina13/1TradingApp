# StockTitan — Assessment (2026-11-24)

## API? NO.
- No /api endpoints (all 404). robots.txt has no api path. Homepage "api" hit = JS internals only.
- Aggressive rate-limiting (sitemap.xml → 429 RATE_LIMITED on first try).
- Free version = web news feed only (AI-scored sentiment per article, momentum scanner, charts).
- No documented developer/API access. Login = website account, not API.

## Metrics (free web UI only)
- AI sentiment per article, momentum scanner, charts — all behind the web UI, no programmatic access.
- Would require scraping (fragile, rate-limited).

## VERDICT: NOT viable as a data source. Web-only, no API, rate-limited.
Manual glance at most; not a pipeline. Add to NOT_LIKELY.