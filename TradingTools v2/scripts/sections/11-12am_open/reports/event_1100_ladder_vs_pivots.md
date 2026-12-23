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
| 1 | 40 | 39 | 19 | 20 | 8.00 | 11.75 | 16.75 | 26.75 | 51.25 | 3 | 0 |
| 2 | 28 | 27 | 14 | 13 | 8.00 | 15.25 | 20.75 | 29.00 | 51.25 | 4 | 0 |
| 3 | 16 | 15 | 8 | 7 | 10.75 | 20.75 | 29.00 | 37.00 | 51.25 | 5 | 0 |
| 4 | 12 | 11 | 5 | 6 | 20.75 | 24.25 | 33.00 | 43.25 | 51.25 | 8 | 0 |
| 5 | 9 | 8 | 4 | 4 | 20.75 | 26.75 | 40.75 | 45.50 | 57.00 | 12 | 0 |
| 6 | 9 | 8 | 4 | 4 | 20.75 | 26.75 | 40.75 | 45.50 | 57.00 | 12 | 0 |
| 8 | 8 | 7 | 4 | 3 | 24.25 | 26.75 | 40.75 | 45.50 | 57.00 | 12 | 0 |
| 10 | 7 | 6 | 3 | 3 | 24.25 | 26.75 | 40.75 | 43.25 | 57.00 | 12 | 0 |

`depth` is the scale knob: larger = coarser. Read the whole ladder —
a single chosen number would be meaningless (PLAN.md).

<details><summary>Pivot legs at depth=3, in time order</summary>

| # | start | end | bars | dir | pts |
|---:|---|---|---:|---|---:|
| 1 | 10:46 | 10:47 | 2 | UP | 29.00 |
| 2 | 10:47 | 10:51 | 5 | DOWN | 37.00 |
| 3 | 10:51 | 10:58 | 8 | UP | 51.25 |
| 4 | 10:58 | 11:01 | 4 | DOWN | 23.25 |
| 5 | 11:01 | 11:03 | 3 | UP | 29.00 |
| 6 | 11:03 | 11:20 | 18 | DOWN | 36.25 |
| 7 | 11:20 | 11:23 | 4 | UP | 10.75 |
| 8 | 11:23 | 11:26 | 4 | DOWN | 15.25 |
| 9 | 11:26 | 11:37 | 12 | UP | 43.25 |
| 10 | 11:37 | 11:43 | 7 | DOWN | 26.75 |
| 11 | 11:43 | 11:50 | 8 | UP | 33.00 |
| 12 | 11:50 | 12:00 | 11 | DOWN | 24.25 |
| 13 | 12:00 | 12:20 | 21 | UP | 45.50 |
| 14 | 12:20 | 12:23 | 4 | DOWN | 20.75 |
| 15 | 12:23 | 12:26 | 4 | UP | 16.75 |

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

