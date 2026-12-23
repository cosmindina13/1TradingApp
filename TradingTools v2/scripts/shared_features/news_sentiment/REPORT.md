# News Sentiment — DAILY 2026-12-08

Generated 2026-12-08 20:03 UTC · trigger=run_daily.py · platforms=6

## Platform status

| Platform | Status | Rows | s |
|---|---|---|---|
| danelfin | OK | 1 | 0.3 |
| stocktwits | OK | 3 | 67.0 |
| quotelinks | OK | 1 | 0.4 |
| marketaux | OK | 2 | 0.6 |
| tipranks | OK | 1 | 0.7 |
| sentimeter | OK | 1 | 4.4 |

## Raw metrics

| Platform | Metric | Value |
|---|---|---|
| Danelfin | aiscore / tech / fund / sent / lowrisk | 7 / 7 / 7 / 9 / 6 |
| StockTwits | bullish% (QQQ) | UNAVAILABLE (HTTP 403) |
| StockTwits | watchlist_count | None |
| Quotelinks | avg_score | 0.0038 (n=50/50) |
| TipRanks | sentiment / investorScore | VeryPositive / 0.6169 |
| Sent-i-meter | composite / trend | None None / None |
| Marketaux | index_pulse | found=0 |
| Marketaux | provenance | found=0 |

## DIVERGENCE (the edge)

**Divergence = 0.8962** — max−min of AI(0.9) / crowd(UNAVAILABLE (HTTP 403)) / news(0.0038). High = lenses disagree = signal.

**Caveat:** a lens marked UNAVAILABLE or LOW_SAMPLE is MISSING from the max−min, so divergence is computed on fewer lenses than the label implies. Treat it as a 2-lens read until every leg reports a number.
## Storage

- JSONL: `data/daily_2026-12-08.jsonl` + per-platform `data/<platform>.jsonl`
- DuckDB: `TradingTools v2/data/duckdb/news_sentiment.duckdb` table `sentiment_daily` (upsert per date+platform)
- History-capable platforms only: danelfin, marketaux — the other 4 are today-only and must be logged forward.
