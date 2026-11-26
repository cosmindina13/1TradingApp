# Sent-i-meter — Assessment (2026-11-24)

## Is there an API? — PARTIAL / unofficial
- `/api` → 200 `{"app":"Global Market Sentiment Meter","status":"ok"}` (health only).
- `/api/tickers` → 200, 20 tickers with price/change/volume (Yahoo-sourced). Market data, NOT sentiment.
- `/api/og/asset/<sym>` + `/api/og/insight/<sym>` → OG social-preview images only.
- NO public docs, NO /openapi.json, /docs = the SPA itself.
- Bundle (main.ef515c90.js, 980KB) contains all logic but only OG endpoints as strings.
- CONCLUSION: **no documented API**. Data is rendered client-side; endpoint is internal/undocumented.
  Scraping the page (browser) works but is fragile. NOT a clean API like Danelfin/Marketaux.

## Metrics available (from live page /asset/AAPL)
- **Composite Sentiment 0-100** (live): AAPL = 53 NEUTRAL.
- **Breakdown (weighted)**: Technical 40% (53), Momentum 20% (69), News 30% (50), Volatility 10% (25).
- **Trend (180d)**: -1.6.
- **Backtest stats**: avg sentiment 180d, price return 180d, sentiment→next-day correlation (0.135).
- **News sentiment**: 0↑ 6= 0↓, 6 headlines.
- **Forecast**: Claude Sonnet 4.5 AI outlook (1-4 weeks).
- Data sources: yfinance + Google News + Claude Sonnet 4.5.

## Quality verdict — UPDATED 2026-11-25: now a working pipeline
`prototype.py:sentimeter()` creates/reuses a Playwriter session, navigates to
`https://sent-i-meter.com/asset/QQQ`, waits 5s, and scrapes composite + label + trend.
Verified: QQQ = 40 NEUTRAL, trend -2.1. Standalone: `python run_sentimeter.py`.
Requires Chrome open with the Playwriter extension connected — that is the only manual step.

## Original verdict (pre-pipeline)
RICH metric set (composite + 4 components + backtest + correlation) — arguably the most
transparent general metric (you SEE the weights). BUT: no API = must scrape the SPA page
per ticker, fragile, and 20-ticker universe only. Not suitable as a clean programmatic
source without a scraper. Best used as a REFERENCE/benchmark, not a data pipeline.

## Comparison (same QQQ/NQ lens)
| Platform | general metrics | API? | NQ | free |
|---|---|---|---|---|
| Danelfin | 5 scores + history | ✅ clean | QQQ | 500/mo |
| StockTwits | 3 crowd | ✅ (unofficial) | QQQ/NDX | soft |
| Sent-i-meter | composite + 4 parts + backtest | ✅ via Playwriter (auto session) | QQQ | free, 20 tickers |
| Marketaux | 1 computed | ✅ | no | 100×3/day |