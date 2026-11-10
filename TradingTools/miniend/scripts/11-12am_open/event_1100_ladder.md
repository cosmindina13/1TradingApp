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

`bars/seg` is the health metric. **1.0–1.5 means the census is too fine** —
re-labelling nearly every candle. 2.0+ means segments are real objects.

## 2026-07-30

- day median bar range: **13.25pt** (p90 23.0pt, 110 bars)
- partition exact: **True** · unreachable labels: none

### Atom distribution

| atom | count | share |
|---|---|---|
| LEG_UP | 27/73 | 37% |
| LEG_DOWN | 22/73 | 30% |
| FLAT | 1/73 | 1% |
| CONFLICT | 23/73 | 32% |

### Named structures

| structure | count | share |
|---|---|---|
| LADDER_DOWN | 2/6 | 33% |
| LADDER_UP | 2/6 | 33% |
| V_UP | 1/6 | 17% |
| BOX_UP | 1/6 | 17% |

<details><summary>Every named structure, in time order</summary>

| structure | start | end | bars | pause |
|---|---|---|---|---|
| LADDER_DOWN | 10:57 | 11:00 | 4 | - |
| LADDER_DOWN | 11:02 | 11:04 | 3 | - |
| V_UP | 11:39 | 11:42 | 4 | - |
| BOX_UP | 11:45 | 11:49 | 5 | 1 |
| LADDER_UP | 12:03 | 12:06 | 4 | - |
| LADDER_UP | 12:14 | 12:17 | 4 | - |

</details>

### Full atom timeline

<details><summary>Every segment, in time order</summary>

| start | end | atom | bars | extent | zone | frame | confirmed |
|---|---|---|---|---|---|---|---|
| 10:40 | 10:41 | LEG_DOWN | 2 | 17.50 | SCAN_PRE | . | Y |
| 10:42 | 10:42 | LEG_UP | 1 | 8.50 | SCAN_PRE | . | n |
| 10:43 | 10:43 | LEG_DOWN | 1 | 12.50 | SCAN_PRE | . | n |
| 10:44 | 10:44 | LEG_UP | 1 | 8.00 | SCAN_PRE | . | n |
| 10:45 | 10:45 | CONFLICT | 1 | 9.50 | SCAN_PRE | . | n |
| 10:46 | 10:47 | LEG_UP | 2 | 12.25 | SCAN_PRE | . | Y |
| 10:48 | 10:48 | CONFLICT | 1 | 12.00 | SCAN_PRE | . | n |
| 10:49 | 10:49 | LEG_UP | 1 | 10.00 | SCAN_PRE | . | n |
| 10:50 | 10:51 | LEG_DOWN | 2 | 11.50 | SCAN_PRE | . | Y |
| 10:52 | 10:53 | CONFLICT | 2 | 12.50 | SCAN_PRE | . | n |
| 10:54 | 10:54 | LEG_UP | 1 | 15.25 | SCAN_PRE | . | n |
| 10:55 | 10:55 | LEG_DOWN | 1 | 10.00 | SCAN_PRE | . | n |
| 10:56 | 10:56 | CONFLICT | 1 | 10.00 | SCAN_PRE | . | n |
| 10:57 | 11:00 | LEG_DOWN | 4 | 65.50 | SCAN_PRE | . | Y |
| 11:01 | 11:01 | LEG_UP | 1 | 23.75 | EARLY_LEG | Y | n |
| 11:02 | 11:04 | LEG_DOWN | 3 | 20.75 | EARLY_LEG | Y | Y |
| 11:05 | 11:05 | LEG_UP | 1 | 26.00 | EARLY_LEG | Y | n |
| 11:06 | 11:06 | CONFLICT | 1 | 11.25 | EARLY_LEG | Y | n |
| 11:07 | 11:07 | LEG_UP | 1 | 30.25 | EARLY_LEG | Y | n |
| 11:08 | 11:08 | LEG_DOWN | 1 | 11.75 | EARLY_LEG | Y | n |
| 11:09 | 11:09 | LEG_UP | 1 | 19.75 | EARLY_LEG | Y | n |
| 11:10 | 11:10 | LEG_DOWN | 1 | 17.25 | EARLY_LEG | Y | n |
| 11:11 | 11:11 | CONFLICT | 1 | 13.25 | EARLY_LEG | Y | n |
| 11:12 | 11:13 | LEG_DOWN | 2 | 18.75 | EARLY_LEG | Y | Y |
| 11:14 | 11:14 | CONFLICT | 1 | 9.00 | EARLY_LEG | Y | n |
| 11:15 | 11:15 | LEG_UP | 1 | 18.50 | EARLY_LEG | Y | n |
| 11:16 | 11:16 | CONFLICT | 1 | 20.50 | EARLY_LEG | Y | n |
| 11:17 | 11:18 | LEG_UP | 2 | 36.00 | EARLY_LEG | Y | Y |
| 11:19 | 11:19 | CONFLICT | 1 | 13.25 | EARLY_LEG | Y | n |
| 11:20 | 11:21 | LEG_UP | 2 | 22.50 | EARLY_LEG | Y | Y |
| 11:22 | 11:22 | CONFLICT | 1 | 12.00 | EARLY_LEG | Y | n |
| 11:23 | 11:23 | LEG_DOWN | 1 | 12.00 | EARLY_LEG | Y | n |
| 11:24 | 11:24 | CONFLICT | 1 | 14.75 | EARLY_LEG | Y | n |
| 11:25 | 11:26 | LEG_UP | 2 | 25.50 | EARLY_LEG | Y | Y |
| 11:27 | 11:27 | LEG_DOWN | 1 | 13.75 | EARLY_LEG | Y | n |
| 11:28 | 11:30 | CONFLICT | 3 | 19.75 | EARLY_LEG | Y | n |
| 11:31 | 11:31 | LEG_UP | 1 | 23.00 | LATE_LEG | Y | n |
| 11:32 | 11:32 | CONFLICT | 1 | 9.50 | LATE_LEG | Y | n |
| 11:33 | 11:33 | LEG_DOWN | 1 | 17.00 | LATE_LEG | Y | n |
| 11:34 | 11:34 | CONFLICT | 1 | 13.50 | LATE_LEG | Y | n |
| 11:35 | 11:36 | LEG_UP | 2 | 23.50 | LATE_LEG | Y | Y |
| 11:37 | 11:37 | LEG_DOWN | 1 | 14.25 | LATE_LEG | Y | n |
| 11:38 | 11:38 | CONFLICT | 1 | 16.00 | LATE_LEG | Y | n |
| 11:39 | 11:40 | LEG_UP | 2 | 32.00 | LATE_LEG | Y | Y |
| 11:41 | 11:42 | LEG_DOWN | 2 | 23.25 | LATE_LEG | Y | Y |
| 11:43 | 11:43 | LEG_UP | 1 | 30.00 | LATE_LEG | Y | n |
| 11:44 | 11:44 | LEG_DOWN | 1 | 17.00 | LATE_LEG | Y | n |
| 11:45 | 11:46 | LEG_UP | 2 | 21.50 | LATE_LEG | Y | Y |
| 11:47 | 11:47 | CONFLICT | 1 | 11.00 | LATE_LEG | Y | n |
| 11:48 | 11:49 | LEG_DOWN | 2 | 19.25 | LATE_LEG | Y | Y |
| 11:50 | 11:50 | LEG_UP | 1 | 18.25 | LATE_LEG | Y | n |
| 11:51 | 11:51 | LEG_DOWN | 1 | 12.25 | LATE_LEG | Y | n |
| 11:52 | 11:52 | LEG_UP | 1 | 11.00 | LATE_LEG | Y | n |
| 11:53 | 11:54 | LEG_DOWN | 2 | 34.50 | LATE_LEG | Y | Y |
| 11:55 | 11:55 | LEG_UP | 1 | 13.00 | LATE_LEG | Y | n |
| 11:56 | 11:56 | LEG_DOWN | 1 | 16.25 | LATE_LEG | Y | n |
| 11:57 | 11:59 | CONFLICT | 3 | 10.00 | LATE_LEG | Y | n |
| 12:00 | 12:01 | LEG_UP | 2 | 34.75 | SCAN_POST | . | Y |
| 12:02 | 12:02 | CONFLICT | 1 | 14.75 | SCAN_POST | . | n |
| 12:03 | 12:06 | LEG_UP | 4 | 41.00 | SCAN_POST | . | Y |
| 12:07 | 12:08 | CONFLICT | 2 | 16.25 | SCAN_POST | . | n |
| 12:09 | 12:09 | LEG_UP | 1 | 11.50 | SCAN_POST | . | n |
| 12:10 | 12:10 | LEG_DOWN | 1 | 17.50 | SCAN_POST | . | n |
| 12:11 | 12:12 | CONFLICT | 2 | 19.75 | SCAN_POST | . | n |
| 12:13 | 12:13 | LEG_DOWN | 1 | 20.50 | SCAN_POST | . | n |
| 12:14 | 12:17 | LEG_UP | 4 | 35.25 | SCAN_POST | . | Y |
| 12:18 | 12:18 | CONFLICT | 1 | 15.00 | SCAN_POST | . | n |
| 12:19 | 12:19 | LEG_DOWN | 1 | 14.00 | SCAN_POST | . | n |
| 12:20 | 12:23 | CONFLICT | 4 | 18.50 | SCAN_POST | . | n |
| 12:24 | 12:25 | LEG_UP | 2 | 30.50 | SCAN_POST | . | Y |
| 12:26 | 12:26 | FLAT | 1 | 7.75 | SCAN_POST | . | n |
| 12:27 | 12:28 | CONFLICT | 2 | 26.25 | SCAN_POST | . | n |
| 12:29 | 12:29 | LEG_UP | 1 | 9.75 | SCAN_POST | . | n |

</details>

## 2026-08-03

- day median bar range: **13.25pt** (p90 21.0pt, 110 bars)
- partition exact: **True** · unreachable labels: none

### Atom distribution

| atom | count | share |
|---|---|---|
| LEG_UP | 24/79 | 30% |
| LEG_DOWN | 30/79 | 38% |
| FLAT | 7/79 | 9% |
| CONFLICT | 18/79 | 23% |

### Named structures

| structure | count | share |
|---|---|---|
| BOX_DOWN | 1/1 | 100% |

<details><summary>Every named structure, in time order</summary>

| structure | start | end | bars | pause |
|---|---|---|---|---|
| BOX_DOWN | 10:49 | 10:56 | 8 | 2 |

</details>

### Full atom timeline

<details><summary>Every segment, in time order</summary>

| start | end | atom | bars | extent | zone | frame | confirmed |
|---|---|---|---|---|---|---|---|
| 10:40 | 10:40 | LEG_UP | 1 | 9.25 | SCAN_PRE | . | n |
| 10:41 | 10:41 | LEG_DOWN | 1 | 12.50 | SCAN_PRE | . | n |
| 10:42 | 10:42 | LEG_UP | 1 | 13.00 | SCAN_PRE | . | n |
| 10:43 | 10:43 | FLAT | 1 | 7.50 | SCAN_PRE | . | n |
| 10:44 | 10:44 | LEG_DOWN | 1 | 13.50 | SCAN_PRE | . | n |
| 10:45 | 10:45 | LEG_UP | 1 | 17.25 | SCAN_PRE | . | n |
| 10:46 | 10:46 | FLAT | 1 | 7.25 | SCAN_PRE | . | n |
| 10:47 | 10:47 | LEG_DOWN | 1 | 9.25 | SCAN_PRE | . | n |
| 10:48 | 10:48 | CONFLICT | 1 | 9.75 | SCAN_PRE | . | n |
| 10:49 | 10:51 | LEG_DOWN | 3 | 33.00 | SCAN_PRE | . | Y |
| 10:52 | 10:53 | CONFLICT | 2 | 11.50 | SCAN_PRE | . | n |
| 10:54 | 10:56 | LEG_UP | 3 | 34.25 | SCAN_PRE | . | Y |
| 10:57 | 10:57 | CONFLICT | 1 | 13.25 | SCAN_PRE | . | n |
| 10:58 | 10:59 | FLAT | 2 | 8.25 | SCAN_PRE | . | n |
| 11:00 | 11:00 | CONFLICT | 1 | 12.00 | EARLY_LEG | Y | n |
| 11:01 | 11:01 | LEG_DOWN | 1 | 24.00 | EARLY_LEG | Y | n |
| 11:02 | 11:02 | CONFLICT | 1 | 9.75 | EARLY_LEG | Y | n |
| 11:03 | 11:03 | LEG_UP | 1 | 13.25 | EARLY_LEG | Y | n |
| 11:04 | 11:04 | LEG_DOWN | 1 | 11.75 | EARLY_LEG | Y | n |
| 11:05 | 11:06 | CONFLICT | 2 | 13.25 | EARLY_LEG | Y | n |
| 11:07 | 11:08 | LEG_DOWN | 2 | 13.50 | EARLY_LEG | Y | Y |
| 11:09 | 11:10 | CONFLICT | 2 | 19.25 | EARLY_LEG | Y | n |
| 11:11 | 11:11 | LEG_DOWN | 1 | 10.25 | EARLY_LEG | Y | n |
| 11:12 | 11:12 | LEG_UP | 1 | 9.75 | EARLY_LEG | Y | n |
| 11:13 | 11:14 | LEG_DOWN | 2 | 16.25 | EARLY_LEG | Y | Y |
| 11:15 | 11:15 | LEG_UP | 1 | 17.00 | EARLY_LEG | Y | n |
| 11:16 | 11:16 | FLAT | 1 | 7.25 | EARLY_LEG | Y | n |
| 11:17 | 11:17 | LEG_DOWN | 1 | 17.25 | EARLY_LEG | Y | n |
| 11:18 | 11:18 | LEG_UP | 1 | 21.00 | EARLY_LEG | Y | n |
| 11:19 | 11:20 | LEG_DOWN | 2 | 30.25 | EARLY_LEG | Y | Y |
| 11:21 | 11:23 | CONFLICT | 3 | 18.50 | EARLY_LEG | Y | n |
| 11:24 | 11:24 | LEG_DOWN | 1 | 23.50 | EARLY_LEG | Y | n |
| 11:25 | 11:25 | CONFLICT | 1 | 14.00 | EARLY_LEG | Y | n |
| 11:26 | 11:26 | LEG_UP | 1 | 18.75 | EARLY_LEG | Y | n |
| 11:27 | 11:27 | LEG_DOWN | 1 | 15.00 | EARLY_LEG | Y | n |
| 11:28 | 11:29 | LEG_UP | 2 | 16.00 | EARLY_LEG | Y | Y |
| 11:30 | 11:30 | LEG_DOWN | 1 | 8.00 | LATE_LEG | Y | n |
| 11:31 | 11:31 | CONFLICT | 1 | 14.00 | LATE_LEG | Y | n |
| 11:32 | 11:32 | LEG_DOWN | 1 | 19.75 | LATE_LEG | Y | n |
| 11:33 | 11:34 | LEG_UP | 2 | 33.75 | LATE_LEG | Y | Y |
| 11:35 | 11:35 | LEG_DOWN | 1 | 11.25 | LATE_LEG | Y | n |
| 11:36 | 11:37 | LEG_UP | 2 | 13.50 | LATE_LEG | Y | Y |
| 11:38 | 11:38 | LEG_DOWN | 1 | 13.50 | LATE_LEG | Y | n |
| 11:39 | 11:39 | LEG_UP | 1 | 17.50 | LATE_LEG | Y | n |
| 11:40 | 11:40 | CONFLICT | 1 | 16.50 | LATE_LEG | Y | n |
| 11:41 | 11:41 | FLAT | 1 | 6.75 | LATE_LEG | Y | n |
| 11:42 | 11:43 | CONFLICT | 2 | 11.75 | LATE_LEG | Y | n |
| 11:44 | 11:44 | LEG_UP | 1 | 8.25 | LATE_LEG | Y | n |
| 11:45 | 11:47 | CONFLICT | 3 | 18.25 | LATE_LEG | Y | n |
| 11:48 | 11:49 | LEG_DOWN | 2 | 14.00 | LATE_LEG | Y | Y |
| 11:50 | 11:52 | CONFLICT | 3 | 16.75 | LATE_LEG | Y | n |
| 11:53 | 11:53 | LEG_UP | 1 | 10.50 | LATE_LEG | Y | n |
| 11:54 | 11:54 | LEG_DOWN | 1 | 10.00 | LATE_LEG | Y | n |
| 11:55 | 11:56 | LEG_UP | 2 | 18.00 | LATE_LEG | Y | Y |
| 11:57 | 11:57 | LEG_DOWN | 1 | 10.25 | LATE_LEG | Y | n |
| 11:58 | 11:58 | FLAT | 1 | 6.50 | LATE_LEG | Y | n |
| 11:59 | 11:59 | LEG_UP | 1 | 13.75 | LATE_LEG | Y | n |
| 12:00 | 12:01 | LEG_DOWN | 2 | 55.75 | SCAN_POST | . | Y |
| 12:02 | 12:05 | CONFLICT | 4 | 23.50 | SCAN_POST | . | n |
| 12:06 | 12:06 | LEG_DOWN | 1 | 37.25 | SCAN_POST | . | n |
| 12:07 | 12:07 | LEG_UP | 1 | 18.75 | SCAN_POST | . | n |
| 12:08 | 12:08 | LEG_DOWN | 1 | 13.75 | SCAN_POST | . | n |
| 12:09 | 12:10 | LEG_UP | 2 | 19.25 | SCAN_POST | . | Y |
| 12:11 | 12:11 | LEG_DOWN | 1 | 11.50 | SCAN_POST | . | n |
| 12:12 | 12:12 | CONFLICT | 1 | 15.75 | SCAN_POST | . | n |
| 12:13 | 12:13 | LEG_UP | 1 | 9.00 | SCAN_POST | . | n |
| 12:14 | 12:16 | CONFLICT | 3 | 20.50 | SCAN_POST | . | n |
| 12:17 | 12:17 | LEG_UP | 1 | 22.00 | SCAN_POST | . | n |
| 12:18 | 12:18 | LEG_DOWN | 1 | 20.50 | SCAN_POST | . | n |
| 12:19 | 12:20 | CONFLICT | 2 | 14.00 | SCAN_POST | . | n |
| 12:21 | 12:21 | LEG_DOWN | 1 | 24.25 | SCAN_POST | . | n |
| 12:22 | 12:22 | LEG_UP | 1 | 20.25 | SCAN_POST | . | n |
| 12:23 | 12:23 | LEG_DOWN | 1 | 11.25 | SCAN_POST | . | n |
| 12:24 | 12:24 | FLAT | 1 | 7.50 | SCAN_POST | . | n |
| 12:25 | 12:25 | LEG_DOWN | 1 | 12.00 | SCAN_POST | . | n |
| 12:26 | 12:26 | LEG_UP | 1 | 20.75 | SCAN_POST | . | n |
| 12:27 | 12:27 | LEG_DOWN | 1 | 21.25 | SCAN_POST | . | n |
| 12:28 | 12:28 | LEG_UP | 1 | 12.50 | SCAN_POST | . | n |
| 12:29 | 12:29 | LEG_DOWN | 1 | 16.75 | SCAN_POST | . | n |

