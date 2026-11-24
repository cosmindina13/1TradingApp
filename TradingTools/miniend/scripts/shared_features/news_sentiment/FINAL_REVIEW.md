# FINAL REVIEW — Notes.md checklist (2026-11-24)

## The final review items (from Notes.md) — status
| # | Item | Status | Where |
|---|---|---|---|
| 1 | Script to run Playwriter (no manual Sent-i-meter) | ✅ DONE | prototype.py `sentimeter()` uses playwriter.cmd |
| 2 | A place in the DB for all of them | ⚠️ JSONL now, DuckDB next | data/*.jsonl → needs DuckDB |
| 3 | Decide \scripts vs \shared_features | ✅ DECIDED: shared_features/news_sentiment/ | (it's a shared capability) |
| 4a | Daily version, all platforms, on-demand | ✅ DONE | prototype.py --date <today> |
| 4b | Historical version, limited info | ⚠️ partial (Danelfin+Marketaux only) | HISTORY_REACH.md |
| 5 | Marketaux custom source filter (incomplete, adjust later) | ✅ DOCUMENTED | marketaux/SOURCES.md + FILTER_STRATEGY.md |
| 6 | Condensed research so we don't redo it | ✅ DONE | RESEARCH.md + NOT_LIKELY.md + FINAL_METRICS.md |
| 7 | Future: 7-day averages for missing days | 📝 NOTED | future work |

## Verdict: 5.5 of 7 done, 2 need a small next step
- DONE: Playwriter script, location decided, daily version, source filter doc, condensed research.
- TODO: (2) DuckDB storage, (4b) historical version (limited to Danelfin+Marketaux).
- Future: 7-day rolling averages.

## The condensed research (so we never redo it)
- 9 platforms probed. KEEP: Danelfin (5 scores, 500/mo, years history), StockTwits (3 crowd,
  free), Quotelinks (50 articles/call, free), Marketaux (provenance+days, filtered),
  TipRanks (1/day contrarian, 50/mo), Sent-i-meter (composite, 8mo, Playwriter scrape).
- DROP: AlphaVantage (premium news), StockTitan (no API), Sentimentick/TradingView (not needed).
- ~31 metrics/day, ~11-16 calls + 1 scrape. NQ = QQQ proxy.
- Edge = divergence (AI vs crowd vs news) + provenance, not any single average.

## Files (all in shared_features/news_sentiment/)
RESEARCH.md · FINAL_METRICS.md · METRIC_TALLY.md · STACK.md · NOT_LIKELY.md ·
HISTORY_REACH.md · PROTOCOL.md · prototype.py · REPORT.md · data/*.jsonl ·
marketaux/ (OPTIONS, SOURCES, FILTER_STRATEGY, VS_STOCKTWITS) · danelfin/ · stocktwits/ ·
tipranks/ (OPTIONS, BUDGET_ANALYSIS) · sentimeter/ · alphavantage/ · stocktitan/ · quotelinks via prototype.