# Tool 2 — `event_1100_ladder` — Stage 1 qualitative census

**Read this before trusting any number below.**

| | |
|---|---|
| Status | **PROVISIONAL.** Thresholds are first estimates, never calibrated |
| Days | Named example days. Per `PLAN.md` §4 these can **falsify** only — they cannot calibrate |
| n | Small. Descriptive only; **no recurrence claim at n<30** |
| Source | `replaydata.duckdb`, `bars_1min`, NQ |
| Scan window | 10:40–12:30 UTC, half-open. Frame 11:00–12:00 tagged separately |

## What this tool measures

Every 1-minute bar gets one of four **atoms**, then consecutive equal atoms
are merged into **segments**, then segments are composed into named shapes.

| Atom | Meaning |
|---|---|
| `LEG_UP` / `LEG_DOWN` | travelled and kept it — directional |
| `CONFLICT` | travelled a lot, gave most of it back — a fight with no winner |
| `FLAT` | barely travelled **relative to this day** |

Two independent axes, never one combined number:

```
CONVICTION = |close-open| / (high-low)    how much travel was kept?
TRAVEL     = (high-low)    / day_median   how big was it for THIS day?
```

A leg is **confirmed** only once held ≥ `min_run_bars`. Confirmation gates
*naming* only — every bar stays in the census, so nothing is discarded.

## Cross-day summary

| date | bars | day med range | segments | bars/seg | UP/DN | FLAT | CONFLICT | confirmed | named |
|---|---|---|---|---|---|---|---|---|---|
| 2026-07-30 | 110 | 13.25 | 73 | 1.51 | 27/22 | 1 | 23 | 19/73 | 6/70 |
| 2026-08-03 | 110 | 13.25 | 79 | 1.39 | 24/30 | 7 | 18 | 12/79 | 1/77 |
| 2026-08-04 | 110 | 10.62 | 74 | 1.49 | 22/20 | 9 | 23 | 13/74 | 6/67 |
| 2026-08-06 | 110 | 10.12 | 69 | 1.59 | 23/21 | 6 | 19 | 14/69 | 8/64 |
| 2026-08-07 | 110 | 7.00 | 83 | 1.33 | 29/25 | 2 | 27 | 6/83 | 3/82 |
| 2026-08-10 | 110 | 8.12 | 75 | 1.47 | 22/24 | 5 | 24 | 19/75 | 8/65 |
| 2026-08-12 | 110 | 6.00 | 68 | 1.62 | 19/21 | 2 | 26 | 8/68 | 4/67 |
| 2026-08-13 | 110 | 5.25 | 77 | 1.43 | 27/21 | 2 | 27 | 13/77 | 2/76 |
| 2026-08-14 | 110 | 5.62 | 78 | 1.41 | 24/26 | 3 | 25 | 15/78 | 6/73 |
| 2026-08-17 | 110 | 6.00 | 79 | 1.39 | 26/22 | 8 | 23 | 14/79 | 4/75 |
| 2026-08-18 | 110 | 9.00 | 80 | 1.38 | 22/27 | 7 | 24 | 16/80 | 4/77 |
| 2026-08-19 | 110 | 9.75 | 79 | 1.39 | 24/25 | 6 | 24 | 15/79 | 4/75 |
| 2026-08-20 | 110 | 12.12 | 81 | 1.36 | 22/26 | 12 | 21 | 14/81 | 4/79 |
| 2026-08-21 | 110 | 7.88 | 74 | 1.49 | 20/21 | 10 | 23 | 17/74 | 4/66 |
| 2026-09-01 | 110 | 14.38 | 61 | 1.80 | 19/12 | 3 | 27 | 9/61 | 2/60 |
| 2026-09-02 | 110 | 14.38 | 75 | 1.47 | 28/12 | 3 | 32 | 10/75 | 3/74 |
| 2026-09-15 | 110 | 8.00 | 82 | 1.34 | 28/19 | 5 | 30 | 16/82 | 3/79 |
| 2026-11-24 | 110 | 24.00 | 81 | 1.36 | 23/28 | 6 | 24 | 17/81 | 2/80 |
| 2026-11-25 | 110 | 19.62 | 76 | 1.45 | 21/25 | 3 | 27 | 15/76 | 7/71 |
| 2026-11-26 | 110 | 13.38 | 72 | 1.53 | 23/20 | 6 | 23 | 14/72 | 6/67 |
| 2026-11-27 | 110 | 13.38 | 88 | 1.25 | 24/32 | 8 | 24 | 9/88 | 1/88 |

