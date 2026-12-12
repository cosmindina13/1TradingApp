# News Sentiment — DAILY 2026-12-10

Generated 2026-12-10 02:57 UTC · trigger=run_daily.py · platforms=6

## Platform status

| Platform | Status | Rows | s |
|---|---|---|---|
| danelfin | OK | 1 | 0.2 |
| stocktwits | OK | 3 | 0.8 |
| quotelinks | OK | 1 | 0.1 |
| marketaux | OK | 2 | 0.4 |
| tipranks | OK | 1 | 1.3 |
| sentimeter | OK | 1 | 0.7 |

## Raw metrics

| Platform | Metric | Value |
|---|---|---|
| Danelfin | aiscore / tech / fund / sent / lowrisk | 5 / 2 / 10 / 9 / 6 |
| StockTwits | bullish% (QQQ) | 0.4545 (11 tagged) |
| StockTwits | watchlist_count | 284974 |
| Quotelinks | avg_score | 0.0046 (n=50/50) |
| TipRanks | sentiment / investorScore | VeryPositive / 0.6383 |
| Sent-i-meter | composite / trend | 50.10660651665454 Neutral / None |
| Marketaux | index_pulse | found=0 |
| Marketaux | provenance | found=0 |

## DIVERGENCE (the edge)

**Divergence = 0.8954** — max−min of AI(0.9) / crowd(0.4545 (11 tagged)) / news(0.0046). High = lenses disagree = signal.

All three lenses reported a number — this is a true 3-lens divergence.
## Storage

- JSONL: `data/daily_2026-12-10.jsonl` + per-platform `data/<platform>.jsonl`
- DuckDB: `TradingTools/data/news_sentiment.duckdb` table `sentiment_daily` (upsert per date+platform)
- History-capable platforms only: danelfin, marketaux — the other 4 are today-only and must be logged forward.