</details>

## 2026-08-04

- day median bar range: **10.62pt** (p90 18.0pt, 110 bars)
- partition exact: **True** · unreachable labels: none

### Atom distribution

| atom | count | share |
|---|---|---|
| LEG_UP | 22/74 | 30% |
| LEG_DOWN | 20/74 | 27% |
| FLAT | 9/74 | 12% |
| CONFLICT | 23/74 | 31% |

### Named structures

| structure | count | share |
|---|---|---|
| LADDER_UP | 3/6 | 50% |
| V_UP | 2/6 | 33% |
| BOX_UP | 1/6 | 17% |

<details><summary>Every named structure, in time order</summary>

| structure | start | end | bars | pause |
|---|---|---|---|---|
| V_UP | 10:47 | 10:51 | 5 | - |
| LADDER_UP | 11:05 | 11:07 | 3 | - |
| BOX_UP | 11:20 | 11:28 | 9 | 5 |
| V_UP | 11:39 | 11:42 | 4 | - |
| LADDER_UP | 11:43 | 11:45 | 3 | - |
| LADDER_UP | 12:12 | 12:14 | 3 | - |

</details>

### Full atom timeline

<details><summary>Every segment, in time order</summary>

| start | end | atom | bars | extent | zone | frame | confirmed |
|---|---|---|---|---|---|---|---|
| 10:40 | 10:41 | LEG_UP | 2 | 16.00 | SCAN_PRE | . | Y |
| 10:42 | 10:44 | FLAT | 3 | 8.25 | SCAN_PRE | . | n |
| 10:45 | 10:45 | CONFLICT | 1 | 24.25 | SCAN_PRE | . | n |
| 10:46 | 10:46 | LEG_DOWN | 1 | 24.75 | SCAN_PRE | . | n |
| 10:47 | 10:49 | LEG_UP | 3 | 23.75 | SCAN_PRE | . | Y |
| 10:50 | 10:51 | LEG_DOWN | 2 | 24.50 | SCAN_PRE | . | Y |
| 10:52 | 10:57 | CONFLICT | 6 | 14.00 | SCAN_PRE | . | n |
| 10:58 | 10:59 | LEG_UP | 2 | 14.75 | SCAN_PRE | . | Y |
| 11:00 | 11:00 | CONFLICT | 1 | 16.00 | EARLY_LEG | Y | n |
| 11:01 | 11:01 | LEG_UP | 1 | 9.50 | EARLY_LEG | Y | n |
| 11:02 | 11:02 | FLAT | 1 | 6.25 | EARLY_LEG | Y | n |
| 11:03 | 11:03 | CONFLICT | 1 | 15.00 | EARLY_LEG | Y | n |
| 11:04 | 11:04 | FLAT | 1 | 5.50 | EARLY_LEG | Y | n |
| 11:05 | 11:07 | LEG_UP | 3 | 22.25 | EARLY_LEG | Y | Y |
| 11:08 | 11:08 | CONFLICT | 1 | 7.75 | EARLY_LEG | Y | n |
| 11:09 | 11:09 | LEG_UP | 1 | 6.50 | EARLY_LEG | Y | n |
| 11:10 | 11:10 | CONFLICT | 1 | 7.25 | EARLY_LEG | Y | n |
| 11:11 | 11:11 | LEG_UP | 1 | 13.00 | EARLY_LEG | Y | n |
| 11:12 | 11:12 | LEG_DOWN | 1 | 7.75 | EARLY_LEG | Y | n |
| 11:13 | 11:14 | CONFLICT | 2 | 12.75 | EARLY_LEG | Y | n |
| 11:15 | 11:15 | LEG_DOWN | 1 | 14.25 | EARLY_LEG | Y | n |
| 11:16 | 11:18 | CONFLICT | 3 | 17.00 | EARLY_LEG | Y | n |
| 11:19 | 11:19 | LEG_DOWN | 1 | 9.00 | EARLY_LEG | Y | n |
| 11:20 | 11:21 | LEG_UP | 2 | 20.25 | EARLY_LEG | Y | Y |
| 11:22 | 11:22 | CONFLICT | 1 | 7.25 | EARLY_LEG | Y | n |
| 11:23 | 11:23 | FLAT | 1 | 5.50 | EARLY_LEG | Y | n |
| 11:24 | 11:25 | CONFLICT | 2 | 9.00 | EARLY_LEG | Y | n |
| 11:26 | 11:26 | FLAT | 1 | 4.75 | EARLY_LEG | Y | n |
| 11:27 | 11:28 | LEG_DOWN | 2 | 18.25 | EARLY_LEG | Y | Y |
| 11:29 | 11:29 | FLAT | 1 | 5.75 | EARLY_LEG | Y | n |
| 11:30 | 11:30 | LEG_UP | 1 | 17.75 | LATE_LEG | Y | n |
| 11:31 | 11:31 | LEG_DOWN | 1 | 13.00 | LATE_LEG | Y | n |
| 11:32 | 11:32 | LEG_UP | 1 | 13.50 | LATE_LEG | Y | n |
| 11:33 | 11:33 | CONFLICT | 1 | 11.00 | LATE_LEG | Y | n |
| 11:34 | 11:34 | LEG_DOWN | 1 | 15.25 | LATE_LEG | Y | n |
| 11:35 | 11:35 | FLAT | 1 | 5.25 | LATE_LEG | Y | n |
| 11:36 | 11:36 | LEG_DOWN | 1 | 21.25 | LATE_LEG | Y | n |
| 11:37 | 11:37 | LEG_UP | 1 | 14.50 | LATE_LEG | Y | n |
| 11:38 | 11:38 | LEG_DOWN | 1 | 13.25 | LATE_LEG | Y | n |
| 11:39 | 11:40 | LEG_UP | 2 | 16.75 | LATE_LEG | Y | Y |
| 11:41 | 11:42 | LEG_DOWN | 2 | 11.50 | LATE_LEG | Y | Y |
| 11:43 | 11:45 | LEG_UP | 3 | 57.50 | LATE_LEG | Y | Y |
| 11:46 | 11:49 | CONFLICT | 4 | 20.25 | LATE_LEG | Y | n |
| 11:50 | 11:50 | LEG_DOWN | 1 | 19.00 | LATE_LEG | Y | n |
| 11:51 | 11:51 | CONFLICT | 1 | 11.50 | LATE_LEG | Y | n |
| 11:52 | 11:52 | LEG_UP | 1 | 20.75 | LATE_LEG | Y | n |
| 11:53 | 11:53 | LEG_DOWN | 1 | 16.75 | LATE_LEG | Y | n |
| 11:54 | 11:54 | LEG_UP | 1 | 10.75 | LATE_LEG | Y | n |
| 11:55 | 11:55 | CONFLICT | 1 | 8.25 | LATE_LEG | Y | n |
| 11:56 | 11:56 | LEG_DOWN | 1 | 13.00 | LATE_LEG | Y | n |
| 11:57 | 11:57 | CONFLICT | 1 | 14.75 | LATE_LEG | Y | n |
| 11:58 | 11:58 | LEG_UP | 1 | 10.75 | LATE_LEG | Y | n |
| 11:59 | 11:59 | LEG_DOWN | 1 | 10.00 | LATE_LEG | Y | n |
| 12:00 | 12:00 | LEG_UP | 1 | 21.75 | SCAN_POST | . | n |
| 12:01 | 12:02 | CONFLICT | 2 | 19.00 | SCAN_POST | . | n |
| 12:03 | 12:03 | LEG_UP | 1 | 14.50 | SCAN_POST | . | n |
| 12:04 | 12:05 | CONFLICT | 2 | 14.00 | SCAN_POST | . | n |
| 12:06 | 12:07 | LEG_DOWN | 2 | 13.00 | SCAN_POST | . | Y |
| 12:08 | 12:08 | CONFLICT | 1 | 12.75 | SCAN_POST | . | n |
| 12:09 | 12:09 | LEG_DOWN | 1 | 10.25 | SCAN_POST | . | n |
| 12:10 | 12:10 | CONFLICT | 1 | 9.00 | SCAN_POST | . | n |
| 12:11 | 12:11 | LEG_DOWN | 1 | 11.50 | SCAN_POST | . | n |
| 12:12 | 12:14 | LEG_UP | 3 | 30.25 | SCAN_POST | . | Y |
| 12:15 | 12:15 | CONFLICT | 1 | 8.25 | SCAN_POST | . | n |
| 12:16 | 12:16 | LEG_DOWN | 1 | 8.75 | SCAN_POST | . | n |
| 12:17 | 12:17 | LEG_UP | 1 | 9.00 | SCAN_POST | . | n |
| 12:18 | 12:19 | CONFLICT | 2 | 12.50 | SCAN_POST | . | n |
| 12:20 | 12:21 | LEG_UP | 2 | 16.50 | SCAN_POST | . | Y |
| 12:22 | 12:22 | FLAT | 1 | 5.25 | SCAN_POST | . | n |
| 12:23 | 12:23 | CONFLICT | 1 | 11.50 | SCAN_POST | . | n |
| 12:24 | 12:24 | LEG_DOWN | 1 | 13.75 | SCAN_POST | . | n |
| 12:25 | 12:27 | CONFLICT | 3 | 14.50 | SCAN_POST | . | n |
| 12:28 | 12:28 | LEG_UP | 1 | 14.25 | SCAN_POST | . | n |
| 12:29 | 12:29 | FLAT | 1 | 5.50 | SCAN_POST | . | n |

</details>

## 2026-08-06

- day median bar range: **10.12pt** (p90 18.0pt, 110 bars)
- partition exact: **True** · unreachable labels: none

### Atom distribution

| atom | count | share |
|---|---|---|
| LEG_UP | 23/69 | 33% |
| LEG_DOWN | 21/69 | 30% |
| FLAT | 6/69 | 9% |
| CONFLICT | 19/69 | 28% |

### Named structures

| structure | count | share |
|---|---|---|
| LADDER_DOWN | 3/8 | 38% |
| V_UP | 2/8 | 25% |
| LADDER_UP | 1/8 | 12% |
| BOX_UP | 1/8 | 12% |
| V_DOWN | 1/8 | 12% |

<details><summary>Every named structure, in time order</summary>

| structure | start | end | bars | pause |
|---|---|---|---|---|
| LADDER_UP | 10:53 | 10:55 | 3 | - |
| V_UP | 11:01 | 11:04 | 4 | - |
| LADDER_DOWN | 11:34 | 11:36 | 3 | - |
| LADDER_DOWN | 11:38 | 11:41 | 4 | - |
| BOX_UP | 11:46 | 11:51 | 6 | 2 |
| LADDER_DOWN | 12:00 | 12:03 | 4 | - |
| V_DOWN | 12:05 | 12:09 | 5 | - |
| V_UP | 12:15 | 12:21 | 7 | - |

</details>

### Full atom timeline

<details><summary>Every segment, in time order</summary>

| start | end | atom | bars | extent | zone | frame | confirmed |
|---|---|---|---|---|---|---|---|
| 10:40 | 10:40 | LEG_UP | 1 | 11.75 | SCAN_PRE | . | n |
| 10:41 | 10:41 | FLAT | 1 | 5.25 | SCAN_PRE | . | n |
| 10:42 | 10:42 | LEG_UP | 1 | 11.25 | SCAN_PRE | . | n |
| 10:43 | 10:43 | CONFLICT | 1 | 8.75 | SCAN_PRE | . | n |
| 10:44 | 10:44 | LEG_DOWN | 1 | 10.75 | SCAN_PRE | . | n |
| 10:45 | 10:45 | LEG_UP | 1 | 7.00 | SCAN_PRE | . | n |
| 10:46 | 10:46 | CONFLICT | 1 | 7.00 | SCAN_PRE | . | n |
| 10:47 | 10:47 | LEG_UP | 1 | 19.25 | SCAN_PRE | . | n |
| 10:48 | 10:48 | CONFLICT | 1 | 8.75 | SCAN_PRE | . | n |
| 10:49 | 10:49 | FLAT | 1 | 5.75 | SCAN_PRE | . | n |
| 10:50 | 10:50 | LEG_DOWN | 1 | 12.00 | SCAN_PRE | . | n |
| 10:51 | 10:52 | CONFLICT | 2 | 11.00 | SCAN_PRE | . | n |
| 10:53 | 10:55 | LEG_UP | 3 | 17.25 | SCAN_PRE | . | Y |
| 10:56 | 10:56 | FLAT | 1 | 5.25 | SCAN_PRE | . | n |
| 10:57 | 10:57 | LEG_UP | 1 | 12.75 | SCAN_PRE | . | n |
| 10:58 | 10:58 | LEG_DOWN | 1 | 8.25 | SCAN_PRE | . | n |
| 10:59 | 10:59 | CONFLICT | 1 | 7.25 | SCAN_PRE | . | n |
| 11:00 | 11:00 | LEG_DOWN | 1 | 14.75 | EARLY_LEG | Y | n |
| 11:01 | 11:02 | LEG_UP | 2 | 21.00 | EARLY_LEG | Y | Y |
| 11:03 | 11:04 | LEG_DOWN | 2 | 19.75 | EARLY_LEG | Y | Y |
| 11:05 | 11:05 | CONFLICT | 1 | 8.25 | EARLY_LEG | Y | n |
| 11:06 | 11:06 | LEG_DOWN | 1 | 7.25 | EARLY_LEG | Y | n |
| 11:07 | 11:09 | CONFLICT | 3 | 13.50 | EARLY_LEG | Y | n |
| 11:10 | 11:10 | LEG_DOWN | 1 | 7.50 | EARLY_LEG | Y | n |
| 11:11 | 11:11 | FLAT | 1 | 5.00 | EARLY_LEG | Y | n |
| 11:12 | 11:12 | LEG_UP | 1 | 7.00 | EARLY_LEG | Y | n |
| 11:13 | 11:13 | LEG_DOWN | 1 | 12.50 | EARLY_LEG | Y | n |
| 11:14 | 11:14 | LEG_UP | 1 | 7.75 | EARLY_LEG | Y | n |
| 11:15 | 11:15 | LEG_DOWN | 1 | 10.25 | EARLY_LEG | Y | n |
| 11:16 | 11:16 | LEG_UP | 1 | 20.00 | EARLY_LEG | Y | n |
| 11:17 | 11:17 | CONFLICT | 1 | 7.25 | EARLY_LEG | Y | n |
| 11:18 | 11:18 | FLAT | 1 | 5.75 | EARLY_LEG | Y | n |
| 11:19 | 11:19 | CONFLICT | 1 | 9.50 | EARLY_LEG | Y | n |
| 11:20 | 11:20 | LEG_UP | 1 | 9.00 | EARLY_LEG | Y | n |
| 11:21 | 11:21 | LEG_DOWN | 1 | 10.00 | EARLY_LEG | Y | n |
| 11:22 | 11:22 | LEG_UP | 1 | 18.50 | EARLY_LEG | Y | n |
| 11:23 | 11:26 | CONFLICT | 4 | 12.25 | EARLY_LEG | Y | n |
| 11:27 | 11:27 | FLAT | 1 | 5.00 | EARLY_LEG | Y | n |
| 11:28 | 11:28 | LEG_UP | 1 | 7.00 | EARLY_LEG | Y | n |
| 11:29 | 11:30 | LEG_DOWN | 2 | 15.25 | EARLY_LEG | Y | Y |
| 11:31 | 11:33 | CONFLICT | 3 | 13.00 | LATE_LEG | Y | n |
| 11:34 | 11:36 | LEG_DOWN | 3 | 18.50 | LATE_LEG | Y | Y |
| 11:37 | 11:37 | CONFLICT | 1 | 8.25 | LATE_LEG | Y | n |
| 11:38 | 11:41 | LEG_DOWN | 4 | 25.25 | LATE_LEG | Y | Y |
| 11:42 | 11:44 | CONFLICT | 3 | 14.25 | LATE_LEG | Y | n |
| 11:45 | 11:45 | LEG_DOWN | 1 | 13.25 | LATE_LEG | Y | n |
| 11:46 | 11:47 | LEG_UP | 2 | 20.00 | LATE_LEG | Y | Y |
| 11:48 | 11:49 | CONFLICT | 2 | 12.00 | LATE_LEG | Y | n |
| 11:50 | 11:51 | LEG_DOWN | 2 | 19.25 | LATE_LEG | Y | Y |
| 11:52 | 11:52 | LEG_UP | 1 | 6.75 | LATE_LEG | Y | n |
| 11:53 | 11:53 | LEG_DOWN | 1 | 10.25 | LATE_LEG | Y | n |
| 11:54 | 11:58 | CONFLICT | 5 | 15.00 | LATE_LEG | Y | n |
| 11:59 | 11:59 | LEG_UP | 1 | 17.50 | LATE_LEG | Y | n |
| 12:00 | 12:03 | LEG_DOWN | 4 | 105.00 | SCAN_POST | . | Y |
| 12:04 | 12:04 | LEG_UP | 1 | 23.25 | SCAN_POST | . | n |
| 12:05 | 12:06 | LEG_DOWN | 2 | 36.50 | SCAN_POST | . | Y |
| 12:07 | 12:09 | LEG_UP | 3 | 51.25 | SCAN_POST | . | Y |
| 12:10 | 12:10 | CONFLICT | 1 | 10.75 | SCAN_POST | . | n |
| 12:11 | 12:11 | LEG_DOWN | 1 | 11.25 | SCAN_POST | . | n |
| 12:12 | 12:13 | LEG_UP | 2 | 17.00 | SCAN_POST | . | Y |
| 12:14 | 12:14 | CONFLICT | 1 | 9.75 | SCAN_POST | . | n |
| 12:15 | 12:19 | LEG_UP | 5 | 43.25 | SCAN_POST | . | Y |
| 12:20 | 12:21 | LEG_DOWN | 2 | 16.50 | SCAN_POST | . | Y |
| 12:22 | 12:22 | LEG_UP | 1 | 14.75 | SCAN_POST | . | n |
| 12:23 | 12:23 | LEG_DOWN | 1 | 14.25 | SCAN_POST | . | n |
| 12:24 | 12:24 | CONFLICT | 1 | 10.25 | SCAN_POST | . | n |
| 12:25 | 12:25 | LEG_UP | 1 | 13.50 | SCAN_POST | . | n |
| 12:26 | 12:28 | CONFLICT | 3 | 13.50 | SCAN_POST | . | n |
| 12:29 | 12:29 | LEG_UP | 1 | 15.25 | SCAN_POST | . | n |