`bars/seg` is the health metric. **1.0–1.5 means the census is too fine** —
re-labelling nearly every candle. 2.0+ means segments are real objects.

Full per-session detail for all 17 usable sessions lives in `findings/event_1100_ladder_<YYYY-MM-DD>.json` — ask for a date and it can be rendered. The JSON is the storage; this report is the reading layer, so it stays the same length as the session count grows.

## Example session — 2026-08-18

- day median bar range: **9.0pt** (p90 17.75pt, 110 bars)
- partition exact: **True** · unreachable labels: none

### Atom distribution

| atom | count | share |
|---|---|---|
| LEG_UP | 22/80 | 28% |
| LEG_DOWN | 27/80 | 34% |
| FLAT | 7/80 | 9% |
| CONFLICT | 24/80 | 30% |

### Named structures

| structure | count | share |
|---|---|---|
| LADDER_UP | 2/4 | 50% |
| V_DOWN | 1/4 | 25% |
| BOX_UP | 1/4 | 25% |

### Every named structure, in time order

| structure | start | end | bars | pause |
|---|---|---|---|---|
| LADDER_UP | 10:52 | 10:54 | 3 | - |
| V_DOWN | 11:23 | 11:29 | 7 | - |
| LADDER_UP | 11:31 | 11:33 | 3 | - |
| BOX_UP | 12:17 | 12:21 | 5 | 1 |

### Full atom timeline

