# NOT-LIKELY Platforms — evaluated but not worth a pipeline (2026-11-24)

These were probed live and rejected as daily data sources. Kept so we don't re-chase them.

## TipRanks — free MCP API, but 50 calls/month is too thin
- Free tier: 50 calls/month, 10 rpm, key via 1 HTTP call (mcp.tipranks.com).
- HARD limits (measured): NO batching (JSON-RPC array → 400), 1 ticker per call,
  1 tool per request. So 50 calls = 50 (tool×ticker) combos, ~1.6/day.
- Fragmented: matching other platforms needs ~5 calls/ticker (sentiment, smartscore,
  technicals, news, market) → 50/mo = 10 refreshes = once/3 days. NOT daily.
- Only 2 market-wide freebies: get_top_smart_score_stocks, get_market_performance.
- VERDICT: use 1 call/day on QQQ (get_investor_sentiment) as a contrarian analyst
  pulse at most. Not a pipeline source. See tipranks/BUDGET_ANALYSIS.md.

## Sent-i-meter — richest metrics but NO API
- Free, no signup, composite 0-100 + 4 weighted parts + 180d trend + backtest corr.
- No documented endpoint; data client-rendered; must scrape SPA per ticker (fragile, 20 tickers).
- VERDICT: manual 30-sec daily glance at ^IXIC trend only. Not programmatic.

## Marketaux (free) — aggregates paid
- Free = per-article only (3/call, 100/day); all aggregate endpoints 403. NQ not tracked.
- VERDICT: only if paid; otherwise per-article → compute own avg (we have the tool).

## Quotelinks — per-article only, no aggregate, unofficial.
## AlphaVantage — 25/day, per-article+ticker, official but tiny quota.

## AlphaVantage — free = price only, NEWS_SENTIMENT is PREMIUM
- Key 5L69LNR70CKYXO6C. Free 25/day, 1 req/s (real, hit fast). 1 function/request, no stacking.
- Free: GLOBAL_QUOTE (10 price fields), MARKET_STATUS. PREMIUM: NEWS_SENTIMENT, TIME_SERIES.
- No news/sentiment free. VERDICT: not viable for sentiment. Price fallback only.

## StockTitan — NO API, web-only, rate-limited
- No /api (404), no developer docs; free = web news feed (AI sentiment, momentum scanner).
- Aggressive 429s. VERDICT: not viable programmatically. Manual glance only.

## Still worth it (the keepers)
- Danelfin (500/mo, 5 scores + history) — core.
- StockTwits (free, 3 crowd metrics) — core crowd leg.
- TipRanks 1/day QQQ — optional contrarian.
- Sent-i-meter — manual context.