# How far back can each platform go? (live 2026-11-24)

## Short answer
- **Danelfin**: YEARS back (every historical date's scores). ✅ full history.
- **Marketaux**: ~days back via `published_after`/`published_before` (news archive). ✅ few days.
- **StockTwits**: ~hours back only (cursor `max` pages backward, but shallow — 30 msgs/page,
  reached only ~2h in 4 pages). ❌ effectively today.
- **Quotelinks**: TODAY ONLY. No archive endpoint (/archive 404), `date=` param ignored
  (returns latest 50 regardless). ❌ today only.
- **TipRanks**: market data tools have history; sentiment is current snapshot. ⚠️ mostly today.

## Measured
| Platform | Back-reach | How |
|---|---|---|
| Danelfin | years | date param per ticker |
| Marketaux | days | published_after / published_before |
| StockTwits | ~2h (today) | cursor max paging, 30/page, shallow |
| Quotelinks | today | no archive, date= ignored |
| TipRanks | today (snapshot) | get_investor_sentiment = current |

## Sent-i-meter (browser) — HAS HISTORY (1M/3M/6M/1Y backtest chart)
- The ^IXIC page shows "Sentiment vs Price · Backtest" with 1M/3M/6M/1Y ranges; x-axis
  labels go back to 2026-03-26 (~8 months). So it DOES offer historical sentiment.
- BUT: no API — history is only viewable in the browser (scrape the chart/series, fragile).
- 180D trend + avg sentiment + sent→next-day corr are computed FROM that history.
- VERDICT: historical data EXISTS (months back) but browser-only, no programmatic access.

## Consequence for backtesting
- A multi-platform DIVERGENCE backtest is only possible for **Danelfin + Marketaux** (the
  two with history). StockTwits/Quotelinks/TipRanks = live-only → can only be logged going
  forward, not backfilled.
- To build a divergence history: **start logging daily from today** (all 5), and use
  Danelfin+Marketaux for any historical divergence study now.

## VERDICT
Not "today only" for all — Danelfin (years) + Marketaux (days) give real history. But the
crowd/news lenses (StockTwits, Quotelinks) are live-only. So: log daily forward, backtest
AI+news historically, and the full 5-lens divergence accumulates from today onward.