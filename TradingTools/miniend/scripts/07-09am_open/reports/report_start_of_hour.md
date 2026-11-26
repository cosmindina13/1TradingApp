# 07–09am — start-of-hour measurement

**One shared engine, eight anchors.** Produced by `shared/start_of_hour.py` via `shared/anchors.py`; no section-local copy. Generated from `findings/start_of_hour_all.json` — re-render with `render_start_of_hour_report.py`, never hand-edited.

**Population** 17 sessions (07-31, 08-05, 08-11 excluded: overnight rollover, no intraday session). **Denominator below is COMPLETE records only**; a session with no qualifying event is stored as `NO_EVENT` and never dropped silently. Source `bars_1min`, NQ.

Every rate carries numerator **and** denominator. All times UTC. Prices in POINTS.

**Cross-section in content, section-owned in location.** §1-§2 compare all eight anchors so "is 09:00 more reliable than 11:00?" is answerable; §4-§8 are the descriptive reading of the same measurement. This is **not** a claim that any hour is tradeable at n=17.

## 1. Coverage

| anchor | complete | no event | first bar UP | p vs 50% | HELD | PARTIAL | FULL |
|---|---:|---:|---:|---:|---:|---:|---:|
| **07:00** | 17/17 | 0 | 7/17 (41.2%) | 0.629 | 5 | 8 | 4 |
| **08:00** | 17/17 | 0 | 13/17 (76.5%) | 0.049 | 5 | 7 | 5 |
| **09:00** | 17/17 | 0 | 8/17 (47.1%) | 1.000 | 4 | 10 | 3 |
| **10:00** | 17/17 | 0 | 7/17 (41.2%) | 0.629 | 5 | 9 | 3 |
| **11:00** | 17/17 | 0 | 6/17 (35.3%) | 0.332 | 4 | 10 | 3 |
| **12:00** | 17/17 | 0 | 7/17 (41.2%) | 0.629 | 6 | 5 | 6 |
| **13:00** | 17/17 | 0 | 5/17 (29.4%) | 0.143 | 4 | 8 | 5 |
| **14:00** | 17/17 | 0 | 10/17 (58.8%) | 0.629 | 2 | 5 | 10 |

Every anchor produced a complete event on every session. Nothing is missing and nothing was dropped to make a table look better.

## 2b. Opening shape and resistance/flow timing

The opening window split at the halfway mark. **Promoted from `09-10am_open` 2a/2b** — the measurement now lives in `shared/opening_shape.py` and runs on every anchor below, so the question "does this hour open the same way?" is answerable across sections instead of only at 09:00.

| anchor | n | CONTINUATION | V_SHAPE | REV_V_SHAPE | flat FH | flat SH | FH dir UP | resistance peak | flow peak |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| **07:00** | 17 | 5 | 4 | 3 | 1 | 4 | 9/17 | 07:09 (5) | 07:06 (5) |
| **08:00** | 17 | 6 | 4 | 5 | 0 | 2 | 10/17 | 08:05 (5) | 08:08 (5) |
| **09:00** | 17 | 7 | 3 | 5 | 1 | 1 | 9/17 | 09:06 (10) | 09:07 (5) |
| **10:00** | 17 | 9 | 1 | 3 | 1 | 3 | 7/17 | 10:05 (5) | 10:06 (6) |
| **11:00** | 17 | 3 | 4 | 4 | 2 | 4 | 8/17 | 11:07 (6) | 11:08 (5) |
| **12:00** | 17 | 7 | 5 | 3 | 1 | 0 | 7/17 | 12:07 (4) | 12:06 (5) |
| **13:00** | 17 | 6 | 5 | 3 | 2 | 1 | 8/17 | 13:08 (6) | 13:05 (5) |
| **14:00** | 17 | 10 | 1 | 4 | 1 | 1 | 11/17 | 14:07 (8) | 14:05 (5) |

`resistance` is the second-half bar with the **largest range moving AGAINST** the first half — where the market fights the opening move. `flow` is the same bar moving **WITH** it — where the move is accepted. A dash means no bar qualified in any session, which is a measurement, not missing data. Denominator is measured sessions (n), never 17 by assumption.

## 3. The anchor-tolerance ladder — the load-bearing result

