# News Sentiment — DAILY 2026-11-26

Generated 2026-11-26 18:11 UTC · trigger=run_daily.py · platforms=6

## Platform status

| Platform | Status | Rows | s |
|---|---|---|---|
| danelfin | OK | 1 | 0.2 |
| stocktwits | OK | 3 | 0.6 |
| quotelinks | OK | 1 | 0.3 |
| marketaux | OK | 2 | 0.4 |
| tipranks | OK | 1 | 0.7 |
| sentimeter | OK | 1 | 14.3 |

## Raw metrics

| Platform | Metric | Value |
|---|---|---|
| Danelfin | aiscore / tech / fund / sent / lowrisk | 7 / 6 / 10 / 9 / 6 |
| StockTwits | bullish% (QQQ) | 0.6154 (13 tagged) |
| StockTwits | watchlist_count | 284331 |
| Quotelinks | avg_score | 0.0246 (n=50/50) |
| TipRanks | sentiment / investorScore | VeryNegative / 0.0 |
| Sent-i-meter | composite / trend | None None / None |
| Marketaux | index_pulse | found=0 |
| Marketaux | provenance | found=0 |

## DIVERGENCE (the edge)

**Divergence = 0.8754** — max−min of AI(0.9) / crowd(0.6154 (13 tagged)) / news(0.0246). High = lenses disagree = signal.

All three lenses reported a number — this is a true 3-lens divergence.
## Storage

- JSONL: `data/daily_2026-11-26.jsonl` + per-platform `data/<platform>.jsonl`
- DuckDB: `TradingTools/data/news_sentiment.duckdb` table `sentiment_daily` (upsert per date+platform)
- History-capable platforms only: danelfin, marketaux — the other 4 are today-only and must be logged forward.
