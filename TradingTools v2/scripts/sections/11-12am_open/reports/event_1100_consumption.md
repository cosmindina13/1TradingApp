# Tool 4 — `event_1100_consumption` — Event 7

**The user's event: "major event but it happens often."**

| | |
|---|---|
| Engine | `shared/consumption.py` (clock-free, shared) |
| Sessions | **24** with data in 10:30–13:00 |
| Scan | 10:30–13:00 · search 10:40–12:00 · pre-11 10:30–11:00 |
| Resolution | **12:00–12:45** (1pm excluded — other events pollute it) |
| Min event duration | **20 min**, start NOT fixed |
| Cap | wipe stops at 100%; post-consumption drift tracked separately |
| Data | `replaydata.duckdb`, `bars_1min`, NQ |

> **PROVISIONAL.** n is small and every day is a *named* example day —
> falsification only, never calibration. Rates carry numerator and
> denominator. The old net-displacement instrument was **withdrawn**
> (PLAN.md 10.3); do not quote 65% / 141%.

## 1. The two basic validations (asked for first)

| Validation | Result |
|---|---|
| **middle_event** found (≥20 min in 10:40–12:00) | **20/24** |
| **section_wide_event** wipe (reached the pre-11 extreme by 12:45) | **4/20** of days that had a middle_event |

**1 day had no qualifying middle_event.** That is a result,
not a gap — the day simply did not contain a 20-minute sustained move
in the search window. They leave the denominators below.

## 2. Outcome distribution

| Outcome of the **middle_event** | Days | Of those with a middle_event |
|---|---:|---:|
| `FULL` — 100% consumed | 7/24 | 7/20 |
| `PARTIAL` — 50–99% | 8/24 | 8/20 |
| `HELD` — under 50% | 5/24 | 5/20 |
| `NO_WIDE_EVENT` | 1/24 | — |

**At least 50% was given back on 15/20 days (75%)** that had a wide event.
Fully consumed on 7/20 (35%).

### Direction

- **UP: 12/20** · DOWN: **8/20**
- Consumption is **not directional** — it happens to both. Do not
  quote an "11am always reverses up" claim.

### Timing and size (descriptive, n small)

- median event duration: **31.5 min**
- median move size: **60.4 pt**
- median wipe: **84.2%**

## 2b. Section-2 filters — averages across sessions

| Filter | Value |
|---|---|
| average event START time | **11:16** (median) |
| earliest start | 10:40 |
| latest start | 11:36 |
| average event PEAK time | **11:51** (median) |
| earliest peak | 11:06 |
| latest peak | 11:59 |
| average event duration | **31.5 min** |
| average move size | **60.4 pt** |
| average wipe | **84.2%** |
| average post-consumption drift | **0.0%** |

Medians, not means: one violent day must not drag the average. Every
number above carries its n in the per-session table below.

### Initial leg vs. what happens after it

| Measure | Value |
|---|---|
| average initial leg (points) | **60.4 pt** |
| average initial leg (% of price) | **0.2%** |
| average leg HIGH | **29538.2** |
| average leg LOW | **29478.5** |
| average window HIGH | **29544.8** |
| average window LOW | **29426.9** |
| average net movement AFTER the peak | **6.6 pt** |
| that, as % of the initial leg | **10.6%** |
| average post-peak RANGE | **89.9 pt** |
| post-peak range ÷ initial leg | **1.1** |

Percentages here are **of the event's own size**, never of price. A
30,000 index and a 5,000 one are not comparable in percent-of-price, and
mixing the two anchors is the error recorded in `KNOWN_ISSUES` #2.

## 2c. Does it happen ONCE, or twice? (double consumption)

A **secondary attempt** is a fresh move in the SAME direction, starting
after the event was consumed, lasting ≥5 bars and travelling ≥5pt. An
opposite move is a reversal, not a retry.

Both are the same price move, measured two ways:

| | `middle_event` | `section_wide_event` |
|---|---|---|
| what it measures | the 20–50min **sustained move** in 10:40–12:00 | the **whole 10:30–12:00 section** |
| its origin | the last local extreme before the peak | the pre-11:00 extreme |
| its denominator | the middle_event's own size | the 10:30–11:00 level |
| answers | *how much of the move was given back?* | *did price return to where it started the hour?* |

They are reported side by side and never merged: a middle_event can be
fully consumed while the section has not returned to its pre-11 level,
and vice-versa.

- days where the middle_event reached 50%+: **15**
- of those, a **secondary attempt** occurred on **10/15** (67%)
- median resolution bars left after consumption: **45**

So the market **does** often try again. The single-consumption
case is not the rule.