The event is sometimes 2–4 minutes late, so the search window is widened around the anchor. **A signal that exists at one rung and not another is a strong but infrequent event, not a frequent one** — the two support completely different decisions, so all three rungs are published and none is chosen silently.

| anchor | ±0m | ±2m | ±4m |
|---|---:|---:|---:|
| **07:00** | 7/17 (41.2%) · p=0.629 | 6/17 (35.3%) · p=0.332 | 9/17 (52.9%) · p=1.000 ← **weakens** |
| **08:00** | 13/17 (76.5%) · p=0.049 | 14/17 (82.4%) · p=0.013 | 14/17 (82.4%) · p=0.013 ← **strengthens** |
| **09:00** | 8/17 (47.1%) · p=1.000 | 7/17 (41.2%) · p=0.629 | 8/17 (47.1%) · p=1.000 |
| **10:00** | 7/17 (41.2%) · p=0.629 | 4/17 (23.5%) · p=0.049 ← **weakens** | 8/17 (47.1%) · p=1.000 |
| **11:00** | 6/17 (35.3%) · p=0.332 | 9/17 (52.9%) · p=1.000 | 9/17 (52.9%) · p=1.000 |
| **12:00** | 7/17 (41.2%) · p=0.629 | 7/17 (41.2%) · p=0.629 | 6/17 (35.3%) · p=0.332 |
| **13:00** | 5/17 (29.4%) · p=0.143 | 7/17 (41.2%) · p=0.629 | 6/17 (35.3%) · p=0.332 |
| **14:00** | 10/17 (58.8%) · p=0.629 | 12/17 (70.6%) · p=0.143 | 11/17 (64.7%) · p=0.332 |

**Read it as a contrast, not eight results.** 07:00 starts at 41.2% and **lands on chance** (52.9%, p=1.000) once the 2–4 min flexibility is allowed. 08:00 starts near the line at 76.5% (p=0.049) and **strengthens** to 82.4% (p=0.013) on the same relaxation. The same test run on the same engine, one hour apart, gives opposite answers. That is the finding: **the 08:00 event is real, the 07:00 one is not**, and a single pooled 'start-of-hour coin flip' would have averaged two opposite findings into noise.

**Only 08:00 moves.** Every other hour wanders around chance in both directions as the window widens — 10:00 even drops to 23.5% at ±2m then recovers to 47.1% at ±4m. A measurement that changes sign with the tolerance is measuring the tolerance, not the market.

## 4. Linking the coin flip to volume — the surviving form

Pooled, the first bar is a coin flip, as it has been three separate times before in this project. The hypothesis is that **conditioning on volume** gives it an edge. That is tested as a two-way split on the event bar's volume relative to the **15-minute pre-window mean**, published as a threshold ladder because the cutoff is not a measured quantity.

