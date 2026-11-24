# News Sentiment — HISTORICAL 2026-09-15

Generated 2026-11-24 23:14 UTC · trigger=run_historical.py --date 2026-09-15

History-capable platforms only (Danelfin years, Marketaux days). StockTwits / Quotelinks / TipRanks / Sent-i-meter are live-only and cannot be backfilled.

## Platform status

| Platform | Status | Rows | s |
|---|---|---|---|
| danelfin | OK | 1 | 0.1 |
| marketaux | OK | 2 | 0.5 |

## Danelfin scores

| Metric | Value |
|---|---|
| aiscore | 5 |
| technical | 2 |
| fundamental | 10 |
| sentiment | 9 |
| low_risk | 6 |

## Marketaux
- **index_pulse**: found=None returned=0
- **provenance**: found=None returned=[]

## DIVERGENCE (2-lens)

**Divergence = None** — Danelfin sentiment norm(0.9) vs Marketaux index pulse(None).

Full 3-lens divergence (AI/crowd/news) is unavailable for past dates; it accumulates forward from run_daily.py.
