# News Sentiment — HISTORICAL 2026-09-15

Generated 2026-11-25 21:23 UTC · trigger=run_historical.py --date 2026-09-15

History-capable platforms only (Danelfin years, Marketaux days). StockTwits / Quotelinks / TipRanks / Sent-i-meter are live-only and cannot be backfilled.

## Platform status

| Platform | Status | Rows | s |
|---|---|---|---|
| danelfin | OK | 1 | 0.2 |
| marketaux | OK | 2 | 13.2 |

## Danelfin scores

| Metric | Value |
|---|---|
| aiscore | 5 |
| technical | 2 |
| fundamental | 10 |
| sentiment | 9 |
| low_risk | 6 |

## Marketaux
- **index_pulse**: found=291 returned=90 avg_sentiment=0.3336
- **provenance**: found=0 returned=0

## DIVERGENCE (2-lens)

**Divergence = 0.5664** — Danelfin sentiment norm(0.9) vs Marketaux index pulse(0.3336).

Full 3-lens divergence (AI/crowd/news) is unavailable for past dates; it accumulates forward from run_daily.py.
