# News-Sentiment Research — Master Document (2026-11-24)

Focus: NQ / US market (not single stocks). Goal: general metrics, few requests,
store in perpetuity. All data below probed LIVE.

## PLATFORMS VISITED

### 1. Marketaux (free token, 100 req/day)
- Aggregates (stats/intraday/trending) = **403 PAID**. Only /news/all free, cap 3 articles/call.
- Metrics: `sentiment_score(-1..+1)`, `match_score`, `industry`, `highlights` per entity/article.
  We COMPUTE `sentiment_avg` + `total_documents` + pos/neg/neu.
- NQ: **not tracked** (equities/ETFs only; QQQ/SPY proxies). No crowd/attention metric.

### 2. StockTwits (free, no key) — RICHEST for NQ
Three general metrics, no article import:
| Metric | Meaning | Example (live) |
|---|---|---|
| bullish% | crowd direction (÷ tagged, suppress <3) | QQQ 0.25 (8 tagged) |
| watchlist_count | attention/interest | QQQ 284,095 |
| trending rank | top-30 hot symbols + sector | DELL, MSTR, HPE... |
Market symbols that work: QQQ, SPY, IWM, NDX, DIA, VIX, ES. NQ=thin(1 tag). YM/US10Y=404.

### 3. Quotelinks (free, no key)
- Per-article `sentiment{score,label}`, 50 items. NO aggregate. Per-article only.

### 4. AlphaVantage (free key, 25/day)
- NEWS_SENTIMENT: per-article + per-ticker. 25 calls/day. Official.

### 5. Danelfin (free key, 500 calls/month, 10/min) — RICHEST
- 5 general scores per ticker (1-10): **aiscore, technical, fundamental, sentiment, low_risk**
  + buy/sell track record. ONE call/ticker. HISTORY included (every past date).
- Whole-market top 100 in ONE call (`/ranking?date=`). Sectors/industries endpoints.
- QQQ live 2026-11-24: aiscore 7, technical 5, fundamental 10, sentiment 9, low_risk 6.
- NQ via QQQ proxy (no futures). Black-box score, no article provenance.

### 6. Sent-i-meter (free, no signup, NO API) — richest but scrape-only
- `/api` health only; `/api/tickers` = 20 tickers price/vol (Yahoo). Sentiment data is
  client-rendered (no documented endpoint). Must scrape SPA per ticker — fragile.
- Metrics (live ^IXIC/Nasdaq): **Composite 0-100**, Technical 40% / Momentum 20% /
  News 30% / Volatility 10%, **Trend 180d** (-10.7), **Sent→next-day corr 0.111**,
  backtest avg/return. Data: yfinance + Google News + Claude Sonnet 4.5.
- Verdict: richest *transparent* metric (see weights), but NO API = manual-check only.

### 7. TipRanks (FREE API via MCP! 50 calls/month, 10/min)
- Website subscription ($7.50/mo) is separate from the API. The API is an MCP server.
- **Free tier: 50 calls/month, 10 rpm, no email verification.** Mint key in 1 HTTP call:
  `POST https://mcp.tipranks.com/dev/api/signup {email,password,accept_terms,label}` → `tr_live_...`
- Endpoint: `https://mcp.tipranks.com/mcp/?apikey=KEY` (MCP protocol, JSON).
- Tools: analyst ratings, **Smart Score (1-10)**, technicals, news, screening, ETFs, forex, crypto.
- Enterprise paid APIs also exist (separate, expensive). Free MCP tier is the viable path.
- NQ: via QQQ/NDX proxy. Analyst-driven = a distinct lens from crowd/AI-score.

## NOT YET VISITED (candidates)
| Platform | Expected general metric | Why next |
|---|---|---|
| StockTitan | AI sentiment + momentum scanner | free, US — last candidate |

## MASTER METRIC TABLE (all platforms, same columns)
| Platform | general_free | metrics available | cap | key | NQ? | reliability |
|---|---|---|---|---|---|---|
| **Danelfin** | ✅ | **5 scores** (AI/tech/fund/sentiment/risk)+history | 500/mo | key | QQQ proxy | official |
| StockTwits | ✅ | bullish%, watchlist_count, trending | soft | none | proxy | unofficial |
| Marketaux | ❌ | sentiment_avg(computed) | 100×3 | token | no | official |
| Quotelinks | ❌ | article score/label | ~2/s | none | no | unofficial |
| AlphaVantage | ⚠️ | article+ticker sentiment | 25/day | key | no | official |
| TipRanks | ✅ | investor sentiment + SmartScore + market perf | 50/mo | key(MCP) | QQQ | official |
| Sent-i-meter | ❌ | composite 0-100 + 4 parts | scrape | none | ^IXIC | unofficial |
| StockTitan | ? | AI sentiment | ? | none | ? | browser |

## RECOMMENDATION
Best free general-metric platform so far: **Danelfin** (5 scores + history + market snapshot).
StockTwits = free crowd workhorse. Marketaux = paid-only AI leg. Next: **Sent-i-meter**
(free, no signup, composite 0-100) as the zero-friction tie-breaker, then TipRanks/StockTitan.