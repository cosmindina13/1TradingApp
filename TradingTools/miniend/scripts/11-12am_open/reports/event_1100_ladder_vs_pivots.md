# Tool 2 — census vs minimum-separation pivots

**Status: BOX-MEASUREMENT CANDIDATE — revisit after the remaining sections land.**
Do not promote to `shared/` yet; it is the most complex of the box tools and its
overlap with the shared spike/consumption tooling (zigzag / spike-recurrence) is unverified.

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

---

**Full per-session comparison is retained in the JSON, not printed here.**
`findings/pivot_depth_ladder.json` holds the pooled depth ladder over the
whole population; `findings/event_1100_ladder_<date>.json` holds each
session's own record. Run
`python pipelines/run_ab.py <YYYY-MM-DD>` to have that date's block
rendered on demand. This report deliberately shows a single example
(`2026-08-18`): the cross-section box-measurement comparison is
not resolved yet, so there is no settled basis for publishing 17 blocks.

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