</details>

## 2026-08-07

- day median bar range: **7.0pt** (p90 11.5pt, 110 bars)
- partition exact: **True** · unreachable labels: none

### Atom distribution

| atom | count | share |
|---|---|---|
| LEG_UP | 29/83 | 35% |
| LEG_DOWN | 25/83 | 30% |
| FLAT | 2/83 | 2% |
| CONFLICT | 27/83 | 33% |

### Named structures

| structure | count | share |
|---|---|---|
| V_UP | 1/3 | 33% |
| LADDER_DOWN | 1/3 | 33% |
| LADDER_UP | 1/3 | 33% |

<details><summary>Every named structure, in time order</summary>

| structure | start | end | bars | pause |
|---|---|---|---|---|
| V_UP | 11:18 | 11:22 | 5 | - |
| LADDER_DOWN | 11:51 | 11:53 | 3 | - |
| LADDER_UP | 12:22 | 12:25 | 4 | - |

</details>

### Full atom timeline

<details><summary>Every segment, in time order</summary>

| start | end | atom | bars | extent | zone | frame | confirmed |
|---|---|---|---|---|---|---|---|
| 10:40 | 10:40 | LEG_DOWN | 1 | 10.50 | SCAN_PRE | . | n |
| 10:41 | 10:42 | CONFLICT | 2 | 11.00 | SCAN_PRE | . | n |
| 10:43 | 10:43 | LEG_UP | 1 | 6.75 | SCAN_PRE | . | n |
| 10:44 | 10:44 | CONFLICT | 1 | 5.25 | SCAN_PRE | . | n |
| 10:45 | 10:45 | LEG_UP | 1 | 10.00 | SCAN_PRE | . | n |
| 10:46 | 10:47 | CONFLICT | 2 | 7.00 | SCAN_PRE | . | n |
| 10:48 | 10:48 | LEG_DOWN | 1 | 11.50 | SCAN_PRE | . | n |
| 10:49 | 10:49 | LEG_UP | 1 | 6.50 | SCAN_PRE | . | n |
| 10:50 | 10:50 | CONFLICT | 1 | 6.25 | SCAN_PRE | . | n |
| 10:51 | 10:51 | LEG_DOWN | 1 | 5.25 | SCAN_PRE | . | n |
| 10:52 | 10:52 | CONFLICT | 1 | 9.00 | SCAN_PRE | . | n |
| 10:53 | 10:53 | LEG_DOWN | 1 | 5.50 | SCAN_PRE | . | n |
| 10:54 | 10:54 | LEG_UP | 1 | 6.75 | SCAN_PRE | . | n |
| 10:55 | 10:55 | LEG_DOWN | 1 | 7.00 | SCAN_PRE | . | n |
| 10:56 | 10:56 | CONFLICT | 1 | 7.75 | SCAN_PRE | . | n |
| 10:57 | 10:57 | LEG_DOWN | 1 | 10.00 | SCAN_PRE | . | n |
| 10:58 | 10:58 | CONFLICT | 1 | 8.75 | SCAN_PRE | . | n |
| 10:59 | 10:59 | LEG_DOWN | 1 | 6.50 | SCAN_PRE | . | n |
| 11:00 | 11:00 | LEG_UP | 1 | 6.75 | EARLY_LEG | Y | n |
| 11:01 | 11:01 | LEG_DOWN | 1 | 8.00 | EARLY_LEG | Y | n |
| 11:02 | 11:02 | LEG_UP | 1 | 12.75 | EARLY_LEG | Y | n |
| 11:03 | 11:03 | CONFLICT | 1 | 7.25 | EARLY_LEG | Y | n |
| 11:04 | 11:04 | LEG_DOWN | 1 | 6.75 | EARLY_LEG | Y | n |
| 11:05 | 11:07 | CONFLICT | 3 | 12.75 | EARLY_LEG | Y | n |
| 11:08 | 11:08 | LEG_DOWN | 1 | 11.00 | EARLY_LEG | Y | n |
| 11:09 | 11:09 | CONFLICT | 1 | 10.50 | EARLY_LEG | Y | n |
| 11:10 | 11:10 | LEG_UP | 1 | 11.50 | EARLY_LEG | Y | n |
| 11:11 | 11:11 | LEG_DOWN | 1 | 5.75 | EARLY_LEG | Y | n |
| 11:12 | 11:12 | CONFLICT | 1 | 6.00 | EARLY_LEG | Y | n |
| 11:13 | 11:13 | LEG_UP | 1 | 6.25 | EARLY_LEG | Y | n |
| 11:14 | 11:14 | LEG_DOWN | 1 | 14.00 | EARLY_LEG | Y | n |
| 11:15 | 11:15 | LEG_UP | 1 | 6.25 | EARLY_LEG | Y | n |
| 11:16 | 11:16 | LEG_DOWN | 1 | 10.25 | EARLY_LEG | Y | n |
| 11:17 | 11:17 | CONFLICT | 1 | 6.00 | EARLY_LEG | Y | n |
| 11:18 | 11:19 | LEG_UP | 2 | 6.75 | EARLY_LEG | Y | Y |
| 11:20 | 11:22 | LEG_DOWN | 3 | 17.25 | EARLY_LEG | Y | Y |
| 11:23 | 11:23 | LEG_UP | 1 | 11.25 | EARLY_LEG | Y | n |
| 11:24 | 11:24 | CONFLICT | 1 | 8.50 | EARLY_LEG | Y | n |
| 11:25 | 11:25 | LEG_UP | 1 | 8.25 | EARLY_LEG | Y | n |
| 11:26 | 11:26 | CONFLICT | 1 | 6.50 | EARLY_LEG | Y | n |
| 11:27 | 11:27 | LEG_DOWN | 1 | 5.00 | EARLY_LEG | Y | n |
| 11:28 | 11:29 | LEG_UP | 2 | 19.75 | EARLY_LEG | Y | Y |
| 11:30 | 11:30 | LEG_DOWN | 1 | 7.50 | LATE_LEG | Y | n |
| 11:31 | 11:32 | CONFLICT | 2 | 8.75 | LATE_LEG | Y | n |
| 11:33 | 11:33 | LEG_UP | 1 | 5.75 | LATE_LEG | Y | n |
| 11:34 | 11:34 | CONFLICT | 1 | 5.25 | LATE_LEG | Y | n |
| 11:35 | 11:35 | LEG_UP | 1 | 4.50 | LATE_LEG | Y | n |
| 11:36 | 11:36 | LEG_DOWN | 1 | 8.00 | LATE_LEG | Y | n |
| 11:37 | 11:37 | LEG_UP | 1 | 9.00 | LATE_LEG | Y | n |
| 11:38 | 11:40 | CONFLICT | 3 | 10.25 | LATE_LEG | Y | n |
| 11:41 | 11:41 | LEG_DOWN | 1 | 5.00 | LATE_LEG | Y | n |
| 11:42 | 11:42 | LEG_UP | 1 | 5.50 | LATE_LEG | Y | n |
| 11:43 | 11:43 | FLAT | 1 | 3.75 | LATE_LEG | Y | n |
| 11:44 | 11:44 | LEG_UP | 1 | 6.50 | LATE_LEG | Y | n |
| 11:45 | 11:45 | CONFLICT | 1 | 6.75 | LATE_LEG | Y | n |
| 11:46 | 11:46 | LEG_DOWN | 1 | 11.75 | LATE_LEG | Y | n |
| 11:47 | 11:49 | CONFLICT | 3 | 12.75 | LATE_LEG | Y | n |
| 11:50 | 11:50 | LEG_UP | 1 | 6.75 | LATE_LEG | Y | n |
| 11:51 | 11:53 | LEG_DOWN | 3 | 18.50 | LATE_LEG | Y | Y |
| 11:54 | 11:57 | CONFLICT | 4 | 6.50 | LATE_LEG | Y | n |
| 11:58 | 11:58 | LEG_UP | 1 | 5.00 | LATE_LEG | Y | n |
| 11:59 | 11:59 | CONFLICT | 1 | 4.75 | LATE_LEG | Y | n |
| 12:00 | 12:00 | LEG_UP | 1 | 28.50 | SCAN_POST | . | n |
| 12:01 | 12:01 | CONFLICT | 1 | 13.50 | SCAN_POST | . | n |
| 12:02 | 12:02 | LEG_DOWN | 1 | 10.50 | SCAN_POST | . | n |
| 12:03 | 12:04 | LEG_UP | 2 | 12.50 | SCAN_POST | . | Y |
| 12:05 | 12:08 | CONFLICT | 4 | 18.75 | SCAN_POST | . | n |
| 12:09 | 12:09 | LEG_UP | 1 | 10.25 | SCAN_POST | . | n |
| 12:10 | 12:10 | CONFLICT | 1 | 5.25 | SCAN_POST | . | n |
| 12:11 | 12:11 | LEG_UP | 1 | 9.25 | SCAN_POST | . | n |
| 12:12 | 12:13 | CONFLICT | 2 | 11.00 | SCAN_POST | . | n |
| 12:14 | 12:14 | LEG_DOWN | 1 | 8.75 | SCAN_POST | . | n |
| 12:15 | 12:15 | LEG_UP | 1 | 8.00 | SCAN_POST | . | n |
| 12:16 | 12:16 | FLAT | 1 | 3.75 | SCAN_POST | . | n |
| 12:17 | 12:17 | CONFLICT | 1 | 10.00 | SCAN_POST | . | n |
| 12:18 | 12:18 | LEG_UP | 1 | 9.50 | SCAN_POST | . | n |
| 12:19 | 12:19 | LEG_DOWN | 1 | 10.75 | SCAN_POST | . | n |
| 12:20 | 12:20 | LEG_UP | 1 | 14.75 | SCAN_POST | . | n |
| 12:21 | 12:21 | LEG_DOWN | 1 | 10.50 | SCAN_POST | . | n |
| 12:22 | 12:25 | LEG_UP | 4 | 17.50 | SCAN_POST | . | Y |
| 12:26 | 12:27 | CONFLICT | 2 | 7.50 | SCAN_POST | . | n |
| 12:28 | 12:28 | LEG_UP | 1 | 6.50 | SCAN_POST | . | n |
| 12:29 | 12:29 | LEG_DOWN | 1 | 14.25 | SCAN_POST | . | n |

</details>

## 2026-08-10

- day median bar range: **8.12pt** (p90 14.75pt, 110 bars)
- partition exact: **True** · unreachable labels: none

### Atom distribution

| atom | count | share |
|---|---|---|
| LEG_UP | 22/75 | 29% |
| LEG_DOWN | 24/75 | 32% |
| FLAT | 5/75 | 7% |
| CONFLICT | 24/75 | 32% |

### Named structures

| structure | count | share |
|---|---|---|
| BOX_UP | 2/8 | 25% |
| V_DOWN | 2/8 | 25% |
| V_UP | 2/8 | 25% |
| LADDER_UP | 1/8 | 12% |
| BOX_DOWN | 1/8 | 12% |

<details><summary>Every named structure, in time order</summary>

| structure | start | end | bars | pause |
|---|---|---|---|---|
| BOX_UP | 10:50 | 10:54 | 5 | 1 |
| BOX_UP | 11:03 | 11:11 | 9 | 1 |
| LADDER_UP | 11:22 | 11:24 | 3 | - |
| V_DOWN | 11:30 | 11:34 | 5 | - |
| BOX_DOWN | 11:39 | 11:45 | 7 | 3 |
| V_UP | 11:50 | 11:54 | 5 | - |
| V_DOWN | 12:11 | 12:15 | 5 | - |
| V_UP | 12:20 | 12:23 | 4 | - |

</details>

### Full atom timeline

<details><summary>Every segment, in time order</summary>