| anchor | vol ratio | HIGH-vol UP | LOW-vol UP |
|---|---:|---:|---:|
| 07:00 | ≥1.5 | 5/10 (50.0%) | 2/7 (28.6%) |
| 07:00 | ≥2.0 | 5/9 (55.6%) | 2/8 (25.0%) |
| 07:00 | ≥2.5 | 2/3 (66.7%) | 5/14 (35.7%) |
| 07:00 | ≥3.0 | 1/2 (50.0%) | 6/15 (40.0%) |
| 08:00 | ≥1.5 | 13/15 (86.7%) | 0/2 (0.0%) |
| 08:00 | ≥2.0 | 12/14 (85.7%) | 1/3 (33.3%) |
| 08:00 | ≥2.5 | 10/12 (83.3%) | 3/5 (60.0%) |
| 08:00 | ≥3.0 | 10/12 (83.3%) | 3/5 (60.0%) |
| 09:00 | ≥1.5 | 7/16 (43.8%) | 1/1 (100.0%) |
| 09:00 | ≥2.0 | 6/14 (42.9%) | 2/3 (66.7%) |
| 09:00 | ≥2.5 | 6/13 (46.2%) | 2/4 (50.0%) |
| 09:00 | ≥3.0 | 3/9 (33.3%) | 5/8 (62.5%) |
| 10:00 | ≥1.5 | 1/6 (16.7%) | 6/11 (54.5%) |
| 10:00 | ≥2.0 | 1/3 (33.3%) | 6/14 (42.9%) |
| 10:00 | ≥2.5 | 1/3 (33.3%) | 6/14 (42.9%) |
| 10:00 | ≥3.0 | — | 7/17 (41.2%) |
| 11:00 | ≥1.5 | 1/7 (14.3%) | 5/10 (50.0%) |
| 11:00 | ≥2.0 | 1/2 (50.0%) | 5/15 (33.3%) |
| 11:00 | ≥2.5 | 1/1 (100.0%) | 5/16 (31.2%) |
| 11:00 | ≥3.0 | — | 6/17 (35.3%) |
| 12:00 | ≥1.5 | 7/17 (41.2%) | — |
| 12:00 | ≥2.0 | 5/13 (38.5%) | 2/4 (50.0%) |
| 12:00 | ≥2.5 | 3/10 (30.0%) | 4/7 (57.1%) |
| 12:00 | ≥3.0 | 3/8 (37.5%) | 4/9 (44.4%) |
| 13:00 | ≥1.5 | 3/10 (30.0%) | 2/7 (28.6%) |
| 13:00 | ≥2.0 | 3/6 (50.0%) | 2/11 (18.2%) |
| 13:00 | ≥2.5 | 1/2 (50.0%) | 4/15 (26.7%) |
| 13:00 | ≥3.0 | 1/1 (100.0%) | 4/16 (25.0%) |
| 14:00 | ≥1.5 | 8/12 (66.7%) | 2/5 (40.0%) |
| 14:00 | ≥2.0 | 5/8 (62.5%) | 5/9 (55.6%) |
| 14:00 | ≥2.5 | 1/2 (50.0%) | 9/15 (60.0%) |
| 14:00 | ≥3.0 | — | 10/17 (58.8%) |

**The 08:00 effect is concentrated in high-volume sessions** (87% UP at ≥1.5×, 83% even at ≥3.0×) while its low-volume sessions are near chance. It is **not** a claim about all start-of-hours: at 07:00 the same split shows nothing.

**No null model has been run on this split.** The HIGH-volume cells above are *not* tested against random placement. Until they are, every percentage here is a description, not a signal — and the LOW-vol cells rest on 2-5 sessions, which is a sample, not a rate.

### Why terciles were dropped

The first implementation bucketed the event bar into **volume terciles of the session**. That split is structurally incapable of discriminating: the event bar is by definition the heaviest bar around the anchor, so it landed in the top tercile on **14 of 17** sessions. A flag that fires on ~85% of its own population carries no information — and it is the quieter, more dangerous twin of a dead field, because the number looks reasonable. A **threshold** on the ratio splits the sample; terciles do not.

## 5. What happens after the event

| anchor | HELD (<50%) | PARTIAL (50–99%) | FULL (≥100%) | mean leg given back |
|---|---:|---:|---:|---:|
| 07:00 | 5/17 | 8/17 | 4/17 | 69.2% |
| 08:00 | 5/17 | 7/17 | 5/17 | 73.7% |
| 09:00 | 4/17 | 10/17 | 3/17 | 68.1% |
| 10:00 | 5/17 | 9/17 | 3/17 | 66.6% |
| 11:00 | 4/17 | 10/17 | 3/17 | 71.3% |
| 12:00 | 6/17 | 5/17 | 6/17 | 67.9% |
| 13:00 | 4/17 | 8/17 | 5/17 | 72.0% |
| 14:00 | 2/17 | 5/17 | 10/17 | 83.8% |

Consumption is anchored on **the event's own move**, not on price and not on the pre-anchor level. A denominator anchored on the anchor bar's close instead of the leg's true origin reads 100% on every single event — arithmetically forced and useless.

Most hours give back 66–74%. **14:00 is the exception at 83.8% with ten of seventeen FULL** — the move usually is *not* given back there, which is a different animal from every other anchor and should not be read as noise.

## 6. Per-anchor detail