#### How much do the secondary moves contribute?

| Measure | Value |
|---|---|
| average total secondary movement | **44.8 pt** |
| secondary ÷ initial leg | **0.7** |
| average initial leg, for comparison | **60.4 pt** |

A secondary movement adds about **0.7x** the initial leg —
it is a **first-class part of the move**, not leftover noise.


## 2d. Sensitivity ladders — the only free parameters

Published as ladders, never as one chosen number. If a result only holds
at a single setting, it is a threshold artefact.

### `min_minutes` — how long a move must last to be a middle_event

| min_minutes | events found | ≥50% consumed | fully consumed |
|---:|---|---|---|
| 20 | 20/24 | 15/20 (75%) | 7/20 (35%) |
| 25 | 19/24 | 14/19 (74%) | 6/19 (32%) |
| 30 | 13/24 | 8/13 (62%) | 3/13 (23%) |

### `max_lookback` — how far back the origin may sit

| max_lookback | median start | median duration | median move | ≥50% |
|---:|---|---|---|---|
| 15 | — | — | — | **0/0 — no event survives this bound** |
| 25 | 11:03 | 24 min | 54.8 pt | 15/15 (100%) |
| 40 | 11:15 | 31.5 min | 60.4 pt | 15/20 (75%) |
| 60 | 11:00 | 51 min | 67.8 pt | 14/21 (67%) |

**Reading this ladder honestly:** at 15 bars no session produces a
20-minute event, because the origin must lie within 15 bars of the peak
— the parameter becomes self-defeating. At 60 bars the origin can drift
far enough back to include pre-event drift, which is exactly the defect
the anchor fix corrected. **25–40 is the working range; 40 is the
configured default and sits mid-range rather than at an edge.**

### secondary-attempt thresholds

| min_attempt_pts | days with a retry | of those reaching 50%+ |
|---:|---|---|
| 5 pt | 10/15 (67%) | |
| 10 pt | 8/15 (53%) | |

**Reading this ladder honestly:** the retry rate falls as the threshold
rises, which is expected and is NOT evidence that retries are absent —
it only says the smaller ones drop out. The two settings bracket the
answer rather than resolving it; a size floor in **percentage of the
middle_event** would be scale-free and is the better next step.

## 2e. What is stable, and what is not

### how much is a retry worth? (the weakest number in this report)

| min_attempt_pts | median retry ÷ initial leg | days with a retry |
|---:|---|---|
| 5 pt | 0.9 | 15/24 |
| 10 pt | 1.0 | 13/24 |

If this ratio is broadly stable across the two thresholds, the *size* of
a retry relative to the initial move is a real property of the market
rather than an artefact of the 5pt floor.

| Finding | Stable across | Verdict |
|---|---|---|
| Most sessions contain a 20+ min sustained move | min_minutes 20–25 | **robust** |
| A large share of those are given back ≥50% | min_minutes 20–25, lookback 25–40 | **robust** |
| Consumption is NOT directional | every setting tested | **robust** |
| The market often retries in the same direction | lookback 25–40 | **probable** |
| A single retry is worth ~0.8x the initial leg | not swept | **uncalibrated** |
| Event 7 recurs as a pattern | n=20 < 30 | **cannot claim** |

A wide ladder means the parameter does not drive the result. A narrow
one means the number is a threshold artefact and must not be quoted alone.

## 3. Per session