| start | end | atom | bars | extent | zone | frame | confirmed |
|---|---|---|---|---|---|---|---|
| 10:40 | 10:41 | CONFLICT | 2 | 11.75 | SCAN_PRE | . | n |
| 10:42 | 10:42 | FLAT | 1 | 4.00 | SCAN_PRE | . | n |
| 10:43 | 10:43 | LEG_DOWN | 1 | 7.25 | SCAN_PRE | . | n |
| 10:44 | 10:44 | LEG_UP | 1 | 11.00 | SCAN_PRE | . | n |
| 10:45 | 10:45 | LEG_DOWN | 1 | 7.75 | SCAN_PRE | . | n |
| 10:46 | 10:46 | LEG_UP | 1 | 12.50 | SCAN_PRE | . | n |
| 10:47 | 10:47 | CONFLICT | 1 | 6.00 | SCAN_PRE | . | n |
| 10:48 | 10:48 | FLAT | 1 | 3.50 | SCAN_PRE | . | n |
| 10:49 | 10:49 | CONFLICT | 1 | 5.25 | SCAN_PRE | . | n |
| 10:50 | 10:51 | LEG_UP | 2 | 10.50 | SCAN_PRE | . | Y |
| 10:52 | 10:52 | CONFLICT | 1 | 6.75 | SCAN_PRE | . | n |
| 10:53 | 10:54 | LEG_DOWN | 2 | 6.50 | SCAN_PRE | . | Y |
| 10:55 | 10:55 | CONFLICT | 1 | 7.00 | SCAN_PRE | . | n |
| 10:56 | 10:56 | LEG_DOWN | 1 | 8.50 | SCAN_PRE | . | n |
| 10:57 | 10:57 | LEG_UP | 1 | 8.50 | SCAN_PRE | . | n |
| 10:58 | 10:58 | FLAT | 1 | 3.50 | SCAN_PRE | . | n |
| 10:59 | 10:59 | LEG_DOWN | 1 | 7.25 | SCAN_PRE | . | n |
| 11:00 | 11:02 | CONFLICT | 3 | 18.50 | EARLY_LEG | Y | n |
| 11:03 | 11:04 | LEG_UP | 2 | 21.50 | EARLY_LEG | Y | Y |
| 11:05 | 11:05 | CONFLICT | 1 | 7.75 | EARLY_LEG | Y | n |
| 11:06 | 11:11 | LEG_DOWN | 6 | 35.00 | EARLY_LEG | Y | Y |
| 11:12 | 11:12 | FLAT | 1 | 3.50 | EARLY_LEG | Y | n |
| 11:13 | 11:14 | LEG_DOWN | 2 | 10.50 | EARLY_LEG | Y | Y |
| 11:15 | 11:15 | LEG_UP | 1 | 6.00 | EARLY_LEG | Y | n |
| 11:16 | 11:16 | CONFLICT | 1 | 6.50 | EARLY_LEG | Y | n |
| 11:17 | 11:18 | LEG_UP | 2 | 11.25 | EARLY_LEG | Y | Y |
| 11:19 | 11:19 | CONFLICT | 1 | 6.75 | EARLY_LEG | Y | n |
| 11:20 | 11:20 | LEG_UP | 1 | 13.25 | EARLY_LEG | Y | n |
| 11:21 | 11:21 | CONFLICT | 1 | 8.50 | EARLY_LEG | Y | n |
| 11:22 | 11:24 | LEG_UP | 3 | 16.50 | EARLY_LEG | Y | Y |
| 11:25 | 11:25 | CONFLICT | 1 | 7.75 | EARLY_LEG | Y | n |
| 11:26 | 11:26 | LEG_DOWN | 1 | 10.25 | EARLY_LEG | Y | n |
| 11:27 | 11:27 | LEG_UP | 1 | 6.00 | EARLY_LEG | Y | n |
| 11:28 | 11:28 | LEG_DOWN | 1 | 7.25 | EARLY_LEG | Y | n |
| 11:29 | 11:29 | LEG_UP | 1 | 5.75 | EARLY_LEG | Y | n |
| 11:30 | 11:32 | LEG_DOWN | 3 | 16.25 | LATE_LEG | Y | Y |
| 11:33 | 11:34 | LEG_UP | 2 | 10.50 | LATE_LEG | Y | Y |
| 11:35 | 11:35 | LEG_DOWN | 1 | 13.25 | LATE_LEG | Y | n |
| 11:36 | 11:36 | CONFLICT | 1 | 10.50 | LATE_LEG | Y | n |
| 11:37 | 11:37 | LEG_DOWN | 1 | 11.00 | LATE_LEG | Y | n |
| 11:38 | 11:38 | CONFLICT | 1 | 5.25 | LATE_LEG | Y | n |
| 11:39 | 11:40 | LEG_DOWN | 2 | 15.00 | LATE_LEG | Y | Y |
| 11:41 | 11:43 | CONFLICT | 3 | 9.50 | LATE_LEG | Y | n |
| 11:44 | 11:45 | LEG_UP | 2 | 11.75 | LATE_LEG | Y | Y |
| 11:46 | 11:47 | FLAT | 2 | 5.25 | LATE_LEG | Y | n |
| 11:48 | 11:48 | CONFLICT | 1 | 8.00 | LATE_LEG | Y | n |
| 11:49 | 11:49 | LEG_DOWN | 1 | 5.00 | LATE_LEG | Y | n |
| 11:50 | 11:52 | LEG_UP | 3 | 20.25 | LATE_LEG | Y | Y |
| 11:53 | 11:54 | LEG_DOWN | 2 | 10.75 | LATE_LEG | Y | Y |
| 11:55 | 11:56 | CONFLICT | 2 | 12.00 | LATE_LEG | Y | n |
| 11:57 | 11:57 | LEG_DOWN | 1 | 15.25 | LATE_LEG | Y | n |
| 11:58 | 11:58 | LEG_UP | 1 | 14.25 | LATE_LEG | Y | n |
| 11:59 | 12:00 | LEG_DOWN | 2 | 33.75 | LATE_LEG | Y | Y |
| 12:01 | 12:01 | LEG_UP | 1 | 24.75 | SCAN_POST | . | n |
| 12:02 | 12:03 | LEG_DOWN | 2 | 18.75 | SCAN_POST | . | Y |
| 12:04 | 12:04 | CONFLICT | 1 | 11.75 | SCAN_POST | . | n |
| 12:05 | 12:05 | LEG_DOWN | 1 | 13.00 | SCAN_POST | . | n |
| 12:06 | 12:06 | CONFLICT | 1 | 9.25 | SCAN_POST | . | n |
| 12:07 | 12:07 | LEG_DOWN | 1 | 10.75 | SCAN_POST | . | n |
| 12:08 | 12:09 | CONFLICT | 2 | 7.75 | SCAN_POST | . | n |
| 12:10 | 12:10 | LEG_UP | 1 | 9.00 | SCAN_POST | . | n |
| 12:11 | 12:12 | LEG_DOWN | 2 | 32.75 | SCAN_POST | . | Y |
| 12:13 | 12:15 | LEG_UP | 3 | 28.50 | SCAN_POST | . | Y |
| 12:16 | 12:16 | LEG_DOWN | 1 | 9.00 | SCAN_POST | . | n |
| 12:17 | 12:17 | CONFLICT | 1 | 11.00 | SCAN_POST | . | n |
| 12:18 | 12:18 | LEG_DOWN | 1 | 12.75 | SCAN_POST | . | n |
| 12:19 | 12:19 | CONFLICT | 1 | 12.00 | SCAN_POST | . | n |
| 12:20 | 12:21 | LEG_UP | 2 | 23.50 | SCAN_POST | . | Y |
| 12:22 | 12:23 | LEG_DOWN | 2 | 16.50 | SCAN_POST | . | Y |
| 12:24 | 12:24 | CONFLICT | 1 | 9.75 | SCAN_POST | . | n |
| 12:25 | 12:25 | LEG_UP | 1 | 12.25 | SCAN_POST | . | n |
| 12:26 | 12:26 | CONFLICT | 1 | 12.00 | SCAN_POST | . | n |
| 12:27 | 12:27 | LEG_UP | 1 | 15.75 | SCAN_POST | . | n |
| 12:28 | 12:28 | CONFLICT | 1 | 5.00 | SCAN_POST | . | n |
| 12:29 | 12:29 | LEG_UP | 1 | 15.75 | SCAN_POST | . | n |

</details>

## 2026-08-12

- day median bar range: **6.0pt** (p90 11.5pt, 110 bars)
- partition exact: **True** · unreachable labels: none

### Atom distribution

| atom | count | share |
|---|---|---|
| LEG_UP | 19/68 | 28% |
| LEG_DOWN | 21/68 | 31% |
| FLAT | 2/68 | 3% |
| CONFLICT | 26/68 | 38% |

### Named structures

| structure | count | share |
|---|---|---|
| LADDER_DOWN | 2/4 | 50% |
| LADDER_UP | 1/4 | 25% |
| V_UP | 1/4 | 25% |

<details><summary>Every named structure, in time order</summary>

| structure | start | end | bars | pause |
|---|---|---|---|---|
| LADDER_DOWN | 10:43 | 10:45 | 3 | - |
| LADDER_DOWN | 10:51 | 10:53 | 3 | - |
| LADDER_UP | 10:58 | 11:01 | 4 | - |
| V_UP | 12:08 | 12:15 | 8 | - |

</details>

### Full atom timeline

<details><summary>Every segment, in time order</summary>

| start | end | atom | bars | extent | zone | frame | confirmed |
|---|---|---|---|---|---|---|---|
| 10:40 | 10:41 | CONFLICT | 2 | 5.00 | SCAN_PRE | . | n |
| 10:42 | 10:42 | LEG_UP | 1 | 4.25 | SCAN_PRE | . | n |
| 10:43 | 10:45 | LEG_DOWN | 3 | 17.50 | SCAN_PRE | . | Y |
| 10:46 | 10:47 | CONFLICT | 2 | 8.75 | SCAN_PRE | . | n |
| 10:48 | 10:48 | LEG_DOWN | 1 | 5.50 | SCAN_PRE | . | n |
| 10:49 | 10:50 | CONFLICT | 2 | 18.25 | SCAN_PRE | . | n |
| 10:51 | 10:53 | LEG_DOWN | 3 | 23.25 | SCAN_PRE | . | Y |
| 10:54 | 10:54 | CONFLICT | 1 | 4.75 | SCAN_PRE | . | n |
| 10:55 | 10:55 | LEG_UP | 1 | 9.75 | SCAN_PRE | . | n |
| 10:56 | 10:56 | CONFLICT | 1 | 6.75 | SCAN_PRE | . | n |
| 10:57 | 10:57 | LEG_DOWN | 1 | 5.50 | SCAN_PRE | . | n |
| 10:58 | 11:01 | LEG_UP | 4 | 18.25 | SCAN_PRE | . | Y |
| 11:02 | 11:02 | LEG_DOWN | 1 | 4.75 | EARLY_LEG | Y | n |
| 11:03 | 11:03 | LEG_UP | 1 | 9.75 | EARLY_LEG | Y | n |
| 11:04 | 11:04 | LEG_DOWN | 1 | 5.50 | EARLY_LEG | Y | n |
| 11:05 | 11:05 | LEG_UP | 1 | 10.00 | EARLY_LEG | Y | n |
| 11:06 | 11:06 | FLAT | 1 | 3.50 | EARLY_LEG | Y | n |
| 11:07 | 11:09 | CONFLICT | 3 | 6.75 | EARLY_LEG | Y | n |
| 11:10 | 11:10 | LEG_UP | 1 | 14.25 | EARLY_LEG | Y | n |
| 11:11 | 11:12 | CONFLICT | 2 | 7.25 | EARLY_LEG | Y | n |
| 11:13 | 11:13 | LEG_UP | 1 | 5.50 | EARLY_LEG | Y | n |
| 11:14 | 11:15 | LEG_DOWN | 2 | 9.75 | EARLY_LEG | Y | Y |
| 11:16 | 11:17 | CONFLICT | 2 | 5.25 | EARLY_LEG | Y | n |
| 11:18 | 11:18 | LEG_UP | 1 | 3.75 | EARLY_LEG | Y | n |
| 11:19 | 11:23 | CONFLICT | 5 | 11.50 | EARLY_LEG | Y | n |
| 11:24 | 11:24 | LEG_UP | 1 | 6.00 | EARLY_LEG | Y | n |
| 11:25 | 11:25 | LEG_DOWN | 1 | 11.00 | EARLY_LEG | Y | n |
| 11:26 | 11:26 | CONFLICT | 1 | 6.50 | EARLY_LEG | Y | n |
| 11:27 | 11:27 | LEG_UP | 1 | 4.50 | EARLY_LEG | Y | n |
| 11:28 | 11:28 | LEG_DOWN | 1 | 5.00 | EARLY_LEG | Y | n |
| 11:29 | 11:31 | CONFLICT | 3 | 9.25 | EARLY_LEG | Y | n |
| 11:32 | 11:32 | FLAT | 1 | 3.50 | LATE_LEG | Y | n |
| 11:33 | 11:33 | CONFLICT | 1 | 5.00 | LATE_LEG | Y | n |
| 11:34 | 11:34 | LEG_UP | 1 | 3.75 | LATE_LEG | Y | n |
| 11:35 | 11:36 | LEG_DOWN | 2 | 5.00 | LATE_LEG | Y | Y |
| 11:37 | 11:37 | CONFLICT | 1 | 5.50 | LATE_LEG | Y | n |
| 11:38 | 11:38 | LEG_DOWN | 1 | 5.25 | LATE_LEG | Y | n |
| 11:39 | 11:39 | CONFLICT | 1 | 6.00 | LATE_LEG | Y | n |
| 11:40 | 11:40 | LEG_UP | 1 | 8.00 | LATE_LEG | Y | n |
| 11:41 | 11:41 | CONFLICT | 1 | 6.25 | LATE_LEG | Y | n |
| 11:42 | 11:42 | LEG_UP | 1 | 6.25 | LATE_LEG | Y | n |
| 11:43 | 11:44 | CONFLICT | 2 | 6.25 | LATE_LEG | Y | n |
| 11:45 | 11:45 | LEG_DOWN | 1 | 4.50 | LATE_LEG | Y | n |
| 11:46 | 11:47 | CONFLICT | 2 | 6.00 | LATE_LEG | Y | n |
| 11:48 | 11:48 | LEG_DOWN | 1 | 24.75 | LATE_LEG | Y | n |
| 11:49 | 11:50 | CONFLICT | 2 | 38.00 | LATE_LEG | Y | n |
| 11:51 | 11:51 | LEG_UP | 1 | 11.50 | LATE_LEG | Y | n |
| 11:52 | 11:55 | CONFLICT | 4 | 8.75 | LATE_LEG | Y | n |
| 11:56 | 11:56 | LEG_DOWN | 1 | 5.25 | LATE_LEG | Y | n |
| 11:57 | 11:57 | CONFLICT | 1 | 4.50 | LATE_LEG | Y | n |
| 11:58 | 11:58 | LEG_DOWN | 1 | 5.25 | LATE_LEG | Y | n |
| 11:59 | 11:59 | CONFLICT | 1 | 13.75 | LATE_LEG | Y | n |
| 12:00 | 12:00 | LEG_UP | 1 | 18.00 | SCAN_POST | . | n |
| 12:01 | 12:02 | LEG_DOWN | 2 | 13.50 | SCAN_POST | . | Y |
| 12:03 | 12:04 | CONFLICT | 2 | 9.75 | SCAN_POST | . | n |
| 12:05 | 12:05 | LEG_DOWN | 1 | 6.25 | SCAN_POST | . | n |
| 12:06 | 12:06 | LEG_UP | 1 | 6.75 | SCAN_POST | . | n |
| 12:07 | 12:07 | CONFLICT | 1 | 10.50 | SCAN_POST | . | n |
| 12:08 | 12:09 | LEG_UP | 2 | 16.75 | SCAN_POST | . | Y |
| 12:10 | 12:15 | LEG_DOWN | 6 | 26.75 | SCAN_POST | . | Y |
| 12:16 | 12:19 | CONFLICT | 4 | 7.25 | SCAN_POST | . | n |
| 12:20 | 12:20 | LEG_UP | 1 | 10.25 | SCAN_POST | . | n |
| 12:21 | 12:21 | LEG_DOWN | 1 | 8.50 | SCAN_POST | . | n |
| 12:22 | 12:23 | CONFLICT | 2 | 5.75 | SCAN_POST | . | n |
| 12:24 | 12:24 | LEG_DOWN | 1 | 7.50 | SCAN_POST | . | n |
| 12:25 | 12:25 | LEG_UP | 1 | 14.25 | SCAN_POST | . | n |
| 12:26 | 12:26 | LEG_DOWN | 1 | 7.50 | SCAN_POST | . | n |
| 12:27 | 12:29 | CONFLICT | 3 | 6.00 | SCAN_POST | . | n |

</details>

## 2026-08-13

- day median bar range: **5.25pt** (p90 9.0pt, 110 bars)
- partition exact: **True** · unreachable labels: none

### Atom distribution

| atom | count | share |
|---|---|---|
| LEG_UP | 27/77 | 35% |
| LEG_DOWN | 21/77 | 27% |
| FLAT | 2/77 | 3% |
| CONFLICT | 27/77 | 35% |

### Named structures

| structure | count | share |
|---|---|---|
| LADDER_UP | 1/2 | 50% |
| V_UP | 1/2 | 50% |

<details><summary>Every named structure, in time order</summary>

| structure | start | end | bars | pause |
|---|---|---|---|---|
| LADDER_UP | 10:49 | 10:51 | 3 | - |
| V_UP | 11:21 | 11:24 | 4 | - |

</details>

### Full atom timeline

<details><summary>Every segment, in time order</summary>

