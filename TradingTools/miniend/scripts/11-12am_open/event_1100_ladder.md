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
| 2026-08-18 | 110 | 9.00 | 80 | 1.38 | 22/27 | 7 | 24 | 16/80 | 4/77 |
| 2026-08-14 | 110 | 5.62 | 78 | 1.41 | 24/26 | 3 | 25 | 15/78 | 6/73 |

`bars/seg` is the health metric. **1.0–1.5 means the census is too fine** —
re-labelling nearly every candle. 2.0+ means segments are real objects.

## 2026-08-18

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

<details><summary>Every named structure, in time order</summary>

| structure | start | end | bars | pause |
|---|---|---|---|---|
| LADDER_UP | 10:52 | 10:54 | 3 | - |
| V_DOWN | 11:23 | 11:29 | 7 | - |
| LADDER_UP | 11:31 | 11:33 | 3 | - |
| BOX_UP | 12:17 | 12:21 | 5 | 1 |

</details>

### Full atom timeline

<details><summary>Every segment, in time order</summary>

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

</details>

## 2026-08-14

- day median bar range: **5.62pt** (p90 8.5pt, 110 bars)
- partition exact: **True** · unreachable labels: none

### Atom distribution

| atom | count | share |
|---|---|---|
| LEG_UP | 24/78 | 31% |
| LEG_DOWN | 26/78 | 33% |
| FLAT | 3/78 | 4% |
| CONFLICT | 25/78 | 32% |

### Named structures

| structure | count | share |
|---|---|---|
| LADDER_UP | 2/6 | 33% |
| V_UP | 2/6 | 33% |
| BOX_DOWN | 1/6 | 17% |
| V_DOWN | 1/6 | 17% |

<details><summary>Every named structure, in time order</summary>

| structure | start | end | bars | pause |
|---|---|---|---|---|
| LADDER_UP | 10:46 | 10:48 | 3 | - |
| LADDER_UP | 10:58 | 11:01 | 4 | - |
| V_UP | 11:09 | 11:13 | 5 | - |
| BOX_DOWN | 11:26 | 11:30 | 5 | 1 |
| V_DOWN | 11:40 | 11:45 | 6 | - |
| V_UP | 11:58 | 12:02 | 5 | - |

</details>

### Full atom timeline

<details><summary>Every segment, in time order</summary>

