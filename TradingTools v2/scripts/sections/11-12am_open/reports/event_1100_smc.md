# Tool 3 — `event_1100_smc` — structure breaks (BOS / CHOCH)

**Independent of the atom census. Shares no threshold with it.**

**Status: possible GLOBAL/SHARED tool — verify whether a shared SMC/structure implementation already exists before promoting this section-local copy.**

| | |
|---|---|
| Engine | `pyvsmc` 0.3.7 (MIT) via `shared/smc_pyvsmc_package.py` |
| Data | `replaydata.duckdb`, `bars_1min`, NQ, 10:40–12:30 |
| Window | 10:40–12:30 scan, 11:00–12:00 tagged as in-frame |
| Break rule | `close` — a level must be **closed** through, not wicked |
| Scale knob | `window_size` (fractal lookback) |

## Why this tool exists at all

Every other tool in this section is **retrospective** — it describes a
stretch of bars *after* the fact. This one reports the **bar at which
the market actually broke structure**, which is the only signal we have
that answers "is a leg starting right now?"

That was the open problem in `what_i_noticed.md` §5. If these breaks
land where the turn is visible on the chart, the retrospective tools
gain a real-time trigger. If they do not, we drop the idea.

> **This is a test of that idea, not a finding.** n is small and every
> day here is a *named* example day — falsification only.

## Cross-day summary (window=2)

| date | bars | swings | BOS bull | BOS bear | CHOCH bull | CHOCH bear | total |
|---|---:|---:|---|---|---|---|---:|
| 2026-07-30 | 110 | 31 | 5 (4.5%) | 1 (0.9%) | 2 (1.8%) | 1 (0.9%) | 9 |
| 2026-08-03 | 110 | 31 | 1 (0.9%) | 6 (5.5%) | 3 (2.7%) | 3 (2.7%) | 13 |
| 2026-08-04 | 110 | 27 | 3 (2.7%) | 1 (0.9%) | 1 (0.9%) | 1 (0.9%) | 6 |
| 2026-08-06 | 110 | 27 | 4 (3.6%) | 0 (0.0%) | 4 (3.6%) | 4 (3.6%) | 12 |
| 2026-08-07 | 110 | 32 | 2 (1.8%) | 6 (5.5%) | 2 (1.8%) | 1 (0.9%) | 11 |
| 2026-08-10 | 110 | 23 | 3 (2.7%) | 2 (1.8%) | 2 (1.8%) | 2 (1.8%) | 9 |
| 2026-08-12 | 110 | 33 | 2 (1.8%) | 2 (1.8%) | 3 (2.7%) | 3 (2.7%) | 10 |
| 2026-08-13 | 110 | 34 | 4 (3.6%) | 3 (2.7%) | 2 (1.8%) | 3 (2.7%) | 12 |
| 2026-08-14 | 110 | 28 | 4 (3.6%) | 2 (1.8%) | 1 (0.9%) | 2 (1.8%) | 9 |
| 2026-08-17 | 110 | 32 | 3 (2.7%) | 1 (0.9%) | 2 (1.8%) | 3 (2.7%) | 9 |
| 2026-08-18 | 110 | 32 | 1 (0.9%) | 4 (3.6%) | 4 (3.6%) | 4 (3.6%) | 13 |
| 2026-08-19 | 110 | 30 | 2 (1.8%) | 4 (3.6%) | 4 (3.6%) | 3 (2.7%) | 13 |
| 2026-08-20 | 110 | 26 | 3 (2.7%) | 2 (1.8%) | 1 (0.9%) | 2 (1.8%) | 8 |
| 2026-08-21 | 110 | 26 | 4 (3.6%) | 3 (2.7%) | 2 (1.8%) | 2 (1.8%) | 11 |
| 2026-09-01 | 110 | 31 | 2 (1.8%) | 1 (0.9%) | 0 (0.0%) | 1 (0.9%) | 4 |
| 2026-09-02 | 110 | 31 | 3 (2.7%) | 0 (0.0%) | 2 (1.8%) | 2 (1.8%) | 7 |
| 2026-09-15 | 110 | 28 | 8 (7.3%) | 1 (0.9%) | 0 (0.0%) | 1 (0.9%) | 10 |
| 2026-11-24 | 110 | 23 | 0 (0.0%) | 3 (2.7%) | 1 (0.9%) | 1 (0.9%) | 5 |
| 2026-11-25 | 110 | 25 | 0 (0.0%) | 5 (4.5%) | 3 (2.7%) | 2 (1.8%) | 10 |
| 2026-11-26 | 110 | 27 | 6 (5.5%) | 0 (0.0%) | 2 (1.8%) | 2 (1.8%) | 10 |
| 2026-11-27 | 110 | 29 | 1 (0.9%) | 4 (3.6%) | 2 (1.8%) | 2 (1.8%) | 9 |