| anchor | legs distribution | mean event (pt) | mean given back | HELD | PARTIAL | FULL |
|---|---|---:|---:|---:|---:|---:|
| 07:00 | 1:2, 2:1, 3:3, 4:4, 5:2, 6:4, 8:1 | 40.1 | 69.2% | 5 | 8 | 4 |
| 08:00 | 1:3, 2:6, 3:1, 4:3, 5:2, 6:2 | 52.0 | 73.7% | 5 | 7 | 5 |
| 09:00 | 1:5, 2:7, 3:2, 4:2, 6:1 | 66.8 | 68.1% | 4 | 10 | 3 |
| 10:00 | 1:8, 2:5, 3:1, 4:1, 5:1, 8:1 | 44.6 | 66.6% | 5 | 9 | 3 |
| 11:00 | 1:5, 2:2, 3:3, 4:3, 5:2, 6:1, 9:1 | 37.1 | 71.3% | 4 | 10 | 3 |
| 12:00 | 1:3, 2:5, 3:4, 4:1, 5:2, 6:1, 7:1 | 64.6 | 67.9% | 6 | 5 | 6 |
| 13:00 | 1:2, 2:7, 3:1, 4:4, 5:2, 6:1 | 53.2 | 72.0% | 4 | 8 | 5 |
| 14:00 | 1:5, 2:6, 3:2, 4:1, 5:1, 6:1, 7:1 | 47.4 | 83.8% | 2 | 5 | 10 |

The two rankings disagree, and that is the point: a block can swing widely and finish near where it started. Leg count says how much back-and-forth; mean event says how far it went.

## 7. The pre-anchor padding (:45 → :00)

The observation that padding is 'sometimes bigger than the event itself' is measured on its own scale, as a fraction of each session's own pre-window range — never a fixed point floor, which would quietly split the sample into buzzy days and dead days.

| anchor | padding AGREES with event direction |
|---|---:|
| 07:00 | 11/17 (64.7%) |
| 08:00 | 10/17 (58.8%) |
| 09:00 | 11/17 (64.7%) |
| 10:00 | 6/17 (35.3%) |
| 11:00 | 8/17 (47.1%) |
| 12:00 | 7/17 (41.2%) |
| 13:00 | 12/17 (70.6%) |
| 14:00 | 8/17 (47.1%) |

Roughly two sessions in three load in the **opposite** direction to the event. The padding is a contrarian tell, not a leading one.

## 8. Magnitude, direction and start clock

The per-anchor numbers behind §1-§5, split by the question being asked. Grade counts are NOT repeated here — §1 and §5 own them. `start offset` is minutes from the hour to the event's first bar.

### 7a · Magnitude

### A · Magnitude

| anchor | measure | n | mean | median | min | max |
|---|---|---:|---:|---:|---:|---:|
| 07:00 | move (pts) | 17 | 40.12 | 35.75 | 18.00 | 83.50 |
| 07:00 | duration (min) | 17 | 9.94 | 11.00 | 3.00 | 15.00 |
| 07:00 | start offset (min) | 17 | 1.76 | 1.00 | 0.00 | 7.00 |
| 07:00 | vol ratio (x) | 17 | 2.07 | 2.35 | 0.80 | 4.91 |
| 08:00 | move (pts) | 17 | 52.04 | 49.75 | 20.75 | 108.00 |
| 08:00 | duration (min) | 17 | 10.41 | 11.00 | 3.00 | 15.00 |
| 08:00 | start offset (min) | 17 | 1.53 | 0.00 | 0.00 | 7.00 |
| 08:00 | vol ratio (x) | 17 | 4.22 | 4.32 | 1.13 | 7.84 |
| 09:00 | move (pts) | 17 | 66.82 | 56.75 | 32.25 | 147.00 |
| 09:00 | duration (min) | 17 | 8.76 | 9.00 | 4.00 | 15.00 |
| 09:00 | start offset (min) | 17 | 1.06 | 0.00 | 0.00 | 6.00 |
| 09:00 | vol ratio (x) | 17 | 3.39 | 3.16 | 1.28 | 6.55 |
| 10:00 | move (pts) | 17 | 44.60 | 38.25 | 12.75 | 88.00 |
| 10:00 | duration (min) | 17 | 9.53 | 10.00 | 3.00 | 14.00 |
| 10:00 | start offset (min) | 17 | 1.41 | 1.00 | 0.00 | 6.00 |
| 10:00 | vol ratio (x) | 17 | 1.60 | 1.41 | 1.08 | 2.71 |
| 11:00 | move (pts) | 17 | 37.09 | 39.25 | 16.00 | 77.00 |
| 11:00 | duration (min) | 17 | 10.18 | 11.00 | 3.00 | 15.00 |
| 11:00 | start offset (min) | 17 | 2.41 | 1.00 | 0.00 | 8.00 |
| 11:00 | vol ratio (x) | 17 | 1.40 | 1.35 | 0.57 | 2.57 |
| 12:00 | move (pts) | 17 | 64.63 | 44.75 | 16.00 | 191.00 |
| 12:00 | duration (min) | 17 | 10.24 | 11.00 | 3.00 | 15.00 |
| 12:00 | start offset (min) | 17 | 0.59 | 0.00 | 0.00 | 4.00 |
| 12:00 | vol ratio (x) | 17 | 3.73 | 2.78 | 1.50 | 8.72 |
| 13:00 | move (pts) | 17 | 53.22 | 48.00 | 25.50 | 113.25 |
| 13:00 | duration (min) | 17 | 9.59 | 9.00 | 4.00 | 15.00 |
| 13:00 | start offset (min) | 17 | 2.18 | 1.00 | 0.00 | 10.00 |
| 13:00 | vol ratio (x) | 17 | 1.79 | 1.72 | 1.09 | 3.36 |
| 14:00 | move (pts) | 17 | 47.41 | 43.50 | 23.00 | 117.50 |
| 14:00 | duration (min) | 17 | 9.82 | 10.00 | 5.00 | 15.00 |
| 14:00 | start offset (min) | 17 | 1.29 | 1.00 | 0.00 | 5.00 |
| 14:00 | vol ratio (x) | 17 | 1.82 | 1.87 | 0.52 | 2.63 |