| start | end | atom | bars | extent | zone | frame | confirmed |
|---|---|---|---|---|---|---|---|
| 10:40 | 10:40 | CONFLICT | 1 | 5.25 | SCAN_PRE | . | n |
| 10:41 | 10:41 | FLAT | 1 | 3.00 | SCAN_PRE | . | n |
| 10:42 | 10:43 | LEG_UP | 2 | 8.25 | SCAN_PRE | . | Y |
| 10:44 | 10:44 | CONFLICT | 1 | 4.00 | SCAN_PRE | . | n |
| 10:45 | 10:46 | LEG_UP | 2 | 7.50 | SCAN_PRE | . | Y |
| 10:47 | 10:47 | LEG_DOWN | 1 | 6.00 | SCAN_PRE | . | n |
| 10:48 | 10:48 | FLAT | 1 | 2.50 | SCAN_PRE | . | n |
| 10:49 | 10:51 | LEG_UP | 3 | 15.75 | SCAN_PRE | . | Y |
| 10:52 | 10:53 | CONFLICT | 2 | 8.00 | SCAN_PRE | . | n |
| 10:54 | 10:55 | LEG_UP | 2 | 5.25 | SCAN_PRE | . | Y |
| 10:56 | 10:56 | CONFLICT | 1 | 4.00 | SCAN_PRE | . | n |
| 10:57 | 10:57 | LEG_UP | 1 | 8.50 | SCAN_PRE | . | n |
| 10:58 | 11:00 | CONFLICT | 3 | 9.25 | SCAN_PRE | . | n |
| 11:01 | 11:02 | LEG_DOWN | 2 | 11.25 | EARLY_LEG | Y | Y |
| 11:03 | 11:04 | CONFLICT | 2 | 7.25 | EARLY_LEG | Y | n |
| 11:05 | 11:05 | LEG_DOWN | 1 | 6.75 | EARLY_LEG | Y | n |
| 11:06 | 11:06 | LEG_UP | 1 | 13.50 | EARLY_LEG | Y | n |
| 11:07 | 11:07 | LEG_DOWN | 1 | 6.00 | EARLY_LEG | Y | n |
| 11:08 | 11:10 | CONFLICT | 3 | 6.50 | EARLY_LEG | Y | n |
| 11:11 | 11:11 | LEG_UP | 1 | 6.50 | EARLY_LEG | Y | n |
| 11:12 | 11:12 | CONFLICT | 1 | 4.75 | EARLY_LEG | Y | n |
| 11:13 | 11:13 | LEG_UP | 1 | 5.00 | EARLY_LEG | Y | n |
| 11:14 | 11:14 | CONFLICT | 1 | 4.75 | EARLY_LEG | Y | n |
| 11:15 | 11:15 | LEG_UP | 1 | 5.25 | EARLY_LEG | Y | n |
| 11:16 | 11:16 | LEG_DOWN | 1 | 4.50 | EARLY_LEG | Y | n |
| 11:17 | 11:17 | LEG_UP | 1 | 5.75 | EARLY_LEG | Y | n |
| 11:18 | 11:19 | CONFLICT | 2 | 4.75 | EARLY_LEG | Y | n |
| 11:20 | 11:20 | LEG_DOWN | 1 | 5.00 | EARLY_LEG | Y | n |
| 11:21 | 11:22 | LEG_UP | 2 | 9.75 | EARLY_LEG | Y | Y |
| 11:23 | 11:24 | LEG_DOWN | 2 | 12.75 | EARLY_LEG | Y | Y |
| 11:25 | 11:26 | CONFLICT | 2 | 9.00 | EARLY_LEG | Y | n |
| 11:27 | 11:27 | LEG_UP | 1 | 10.00 | EARLY_LEG | Y | n |
| 11:28 | 11:28 | LEG_DOWN | 1 | 8.25 | EARLY_LEG | Y | n |
| 11:29 | 11:29 | CONFLICT | 1 | 6.00 | EARLY_LEG | Y | n |
| 11:30 | 11:30 | LEG_UP | 1 | 10.75 | LATE_LEG | Y | n |
| 11:31 | 11:32 | LEG_DOWN | 2 | 10.50 | LATE_LEG | Y | Y |
| 11:33 | 11:37 | CONFLICT | 5 | 6.25 | LATE_LEG | Y | n |
| 11:38 | 11:38 | LEG_UP | 1 | 6.25 | LATE_LEG | Y | n |
| 11:39 | 11:40 | LEG_DOWN | 2 | 6.50 | LATE_LEG | Y | Y |
| 11:41 | 11:41 | CONFLICT | 1 | 4.50 | LATE_LEG | Y | n |
| 11:42 | 11:42 | LEG_UP | 1 | 5.50 | LATE_LEG | Y | n |
| 11:43 | 11:43 | CONFLICT | 1 | 4.00 | LATE_LEG | Y | n |
| 11:44 | 11:44 | LEG_UP | 1 | 4.50 | LATE_LEG | Y | n |
| 11:45 | 11:46 | CONFLICT | 2 | 5.25 | LATE_LEG | Y | n |
| 11:47 | 11:47 | LEG_UP | 1 | 7.25 | LATE_LEG | Y | n |
| 11:48 | 11:48 | CONFLICT | 1 | 4.25 | LATE_LEG | Y | n |
| 11:49 | 11:49 | LEG_UP | 1 | 6.50 | LATE_LEG | Y | n |
| 11:50 | 11:50 | LEG_DOWN | 1 | 10.00 | LATE_LEG | Y | n |
| 11:51 | 11:51 | LEG_UP | 1 | 10.50 | LATE_LEG | Y | n |
| 11:52 | 11:54 | CONFLICT | 3 | 5.50 | LATE_LEG | Y | n |
| 11:55 | 11:55 | LEG_DOWN | 1 | 5.00 | LATE_LEG | Y | n |
| 11:56 | 11:56 | LEG_UP | 1 | 4.00 | LATE_LEG | Y | n |
| 11:57 | 11:59 | CONFLICT | 3 | 5.00 | LATE_LEG | Y | n |
| 12:00 | 12:00 | LEG_UP | 1 | 12.50 | SCAN_POST | . | n |
| 12:01 | 12:01 | LEG_DOWN | 1 | 11.75 | SCAN_POST | . | n |
| 12:02 | 12:02 | CONFLICT | 1 | 9.00 | SCAN_POST | . | n |
| 12:03 | 12:03 | LEG_DOWN | 1 | 5.75 | SCAN_POST | . | n |
| 12:04 | 12:04 | CONFLICT | 1 | 4.25 | SCAN_POST | . | n |
| 12:05 | 12:05 | LEG_DOWN | 1 | 7.25 | SCAN_POST | . | n |
| 12:06 | 12:06 | LEG_UP | 1 | 12.00 | SCAN_POST | . | n |
| 12:07 | 12:07 | LEG_DOWN | 1 | 8.25 | SCAN_POST | . | n |
| 12:08 | 12:08 | LEG_UP | 1 | 4.50 | SCAN_POST | . | n |
| 12:09 | 12:10 | LEG_DOWN | 2 | 10.75 | SCAN_POST | . | Y |
| 12:11 | 12:11 | LEG_UP | 1 | 5.25 | SCAN_POST | . | n |
| 12:12 | 12:13 | LEG_DOWN | 2 | 9.00 | SCAN_POST | . | Y |
| 12:14 | 12:16 | CONFLICT | 3 | 9.75 | SCAN_POST | . | n |
| 12:17 | 12:18 | LEG_DOWN | 2 | 9.50 | SCAN_POST | . | Y |
| 12:19 | 12:19 | CONFLICT | 1 | 6.50 | SCAN_POST | . | n |
| 12:20 | 12:20 | LEG_UP | 1 | 4.75 | SCAN_POST | . | n |
| 12:21 | 12:21 | LEG_DOWN | 1 | 4.25 | SCAN_POST | . | n |
| 12:22 | 12:22 | CONFLICT | 1 | 5.50 | SCAN_POST | . | n |
| 12:23 | 12:23 | LEG_UP | 1 | 5.50 | SCAN_POST | . | n |
| 12:24 | 12:24 | CONFLICT | 1 | 6.75 | SCAN_POST | . | n |
| 12:25 | 12:25 | LEG_DOWN | 1 | 9.50 | SCAN_POST | . | n |
| 12:26 | 12:26 | CONFLICT | 1 | 4.75 | SCAN_POST | . | n |
| 12:27 | 12:28 | LEG_UP | 2 | 6.75 | SCAN_POST | . | Y |
| 12:29 | 12:29 | CONFLICT | 1 | 4.50 | SCAN_POST | . | n |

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

## 2026-08-17

- day median bar range: **6.0pt** (p90 12.5pt, 110 bars)
- partition exact: **True** · unreachable labels: none

### Atom distribution

| atom | count | share |
|---|---|---|
| LEG_UP | 26/79 | 33% |
| LEG_DOWN | 22/79 | 28% |
| FLAT | 8/79 | 10% |
| CONFLICT | 23/79 | 29% |

### Named structures

| structure | count | share |
|---|---|---|
| LADDER_UP | 1/4 | 25% |
| BOX_UP | 1/4 | 25% |
| V_DOWN | 1/4 | 25% |
| LADDER_DOWN | 1/4 | 25% |

<details><summary>Every named structure, in time order</summary>

| structure | start | end | bars | pause |
|---|---|---|---|---|
| LADDER_UP | 10:43 | 10:45 | 3 | - |
| BOX_UP | 11:12 | 11:21 | 10 | 5 |
| V_DOWN | 11:48 | 11:51 | 4 | - |
| LADDER_DOWN | 12:15 | 12:17 | 3 | - |

</details>

### Full atom timeline

<details><summary>Every segment, in time order</summary>

| start | end | atom | bars | extent | zone | frame | confirmed |
|---|---|---|---|---|---|---|---|
| 10:40 | 10:41 | LEG_UP | 2 | 8.25 | SCAN_PRE | . | Y |
| 10:42 | 10:42 | FLAT | 1 | 3.50 | SCAN_PRE | . | n |
| 10:43 | 10:45 | LEG_UP | 3 | 17.25 | SCAN_PRE | . | Y |
| 10:46 | 10:46 | LEG_DOWN | 1 | 6.75 | SCAN_PRE | . | n |
| 10:47 | 10:51 | CONFLICT | 5 | 10.00 | SCAN_PRE | . | n |
| 10:52 | 10:53 | LEG_DOWN | 2 | 6.75 | SCAN_PRE | . | Y |
| 10:54 | 10:54 | CONFLICT | 1 | 11.25 | SCAN_PRE | . | n |
| 10:55 | 10:55 | LEG_UP | 1 | 4.75 | SCAN_PRE | . | n |
| 10:56 | 10:56 | CONFLICT | 1 | 5.75 | SCAN_PRE | . | n |
| 10:57 | 10:57 | FLAT | 1 | 3.50 | SCAN_PRE | . | n |
| 10:58 | 10:58 | LEG_DOWN | 1 | 10.00 | SCAN_PRE | . | n |
| 10:59 | 10:59 | LEG_UP | 1 | 4.00 | SCAN_PRE | . | n |
| 11:00 | 11:00 | CONFLICT | 1 | 5.75 | EARLY_LEG | Y | n |
| 11:01 | 11:01 | LEG_UP | 1 | 5.50 | EARLY_LEG | Y | n |
| 11:02 | 11:03 | FLAT | 2 | 3.25 | EARLY_LEG | Y | n |
| 11:04 | 11:04 | CONFLICT | 1 | 6.75 | EARLY_LEG | Y | n |
| 11:05 | 11:05 | LEG_UP | 1 | 10.50 | EARLY_LEG | Y | n |
| 11:06 | 11:06 | CONFLICT | 1 | 5.00 | EARLY_LEG | Y | n |
| 11:07 | 11:08 | LEG_DOWN | 2 | 16.50 | EARLY_LEG | Y | Y |
| 11:09 | 11:09 | CONFLICT | 1 | 3.75 | EARLY_LEG | Y | n |
| 11:10 | 11:10 | LEG_UP | 1 | 4.75 | EARLY_LEG | Y | n |
| 11:11 | 11:11 | LEG_DOWN | 1 | 5.50 | EARLY_LEG | Y | n |
| 11:12 | 11:14 | LEG_UP | 3 | 18.00 | EARLY_LEG | Y | Y |
| 11:15 | 11:17 | FLAT | 3 | 4.00 | EARLY_LEG | Y | n |
| 11:18 | 11:19 | CONFLICT | 2 | 18.50 | EARLY_LEG | Y | n |
| 11:20 | 11:21 | LEG_DOWN | 2 | 9.75 | EARLY_LEG | Y | Y |
| 11:22 | 11:22 | CONFLICT | 1 | 5.00 | EARLY_LEG | Y | n |
| 11:23 | 11:23 | FLAT | 1 | 3.25 | EARLY_LEG | Y | n |
| 11:24 | 11:26 | CONFLICT | 3 | 5.75 | EARLY_LEG | Y | n |
| 11:27 | 11:27 | LEG_DOWN | 1 | 8.50 | EARLY_LEG | Y | n |
| 11:28 | 11:29 | LEG_UP | 2 | 64.25 | EARLY_LEG | Y | Y |
| 11:30 | 11:30 | LEG_DOWN | 1 | 44.50 | LATE_LEG | Y | n |
| 11:31 | 11:31 | LEG_UP | 1 | 19.00 | LATE_LEG | Y | n |
| 11:32 | 11:33 | CONFLICT | 2 | 13.00 | LATE_LEG | Y | n |
| 11:34 | 11:34 | LEG_DOWN | 1 | 10.75 | LATE_LEG | Y | n |
| 11:35 | 11:36 | CONFLICT | 2 | 11.00 | LATE_LEG | Y | n |
| 11:37 | 11:38 | LEG_UP | 2 | 9.00 | LATE_LEG | Y | Y |
| 11:39 | 11:39 | CONFLICT | 1 | 4.75 | LATE_LEG | Y | n |
| 11:40 | 11:40 | LEG_DOWN | 1 | 5.75 | LATE_LEG | Y | n |
| 11:41 | 11:41 | LEG_UP | 1 | 10.50 | LATE_LEG | Y | n |
| 11:42 | 11:42 | CONFLICT | 1 | 5.75 | LATE_LEG | Y | n |
| 11:43 | 11:43 | LEG_DOWN | 1 | 5.00 | LATE_LEG | Y | n |
| 11:44 | 11:44 | LEG_UP | 1 | 6.00 | LATE_LEG | Y | n |
| 11:45 | 11:45 | LEG_DOWN | 1 | 6.50 | LATE_LEG | Y | n |
| 11:46 | 11:46 | LEG_UP | 1 | 4.25 | LATE_LEG | Y | n |
| 11:47 | 11:47 | FLAT | 1 | 3.25 | LATE_LEG | Y | n |
| 11:48 | 11:49 | LEG_DOWN | 2 | 6.50 | LATE_LEG | Y | Y |
| 11:50 | 11:51 | LEG_UP | 2 | 5.75 | LATE_LEG | Y | Y |
| 11:52 | 11:52 | CONFLICT | 1 | 6.25 | LATE_LEG | Y | n |
| 11:53 | 11:53 | LEG_DOWN | 1 | 6.75 | LATE_LEG | Y | n |
| 11:54 | 11:54 | LEG_UP | 1 | 4.50 | LATE_LEG | Y | n |
| 11:55 | 11:55 | CONFLICT | 1 | 3.75 | LATE_LEG | Y | n |
| 11:56 | 11:56 | FLAT | 1 | 3.50 | LATE_LEG | Y | n |
| 11:57 | 11:57 | LEG_DOWN | 1 | 6.00 | LATE_LEG | Y | n |
| 11:58 | 11:59 | LEG_UP | 2 | 10.00 | LATE_LEG | Y | Y |
| 12:00 | 12:00 | LEG_DOWN | 1 | 26.75 | SCAN_POST | . | n |
| 12:01 | 12:01 | LEG_UP | 1 | 18.00 | SCAN_POST | . | n |
| 12:02 | 12:02 | LEG_DOWN | 1 | 4.75 | SCAN_POST | . | n |
| 12:03 | 12:03 | CONFLICT | 1 | 6.50 | SCAN_POST | . | n |
| 12:04 | 12:04 | FLAT | 1 | 3.25 | SCAN_POST | . | n |
| 12:05 | 12:05 | LEG_UP | 1 | 8.50 | SCAN_POST | . | n |
| 12:06 | 12:07 | CONFLICT | 2 | 5.50 | SCAN_POST | . | n |
| 12:08 | 12:08 | LEG_UP | 1 | 5.75 | SCAN_POST | . | n |
| 12:09 | 12:09 | CONFLICT | 1 | 11.50 | SCAN_POST | . | n |
| 12:10 | 12:11 | LEG_DOWN | 2 | 20.00 | SCAN_POST | . | Y |
| 12:12 | 12:12 | LEG_UP | 1 | 8.25 | SCAN_POST | . | n |
| 12:13 | 12:13 | LEG_DOWN | 1 | 7.50 | SCAN_POST | . | n |
| 12:14 | 12:14 | CONFLICT | 1 | 4.25 | SCAN_POST | . | n |
| 12:15 | 12:17 | LEG_DOWN | 3 | 14.75 | SCAN_POST | . | Y |
| 12:18 | 12:18 | LEG_UP | 1 | 3.75 | SCAN_POST | . | n |
| 12:19 | 12:20 | CONFLICT | 2 | 6.75 | SCAN_POST | . | n |
| 12:21 | 12:22 | LEG_UP | 2 | 8.50 | SCAN_POST | . | Y |
| 12:23 | 12:23 | CONFLICT | 1 | 4.50 | SCAN_POST | . | n |
| 12:24 | 12:24 | LEG_UP | 1 | 7.75 | SCAN_POST | . | n |
| 12:25 | 12:25 | LEG_DOWN | 1 | 12.50 | SCAN_POST | . | n |
| 12:26 | 12:26 | LEG_UP | 1 | 5.75 | SCAN_POST | . | n |
| 12:27 | 12:27 | LEG_DOWN | 1 | 8.25 | SCAN_POST | . | n |
| 12:28 | 12:28 | CONFLICT | 1 | 5.00 | SCAN_POST | . | n |
| 12:29 | 12:29 | LEG_UP | 1 | 6.50 | SCAN_POST | . | n |

</details>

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

## 2026-08-19

- day median bar range: **9.75pt** (p90 15.5pt, 110 bars)
- partition exact: **True** · unreachable labels: none

### Atom distribution

| atom | count | share |
|---|---|---|
| LEG_UP | 24/79 | 30% |
| LEG_DOWN | 25/79 | 32% |
| FLAT | 6/79 | 8% |
| CONFLICT | 24/79 | 30% |

### Named structures

| structure | count | share |
|---|---|---|
| BOX_UP | 2/4 | 50% |
| LADDER_UP | 2/4 | 50% |

<details><summary>Every named structure, in time order</summary>

| structure | start | end | bars | pause |
|---|---|---|---|---|
| BOX_UP | 10:57 | 11:04 | 8 | 1 |
| BOX_UP | 11:12 | 11:16 | 5 | 1 |
| LADDER_UP | 11:34 | 11:38 | 5 | - |
| LADDER_UP | 12:03 | 12:05 | 3 | - |

</details>

### Full atom timeline

<details><summary>Every segment, in time order</summary>

