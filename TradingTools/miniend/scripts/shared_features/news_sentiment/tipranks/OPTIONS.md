# TipRanks — Live Assessment (2026-11-24)

## API: YES, free tier via MCP server
- Endpoint: `https://mcp.tipranks.com/mcp/?apikey=tr_live_...` (MCP JSON-RPC over SSE).
- Free: **50 calls/month, 10 rpm**, no email verification. Key minted in 1 HTTP call.
- 70+ read-only tools (ratings, Smart Score, sentiment, technicals, news, ETFs, forex, crypto, options, insider, hedge funds, economic calendar).
- Website $7.50/mo is SEPARATE (that's the UI). Enterprise APIs separate/expensive.

## General metrics for NQ (QQQ proxy) — live
| Tool | Metric | QQQ value |
|---|---|---|
| get_investor_sentiment | sentiment label + investorScore | **VeryNegative**, score 0.0 |
| get_investor_sentiment | portfolios holding / total | 85,247 / 884,468 |
| get_top_smart_score_stocks | Smart Score 1-10 ranking | AMZN 10, LLY 10, CSCO 10... |
| get_market_performance | US market avg returns by sector | 13,605 stocks, avgMonth +1.2% |
| get_technical_analysis | technicals (tickers=) | (needs tickers param) |
| get_bulls_bears_summary | analyst bull/bear | 404 for QQQ (use stock not ETF) |

## Quality verdict
RICH — analyst sentiment (VeryNegative for QQQ is a strong contrarian/positioning signal),
Smart Score, market-wide performance, 70+ tools. Free 50/month is tight but enough for a
daily QQQ snapshot (50/month ≈ 1.6/day). Distinct lens: **analyst/institutional positioning**
vs crowd (StockTwits) vs AI-score (Danelfin) vs news (Marketaux).

## Comparison (QQQ target)
| Platform | general metrics | free cap | NQ | lens |
|---|---|---|---|---|
| Danelfin | 5 scores + history | 500/mo | QQQ | AI multi-score |
| TipRanks | sentiment + SmartScore + market perf | 50/mo | QQQ | analyst/institutional |
| StockTwits | bullish% + watchers + trending | soft | QQQ/NDX | crowd |
| Sent-i-meter | composite + 4 parts | scrape | ^IXIC | blended (manual) |
| Marketaux | 1 computed | 100×3/day | no | news AI (paid agg) |