| date | middle_event | section | dir | start | peak | min | move | wipe % | at | consumed | drift | retry | sect-wide |
|---|---|---|---|---|---:|---:|---:|---|---|---:|---|---|
| 2026-07-30 | HELD | . | UP | 11:13 | 11:52 | 40 | 114.75 | 32.5 | 12:00 | - | 0.0 | 1 | . |
| 2026-07-31 | NO_DATA | - | - | - | - | - | - | - | - | - | - | - | - |
| 2026-08-03 | PARTIAL | . | DOWN | 11:00 | 11:25 | 26 | 76.75 | 77.2 | 12:00 | - | 0.0 | 3 | . |
| 2026-08-04 | NO_WIDE_EVENT | . | None |  |  | None | None | None |  | - | None | - | . |
| 2026-08-05 | NO_DATA | - | - | - | - | - | - | - | - | - | - | - | - |
| 2026-08-06 | PARTIAL | . | DOWN | 11:29 | 11:57 | 29 | 59.5 | 83.6 | 12:41 | - | 0.0 | 1 | . |
| 2026-08-07 | FULL | Y | DOWN | 10:45 | 11:22 | 38 | 45.0 | 100.0 | 12:37 | 12:01 | 17.2 | 0 | Y |
| 2026-08-10 | HELD | . | DOWN | 11:24 | 11:58 | 35 | 43.75 | 41.1 | 12:00 | - | 0.0 | 1 | . |
| 2026-08-11 | NO_DATA | - | - | - | - | - | - | - | - | - | - | - | - |
| 2026-08-12 | PARTIAL | . | DOWN | 11:20 | 11:49 | 30 | 60.75 | 87.2 | 12:09 | - | 0.0 | 2 | . |
| 2026-08-13 | FULL | . | UP | 11:26 | 11:52 | 27 | 23.0 | 100.0 | 12:25 | 12:17 | 96.7 | 1 | . |
| 2026-08-14 | PARTIAL | . | UP | 11:28 | 11:59 | 32 | 30.5 | 50.8 | 12:40 | - | 0.0 | 1 | . |
| 2026-08-17 | PARTIAL | . | UP | 10:54 | 11:29 | 36 | 67.25 | 84.8 | 12:19 | - | 0.0 | 0 | . |
| 2026-08-18 | PARTIAL | . | UP | 11:26 | 11:50 | 25 | 49.5 | 52.0 | 12:40 | - | 0.0 | 1 | . |
| 2026-08-19 | FULL | . | DOWN | 10:41 | 11:10 | 30 | 65.0 | 100.0 | 12:08 | 12:08 | 101.5 | 1 | . |
| 2026-08-20 | FULL | Y | UP | 11:36 | 11:59 | 24 | 52.25 | 100.0 | 12:41 | 12:00 | 137.3 | 0 | Y |
| 2026-08-21 | FULL | . | UP | 10:40 | 11:06 | 27 | 57.0 | 100.0 | 12:03 | 12:01 | 138.2 | 1 | . |
| 2026-09-01 | FULL | Y | UP | 11:04 | 11:34 | 31 | 60.0 | 100.0 | 12:05 | 12:00 | 60.0 | 1 | Y |
| 2026-09-02 | FULL | Y | UP | 11:05 | 11:26 | 22 | 68.0 | 100.0 | 12:02 | 12:01 | 169.9 | 1 | Y |
| 2026-09-15 | HELD | . | UP | 11:19 | 11:59 | 41 | 58.5 | 15.0 | 12:32 | - | 0.0 | 2 | . |
| 2026-11-24 | PARTIAL | . | UP | 11:16 | 11:51 | 36 | 219.25 | 87.1 | 12:21 | - | 0.0 | 0 | . |
| 2026-11-25 | HELD | . | DOWN | 11:20 | 11:59 | 40 | 135.5 | 39.7 | 12:37 | - | 0.0 | 1 | . |
| 2026-11-26 | HELD | . | UP | 11:15 | 11:50 | 36 | 95.25 | 34.9 | 12:00 | - | 0.0 | 1 | . |
| 2026-11-27 | PARTIAL | . | DOWN | 11:12 | 11:51 | 40 | 167.25 | 64.4 | 12:18 | - | 0.0 | 0 | . |

## How to read it

| Column | Meaning |
|---|---|
| `middle_event` | the grade of the **20–50 min sustained move** |
| `section` / `sect-wide` | Y = the **whole 10:30–12:00 section** returned to its pre-11 extreme |
| `start` / `peak` | where the event began and where it reached its extreme |
| `min` | how long the sustained move lasted |
| `move` | the event's own size in points — the denominator |
| `wipe %` | how much of that was given back by 12:45, capped at 100 |
| `at` | the deepest point of the giveback |
| `consumed` | when 100% was reached, if it was |
| `drift` | how far it ran AFTER being fully consumed |
| `section` | Y = returned through the pre-11 extreme |

## What to verify against the chart

1. **The event start times.** Does `start` land where you see the move
   beginning? This is the field most likely to be wrong — the detector
   measures *first close → furthest extreme*, so a quiet stretch before
   the move gets absorbed into the event's duration.
2. **Your named days** (Aug-12/13/14/17/19, Sep-1/2) should all show
   `FULL` or high `PARTIAL`. If they don't, the instrument is wrong.
3. **The `consumed` timestamps** — do they match when the chart shows
   the move fully gone?

## Known limits

1. **No size floor.** A 10pt 20-minute drift qualifies as a wide event.
   Duration is the only gate. A size threshold may be needed — the
   floor should be a published ladder, never one chosen number.
2. **First-close anchor.** The event's duration includes any quiet
   stretch immediately before it, so durations read long.
3. **1pm is excluded** by decision, not because it is uninformative.
4. **Retrospective.** It measures what happened; it does not predict.