| start | end | atom | bars | extent | zone | frame | confirmed |
|---|---|---|---|---|---|---|---|
| 10:40 | 10:41 | LEG_DOWN | 2 | 30.00 | SCAN_PRE | . | Y |
| 10:42 | 10:42 | LEG_UP | 1 | 19.75 | SCAN_PRE | . | n |
| 10:43 | 10:43 | LEG_DOWN | 1 | 19.75 | SCAN_PRE | . | n |
| 10:44 | 10:44 | LEG_UP | 1 | 11.25 | SCAN_PRE | . | n |
| 10:45 | 10:45 | LEG_DOWN | 1 | 21.00 | SCAN_PRE | . | n |
| 10:46 | 10:46 | LEG_UP | 1 | 18.50 | SCAN_PRE | . | n |
| 10:47 | 10:48 | CONFLICT | 2 | 18.50 | SCAN_PRE | . | n |
| 10:49 | 10:49 | LEG_DOWN | 1 | 16.50 | SCAN_PRE | . | n |
| 10:50 | 10:50 | CONFLICT | 1 | 9.00 | SCAN_PRE | . | n |
| 10:51 | 10:51 | LEG_DOWN | 1 | 12.50 | SCAN_PRE | . | n |
| 10:52 | 10:54 | LEG_UP | 3 | 28.25 | SCAN_PRE | . | Y |
| 10:55 | 10:55 | CONFLICT | 1 | 10.50 | SCAN_PRE | . | n |
| 10:56 | 10:57 | LEG_UP | 2 | 21.75 | SCAN_PRE | . | Y |
| 10:58 | 10:58 | LEG_DOWN | 1 | 8.00 | SCAN_PRE | . | n |
| 10:59 | 11:00 | CONFLICT | 2 | 15.25 | SCAN_PRE | . | n |
| 11:01 | 11:01 | LEG_DOWN | 1 | 18.50 | EARLY_LEG | Y | n |
| 11:02 | 11:03 | LEG_UP | 2 | 26.50 | EARLY_LEG | Y | Y |
| 11:04 | 11:04 | LEG_DOWN | 1 | 7.50 | EARLY_LEG | Y | n |
| 11:05 | 11:05 | FLAT | 1 | 5.25 | EARLY_LEG | Y | n |
| 11:06 | 11:06 | CONFLICT | 1 | 7.50 | EARLY_LEG | Y | n |
| 11:07 | 11:08 | LEG_DOWN | 2 | 16.00 | EARLY_LEG | Y | Y |
| 11:09 | 11:09 | LEG_UP | 1 | 14.50 | EARLY_LEG | Y | n |
| 11:10 | 11:11 | LEG_DOWN | 2 | 20.25 | EARLY_LEG | Y | Y |
| 11:12 | 11:12 | CONFLICT | 1 | 7.50 | EARLY_LEG | Y | n |
| 11:13 | 11:13 | LEG_DOWN | 1 | 6.25 | EARLY_LEG | Y | n |
| 11:14 | 11:14 | LEG_UP | 1 | 7.50 | EARLY_LEG | Y | n |
| 11:15 | 11:17 | CONFLICT | 3 | 10.25 | EARLY_LEG | Y | n |
| 11:18 | 11:18 | LEG_UP | 1 | 23.25 | EARLY_LEG | Y | n |
| 11:19 | 11:19 | LEG_DOWN | 1 | 24.25 | EARLY_LEG | Y | n |
| 11:20 | 11:21 | CONFLICT | 2 | 10.50 | EARLY_LEG | Y | n |
| 11:22 | 11:22 | LEG_UP | 1 | 5.75 | EARLY_LEG | Y | n |
| 11:23 | 11:25 | LEG_DOWN | 3 | 14.25 | EARLY_LEG | Y | Y |
| 11:26 | 11:29 | LEG_UP | 4 | 26.00 | EARLY_LEG | Y | Y |
| 11:30 | 11:30 | CONFLICT | 1 | 9.00 | LATE_LEG | Y | n |
| 11:31 | 11:33 | LEG_UP | 3 | 20.50 | LATE_LEG | Y | Y |
| 11:34 | 11:34 | LEG_DOWN | 1 | 8.00 | LATE_LEG | Y | n |
| 11:35 | 11:35 | FLAT | 1 | 5.25 | LATE_LEG | Y | n |
| 11:36 | 11:36 | CONFLICT | 1 | 6.75 | LATE_LEG | Y | n |
| 11:37 | 11:37 | LEG_UP | 1 | 11.25 | LATE_LEG | Y | n |
| 11:38 | 11:39 | LEG_DOWN | 2 | 13.50 | LATE_LEG | Y | Y |
| 11:40 | 11:40 | CONFLICT | 1 | 6.25 | LATE_LEG | Y | n |
| 11:41 | 11:42 | LEG_DOWN | 2 | 12.75 | LATE_LEG | Y | Y |
| 11:43 | 11:43 | LEG_UP | 1 | 9.75 | LATE_LEG | Y | n |
| 11:44 | 11:44 | FLAT | 1 | 5.25 | LATE_LEG | Y | n |
| 11:45 | 11:45 | CONFLICT | 1 | 14.25 | LATE_LEG | Y | n |
| 11:46 | 11:46 | LEG_DOWN | 1 | 9.25 | LATE_LEG | Y | n |
| 11:47 | 11:48 | LEG_UP | 2 | 23.50 | LATE_LEG | Y | Y |
| 11:49 | 11:49 | CONFLICT | 1 | 6.75 | LATE_LEG | Y | n |
| 11:50 | 11:50 | FLAT | 1 | 5.00 | LATE_LEG | Y | n |
| 11:51 | 11:51 | LEG_DOWN | 1 | 7.50 | LATE_LEG | Y | n |
| 11:52 | 11:52 | LEG_UP | 1 | 8.00 | LATE_LEG | Y | n |
| 11:53 | 11:53 | LEG_DOWN | 1 | 6.50 | LATE_LEG | Y | n |
| 11:54 | 11:54 | CONFLICT | 1 | 6.25 | LATE_LEG | Y | n |
| 11:55 | 11:55 | LEG_DOWN | 1 | 9.00 | LATE_LEG | Y | n |
| 11:56 | 11:56 | CONFLICT | 1 | 10.00 | LATE_LEG | Y | n |
| 11:57 | 11:57 | LEG_DOWN | 1 | 8.75 | LATE_LEG | Y | n |
| 11:58 | 11:58 | CONFLICT | 1 | 7.25 | LATE_LEG | Y | n |
| 11:59 | 11:59 | FLAT | 1 | 5.25 | LATE_LEG | Y | n |
| 12:00 | 12:00 | CONFLICT | 1 | 23.00 | SCAN_POST | . | n |
| 12:01 | 12:02 | LEG_UP | 2 | 20.25 | SCAN_POST | . | Y |
| 12:03 | 12:05 | CONFLICT | 3 | 11.25 | SCAN_POST | . | n |
| 12:06 | 12:06 | LEG_UP | 1 | 9.25 | SCAN_POST | . | n |
| 12:07 | 12:07 | CONFLICT | 1 | 6.50 | SCAN_POST | . | n |
| 12:08 | 12:08 | LEG_DOWN | 1 | 7.75 | SCAN_POST | . | n |
| 12:09 | 12:09 | CONFLICT | 1 | 7.25 | SCAN_POST | . | n |
| 12:10 | 12:10 | LEG_UP | 1 | 17.00 | SCAN_POST | . | n |
| 12:11 | 12:12 | LEG_DOWN | 2 | 15.25 | SCAN_POST | . | Y |
| 12:13 | 12:13 | LEG_UP | 1 | 15.25 | SCAN_POST | . | n |
| 12:14 | 12:14 | FLAT | 1 | 5.25 | SCAN_POST | . | n |
| 12:15 | 12:15 | LEG_DOWN | 1 | 7.50 | SCAN_POST | . | n |
| 12:16 | 12:16 | CONFLICT | 1 | 8.75 | SCAN_POST | . | n |
| 12:17 | 12:18 | LEG_UP | 2 | 10.25 | SCAN_POST | . | Y |
| 12:19 | 12:19 | CONFLICT | 1 | 7.00 | SCAN_POST | . | n |
| 12:20 | 12:21 | LEG_DOWN | 2 | 15.00 | SCAN_POST | . | Y |
| 12:22 | 12:22 | CONFLICT | 1 | 15.25 | SCAN_POST | . | n |
| 12:23 | 12:23 | LEG_DOWN | 1 | 11.00 | SCAN_POST | . | n |
| 12:24 | 12:24 | FLAT | 1 | 5.25 | SCAN_POST | . | n |
| 12:25 | 12:27 | CONFLICT | 3 | 16.75 | SCAN_POST | . | n |
| 12:28 | 12:28 | LEG_UP | 1 | 8.75 | SCAN_POST | . | n |
| 12:29 | 12:29 | LEG_DOWN | 1 | 8.75 | SCAN_POST | . | n |

## Known limits — do not promote past these

1. **1-minute atoms may be too fine.** A bar-by-bar census is a very small
   ruler. Check `bars/seg` above before believing any structure count.
2. **`CONFLICT` is a large share of the market** and may just be what a 1-min
   NQ bar looks like. It needs its own calibration before it means anything.
3. **No numerical calibration has been done.** Every threshold is a guess.
4. **LADDER here is a same-direction *run*.** It is NOT your visual ladder —
   a staircase of advances separated by pullbacks is not representable yet.
5. **Both legs of a V/BOX must be confirmed**, so quiet two-legged shapes
   read UNNAMED. That is intended, not a gap.

## What to verify against the chart

- Do the named structures land where you see them?
- Where they are wrong, is the detector wrong, or the definition?
- Is the FLAT/CONFLICT split matching your sense of 'going nowhere'?

