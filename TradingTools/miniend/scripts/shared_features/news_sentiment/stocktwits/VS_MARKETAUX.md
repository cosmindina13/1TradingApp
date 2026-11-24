# StockTwits vs Marketaux — Metric Richness (corrected, live 2026-11-24)

## StockTwits free general metrics (NO article import needed) — 3 of them
1. **bullish%** — crowd sentiment, from tagged posts (entities.sentiment.basic).
   Denominator = `tagged` count. Suppress if tagged < 3.
2. **watchlist_count** — how many users watch the symbol (attention/interest gauge).
   From streams/symbol/<SYM>.json -> symbol.watchlist_count. e.g. QQQ = 284,095.
3. **trending rank** — /trending/symbols.json returns top 30 by activity, each with
   watchlist_count + sector. A market-wide "what's hot right now" general metric.

Endpoints that 404 (do NOT exist): /symbols/<SYM>, /search.

## Marketaux free metrics (per-article, aggregates PAID)
- sentiment_score (-1..+1) per entity per article; we compute sentiment_avg + doc count.
- No crowd/attention metric. No watchlist/trending. Free cap 3 articles/call, 100/day.
- Does NOT track NQ futures (equities/ETFs only; QQQ/SPY are proxies).

## Is Marketaux "better"? — NO, not for NQ. Different axes.
| Axis | Winner |
|---|---|
| Crowd/attention (watchers, trending, bull%) | **StockTwits** (3 metrics, free) |
| AI news sentiment per symbol | **Marketaux** (but per-article, NQ absent) |
| NQ / US-market focus | **StockTwits** (QQQ/NDX/ES/VIX work) |
| History / official API | Marketaux (official) |
| Free general metric without articles | **StockTwits** |

**Verdict:** For NQ/US-market general metrics without importing articles, StockTwits is
RICHER (3 free metrics) and Marketaux is NARROWER (1 computed metric, no NQ). Marketaux
is only "better" if you specifically want AI-scored news text and will pay for aggregates.
Use both as independent legs, but StockTwits is the free workhorse for NQ.