| start | end | atom | bars | extent | zone | frame | confirmed |
|---|---|---|---|---|---|---|---|
| 10:40 | 10:40 | LEG_DOWN | 1 | 8.50 | SCAN_PRE | . | n |
| 10:41 | 10:41 | LEG_UP | 1 | 9.50 | SCAN_PRE | . | n |
| 10:42 | 10:43 | LEG_DOWN | 2 | 23.00 | SCAN_PRE | . | Y |
| 10:44 | 10:44 | CONFLICT | 1 | 6.00 | SCAN_PRE | . | n |
| 10:45 | 10:45 | LEG_UP | 1 | 8.50 | SCAN_PRE | . | n |
| 10:46 | 10:46 | CONFLICT | 1 | 10.00 | SCAN_PRE | . | n |
| 10:47 | 10:47 | LEG_UP | 1 | 12.75 | SCAN_PRE | . | n |
| 10:48 | 10:48 | LEG_DOWN | 1 | 9.25 | SCAN_PRE | . | n |
| 10:49 | 10:49 | LEG_UP | 1 | 9.25 | SCAN_PRE | . | n |
| 10:50 | 10:51 | LEG_DOWN | 2 | 16.50 | SCAN_PRE | . | Y |
| 10:52 | 10:52 | FLAT | 1 | 5.00 | SCAN_PRE | . | n |
| 10:53 | 10:53 | CONFLICT | 1 | 6.50 | SCAN_PRE | . | n |
| 10:54 | 10:54 | LEG_UP | 1 | 10.25 | SCAN_PRE | . | n |
| 10:55 | 10:55 | LEG_DOWN | 1 | 21.00 | SCAN_PRE | . | n |
| 10:56 | 10:56 | CONFLICT | 1 | 9.50 | SCAN_PRE | . | n |
| 10:57 | 10:58 | LEG_UP | 2 | 15.00 | SCAN_PRE | . | Y |
| 10:59 | 10:59 | FLAT | 1 | 5.50 | SCAN_PRE | . | n |
| 11:00 | 11:04 | LEG_DOWN | 5 | 36.25 | EARLY_LEG | Y | Y |
| 11:05 | 11:05 | CONFLICT | 1 | 7.50 | EARLY_LEG | Y | n |
| 11:06 | 11:06 | LEG_UP | 1 | 8.75 | EARLY_LEG | Y | n |
| 11:07 | 11:08 | LEG_DOWN | 2 | 17.50 | EARLY_LEG | Y | Y |
| 11:09 | 11:09 | CONFLICT | 1 | 12.50 | EARLY_LEG | Y | n |
| 11:10 | 11:10 | LEG_UP | 1 | 26.75 | EARLY_LEG | Y | n |
| 11:11 | 11:11 | CONFLICT | 1 | 9.75 | EARLY_LEG | Y | n |
| 11:12 | 11:13 | LEG_UP | 2 | 12.25 | EARLY_LEG | Y | Y |
| 11:14 | 11:14 | CONFLICT | 1 | 8.25 | EARLY_LEG | Y | n |
| 11:15 | 11:16 | LEG_DOWN | 2 | 19.00 | EARLY_LEG | Y | Y |
| 11:17 | 11:18 | LEG_UP | 2 | 13.50 | EARLY_LEG | Y | Y |
| 11:19 | 11:19 | CONFLICT | 1 | 13.00 | EARLY_LEG | Y | n |
| 11:20 | 11:20 | LEG_DOWN | 1 | 9.50 | EARLY_LEG | Y | n |
| 11:21 | 11:21 | LEG_UP | 1 | 16.00 | EARLY_LEG | Y | n |
| 11:22 | 11:22 | CONFLICT | 1 | 7.00 | EARLY_LEG | Y | n |
| 11:23 | 11:23 | LEG_UP | 1 | 9.75 | EARLY_LEG | Y | n |
| 11:24 | 11:25 | LEG_DOWN | 2 | 18.00 | EARLY_LEG | Y | Y |
| 11:26 | 11:26 | FLAT | 1 | 5.50 | EARLY_LEG | Y | n |
| 11:27 | 11:27 | CONFLICT | 1 | 6.00 | EARLY_LEG | Y | n |
| 11:28 | 11:28 | LEG_UP | 1 | 26.75 | EARLY_LEG | Y | n |
| 11:29 | 11:29 | LEG_DOWN | 1 | 7.25 | EARLY_LEG | Y | n |
| 11:30 | 11:30 | LEG_UP | 1 | 8.00 | LATE_LEG | Y | n |
| 11:31 | 11:31 | CONFLICT | 1 | 6.50 | LATE_LEG | Y | n |
| 11:32 | 11:32 | LEG_DOWN | 1 | 10.75 | LATE_LEG | Y | n |
| 11:33 | 11:33 | CONFLICT | 1 | 9.50 | LATE_LEG | Y | n |
| 11:34 | 11:38 | LEG_UP | 5 | 26.50 | LATE_LEG | Y | Y |
| 11:39 | 11:40 | CONFLICT | 2 | 8.50 | LATE_LEG | Y | n |
| 11:41 | 11:41 | LEG_DOWN | 1 | 8.25 | LATE_LEG | Y | n |
| 11:42 | 11:42 | LEG_UP | 1 | 8.50 | LATE_LEG | Y | n |
| 11:43 | 11:43 | LEG_DOWN | 1 | 12.00 | LATE_LEG | Y | n |
| 11:44 | 11:44 | LEG_UP | 1 | 8.00 | LATE_LEG | Y | n |
| 11:45 | 11:45 | FLAT | 1 | 5.00 | LATE_LEG | Y | n |
| 11:46 | 11:46 | LEG_DOWN | 1 | 10.25 | LATE_LEG | Y | n |
| 11:47 | 11:48 | FLAT | 2 | 7.50 | LATE_LEG | Y | n |
| 11:49 | 11:49 | LEG_DOWN | 1 | 12.25 | LATE_LEG | Y | n |
| 11:50 | 11:50 | CONFLICT | 1 | 6.50 | LATE_LEG | Y | n |
| 11:51 | 11:52 | LEG_DOWN | 2 | 11.00 | LATE_LEG | Y | Y |
| 11:53 | 11:54 | FLAT | 2 | 5.25 | LATE_LEG | Y | n |
| 11:55 | 11:55 | LEG_DOWN | 1 | 6.50 | LATE_LEG | Y | n |
| 11:56 | 11:56 | CONFLICT | 1 | 6.50 | LATE_LEG | Y | n |
| 11:57 | 11:57 | LEG_DOWN | 1 | 8.75 | LATE_LEG | Y | n |
| 11:58 | 11:59 | CONFLICT | 2 | 10.75 | LATE_LEG | Y | n |
| 12:00 | 12:01 | LEG_UP | 2 | 43.00 | SCAN_POST | . | Y |
| 12:02 | 12:02 | CONFLICT | 1 | 7.25 | SCAN_POST | . | n |
| 12:03 | 12:05 | LEG_UP | 3 | 19.25 | SCAN_POST | . | Y |
| 12:06 | 12:06 | LEG_DOWN | 1 | 9.75 | SCAN_POST | . | n |
| 12:07 | 12:08 | LEG_UP | 2 | 23.00 | SCAN_POST | . | Y |
| 12:09 | 12:09 | LEG_DOWN | 1 | 29.50 | SCAN_POST | . | n |
| 12:10 | 12:10 | LEG_UP | 1 | 12.50 | SCAN_POST | . | n |
| 12:11 | 12:11 | CONFLICT | 1 | 7.50 | SCAN_POST | . | n |
| 12:12 | 12:12 | LEG_DOWN | 1 | 10.00 | SCAN_POST | . | n |
| 12:13 | 12:14 | CONFLICT | 2 | 15.75 | SCAN_POST | . | n |
| 12:15 | 12:15 | LEG_DOWN | 1 | 12.00 | SCAN_POST | . | n |
| 12:16 | 12:17 | CONFLICT | 2 | 9.50 | SCAN_POST | . | n |
| 12:18 | 12:18 | LEG_UP | 1 | 10.50 | SCAN_POST | . | n |
| 12:19 | 12:19 | CONFLICT | 1 | 13.25 | SCAN_POST | . | n |
| 12:20 | 12:20 | LEG_DOWN | 1 | 12.00 | SCAN_POST | . | n |
| 12:21 | 12:21 | CONFLICT | 1 | 10.75 | SCAN_POST | . | n |
| 12:22 | 12:22 | LEG_UP | 1 | 20.50 | SCAN_POST | . | n |
| 12:23 | 12:26 | CONFLICT | 4 | 17.25 | SCAN_POST | . | n |
| 12:27 | 12:27 | LEG_UP | 1 | 9.75 | SCAN_POST | . | n |
| 12:28 | 12:29 | LEG_DOWN | 2 | 25.75 | SCAN_POST | . | Y |

</details>

## 2026-08-20

- day median bar range: **12.12pt** (p90 20.25pt, 110 bars)
- partition exact: **True** · unreachable labels: none

### Atom distribution

| atom | count | share |
|---|---|---|
| LEG_UP | 22/81 | 27% |
| LEG_DOWN | 26/81 | 32% |
| FLAT | 12/81 | 15% |
| CONFLICT | 21/81 | 26% |

### Named structures

| structure | count | share |
|---|---|---|
| LADDER_DOWN | 2/4 | 50% |
| V_UP | 1/4 | 25% |
| V_DOWN | 1/4 | 25% |

<details><summary>Every named structure, in time order</summary>

| structure | start | end | bars | pause |
|---|---|---|---|---|
| LADDER_DOWN | 11:33 | 11:35 | 3 | - |
| V_UP | 11:58 | 12:01 | 4 | - |
| V_DOWN | 12:19 | 12:23 | 5 | - |
| LADDER_DOWN | 12:26 | 12:29 | 4 | - |

</details>

### Full atom timeline

<details><summary>Every segment, in time order</summary>

| start | end | atom | bars | extent | zone | frame | confirmed |
|---|---|---|---|---|---|---|---|
| 10:40 | 10:40 | LEG_UP | 1 | 19.50 | SCAN_PRE | . | n |
| 10:41 | 10:41 | LEG_DOWN | 1 | 24.25 | SCAN_PRE | . | n |
| 10:42 | 10:42 | LEG_UP | 1 | 22.75 | SCAN_PRE | . | n |
| 10:43 | 10:43 | FLAT | 1 | 5.75 | SCAN_PRE | . | n |
| 10:44 | 10:45 | LEG_UP | 2 | 17.25 | SCAN_PRE | . | Y |
| 10:46 | 10:46 | CONFLICT | 1 | 8.00 | SCAN_PRE | . | n |
| 10:47 | 10:47 | LEG_DOWN | 1 | 13.00 | SCAN_PRE | . | n |
| 10:48 | 10:49 | FLAT | 2 | 7.75 | SCAN_PRE | . | n |
| 10:50 | 10:50 | CONFLICT | 1 | 14.75 | SCAN_PRE | . | n |
| 10:51 | 10:52 | LEG_DOWN | 2 | 26.50 | SCAN_PRE | . | Y |
| 10:53 | 10:53 | CONFLICT | 1 | 9.75 | SCAN_PRE | . | n |
| 10:54 | 10:54 | LEG_UP | 1 | 19.00 | SCAN_PRE | . | n |
| 10:55 | 10:55 | FLAT | 1 | 6.75 | SCAN_PRE | . | n |
| 10:56 | 10:56 | CONFLICT | 1 | 7.50 | SCAN_PRE | . | n |
| 10:57 | 10:57 | FLAT | 1 | 5.75 | SCAN_PRE | . | n |
| 10:58 | 10:58 | CONFLICT | 1 | 9.25 | SCAN_PRE | . | n |
| 10:59 | 10:59 | LEG_DOWN | 1 | 9.50 | SCAN_PRE | . | n |
| 11:00 | 11:00 | LEG_UP | 1 | 25.00 | EARLY_LEG | Y | n |
| 11:01 | 11:02 | LEG_DOWN | 2 | 17.00 | EARLY_LEG | Y | Y |
| 11:03 | 11:03 | LEG_UP | 1 | 16.00 | EARLY_LEG | Y | n |
| 11:04 | 11:04 | CONFLICT | 1 | 8.50 | EARLY_LEG | Y | n |
| 11:05 | 11:05 | LEG_DOWN | 1 | 10.00 | EARLY_LEG | Y | n |
| 11:06 | 11:06 | LEG_UP | 1 | 12.75 | EARLY_LEG | Y | n |
| 11:07 | 11:07 | LEG_DOWN | 1 | 11.00 | EARLY_LEG | Y | n |
| 11:08 | 11:09 | LEG_UP | 2 | 19.75 | EARLY_LEG | Y | Y |
| 11:10 | 11:10 | CONFLICT | 1 | 7.75 | EARLY_LEG | Y | n |
| 11:11 | 11:11 | LEG_UP | 1 | 11.50 | EARLY_LEG | Y | n |
| 11:12 | 11:12 | CONFLICT | 1 | 11.50 | EARLY_LEG | Y | n |
| 11:13 | 11:13 | LEG_DOWN | 1 | 7.50 | EARLY_LEG | Y | n |
| 11:14 | 11:14 | CONFLICT | 1 | 8.50 | EARLY_LEG | Y | n |
| 11:15 | 11:15 | FLAT | 1 | 6.25 | EARLY_LEG | Y | n |
| 11:16 | 11:16 | LEG_DOWN | 1 | 12.50 | EARLY_LEG | Y | n |
| 11:17 | 11:18 | CONFLICT | 2 | 13.00 | EARLY_LEG | Y | n |
| 11:19 | 11:19 | FLAT | 1 | 6.75 | EARLY_LEG | Y | n |
| 11:20 | 11:21 | CONFLICT | 2 | 12.50 | EARLY_LEG | Y | n |
| 11:22 | 11:22 | LEG_UP | 1 | 9.50 | EARLY_LEG | Y | n |
| 11:23 | 11:23 | LEG_DOWN | 1 | 8.00 | EARLY_LEG | Y | n |
| 11:24 | 11:24 | LEG_UP | 1 | 13.50 | EARLY_LEG | Y | n |
| 11:25 | 11:25 | LEG_DOWN | 1 | 17.25 | EARLY_LEG | Y | n |
| 11:26 | 11:26 | CONFLICT | 1 | 18.25 | EARLY_LEG | Y | n |
| 11:27 | 11:27 | LEG_DOWN | 1 | 12.50 | EARLY_LEG | Y | n |
| 11:28 | 11:29 | FLAT | 2 | 7.75 | EARLY_LEG | Y | n |
| 11:30 | 11:31 | CONFLICT | 2 | 9.00 | LATE_LEG | Y | n |
| 11:32 | 11:32 | LEG_UP | 1 | 20.25 | LATE_LEG | Y | n |
| 11:33 | 11:35 | LEG_DOWN | 3 | 30.75 | LATE_LEG | Y | Y |
| 11:36 | 11:36 | CONFLICT | 1 | 33.75 | LATE_LEG | Y | n |
| 11:37 | 11:37 | LEG_UP | 1 | 17.50 | LATE_LEG | Y | n |
| 11:38 | 11:39 | LEG_DOWN | 2 | 18.50 | LATE_LEG | Y | Y |
| 11:40 | 11:40 | CONFLICT | 1 | 9.25 | LATE_LEG | Y | n |
| 11:41 | 11:41 | LEG_DOWN | 1 | 14.25 | LATE_LEG | Y | n |
| 11:42 | 11:42 | CONFLICT | 1 | 9.75 | LATE_LEG | Y | n |
| 11:43 | 11:44 | FLAT | 2 | 8.50 | LATE_LEG | Y | n |
| 11:45 | 11:45 | LEG_UP | 1 | 11.25 | LATE_LEG | Y | n |
| 11:46 | 11:46 | LEG_DOWN | 1 | 11.00 | LATE_LEG | Y | n |
| 11:47 | 11:48 | LEG_UP | 2 | 32.50 | LATE_LEG | Y | Y |
| 11:49 | 11:51 | FLAT | 3 | 12.50 | LATE_LEG | Y | n |
| 11:52 | 11:52 | LEG_UP | 1 | 13.25 | LATE_LEG | Y | n |
| 11:53 | 11:53 | LEG_DOWN | 1 | 15.00 | LATE_LEG | Y | n |
| 11:54 | 11:54 | FLAT | 1 | 5.75 | LATE_LEG | Y | n |
| 11:55 | 11:55 | CONFLICT | 1 | 7.75 | LATE_LEG | Y | n |
| 11:56 | 11:57 | FLAT | 2 | 7.00 | LATE_LEG | Y | n |
| 11:58 | 11:59 | LEG_UP | 2 | 23.25 | LATE_LEG | Y | Y |
| 12:00 | 12:01 | LEG_DOWN | 2 | 75.75 | SCAN_POST | . | Y |
| 12:02 | 12:03 | CONFLICT | 2 | 17.25 | SCAN_POST | . | n |
| 12:04 | 12:05 | LEG_DOWN | 2 | 26.75 | SCAN_POST | . | Y |
| 12:06 | 12:07 | CONFLICT | 2 | 14.75 | SCAN_POST | . | n |
| 12:08 | 12:08 | LEG_DOWN | 1 | 8.75 | SCAN_POST | . | n |
| 12:09 | 12:09 | LEG_UP | 1 | 16.50 | SCAN_POST | . | n |
| 12:10 | 12:10 | FLAT | 1 | 6.75 | SCAN_POST | . | n |
| 12:11 | 12:11 | CONFLICT | 1 | 12.75 | SCAN_POST | . | n |
| 12:12 | 12:13 | LEG_DOWN | 2 | 27.50 | SCAN_POST | . | Y |
| 12:14 | 12:14 | LEG_UP | 1 | 20.50 | SCAN_POST | . | n |
| 12:15 | 12:15 | LEG_DOWN | 1 | 13.50 | SCAN_POST | . | n |
| 12:16 | 12:16 | LEG_UP | 1 | 20.25 | SCAN_POST | . | n |
| 12:17 | 12:17 | LEG_DOWN | 1 | 11.50 | SCAN_POST | . | n |
| 12:18 | 12:18 | CONFLICT | 1 | 8.75 | SCAN_POST | . | n |
| 12:19 | 12:21 | LEG_DOWN | 3 | 39.75 | SCAN_POST | . | Y |
| 12:22 | 12:23 | LEG_UP | 2 | 21.75 | SCAN_POST | . | Y |
| 12:24 | 12:24 | LEG_DOWN | 1 | 24.00 | SCAN_POST | . | n |
| 12:25 | 12:25 | LEG_UP | 1 | 12.00 | SCAN_POST | . | n |
| 12:26 | 12:29 | LEG_DOWN | 4 | 37.00 | SCAN_POST | . | Y |

</details>

## 2026-08-21

- day median bar range: **7.88pt** (p90 14.25pt, 110 bars)
- partition exact: **True** · unreachable labels: none

### Atom distribution

| atom | count | share |
|---|---|---|
| LEG_UP | 20/74 | 27% |
| LEG_DOWN | 21/74 | 28% |
| FLAT | 10/74 | 14% |
| CONFLICT | 23/74 | 31% |

### Named structures

| structure | count | share |
|---|---|---|
| BOX_DOWN | 2/4 | 50% |
| BOX_UP | 1/4 | 25% |
| LADDER_UP | 1/4 | 25% |

<details><summary>Every named structure, in time order</summary>

