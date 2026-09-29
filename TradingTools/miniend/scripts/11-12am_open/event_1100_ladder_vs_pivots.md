# Tool 2 — census vs minimum-separation pivots

**A/B of two ways to find structure in the same bars.**

| | Census (current) | Pivot legs (new) |
|---|---|---|
| Idea | label every bar, merge, compose | find turning points, connect |
| Discards | **nothing** | everything between pivots |
| Natural unit | segment / structure | leg |
| Scale knob | `min_run_bars`, `max_pattern_bars` | `depth` |

They are **not competitors.** The census is a record; the pivot detector
is a structure. A pivot it fails to find simply is not in its output.

The idea is `scipy.signal.find_peaks(series, distance=depth)` — a pivot
must be at least `depth` bars from the last one. Taken from
[liraeng/ta-zigzag-indicator](https://github.com/liraeng/ta-zigzag-indicator)
(MIT). Reimplemented in numpy because **scipy is not installed here**;
that package also deletes pivots below a percent threshold (this census
never discards) and its ROI helper references an undefined `paper_fees`
global, so it cannot run unmodified.

> **PROVISIONAL.** `depth` has no calibration. The ladder below is the
> result; no single value is a finding. n is small and every day is a
> *named* example day — falsification only, never calibration.

## 2026-08-18

- 110 bars, 10:40–12:30 · day median bar range **9.00pt**
- census: 80 segments, 16 confirmed, 4/77 patterns named
- census density: **1.38 bars/segment**

### Pivot legs across the depth ladder

| depth | pivots | legs | UP | DOWN | min | p25 | med | p75 | max | med bars | sub-floor |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 43 | 42 | 21 | 21 | 8.00 | 11.75 | 16.75 | 26.75 | 51.25 | 2 | 0 |
| 2 | 43 | 42 | 21 | 21 | 8.00 | 11.75 | 16.75 | 26.75 | 51.25 | 2 | 0 |
| 3 | 33 | 32 | 16 | 16 | 2.75 | 14.25 | 16.75 | 29.00 | 51.25 | 3 | 1 |
| 4 | 26 | 25 | 12 | 13 | 2.75 | 14.25 | 20.50 | 29.00 | 51.25 | 4 | 1 |
| 5 | 26 | 25 | 12 | 13 | 2.75 | 14.25 | 20.50 | 29.00 | 51.25 | 4 | 1 |
| 6 | 18 | 17 | 8 | 9 | 12.00 | 19.75 | 25.25 | 37.00 | 57.00 | 5 | 0 |
| 8 | 15 | 14 | 7 | 7 | 9.75 | 12.75 | 26.75 | 40.00 | 57.00 | 8 | 0 |
| 10 | 14 | 13 | 6 | 7 | 9.75 | 14.25 | 20.50 | 30.25 | 41.25 | 6 | 0 |

`depth` is the scale knob: larger = coarser. Read the whole ladder —
a single chosen number would be meaningless (PLAN.md).

<details><summary>Pivot legs at depth=3, in time order</summary>

| # | start | end | bars | dir | pts |
|---:|---|---|---:|---|---:|
| 1 | 10:40 | 10:46 | 6 | DOWN | 33.00 |
| 2 | 10:46 | 10:47 | 1 | UP | 29.00 |
| 3 | 10:47 | 10:52 | 5 | DOWN | 37.00 |
| 4 | 10:52 | 10:58 | 6 | UP | 51.25 |
| 5 | 10:58 | 11:01 | 3 | DOWN | 23.25 |
| 6 | 11:01 | 11:03 | 2 | UP | 29.00 |
| 7 | 11:03 | 11:08 | 5 | DOWN | 20.50 |
| 8 | 11:08 | 11:10 | 2 | UP | 16.25 |
| 9 | 11:10 | 11:17 | 7 | DOWN | 23.25 |
| 10 | 11:17 | 11:18 | 1 | UP | 26.75 |
| 11 | 11:18 | 11:20 | 2 | DOWN | 35.50 |
| 12 | 11:20 | 11:23 | 3 | UP | 10.75 |
| 13 | 11:23 | 11:26 | 3 | DOWN | 15.25 |
| 14 | 11:26 | 11:37 | 11 | UP | 43.25 |
| 15 | 11:37 | 11:38 | 1 | DOWN | 14.25 |
| 16 | 11:38 | 11:45 | 7 | UP | 2.75 |
| 17 | 11:45 | 11:45 | 0 | DOWN | 14.25 |
| 18 | 11:45 | 11:50 | 5 | UP | 32.00 |
| 19 | 11:50 | 11:52 | 2 | DOWN | 9.75 |
| 20 | 11:52 | 11:55 | 3 | UP | 8.00 |
| 21 | 11:55 | 11:58 | 3 | DOWN | 14.75 |
| 22 | 11:58 | 12:07 | 9 | UP | 31.00 |
| 23 | 12:07 | 12:09 | 2 | DOWN | 12.75 |
| 24 | 12:09 | 12:10 | 1 | UP | 18.75 |
| 25 | 12:10 | 12:13 | 3 | DOWN | 16.50 |
| 26 | 12:13 | 12:14 | 1 | UP | 15.25 |
| 27 | 12:14 | 12:16 | 2 | DOWN | 10.75 |
| 28 | 12:16 | 12:20 | 4 | UP | 12.75 |
| 29 | 12:20 | 12:25 | 5 | DOWN | 20.75 |
| 30 | 12:25 | 12:26 | 1 | UP | 16.75 |
| 31 | 12:26 | 12:28 | 2 | DOWN | 15.75 |
| 32 | 12:28 | 12:29 | 1 | UP | 11.00 |

</details>

### Census structures, for comparison

| structure | count |
|---|---:|
| LADDER_UP | 2 |
| V_DOWN | 1 |
| BOX_UP | 1 |

## 2026-08-14

- 110 bars, 10:40–12:30 · day median bar range **5.62pt**
- census: 78 segments, 15 confirmed, 6/73 patterns named
- census density: **1.41 bars/segment**

### Pivot legs across the depth ladder

| depth | pivots | legs | UP | DOWN | min | p25 | med | p75 | max | med bars | sub-floor |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 40 | 39 | 19 | 20 | 4.25 | 7.75 | 10.50 | 14.00 | 26.50 | 2 | 0 |
| 2 | 40 | 39 | 19 | 20 | 4.25 | 7.75 | 10.50 | 14.00 | 26.50 | 2 | 0 |
| 3 | 34 | 33 | 16 | 17 | 3.25 | 9.25 | 10.50 | 14.75 | 25.00 | 3 | 1 |
| 4 | 28 | 27 | 13 | 14 | 4.25 | 9.00 | 10.75 | 15.75 | 25.00 | 4 | 0 |
| 5 | 24 | 23 | 11 | 12 | 0.75 | 8.75 | 10.50 | 13.75 | 25.00 | 4 | 1 |
| 6 | 22 | 21 | 10 | 11 | 0.75 | 8.50 | 9.75 | 12.00 | 24.75 | 4 | 1 |
| 8 | 14 | 13 | 7 | 6 | 4.25 | 8.50 | 9.75 | 15.25 | 23.00 | 9 | 0 |
| 10 | 10 | 9 | 6 | 3 | 4.00 | 8.00 | 9.75 | 15.25 | 29.25 | 12 | 0 |

`depth` is the scale knob: larger = coarser. Read the whole ladder —
a single chosen number would be meaningless (PLAN.md).

<details><summary>Pivot legs at depth=3, in time order</summary>

| # | start | end | bars | dir | pts |
|---:|---|---|---:|---|---:|
| 1 | 10:40 | 10:44 | 4 | DOWN | 10.50 |
| 2 | 10:44 | 10:52 | 8 | UP | 25.00 |
| 3 | 10:52 | 10:53 | 1 | DOWN | 10.50 |
| 4 | 10:53 | 10:55 | 2 | UP | 6.75 |
| 5 | 10:55 | 10:58 | 3 | DOWN | 3.25 |
| 6 | 10:58 | 11:05 | 7 | UP | 24.75 |
| 7 | 11:05 | 11:07 | 2 | DOWN | 9.25 |
| 8 | 11:07 | 11:11 | 4 | UP | 9.75 |
| 9 | 11:11 | 11:17 | 6 | DOWN | 15.00 |
| 10 | 11:17 | 11:19 | 2 | UP | 4.25 |
| 11 | 11:19 | 11:22 | 3 | DOWN | 10.25 |
| 12 | 11:22 | 11:24 | 2 | UP | 10.00 |
| 13 | 11:24 | 11:28 | 4 | DOWN | 17.00 |
| 14 | 11:28 | 11:31 | 3 | UP | 10.00 |
| 15 | 11:31 | 11:32 | 1 | DOWN | 6.75 |
| 16 | 11:32 | 11:34 | 2 | UP | 12.50 |
| 17 | 11:34 | 11:37 | 3 | DOWN | 12.00 |
| 18 | 11:37 | 11:41 | 4 | UP | 9.50 |
| 19 | 11:41 | 11:42 | 1 | DOWN | 12.50 |
| 20 | 11:42 | 11:46 | 4 | UP | 18.75 |
| 21 | 11:46 | 11:49 | 3 | DOWN | 9.25 |
| 22 | 11:49 | 11:53 | 4 | UP | 16.50 |
| 23 | 11:53 | 11:56 | 3 | DOWN | 8.75 |
| 24 | 11:56 | 12:02 | 6 | UP | 21.00 |
| 25 | 12:02 | 12:04 | 2 | DOWN | 14.75 |
| 26 | 12:04 | 12:06 | 2 | UP | 16.00 |
| 27 | 12:06 | 12:08 | 2 | DOWN | 10.75 |
| 28 | 12:08 | 12:12 | 4 | UP | 7.50 |
| 29 | 12:12 | 12:18 | 6 | DOWN | 12.00 |
| 30 | 12:18 | 12:20 | 2 | UP | 7.75 |
| 31 | 12:20 | 12:22 | 2 | DOWN | 12.75 |
| 32 | 12:22 | 12:27 | 5 | UP | 13.00 |
| 33 | 12:27 | 12:27 | 0 | DOWN | 9.00 |

</details>

### Census structures, for comparison

| structure | count |
|---|---:|
| LADDER_UP | 2 |
| V_UP | 2 |
| BOX_DOWN | 1 |
| V_DOWN | 1 |

## How to read the comparison

1. **Census density** near 1.0–1.5 means the census is too fine to be
   useful. The pivot legs at a comparable `depth` are the denser view.
2. **`sub-floor`** is the pivot version of noise: legs that never
   travelled a meaningful share of the day's range. If it is large, the
   depth is too small. Unlike the census these legs are simply absent —
   which is the one real weakness of this approach.
3. **median bars** is the duration measure you asked for. A usable depth
   gives legs of a few minutes, not 1 and not 40.
4. If pivot legs look clean but the census structures still match the
   chart, **use both**: pivots for legs and triggers, census for the
   record and the structures.