| start | end | atom | bars | extent | zone | frame | confirmed |
|---|---|---|---|---|---|---|---|
| 10:40 | 10:40 | LEG_DOWN | 1 | 5.75 | SCAN_PRE | . | n |
| 10:41 | 10:41 | CONFLICT | 1 | 4.00 | SCAN_PRE | . | n |
| 10:42 | 10:42 | LEG_DOWN | 1 | 7.25 | SCAN_PRE | . | n |
| 10:43 | 10:45 | CONFLICT | 3 | 7.25 | SCAN_PRE | . | n |
| 10:46 | 10:48 | LEG_UP | 3 | 19.75 | SCAN_PRE | . | Y |
| 10:49 | 10:49 | LEG_DOWN | 1 | 6.25 | SCAN_PRE | . | n |
| 10:50 | 10:50 | CONFLICT | 1 | 4.25 | SCAN_PRE | . | n |
| 10:51 | 10:51 | LEG_UP | 1 | 9.50 | SCAN_PRE | . | n |
| 10:52 | 10:52 | CONFLICT | 1 | 6.00 | SCAN_PRE | . | n |
| 10:53 | 10:53 | LEG_DOWN | 1 | 7.00 | SCAN_PRE | . | n |
| 10:54 | 10:54 | LEG_UP | 1 | 5.25 | SCAN_PRE | . | n |
| 10:55 | 10:55 | LEG_DOWN | 1 | 4.00 | SCAN_PRE | . | n |
| 10:56 | 10:56 | CONFLICT | 1 | 4.75 | SCAN_PRE | . | n |
| 10:57 | 10:57 | FLAT | 1 | 3.25 | SCAN_PRE | . | n |
| 10:58 | 11:01 | LEG_UP | 4 | 17.75 | SCAN_PRE | . | Y |
| 11:02 | 11:02 | CONFLICT | 1 | 4.75 | EARLY_LEG | Y | n |
| 11:03 | 11:04 | LEG_UP | 2 | 6.25 | EARLY_LEG | Y | Y |
| 11:05 | 11:05 | CONFLICT | 1 | 5.50 | EARLY_LEG | Y | n |
| 11:06 | 11:06 | LEG_DOWN | 1 | 6.25 | EARLY_LEG | Y | n |
| 11:07 | 11:07 | CONFLICT | 1 | 6.75 | EARLY_LEG | Y | n |
| 11:08 | 11:08 | LEG_DOWN | 1 | 4.00 | EARLY_LEG | Y | n |
| 11:09 | 11:11 | LEG_UP | 3 | 8.00 | EARLY_LEG | Y | Y |
| 11:12 | 11:13 | LEG_DOWN | 2 | 11.00 | EARLY_LEG | Y | Y |
| 11:14 | 11:14 | CONFLICT | 1 | 3.75 | EARLY_LEG | Y | n |
| 11:15 | 11:16 | LEG_DOWN | 2 | 6.25 | EARLY_LEG | Y | Y |
| 11:17 | 11:17 | CONFLICT | 1 | 5.50 | EARLY_LEG | Y | n |
| 11:18 | 11:18 | FLAT | 1 | 3.00 | EARLY_LEG | Y | n |
| 11:19 | 11:20 | LEG_DOWN | 2 | 11.25 | EARLY_LEG | Y | Y |
| 11:21 | 11:21 | LEG_UP | 1 | 5.25 | EARLY_LEG | Y | n |
| 11:22 | 11:22 | CONFLICT | 1 | 5.25 | EARLY_LEG | Y | n |
| 11:23 | 11:23 | LEG_UP | 1 | 5.50 | EARLY_LEG | Y | n |
| 11:24 | 11:25 | CONFLICT | 2 | 5.50 | EARLY_LEG | Y | n |
| 11:26 | 11:27 | LEG_DOWN | 2 | 9.75 | EARLY_LEG | Y | Y |
| 11:28 | 11:28 | CONFLICT | 1 | 8.00 | EARLY_LEG | Y | n |
| 11:29 | 11:30 | LEG_UP | 2 | 7.00 | EARLY_LEG | Y | Y |
| 11:31 | 11:32 | CONFLICT | 2 | 6.75 | LATE_LEG | Y | n |
| 11:33 | 11:33 | LEG_UP | 1 | 8.00 | LATE_LEG | Y | n |
| 11:34 | 11:34 | CONFLICT | 1 | 5.00 | LATE_LEG | Y | n |
| 11:35 | 11:35 | LEG_DOWN | 1 | 8.25 | LATE_LEG | Y | n |
| 11:36 | 11:36 | CONFLICT | 1 | 5.00 | LATE_LEG | Y | n |
| 11:37 | 11:37 | LEG_DOWN | 1 | 5.00 | LATE_LEG | Y | n |
| 11:38 | 11:38 | CONFLICT | 1 | 4.75 | LATE_LEG | Y | n |
| 11:39 | 11:39 | LEG_UP | 1 | 5.75 | LATE_LEG | Y | n |
| 11:40 | 11:42 | LEG_DOWN | 3 | 12.50 | LATE_LEG | Y | Y |
| 11:43 | 11:45 | LEG_UP | 3 | 16.00 | LATE_LEG | Y | Y |
| 11:46 | 11:46 | LEG_DOWN | 1 | 8.50 | LATE_LEG | Y | n |
| 11:47 | 11:48 | CONFLICT | 2 | 5.00 | LATE_LEG | Y | n |
| 11:49 | 11:49 | FLAT | 1 | 3.00 | LATE_LEG | Y | n |
| 11:50 | 11:50 | LEG_UP | 1 | 5.75 | LATE_LEG | Y | n |
| 11:51 | 11:51 | CONFLICT | 1 | 5.00 | LATE_LEG | Y | n |
| 11:52 | 11:52 | LEG_UP | 1 | 9.00 | LATE_LEG | Y | n |
| 11:53 | 11:54 | CONFLICT | 2 | 5.75 | LATE_LEG | Y | n |
| 11:55 | 11:55 | LEG_DOWN | 1 | 7.25 | LATE_LEG | Y | n |
| 11:56 | 11:56 | CONFLICT | 1 | 4.75 | LATE_LEG | Y | n |
| 11:57 | 11:57 | LEG_DOWN | 1 | 4.75 | LATE_LEG | Y | n |
| 11:58 | 12:00 | LEG_UP | 3 | 21.00 | LATE_LEG | Y | Y |
| 12:01 | 12:02 | LEG_DOWN | 2 | 12.50 | SCAN_POST | . | Y |
| 12:03 | 12:03 | LEG_UP | 1 | 9.50 | SCAN_POST | . | n |
| 12:04 | 12:04 | LEG_DOWN | 1 | 8.25 | SCAN_POST | . | n |
| 12:05 | 12:05 | LEG_UP | 1 | 12.75 | SCAN_POST | . | n |
| 12:06 | 12:06 | CONFLICT | 1 | 5.25 | SCAN_POST | . | n |
| 12:07 | 12:08 | LEG_DOWN | 2 | 9.00 | SCAN_POST | . | Y |
| 12:09 | 12:09 | LEG_UP | 1 | 6.00 | SCAN_POST | . | n |
| 12:10 | 12:14 | CONFLICT | 5 | 8.50 | SCAN_POST | . | n |
| 12:15 | 12:15 | LEG_DOWN | 1 | 8.00 | SCAN_POST | . | n |
| 12:16 | 12:16 | LEG_UP | 1 | 7.00 | SCAN_POST | . | n |
| 12:17 | 12:17 | LEG_DOWN | 1 | 6.00 | SCAN_POST | . | n |
| 12:18 | 12:18 | LEG_UP | 1 | 5.00 | SCAN_POST | . | n |
| 12:19 | 12:20 | LEG_DOWN | 2 | 10.50 | SCAN_POST | . | Y |
| 12:21 | 12:21 | LEG_UP | 1 | 6.75 | SCAN_POST | . | n |
| 12:22 | 12:22 | LEG_DOWN | 1 | 6.50 | SCAN_POST | . | n |
| 12:23 | 12:23 | CONFLICT | 1 | 4.25 | SCAN_POST | . | n |
| 12:24 | 12:24 | LEG_UP | 1 | 4.75 | SCAN_POST | . | n |
| 12:25 | 12:25 | CONFLICT | 1 | 6.50 | SCAN_POST | . | n |
| 12:26 | 12:26 | LEG_UP | 1 | 6.50 | SCAN_POST | . | n |
| 12:27 | 12:27 | LEG_DOWN | 1 | 9.00 | SCAN_POST | . | n |
| 12:28 | 12:28 | LEG_UP | 1 | 6.50 | SCAN_POST | . | n |
| 12:29 | 12:29 | LEG_DOWN | 1 | 5.00 | SCAN_POST | . | n |

</details>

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

