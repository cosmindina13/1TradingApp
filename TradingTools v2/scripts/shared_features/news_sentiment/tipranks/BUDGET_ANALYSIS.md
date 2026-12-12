# TipRanks 50-call Budget — Coverage Analysis (2026-11-24)

## Hard constraints (measured)
- **No batching**: JSON-RPC batch array → 400. 1 tool = 1 HTTP request.
- **1 ticker per call**: get_investor_sentiment takes a single `ticker` string; comma/list → 404/validation error.
- So 50 calls/month = 50 (tool × ticker) combinations TOTAL. ~1.6/day.
- `get_my_usage` is FREE (doesn't count). `get_top_smart_score_stocks` / `get_market_performance`
  are MARKET-WIDE (1 call = whole market, no ticker needed) — the only "general" freebies.

## Does 1 request cover what other platforms give? NO — fragmented.
Each TipRanks tool = ONE lens. To match the others you'd need:
| Want (from other platforms) | TipRanks tool | calls/ticker |
|---|---|---|
| analyst sentiment (vs StockTwits crowd) | get_investor_sentiment | 1 |
| Smart Score 1-10 (vs Danelfin aiscore) | get_top_smart_score_stocks (market) OR per-ticker via get_assets_data | 1 |
| technicals (vs Danelfin technical) | get_technical_analysis | 1 |
| news (vs Marketaux) | get_assets_news | 1 |
| market overview (vs Danelfin top100) | get_market_performance | 1 (market-wide) |

**5 lenses × 1 ticker = 5 calls per ticker per refresh.** 50/mo ÷ 5 = **10 refreshes/month** for ONE ticker (QQQ). That's ~1 refresh every 3 days — NOT daily.

## Verdict
- **NOT worth it as a daily pipeline.** 50 calls is a "check QQQ once every 3 days" budget, not daily.
- Only 2 calls are "general" (market-wide): get_top_smart_score_stocks + get_market_performance.
  Those 2 give a market snapshot for 2 calls — the rest is per-ticker and burns budget fast.
- **Best use**: spend 2 calls/month on the market-wide Smart Score + market performance (general
  market pulse), and skip per-ticker (Danelfin/StockTwits already cover QQQ daily free).
- If you want daily TipRanks analyst sentiment on QQQ: 1 call/day = 30/mo, leaving 20 for
  occasional deep-dives. That's the ONLY sustainable daily pattern (single lens, single ticker).

## Recommendation
Use TipRanks for what it's uniquely good at — **analyst/institutional positioning** — ONE
call/day on QQQ (get_investor_sentiment). Treat the other 49 tools as occasional, not daily.
Do NOT try to make TipRanks a full-pipeline source; it's a once-daily contrarian indicator.