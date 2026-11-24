# STACK LOCKED — 6 platforms, ~31 metrics/day (2026-11-24)

All 6 platforms run in prototype.py and produce a combined REPORT.md. Verified live.

## Final 6-platform run (2026-11-24)
| Platform | Output | Status |
|---|---|---|
| Danelfin | aiscore7 tech5 fund10 sent9 risk6 | ✅ |
| StockTwits | bullish% 0.4545 (11 tagged), watchlist 284093 | ✅ |
| Quotelinks | avg -0.0114 (50 articles, 7 publishers) | ✅ |
| TipRanks | VeryNegative | ✅ |
| Sent-i-meter | composite 39 NEUTRAL, trend -10.7 | ✅ (Playwriter scrape) |
| Marketaux | found 0 today (news archive lags intraday — expected) | ⚠️ today only |

Divergence = 0.9114 (AI 0.9 vs crowd 0.45 vs news -0.01).

## Notes
- Marketaux 0 for today = its news archive hasn't ingested today's index articles yet;
  use published_after=<yesterday> for a populated pull. Not a bug.
- Sent-i-meter scraper uses full playwriter.cmd path (npm global not on Python PATH).
- Stack spec: STACK.md. Tally: METRIC_TALLY.md (~31 metrics).
- Next: schedule daily run (cron/Task Scheduler) + DuckDB storage for history.