| structure | start | end | bars | pause |
|---|---|---|---|---|
| BOX_DOWN | 10:44 | 10:49 | 6 | 1 |
| BOX_UP | 11:37 | 11:43 | 7 | 3 |
| BOX_DOWN | 12:00 | 12:05 | 6 | 1 |
| LADDER_UP | 12:20 | 12:24 | 5 | - |

</details>

### Full atom timeline

<details><summary>Every segment, in time order</summary>

| start | end | atom | bars | extent | zone | frame | confirmed |
|---|---|---|---|---|---|---|---|
| 10:40 | 10:42 | CONFLICT | 3 | 18.50 | SCAN_PRE | . | n |
| 10:43 | 10:43 | LEG_UP | 1 | 11.25 | SCAN_PRE | . | n |
| 10:44 | 10:45 | LEG_DOWN | 2 | 15.00 | SCAN_PRE | . | Y |
| 10:46 | 10:46 | FLAT | 1 | 4.25 | SCAN_PRE | . | n |
| 10:47 | 10:49 | LEG_UP | 3 | 19.50 | SCAN_PRE | . | Y |
| 10:50 | 10:50 | LEG_DOWN | 1 | 11.00 | SCAN_PRE | . | n |
| 10:51 | 10:51 | LEG_UP | 1 | 10.00 | SCAN_PRE | . | n |
| 10:52 | 10:52 | CONFLICT | 1 | 14.25 | SCAN_PRE | . | n |
| 10:53 | 10:53 | LEG_DOWN | 1 | 6.50 | SCAN_PRE | . | n |
| 10:54 | 10:55 | LEG_UP | 2 | 15.00 | SCAN_PRE | . | Y |
| 10:56 | 10:57 | FLAT | 2 | 4.25 | SCAN_PRE | . | n |
| 10:58 | 10:58 | CONFLICT | 1 | 7.00 | SCAN_PRE | . | n |
| 10:59 | 10:59 | FLAT | 1 | 3.75 | SCAN_PRE | . | n |
| 11:00 | 11:01 | LEG_UP | 2 | 23.50 | EARLY_LEG | Y | Y |
| 11:02 | 11:04 | CONFLICT | 3 | 11.50 | EARLY_LEG | Y | n |
| 11:05 | 11:05 | LEG_UP | 1 | 8.25 | EARLY_LEG | Y | n |
| 11:06 | 11:06 | CONFLICT | 1 | 11.25 | EARLY_LEG | Y | n |
| 11:07 | 11:08 | LEG_DOWN | 2 | 27.25 | EARLY_LEG | Y | Y |
| 11:09 | 11:10 | CONFLICT | 2 | 11.75 | EARLY_LEG | Y | n |
| 11:11 | 11:12 | LEG_DOWN | 2 | 11.75 | EARLY_LEG | Y | Y |
| 11:13 | 11:14 | CONFLICT | 2 | 12.50 | EARLY_LEG | Y | n |
| 11:15 | 11:15 | LEG_DOWN | 1 | 6.00 | EARLY_LEG | Y | n |
| 11:16 | 11:16 | LEG_UP | 1 | 5.00 | EARLY_LEG | Y | n |
| 11:17 | 11:18 | CONFLICT | 2 | 10.00 | EARLY_LEG | Y | n |
| 11:19 | 11:20 | LEG_DOWN | 2 | 15.00 | EARLY_LEG | Y | Y |
| 11:21 | 11:21 | LEG_UP | 1 | 7.25 | EARLY_LEG | Y | n |
| 11:22 | 11:22 | FLAT | 1 | 3.75 | EARLY_LEG | Y | n |
| 11:23 | 11:23 | LEG_DOWN | 1 | 5.50 | EARLY_LEG | Y | n |
| 11:24 | 11:24 | FLAT | 1 | 4.50 | EARLY_LEG | Y | n |
| 11:25 | 11:26 | LEG_UP | 2 | 11.50 | EARLY_LEG | Y | Y |
| 11:27 | 11:27 | LEG_DOWN | 1 | 7.50 | EARLY_LEG | Y | n |
| 11:28 | 11:29 | LEG_UP | 2 | 10.50 | EARLY_LEG | Y | Y |
| 11:30 | 11:30 | CONFLICT | 1 | 6.75 | LATE_LEG | Y | n |
| 11:31 | 11:31 | LEG_DOWN | 1 | 11.25 | LATE_LEG | Y | n |
| 11:32 | 11:32 | CONFLICT | 1 | 9.00 | LATE_LEG | Y | n |
| 11:33 | 11:33 | LEG_DOWN | 1 | 7.25 | LATE_LEG | Y | n |
| 11:34 | 11:36 | CONFLICT | 3 | 11.50 | LATE_LEG | Y | n |
| 11:37 | 11:38 | LEG_UP | 2 | 9.75 | LATE_LEG | Y | Y |
| 11:39 | 11:39 | FLAT | 1 | 4.25 | LATE_LEG | Y | n |
| 11:40 | 11:40 | CONFLICT | 1 | 4.75 | LATE_LEG | Y | n |
| 11:41 | 11:41 | FLAT | 1 | 4.25 | LATE_LEG | Y | n |
| 11:42 | 11:43 | LEG_DOWN | 2 | 7.75 | LATE_LEG | Y | Y |
| 11:44 | 11:44 | CONFLICT | 1 | 5.50 | LATE_LEG | Y | n |
| 11:45 | 11:45 | LEG_UP | 1 | 4.75 | LATE_LEG | Y | n |
| 11:46 | 11:46 | CONFLICT | 1 | 5.50 | LATE_LEG | Y | n |
| 11:47 | 11:47 | FLAT | 1 | 4.50 | LATE_LEG | Y | n |
| 11:48 | 11:48 | LEG_DOWN | 1 | 5.00 | LATE_LEG | Y | n |
| 11:49 | 11:49 | FLAT | 1 | 4.25 | LATE_LEG | Y | n |
| 11:50 | 11:50 | LEG_DOWN | 1 | 8.00 | LATE_LEG | Y | n |
| 11:51 | 11:52 | LEG_UP | 2 | 12.50 | LATE_LEG | Y | Y |
| 11:53 | 11:53 | CONFLICT | 1 | 8.50 | LATE_LEG | Y | n |
| 11:54 | 11:55 | FLAT | 2 | 5.25 | LATE_LEG | Y | n |
| 11:56 | 11:57 | CONFLICT | 2 | 12.75 | LATE_LEG | Y | n |
| 11:58 | 11:58 | LEG_DOWN | 1 | 14.25 | LATE_LEG | Y | n |
| 11:59 | 11:59 | LEG_UP | 1 | 9.25 | LATE_LEG | Y | n |
| 12:00 | 12:02 | LEG_DOWN | 3 | 32.75 | SCAN_POST | . | Y |
| 12:03 | 12:03 | CONFLICT | 1 | 7.25 | SCAN_POST | . | n |
| 12:04 | 12:05 | LEG_UP | 2 | 33.50 | SCAN_POST | . | Y |
| 12:06 | 12:06 | LEG_DOWN | 1 | 12.75 | SCAN_POST | . | n |
| 12:07 | 12:07 | CONFLICT | 1 | 5.25 | SCAN_POST | . | n |
| 12:08 | 12:08 | LEG_DOWN | 1 | 10.25 | SCAN_POST | . | n |
| 12:09 | 12:09 | LEG_UP | 1 | 10.50 | SCAN_POST | . | n |
| 12:10 | 12:11 | CONFLICT | 2 | 9.50 | SCAN_POST | . | n |
| 12:12 | 12:12 | LEG_DOWN | 1 | 18.75 | SCAN_POST | . | n |
| 12:13 | 12:13 | CONFLICT | 1 | 5.75 | SCAN_POST | . | n |
| 12:14 | 12:15 | LEG_UP | 2 | 16.75 | SCAN_POST | . | Y |
| 12:16 | 12:17 | CONFLICT | 2 | 7.00 | SCAN_POST | . | n |
| 12:18 | 12:18 | LEG_UP | 1 | 7.50 | SCAN_POST | . | n |
| 12:19 | 12:19 | LEG_DOWN | 1 | 6.00 | SCAN_POST | . | n |
| 12:20 | 12:24 | LEG_UP | 5 | 48.50 | SCAN_POST | . | Y |
| 12:25 | 12:25 | CONFLICT | 1 | 22.00 | SCAN_POST | . | n |
| 12:26 | 12:26 | LEG_DOWN | 1 | 16.50 | SCAN_POST | . | n |
| 12:27 | 12:27 | CONFLICT | 1 | 10.75 | SCAN_POST | . | n |
| 12:28 | 12:29 | LEG_UP | 2 | 11.75 | SCAN_POST | . | Y |

</details>

## 2026-09-01

- day median bar range: **14.38pt** (p90 20.0pt, 110 bars)
- partition exact: **True** · unreachable labels: none

### Atom distribution

| atom | count | share |
|---|---|---|
| LEG_UP | 19/61 | 31% |
| LEG_DOWN | 12/61 | 20% |
| FLAT | 3/61 | 5% |
| CONFLICT | 27/61 | 44% |

### Named structures

| structure | count | share |
|---|---|---|
| LADDER_UP | 1/2 | 50% |
| V_DOWN | 1/2 | 50% |

<details><summary>Every named structure, in time order</summary>

| structure | start | end | bars | pause |
|---|---|---|---|---|
| LADDER_UP | 10:40 | 10:43 | 4 | - |
| V_DOWN | 11:39 | 11:42 | 4 | - |

</details>

### Full atom timeline

<details><summary>Every segment, in time order</summary>

| start | end | atom | bars | extent | zone | frame | confirmed |
|---|---|---|---|---|---|---|---|
| 10:40 | 10:43 | LEG_UP | 4 | 35.25 | SCAN_PRE | . | Y |
| 10:44 | 10:44 | CONFLICT | 1 | 10.50 | SCAN_PRE | . | n |
| 10:45 | 10:45 | LEG_UP | 1 | 13.25 | SCAN_PRE | . | n |
| 10:46 | 10:52 | CONFLICT | 7 | 17.75 | SCAN_PRE | . | n |
| 10:53 | 10:54 | LEG_UP | 2 | 16.75 | SCAN_PRE | . | Y |
| 10:55 | 10:55 | LEG_DOWN | 1 | 13.50 | SCAN_PRE | . | n |
| 10:56 | 10:57 | LEG_UP | 2 | 13.25 | SCAN_PRE | . | Y |
| 10:58 | 10:59 | CONFLICT | 2 | 16.75 | SCAN_PRE | . | n |
| 11:00 | 11:00 | LEG_UP | 1 | 19.00 | EARLY_LEG | Y | n |
| 11:01 | 11:02 | CONFLICT | 2 | 16.75 | EARLY_LEG | Y | n |
| 11:03 | 11:03 | LEG_DOWN | 1 | 21.50 | EARLY_LEG | Y | n |
| 11:04 | 11:05 | CONFLICT | 2 | 27.00 | EARLY_LEG | Y | n |
| 11:06 | 11:06 | LEG_DOWN | 1 | 18.00 | EARLY_LEG | Y | n |
| 11:07 | 11:12 | CONFLICT | 6 | 28.50 | EARLY_LEG | Y | n |
| 11:13 | 11:13 | FLAT | 1 | 8.25 | EARLY_LEG | Y | n |
| 11:14 | 11:14 | CONFLICT | 1 | 12.50 | EARLY_LEG | Y | n |
| 11:15 | 11:16 | LEG_UP | 2 | 15.00 | EARLY_LEG | Y | Y |
| 11:17 | 11:17 | CONFLICT | 1 | 13.75 | EARLY_LEG | Y | n |
| 11:18 | 11:18 | LEG_DOWN | 1 | 25.25 | EARLY_LEG | Y | n |
| 11:19 | 11:20 | CONFLICT | 2 | 20.00 | EARLY_LEG | Y | n |
| 11:21 | 11:21 | LEG_UP | 1 | 30.00 | EARLY_LEG | Y | n |
| 11:22 | 11:23 | CONFLICT | 2 | 17.75 | EARLY_LEG | Y | n |
| 11:24 | 11:24 | FLAT | 1 | 7.25 | EARLY_LEG | Y | n |
| 11:25 | 11:25 | LEG_DOWN | 1 | 13.75 | EARLY_LEG | Y | n |
| 11:26 | 11:26 | FLAT | 1 | 6.50 | EARLY_LEG | Y | n |
| 11:27 | 11:29 | CONFLICT | 3 | 19.50 | EARLY_LEG | Y | n |
| 11:30 | 11:30 | LEG_UP | 1 | 13.50 | LATE_LEG | Y | n |
| 11:31 | 11:33 | CONFLICT | 3 | 20.50 | LATE_LEG | Y | n |
| 11:34 | 11:34 | LEG_UP | 1 | 15.50 | LATE_LEG | Y | n |
| 11:35 | 11:36 | CONFLICT | 2 | 14.00 | LATE_LEG | Y | n |
| 11:37 | 11:37 | LEG_DOWN | 1 | 9.50 | LATE_LEG | Y | n |
| 11:38 | 11:38 | CONFLICT | 1 | 9.75 | LATE_LEG | Y | n |
| 11:39 | 11:40 | LEG_DOWN | 2 | 25.00 | LATE_LEG | Y | Y |
| 11:41 | 11:42 | LEG_UP | 2 | 14.75 | LATE_LEG | Y | Y |
| 11:43 | 11:43 | CONFLICT | 1 | 16.25 | LATE_LEG | Y | n |
| 11:44 | 11:44 | LEG_DOWN | 1 | 18.25 | LATE_LEG | Y | n |
| 11:45 | 11:50 | CONFLICT | 6 | 60.00 | LATE_LEG | Y | n |
| 11:51 | 11:51 | LEG_DOWN | 1 | 21.50 | LATE_LEG | Y | n |
| 11:52 | 11:52 | CONFLICT | 1 | 19.75 | LATE_LEG | Y | n |
| 11:53 | 11:54 | LEG_UP | 2 | 18.25 | LATE_LEG | Y | Y |
| 11:55 | 11:56 | CONFLICT | 2 | 16.50 | LATE_LEG | Y | n |
| 11:57 | 11:57 | LEG_DOWN | 1 | 9.75 | LATE_LEG | Y | n |
| 11:58 | 12:00 | CONFLICT | 3 | 25.00 | LATE_LEG | Y | n |
| 12:01 | 12:01 | LEG_DOWN | 1 | 19.25 | SCAN_POST | . | n |
| 12:02 | 12:02 | LEG_UP | 1 | 16.25 | SCAN_POST | . | n |
| 12:03 | 12:03 | CONFLICT | 1 | 16.75 | SCAN_POST | . | n |
| 12:04 | 12:04 | LEG_UP | 1 | 16.75 | SCAN_POST | . | n |
| 12:05 | 12:05 | CONFLICT | 1 | 60.25 | SCAN_POST | . | n |
| 12:06 | 12:07 | LEG_UP | 2 | 20.00 | SCAN_POST | . | Y |
| 12:08 | 12:09 | CONFLICT | 2 | 21.75 | SCAN_POST | . | n |
| 12:10 | 12:10 | LEG_DOWN | 1 | 19.00 | SCAN_POST | . | n |
| 12:11 | 12:11 | CONFLICT | 1 | 18.25 | SCAN_POST | . | n |
| 12:12 | 12:12 | LEG_UP | 1 | 14.75 | SCAN_POST | . | n |
| 12:13 | 12:14 | CONFLICT | 2 | 13.50 | SCAN_POST | . | n |
| 12:15 | 12:15 | LEG_UP | 1 | 10.00 | SCAN_POST | . | n |
| 12:16 | 12:17 | CONFLICT | 2 | 20.25 | SCAN_POST | . | n |
| 12:18 | 12:18 | LEG_UP | 1 | 14.75 | SCAN_POST | . | n |
| 12:19 | 12:25 | CONFLICT | 7 | 31.75 | SCAN_POST | . | n |
| 12:26 | 12:26 | LEG_UP | 1 | 18.00 | SCAN_POST | . | n |
| 12:27 | 12:27 | CONFLICT | 1 | 17.00 | SCAN_POST | . | n |
| 12:28 | 12:29 | LEG_UP | 2 | 14.50 | SCAN_POST | . | Y |

</details>

## 2026-09-02

- day median bar range: **14.38pt** (p90 23.75pt, 110 bars)
- partition exact: **True** · unreachable labels: none

### Atom distribution

| atom | count | share |
|---|---|---|
| LEG_UP | 28/75 | 37% |
| LEG_DOWN | 12/75 | 16% |
| FLAT | 3/75 | 4% |
| CONFLICT | 32/75 | 43% |

### Named structures

| structure | count | share |
|---|---|---|
| LADDER_UP | 2/3 | 67% |
| V_UP | 1/3 | 33% |

<details><summary>Every named structure, in time order</summary>

| structure | start | end | bars | pause |
|---|---|---|---|---|
| LADDER_UP | 11:13 | 11:15 | 3 | - |
| V_UP | 11:48 | 11:51 | 4 | - |
| LADDER_UP | 12:07 | 12:10 | 4 | - |

</details>

### Full atom timeline

<details><summary>Every segment, in time order</summary>

