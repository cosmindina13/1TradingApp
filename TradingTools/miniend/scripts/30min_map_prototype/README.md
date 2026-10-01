# 30min_map_prototype — market-wide, NOT a section

**Status: PROTOTYPE. Claims no section, feeds no section, is cited by no
section's report.**

## The link rule

> No section may reference this prototype until a correlation here survives
> the null model. Linking before that would make a coincidence permanent and
> force the next reader to explain it forever.

The `_prototype` suffix in the folder name exists to make that structural
rather than a promise. If a section ever cites this, that rule was broken.

## What it is

The user's idea 2: map every 30-minute block from 06:00 to 13:30, give each
one a direction and a strength, then test whether one block predicts the
next — the "market tempo" hypothesis.

## What it is not

- Not owned by any time-window section.
- Not predictive. It is an association study on 17 sessions.
- Not extended to 14:30 — `market_features_30m` stops at 13:30 and
  extending it would rebuild a closed section's verified artifact.

## Design decisions that are not optional

| decision | why |
|---|---|
| **Day-relative strength** = \|net\| / sum(\|net\|) over that session's own grid | A fixed POINTS cut partitions the sample into buzzy days and dead days. 20 points is a lot on a slow day and nothing on a violent one. |
| **Shift/rotate null, not 50%** | Real tape is not independent block to block. A trending day makes neighbours agree for boring reasons. The null rotates each day's block sequence, preserving autocorrelation and day trend while destroying block alignment. |
| **Ladder published, never a chosen value** | The strength cut is not a measured quantity. At 0.35 there are **zero** qualifying blocks — reported as a blank, not a zero. |
| **"Adjusted block" read as a lag** | The brief's 9:30-adjusted-of-10:00–11:30 is a one-block transition on the existing grid. No new feature table required. |
| **The JSON keeps every block** | net, range, efficiency, volume, strength, class — so a future filter is a re-slice, not a rescan. |

## Result as of 2026-09-30

**The tempo hypothesis is NOT supported.**

- lag 1: 47.9% agreement — inside the null
- lag 2: 56.2% (123/219) — **P=0.289**, an apparent first-pass win that did
  not replicate under more trials
- lag 3: 50.5% — inside the null
- per-block UP balance: 29%–65%, no directional bias
- strong-block continuation: **n=4**, unanswerable

A negative result, and a complete one. The null was built in from the start
rather than added after a number looked interesting — which is the only
reason this was caught.

## Commands

```bash
cd E:/1TradingApp/TradingTools/miniend/scripts/30min_map_prototype
"E:/1TradingApp/.venv/Scripts/python.exe" scan_30min_map.py
"E:/1TradingApp/.venv/Scripts/python.exe" render_30min_map_report.py
```

- Authority: `findings/30min_map.json`
- Generated report: `reports/30min_map.md` (never hand-edited)
- Source data: `market_features_30m` in
  `E:/1TradingApp/TradingTools/data/replaydata.duckdb`

## Reading the report

1. **Verdict table** — the whole answer in five rows.
2. **§3** — why the lag-2 result evaporated when retested with more trials.
3. **§4** — the 100% cell that is actually 4 observations, and why it is not
   a finding.
4. **§6** — limits. Read before quoting anything.