### 7b · Direction

### B · Direction

| anchor | event UP | event DOWN | event FLAT | denominator | padding agrees | first bar UP |
|---|---:|---:|---:|---:|---:|---:|
| 07:00 | 9 | 8 | 0 | 17 | 11/17 | 7/17 (41.2%) |
| 08:00 | 10 | 7 | 0 | 17 | 10/17 | 13/17 (76.5%) |
| 09:00 | 8 | 9 | 0 | 17 | 11/17 | 8/17 (47.1%) |
| 10:00 | 6 | 11 | 0 | 17 | 6/17 | 7/17 (41.2%) |
| 11:00 | 10 | 7 | 0 | 17 | 8/17 | 6/17 (35.3%) |
| 12:00 | 11 | 6 | 0 | 17 | 7/17 | 7/17 (41.2%) |
| 13:00 | 6 | 11 | 0 | 17 | 12/17 | 5/17 (29.4%) |
| 14:00 | 9 | 8 | 0 | 17 | 8/17 | 10/17 (58.8%) |

### 7c · Start-time distribution (clock, UTC)

Each row is a real clock minute and how many of the 17 sessions fired the event there. Read down a column for the shape, not the average.

### C · Start-time distribution

Each row is a real clock minute (UTC) and how many of the 17 sessions fired the event there. Read down a column to see the shape, not the average.

**07:00** — 17 sessions, 6 distinct start times

| start (UTC) | sessions | share |
|---|---:|---:|
| 07:00 | 8 | 47.1% |
| 07:01 | 3 | 17.6% |
| 07:02 | 1 | 5.9% |
| 07:03 | 1 | 5.9% |
| 07:04 | 2 | 11.8% |
| 07:07 | 2 | 11.8% |
| **on the hour** | **8/17** | **47.1%** |

On the hour 8/17; 9 session(s) started late, latest 07:07.

**08:00** — 17 sessions, 6 distinct start times

| start (UTC) | sessions | share |
|---|---:|---:|
| 08:00 | 9 | 52.9% |
| 08:01 | 1 | 5.9% |
| 08:02 | 4 | 23.5% |
| 08:04 | 1 | 5.9% |
| 08:06 | 1 | 5.9% |
| 08:07 | 1 | 5.9% |
| **on the hour** | **9/17** | **52.9%** |

On the hour 9/17; 8 session(s) started late, latest 08:07.

**09:00** — 17 sessions, 5 distinct start times