| start | end | atom | bars | extent | zone | frame | confirmed |
|---|---|---|---|---|---|---|---|
| 10:40 | 10:40 | CONFLICT | 1 | 13.00 | SCAN_PRE | . | n |
| 10:41 | 10:41 | LEG_UP | 1 | 10.75 | SCAN_PRE | . | n |
| 10:42 | 10:42 | LEG_DOWN | 1 | 17.25 | SCAN_PRE | . | n |
| 10:43 | 10:43 | CONFLICT | 1 | 10.75 | SCAN_PRE | . | n |
| 10:44 | 10:44 | LEG_DOWN | 1 | 12.75 | SCAN_PRE | . | n |
| 10:45 | 10:45 | LEG_UP | 1 | 15.25 | SCAN_PRE | . | n |
| 10:46 | 10:49 | CONFLICT | 4 | 23.75 | SCAN_PRE | . | n |
| 10:50 | 10:50 | LEG_UP | 1 | 12.25 | SCAN_PRE | . | n |
| 10:51 | 10:51 | LEG_DOWN | 1 | 15.00 | SCAN_PRE | . | n |
| 10:52 | 10:53 | LEG_UP | 2 | 17.00 | SCAN_PRE | . | Y |
| 10:54 | 10:55 | CONFLICT | 2 | 12.75 | SCAN_PRE | . | n |
| 10:56 | 10:57 | LEG_UP | 2 | 16.75 | SCAN_PRE | . | Y |
| 10:58 | 10:58 | CONFLICT | 1 | 14.75 | SCAN_PRE | . | n |
| 10:59 | 10:59 | LEG_UP | 1 | 10.50 | SCAN_PRE | . | n |
| 11:00 | 11:01 | CONFLICT | 2 | 23.25 | EARLY_LEG | Y | n |
| 11:02 | 11:02 | LEG_DOWN | 1 | 21.00 | EARLY_LEG | Y | n |
| 11:03 | 11:03 | CONFLICT | 1 | 11.00 | EARLY_LEG | Y | n |
| 11:04 | 11:04 | LEG_DOWN | 1 | 11.25 | EARLY_LEG | Y | n |
| 11:05 | 11:05 | CONFLICT | 1 | 15.75 | EARLY_LEG | Y | n |
| 11:06 | 11:06 | LEG_UP | 1 | 10.50 | EARLY_LEG | Y | n |
| 11:07 | 11:10 | CONFLICT | 4 | 16.00 | EARLY_LEG | Y | n |
| 11:11 | 11:11 | LEG_UP | 1 | 16.00 | EARLY_LEG | Y | n |
| 11:12 | 11:12 | CONFLICT | 1 | 17.75 | EARLY_LEG | Y | n |
| 11:13 | 11:15 | LEG_UP | 3 | 33.50 | EARLY_LEG | Y | Y |
| 11:16 | 11:16 | CONFLICT | 1 | 14.50 | EARLY_LEG | Y | n |
| 11:17 | 11:17 | LEG_UP | 1 | 14.00 | EARLY_LEG | Y | n |
| 11:18 | 11:18 | LEG_DOWN | 1 | 11.25 | EARLY_LEG | Y | n |
| 11:19 | 11:19 | LEG_UP | 1 | 9.75 | EARLY_LEG | Y | n |
| 11:20 | 11:20 | FLAT | 1 | 8.00 | EARLY_LEG | Y | n |
| 11:21 | 11:22 | CONFLICT | 2 | 15.00 | EARLY_LEG | Y | n |
| 11:23 | 11:23 | LEG_DOWN | 1 | 14.50 | EARLY_LEG | Y | n |
| 11:24 | 11:24 | CONFLICT | 1 | 14.75 | EARLY_LEG | Y | n |
| 11:25 | 11:25 | LEG_UP | 1 | 16.50 | EARLY_LEG | Y | n |
| 11:26 | 11:26 | CONFLICT | 1 | 32.25 | EARLY_LEG | Y | n |
| 11:27 | 11:27 | LEG_UP | 1 | 11.00 | EARLY_LEG | Y | n |
| 11:28 | 11:30 | CONFLICT | 3 | 23.75 | EARLY_LEG | Y | n |
| 11:31 | 11:31 | LEG_DOWN | 1 | 22.50 | LATE_LEG | Y | n |
| 11:32 | 11:33 | CONFLICT | 2 | 23.50 | LATE_LEG | Y | n |
| 11:34 | 11:34 | FLAT | 1 | 7.75 | LATE_LEG | Y | n |
| 11:35 | 11:35 | LEG_UP | 1 | 12.50 | LATE_LEG | Y | n |
| 11:36 | 11:37 | CONFLICT | 2 | 16.50 | LATE_LEG | Y | n |
| 11:38 | 11:38 | LEG_DOWN | 1 | 14.25 | LATE_LEG | Y | n |
| 11:39 | 11:41 | CONFLICT | 3 | 19.75 | LATE_LEG | Y | n |
| 11:42 | 11:42 | LEG_UP | 1 | 12.75 | LATE_LEG | Y | n |
| 11:43 | 11:43 | CONFLICT | 1 | 9.00 | LATE_LEG | Y | n |
| 11:44 | 11:44 | LEG_UP | 1 | 10.00 | LATE_LEG | Y | n |
| 11:45 | 11:47 | CONFLICT | 3 | 17.25 | LATE_LEG | Y | n |
| 11:48 | 11:49 | LEG_UP | 2 | 16.50 | LATE_LEG | Y | Y |
| 11:50 | 11:51 | LEG_DOWN | 2 | 17.25 | LATE_LEG | Y | Y |
| 11:52 | 11:52 | CONFLICT | 1 | 16.00 | LATE_LEG | Y | n |
| 11:53 | 11:54 | LEG_UP | 2 | 21.50 | LATE_LEG | Y | Y |
| 11:55 | 11:55 | LEG_DOWN | 1 | 11.75 | LATE_LEG | Y | n |
| 11:56 | 11:56 | CONFLICT | 1 | 11.25 | LATE_LEG | Y | n |
| 11:57 | 11:57 | LEG_UP | 1 | 13.00 | LATE_LEG | Y | n |
| 11:58 | 11:58 | CONFLICT | 1 | 10.00 | LATE_LEG | Y | n |
| 11:59 | 11:59 | LEG_UP | 1 | 22.75 | LATE_LEG | Y | n |
| 12:00 | 12:01 | LEG_DOWN | 2 | 52.50 | SCAN_POST | . | Y |
| 12:02 | 12:03 | CONFLICT | 2 | 115.00 | SCAN_POST | . | n |
| 12:04 | 12:04 | FLAT | 1 | 8.00 | SCAN_POST | . | n |
| 12:05 | 12:05 | LEG_UP | 1 | 10.50 | SCAN_POST | . | n |
| 12:06 | 12:06 | CONFLICT | 1 | 14.50 | SCAN_POST | . | n |
| 12:07 | 12:10 | LEG_UP | 4 | 72.25 | SCAN_POST | . | Y |
| 12:11 | 12:11 | CONFLICT | 1 | 20.75 | SCAN_POST | . | n |
| 12:12 | 12:12 | LEG_UP | 1 | 16.50 | SCAN_POST | . | n |
| 12:13 | 12:13 | CONFLICT | 1 | 14.00 | SCAN_POST | . | n |
| 12:14 | 12:14 | LEG_UP | 1 | 47.50 | SCAN_POST | . | n |
| 12:15 | 12:18 | CONFLICT | 4 | 37.75 | SCAN_POST | . | n |
| 12:19 | 12:19 | LEG_UP | 1 | 29.50 | SCAN_POST | . | n |
| 12:20 | 12:20 | CONFLICT | 1 | 18.25 | SCAN_POST | . | n |
| 12:21 | 12:22 | LEG_UP | 2 | 11.50 | SCAN_POST | . | Y |
| 12:23 | 12:23 | CONFLICT | 1 | 31.00 | SCAN_POST | . | n |
| 12:24 | 12:24 | LEG_UP | 1 | 12.50 | SCAN_POST | . | n |
| 12:25 | 12:25 | CONFLICT | 1 | 13.50 | SCAN_POST | . | n |
| 12:26 | 12:27 | LEG_UP | 2 | 26.75 | SCAN_POST | . | Y |
| 12:28 | 12:29 | CONFLICT | 2 | 21.00 | SCAN_POST | . | n |

</details>

## 2026-09-15

- day median bar range: **8.0pt** (p90 13.25pt, 110 bars)
- partition exact: **True** · unreachable labels: none

### Atom distribution

| atom | count | share |
|---|---|---|
| LEG_UP | 28/82 | 34% |
| LEG_DOWN | 19/82 | 23% |
| FLAT | 5/82 | 6% |
| CONFLICT | 30/82 | 37% |

### Named structures

| structure | count | share |
|---|---|---|
| LADDER_UP | 1/3 | 33% |
| BOX_UP | 1/3 | 33% |
| V_UP | 1/3 | 33% |

<details><summary>Every named structure, in time order</summary>

| structure | start | end | bars | pause |
|---|---|---|---|---|
| LADDER_UP | 10:45 | 10:48 | 4 | - |
| BOX_UP | 10:53 | 10:58 | 6 | 1 |
| V_UP | 12:09 | 12:12 | 4 | - |

</details>

### Full atom timeline

<details><summary>Every segment, in time order</summary>

| start | end | atom | bars | extent | zone | frame | confirmed |
|---|---|---|---|---|---|---|---|
| 10:40 | 10:40 | CONFLICT | 1 | 5.75 | SCAN_PRE | . | n |
| 10:41 | 10:42 | LEG_UP | 2 | 12.75 | SCAN_PRE | . | Y |
| 10:43 | 10:43 | FLAT | 1 | 4.75 | SCAN_PRE | . | n |
| 10:44 | 10:44 | LEG_DOWN | 1 | 5.50 | SCAN_PRE | . | n |
| 10:45 | 10:48 | LEG_UP | 4 | 33.75 | SCAN_PRE | . | Y |
| 10:49 | 10:49 | CONFLICT | 1 | 6.50 | SCAN_PRE | . | n |
| 10:50 | 10:51 | LEG_UP | 2 | 15.00 | SCAN_PRE | . | Y |
| 10:52 | 10:52 | CONFLICT | 1 | 16.25 | SCAN_PRE | . | n |
| 10:53 | 10:54 | LEG_UP | 2 | 12.50 | SCAN_PRE | . | Y |
| 10:55 | 10:55 | CONFLICT | 1 | 7.25 | SCAN_PRE | . | n |
| 10:56 | 10:58 | LEG_DOWN | 3 | 14.50 | SCAN_PRE | . | Y |
| 10:59 | 11:00 | LEG_UP | 2 | 19.50 | SCAN_PRE | . | Y |
| 11:01 | 11:01 | LEG_DOWN | 1 | 9.50 | EARLY_LEG | Y | n |
| 11:02 | 11:02 | LEG_UP | 1 | 8.00 | EARLY_LEG | Y | n |
| 11:03 | 11:03 | FLAT | 1 | 4.75 | EARLY_LEG | Y | n |
| 11:04 | 11:04 | LEG_DOWN | 1 | 14.25 | EARLY_LEG | Y | n |
| 11:05 | 11:05 | CONFLICT | 1 | 8.00 | EARLY_LEG | Y | n |
| 11:06 | 11:06 | LEG_UP | 1 | 6.50 | EARLY_LEG | Y | n |
| 11:07 | 11:07 | CONFLICT | 1 | 7.50 | EARLY_LEG | Y | n |
| 11:08 | 11:08 | LEG_UP | 1 | 8.50 | EARLY_LEG | Y | n |
| 11:09 | 11:09 | CONFLICT | 1 | 5.25 | EARLY_LEG | Y | n |
| 11:10 | 11:10 | LEG_UP | 1 | 9.50 | EARLY_LEG | Y | n |
| 11:11 | 11:11 | CONFLICT | 1 | 21.25 | EARLY_LEG | Y | n |
| 11:12 | 11:12 | LEG_DOWN | 1 | 12.50 | EARLY_LEG | Y | n |
| 11:13 | 11:14 | CONFLICT | 2 | 7.50 | EARLY_LEG | Y | n |
| 11:15 | 11:16 | LEG_DOWN | 2 | 14.75 | EARLY_LEG | Y | Y |
| 11:17 | 11:17 | LEG_UP | 1 | 6.75 | EARLY_LEG | Y | n |
| 11:18 | 11:18 | CONFLICT | 1 | 9.00 | EARLY_LEG | Y | n |
| 11:19 | 11:20 | LEG_UP | 2 | 16.50 | EARLY_LEG | Y | Y |
| 11:21 | 11:21 | LEG_DOWN | 1 | 9.50 | EARLY_LEG | Y | n |
| 11:22 | 11:22 | CONFLICT | 1 | 7.75 | EARLY_LEG | Y | n |
| 11:23 | 11:24 | LEG_UP | 2 | 12.75 | EARLY_LEG | Y | Y |
| 11:25 | 11:27 | CONFLICT | 3 | 10.75 | EARLY_LEG | Y | n |
| 11:28 | 11:29 | LEG_UP | 2 | 11.75 | EARLY_LEG | Y | Y |
| 11:30 | 11:31 | CONFLICT | 2 | 10.00 | LATE_LEG | Y | n |
| 11:32 | 11:33 | LEG_UP | 2 | 13.00 | LATE_LEG | Y | Y |
| 11:34 | 11:34 | CONFLICT | 1 | 6.00 | LATE_LEG | Y | n |
| 11:35 | 11:35 | LEG_UP | 1 | 7.50 | LATE_LEG | Y | n |
| 11:36 | 11:37 | CONFLICT | 2 | 12.25 | LATE_LEG | Y | n |
| 11:38 | 11:38 | FLAT | 1 | 4.75 | LATE_LEG | Y | n |
| 11:39 | 11:39 | CONFLICT | 1 | 8.75 | LATE_LEG | Y | n |
| 11:40 | 11:40 | FLAT | 1 | 4.75 | LATE_LEG | Y | n |
| 11:41 | 11:41 | LEG_DOWN | 1 | 7.50 | LATE_LEG | Y | n |
| 11:42 | 11:42 | CONFLICT | 1 | 9.75 | LATE_LEG | Y | n |
| 11:43 | 11:43 | LEG_DOWN | 1 | 9.50 | LATE_LEG | Y | n |
| 11:44 | 11:44 | LEG_UP | 1 | 7.75 | LATE_LEG | Y | n |
| 11:45 | 11:46 | FLAT | 2 | 4.75 | LATE_LEG | Y | n |
| 11:47 | 11:47 | LEG_DOWN | 1 | 7.00 | LATE_LEG | Y | n |
| 11:48 | 11:49 | LEG_UP | 2 | 17.25 | LATE_LEG | Y | Y |
| 11:50 | 11:50 | CONFLICT | 1 | 6.00 | LATE_LEG | Y | n |
| 11:51 | 11:51 | LEG_UP | 1 | 8.50 | LATE_LEG | Y | n |
| 11:52 | 11:52 | CONFLICT | 1 | 6.00 | LATE_LEG | Y | n |
| 11:53 | 11:53 | LEG_UP | 1 | 5.50 | LATE_LEG | Y | n |
| 11:54 | 11:54 | CONFLICT | 1 | 5.75 | LATE_LEG | Y | n |
| 11:55 | 11:55 | LEG_UP | 1 | 13.50 | LATE_LEG | Y | n |
| 11:56 | 11:56 | LEG_DOWN | 1 | 9.25 | LATE_LEG | Y | n |
| 11:57 | 11:57 | CONFLICT | 1 | 6.00 | LATE_LEG | Y | n |
| 11:58 | 11:58 | LEG_UP | 1 | 5.25 | LATE_LEG | Y | n |
| 11:59 | 11:59 | CONFLICT | 1 | 9.25 | LATE_LEG | Y | n |
| 12:00 | 12:01 | LEG_UP | 2 | 21.00 | SCAN_POST | . | Y |
| 12:02 | 12:02 | CONFLICT | 1 | 12.25 | SCAN_POST | . | n |
| 12:03 | 12:03 | LEG_DOWN | 1 | 9.25 | SCAN_POST | . | n |
| 12:04 | 12:04 | CONFLICT | 1 | 9.00 | SCAN_POST | . | n |
| 12:05 | 12:05 | LEG_DOWN | 1 | 14.25 | SCAN_POST | . | n |
| 12:06 | 12:06 | CONFLICT | 1 | 8.00 | SCAN_POST | . | n |
| 12:07 | 12:07 | LEG_UP | 1 | 12.25 | SCAN_POST | . | n |
| 12:08 | 12:08 | CONFLICT | 1 | 7.75 | SCAN_POST | . | n |
| 12:09 | 12:10 | LEG_UP | 2 | 22.00 | SCAN_POST | . | Y |
| 12:11 | 12:12 | LEG_DOWN | 2 | 13.75 | SCAN_POST | . | Y |
| 12:13 | 12:13 | LEG_UP | 1 | 5.50 | SCAN_POST | . | n |
| 12:14 | 12:14 | CONFLICT | 1 | 6.75 | SCAN_POST | . | n |
| 12:15 | 12:15 | LEG_DOWN | 1 | 7.50 | SCAN_POST | . | n |
| 12:16 | 12:17 | CONFLICT | 2 | 8.50 | SCAN_POST | . | n |
| 12:18 | 12:18 | LEG_UP | 1 | 15.50 | SCAN_POST | . | n |
| 12:19 | 12:19 | LEG_DOWN | 1 | 10.25 | SCAN_POST | . | n |
| 12:20 | 12:20 | CONFLICT | 1 | 6.25 | SCAN_POST | . | n |
| 12:21 | 12:21 | LEG_DOWN | 1 | 8.75 | SCAN_POST | . | n |
| 12:22 | 12:22 | LEG_UP | 1 | 13.25 | SCAN_POST | . | n |
| 12:23 | 12:24 | LEG_DOWN | 2 | 18.25 | SCAN_POST | . | Y |
| 12:25 | 12:27 | CONFLICT | 3 | 14.25 | SCAN_POST | . | n |
| 12:28 | 12:28 | LEG_UP | 1 | 11.25 | SCAN_POST | . | n |
| 12:29 | 12:29 | LEG_DOWN | 1 | 9.50 | SCAN_POST | . | n |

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

