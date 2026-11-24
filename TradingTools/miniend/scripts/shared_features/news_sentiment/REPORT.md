# News Sentiment — DAILY 2026-11-24

Generated 2026-11-24 23:22 UTC · trigger=run_daily.py · platforms=6

## Platform status

| Platform | Status | Rows | s |
|---|---|---|---|
| danelfin | OK | 1 | 0.2 |
| stocktwits | OK | 3 | 0.6 |
| quotelinks | OK | 1 | 0.3 |
| marketaux | OK | 2 | 0.4 |
| tipranks | OK | 1 | 0.3 |
| sentimeter | OK | 1 | 0.6 |

## Raw metrics

| Platform | Metric | Value |
|---|---|---|
| Danelfin | aiscore / tech / fund / sent / lowrisk | 7 / 5 / 10 / 9 / 6 |
| StockTwits | bullish% (QQQ) | 0.6667 (tagged 9) |
| StockTwits | watchlist_count | 284094 |
| Quotelinks | avg_score | -0.0114 (n=50/50) |
| TipRanks | sentiment / investorScore | VeryNegative / 0.0 |
| Sent-i-meter | composite / trend | 39 NEUTRAL / -10.7 |
| Marketaux | index_pulse | found=None |
| Marketaux | provenance | found=None |

## DIVERGENCE (the edge)

**Divergence = 0.9114** — max−min of AI(0.9) / crowd(0.6667) / news(-0.0114). High = lenses disagree = signal.

## Storage

- JSONL: `data/daily_2026-11-24.jsonl` + per-platform `data/<platform>.jsonl`
- DuckDB: `news_sentiment.duckdb` table `sentiment_daily` (upsert per date+platform)
- History-capable platforms only: danelfin, marketaux — the other 4 are today-only and must be logged forward.
