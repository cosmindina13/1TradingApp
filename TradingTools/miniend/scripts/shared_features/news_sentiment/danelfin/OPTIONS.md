# Danelfin — Live Assessment (2026-11-24)

Base: https://apirest.danelfin.com · auth: `x-api-key` header · free: 500 calls/month, 10/min.

## THE RICHEST free general metrics of any platform so far — 5 scores per ticker (1-10)
| Score | Meaning |
|---|---|
| **aiscore** | overall AI ranking |
| **technical** | technical analysis rating |
| **fundamental** | fundamental rating |
| **sentiment** | market sentiment rating |
| **low_risk** | risk rating |
Plus: buy_track_record / sell_track_record (proven signals, bool).

## Why it beats the others for NQ/US-market
- **5 general metrics in ONE call per ticker** (vs Marketaux 1 computed, StockTwits 3 crowd).
- **HISTORY** — a ticker call returns every past date's scores (backtest-ready). Others = today only.
- **Whole-market top 100 in ONE call** (`/ranking?date=`) — a true general market snapshot.
- QQQ (NQ proxy) LIVE 2026-11-24: aiscore 7, technical 5, fundamental 10, **sentiment 9**, low_risk 6.
- Free 500/month is plenty for a daily watchlist (20 symbols × 20 days = 400).

## Endpoints
- `/ranking` (ticker OR date; filters: aiscore_min, sentiment_min, sector, asset, fields)
- `/sectors`, `/industries` (slugs)
- v3: `/trade-ideas`, `/best-stocks`, `/trading-parameters`, `/price-forecasts`, `/track-record`

## Quality verdict
HIGHEST quality free general metric so far: 5 orthogonal scores + history + market-wide
snapshot. Only "better" caveat: it's a black-box 1-10 score (no article provenance), and
it's equities/ETFs (QQQ proxy for NQ, no futures). Sentiment sub-score is the direct
 analogue to what we wanted from Marketaux — but free and pre-computed.

## Comparison vs others (same QQQ target)
| Platform | #general metrics | history | NQ | free cap |
|---|---|---|---|---|
| **Danelfin** | **5** | ✅ | QQQ proxy | 500/mo |
| StockTwits | 3 (crowd) | ❌ | QQQ/NDX | soft |
| Marketaux | 1 (computed) | ❌ | no | 100×3/day |
| Quotelinks | 0 | ❌ | no | ~2/s |
| AlphaVantage | 1/ticker | ❌ | no | 25/day |