### How to read these columns

```
swings        = swing highs + swing lows found (the turning points)
BOS bull      = upward breaks, trend CONTINUING
BOS bear      = downward breaks, trend CONTINUING
CHOCH bull    = upward breaks AGAINST a downtrend -> the trend FLIPPED
CHOCH bear    = downward breaks AGAINST an uptrend -> the trend FLIPPED
total         = every event above combined
```

**A BOS means the trend kept going. A CHOCH means the trend turned.**
If you only care about reversals, read the two CHOCH columns.

Rates below are printed as `n events (x.x% of scanned bars)`. A rate is
NEVER events per single bar — the percentage is of the whole scan window.
n is far below 30, so **nothing here is a recurrence claim.**

One worked example follows — `2026-08-18`. Every other session's
block is the same shape and lives in `findings/event_1100_smc.json`.

## 2026-08-18

- 110 bars, 10:40–12:30

### Rate across the fractal window ladder

| window | swings | BOS bull | BOS bear | CHOCH bull | CHOCH bear | total | in-frame |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 51 | 2 | 5 | 5 | 5 | 17 | 10 |
| 2 | 32 | 1 | 4 | 4 | 4 | 13 | 7 |
| 3 | 23 | 2 | 2 | 2 | 1 | 7 | 4 |
| 5 | 13 | 3 | 0 | 0 | 0 | 3 | 2 |

Larger `window` = coarser structure. Read the whole ladder, not one row.

`in-frame` column: **Y** = the break happened between 11:00 and 12:00,
inside the section we actually measure. **.** = it happened in the scan
context (10:40-11:00 or 12:00-12:30), outside the section but kept so you
can see what led into it.

<details><summary>Every break at window=2, in time order</summary>

| # | time | event | level | in-frame |
|---:|---|---|---:|---|
| 1 | 10:51 | BOS bear | 29695.00 | . |
| 2 | 10:56 | CHOCH bull | 29724.00 | . |
| 3 | 11:11 | CHOCH bear | 29723.50 | Y |
| 4 | 11:19 | BOS bear | 29717.00 | Y |
| 5 | 11:25 | BOS bear | 29707.75 | Y |
| 6 | 11:28 | CHOCH bull | 29718.50 | Y |
| 7 | 11:41 | CHOCH bear | 29732.25 | Y |
| 8 | 11:48 | CHOCH bull | 29746.50 | Y |
| 9 | 11:57 | CHOCH bear | 29743.00 | Y |
| 10 | 12:01 | CHOCH bull | 29751.00 | . |
| 11 | 12:10 | BOS bull | 29767.25 | . |
| 12 | 12:21 | CHOCH bear | 29761.25 | . |
| 13 | 12:23 | BOS bear | 29761.25 | . |

</details>

Full per-session rates for every session are in `findings/event_1100_smc.json`; request a date to have it rendered.

## What to verify against the chart

- Do the breaks land where you see the turn?
- **Especially the in-frame ones** — 11:00 to 12:00 is the section.
- Is a CHOCH earlier than your own read of the turn? That is the only
  thing that makes this worth having.
- Where it fires early and wrongly, is `break_mode="close"` the wrong
  setting, or is `window` too small?

## Known limits

1. **No clock, no context.** pyvsmc never sees 11:00, the date, or the
   day before. Every window and tag here is ours.
2. **No day-relative yardstick.** It has no notion of what 'a big move'
   means today, so it cannot be trusted across a violent and a quiet day
   without the census's relative measures.
3. **Not a strategy.** It labels bars. It has no opinion about edges,
   entries or direction bias, and neither should anyone read into it.
4. **Still no candles at 11:20 or 11:30 are explained by this.** It finds
   breaks, not causes.