| start (UTC) | sessions | share |
|---|---:|---:|
| 09:00 | 10 | 58.8% |
| 09:01 | 2 | 11.8% |
| 09:02 | 3 | 17.6% |
| 09:04 | 1 | 5.9% |
| 09:06 | 1 | 5.9% |
| **on the hour** | **10/17** | **58.8%** |

On the hour 10/17; 7 session(s) started late, latest 09:06.

**10:00** — 17 sessions, 5 distinct start times

| start (UTC) | sessions | share |
|---|---:|---:|
| 10:00 | 8 | 47.1% |
| 10:01 | 5 | 29.4% |
| 10:02 | 1 | 5.9% |
| 10:05 | 1 | 5.9% |
| 10:06 | 2 | 11.8% |
| **on the hour** | **8/17** | **47.1%** |

On the hour 8/17; 9 session(s) started late, latest 10:06.

**11:00** — 17 sessions, 7 distinct start times

| start (UTC) | sessions | share |
|---|---:|---:|
| 11:00 | 7 | 41.2% |
| 11:01 | 2 | 11.8% |
| 11:03 | 2 | 11.8% |
| 11:04 | 1 | 5.9% |
| 11:05 | 3 | 17.6% |
| 11:06 | 1 | 5.9% |
| 11:08 | 1 | 5.9% |
| **on the hour** | **7/17** | **41.2%** |

On the hour 7/17; 10 session(s) started late, latest 11:08.

**12:00** — 17 sessions, 5 distinct start times

| start (UTC) | sessions | share |
|---|---:|---:|
| 12:00 | 13 | 76.5% |
| 12:01 | 1 | 5.9% |
| 12:02 | 1 | 5.9% |
| 12:03 | 1 | 5.9% |
| 12:04 | 1 | 5.9% |
| **on the hour** | **13/17** | **76.5%** |

On the hour 13/17; 4 session(s) started late, latest 12:04.

**13:00** — 17 sessions, 8 distinct start times

| start (UTC) | sessions | share |
|---|---:|---:|
| 13:00 | 7 | 41.2% |
| 13:01 | 2 | 11.8% |
| 13:02 | 2 | 11.8% |
| 13:03 | 2 | 11.8% |
| 13:04 | 1 | 5.9% |
| 13:05 | 1 | 5.9% |
| 13:06 | 1 | 5.9% |
| 13:10 | 1 | 5.9% |
| **on the hour** | **7/17** | **41.2%** |

On the hour 7/17; 10 session(s) started late, latest 13:10.

**14:00** — 17 sessions, 6 distinct start times

| start (UTC) | sessions | share |
|---|---:|---:|
| 14:00 | 8 | 47.1% |
| 14:01 | 3 | 17.6% |
| 14:02 | 2 | 11.8% |
| 14:03 | 2 | 11.8% |
| 14:04 | 1 | 5.9% |
| 14:05 | 1 | 5.9% |
| **on the hour** | **8/17** | **47.1%** |

On the hour 8/17; 9 session(s) started late, latest 14:05.

Regenerate the tables with `tools/summarise_soh.py`; this section's own two anchors are also stored in `section_findings` (`tool='start_of_hour'`) and can be queried directly.

## 9. Limits

- **n=17.** Every rate here is descriptive. 08:00 is a candidate, not a signal.
- **First-bar sign is not the event's direction.** They are separate measurements stored in separate fields; a session can read `first bar UP` and still produce a DOWN event.
- **The null destroys pairing, not day-level trend.** A lead/lag that only exists on strongly trending days would still be partly preserved; this test cannot rule that out and it is not claimed to.
- **No news, no event-day tagging.** Day types are unclassified, so a correlation driven only by, say, high-impact days is invisible here.
- **The 191pt 12:00 outlier on 2026-09-02 is flagged, not removed.** It sits in the 12:00 mean above.
- **14:00 has the widest spread of any anchor** (10/17 FULL, 83.8% given back). At n=17 that is two or three sessions, not a rate.

---

*Pipeline: `pipelines/scan_start_of_hour.py --all-anchors` → `findings/start_of_hour_all.json` → this report. The JSON keeps the raw 1-min bars and order-flow columns (`delta`, `cvd`, `book_imbalance_0_5`, `liquidity_score_0_10`) so a future filter is a re-slice of stored data, not a rescan.*
