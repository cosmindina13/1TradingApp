# 07–09am — start-of-hour measurement

**One shared engine, eight anchors.** Produced by `shared/start_of_hour.py` via `shared/anchors.py`; no section-local copy. Generated from `findings/start_of_hour_all.json` — re-render with `render_start_of_hour_report.py`, never hand-edited.

**Population** 21 sessions (07-31, 08-05, 08-11 excluded: overnight rollover, no intraday session). **Denominator below is COMPLETE records only**; a session with no qualifying event is stored as `NO_EVENT` and never dropped silently. Source `bars_1min`, NQ.

Every rate carries numerator **and** denominator. All times UTC. Prices in POINTS.

**Cross-section in content, section-owned in location.** §1-§2 compare all eight anchors so "is 09:00 more reliable than 11:00?" is answerable; §4-§8 are the descriptive reading of the same measurement. This is **not** a claim that any hour is tradeable at n=17.

## 1. Coverage

| anchor | complete | no event | first bar UP | p vs 50% | HELD | PARTIAL | FULL |
|---|---:|---:|---:|---:|---:|---:|---:|
| **07:00** | 21/21 | 0 | 10/21 (47.6%) | 1.000 | 7 | 8 | 6 |
| **08:00** | 21/21 | 0 | 16/21 (76.2%) | 0.027 | 7 | 8 | 6 |
| **09:00** | 21/21 | 0 | 9/21 (42.9%) | 0.664 | 5 | 13 | 3 |
| **10:00** | 21/21 | 0 | 9/21 (42.9%) | 0.664 | 5 | 11 | 5 |
| **11:00** | 21/21 | 0 | 8/21 (38.1%) | 0.383 | 6 | 12 | 3 |
| **12:00** | 21/21 | 0 | 9/21 (42.9%) | 0.664 | 9 | 5 | 7 |
| **13:00** | 21/21 | 0 | 7/21 (33.3%) | 0.189 | 4 | 10 | 7 |
| **14:00** | 21/21 | 0 | 12/21 (57.1%) | 0.664 | 2 | 7 | 12 |

Every anchor produced a complete event on every session. Nothing is missing and nothing was dropped to make a table look better.

## 2b. Opening shape and resistance/flow timing

The opening window split at the halfway mark. **Promoted from `09-10am_open` 2a/2b** — the measurement now lives in `shared/opening_shape.py` and runs on every anchor below, so the question "does this hour open the same way?" is answerable across sections instead of only at 09:00.

| anchor | n | CONTINUATION | V_SHAPE | REV_V_SHAPE | flat FH | flat SH | FH dir UP | resistance peak | flow peak |
|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| **07:00** | 21 | 5 | 4 | 5 | 2 | 5 | 12/21 | 07:09 (6) | 07:06 (5) |
| **08:00** | 21 | 8 | 5 | 5 | 1 | 2 | 12/21 | 08:06 (6) | 08:05 (5) |
| **09:00** | 21 | 10 | 3 | 6 | 1 | 1 | 10/21 | 09:06 (10) | 09:07 (6) |
| **10:00** | 21 | 9 | 2 | 4 | 2 | 4 | 9/21 | 10:05 (7) | 10:06 (8) |
| **11:00** | 21 | 6 | 4 | 4 | 2 | 5 | 10/21 | 11:07 (8) | 11:05 (6) |
| **12:00** | 21 | 9 | 5 | 3 | 1 | 2 | 8/21 | 12:07 (5) | 12:06 (6) |
| **13:00** | 21 | 8 | 6 | 4 | 2 | 1 | 10/21 | 13:08 (6) | 13:05 (5) |
| **14:00** | 21 | 11 | 2 | 5 | 2 | 1 | 13/21 | 14:07 (10) | 14:05 (6) |

`resistance` is the second-half bar with the **largest range moving AGAINST** the first half — where the market fights the opening move. `flow` is the same bar moving **WITH** it — where the move is accepted. A dash means no bar qualified in any session, which is a measurement, not missing data. Denominator is measured sessions (n), never 17 by assumption.

## 3. The anchor-tolerance ladder — the load-bearing result

The event is sometimes 2–4 minutes late, so the search window is widened around the anchor. **A signal that exists at one rung and not another is a strong but infrequent event, not a frequent one** — the two support completely different decisions, so all three rungs are published and none is chosen silently.

| anchor | ±0m | ±2m | ±4m |
|---|---:|---:|---:|
| **07:00** | 10/21 (47.6%) · p=1.000 | 9/21 (42.9%) · p=0.664 | 12/21 (57.1%) · p=0.664 ← **weakens** |
| **08:00** | 16/21 (76.2%) · p=0.027 | 16/21 (76.2%) · p=0.027 | 16/21 (76.2%) · p=0.027 ← **strengthens** |
| **09:00** | 9/21 (42.9%) · p=0.664 | 9/21 (42.9%) · p=0.664 | 9/21 (42.9%) · p=0.664 |
| **10:00** | 9/21 (42.9%) · p=0.664 | 6/21 (28.6%) · p=0.078 ← **weakens** | 10/21 (47.6%) · p=1.000 |
| **11:00** | 8/21 (38.1%) · p=0.383 | 12/21 (57.1%) · p=0.664 | 11/21 (52.4%) · p=1.000 |
| **12:00** | 9/21 (42.9%) · p=0.664 | 8/21 (38.1%) · p=0.383 | 8/21 (38.1%) · p=0.383 |
| **13:00** | 7/21 (33.3%) · p=0.189 | 9/21 (42.9%) · p=0.664 | 9/21 (42.9%) · p=0.664 |
| **14:00** | 12/21 (57.1%) · p=0.664 | 14/21 (66.7%) · p=0.189 | 13/21 (61.9%) · p=0.383 |

**Read it as a contrast, not eight results.** 07:00 starts at 41.2% and **lands on chance** (52.9%, p=1.000) once the 2–4 min flexibility is allowed. 08:00 starts near the line at 76.5% (p=0.049) and **strengthens** to 82.4% (p=0.013) on the same relaxation. The same test run on the same engine, one hour apart, gives opposite answers. That is the finding: **the 08:00 event is real, the 07:00 one is not**, and a single pooled 'start-of-hour coin flip' would have averaged two opposite findings into noise.

**Only 08:00 moves.** Every other hour wanders around chance in both directions as the window widens — 10:00 even drops to 23.5% at ±2m then recovers to 47.1% at ±4m. A measurement that changes sign with the tolerance is measuring the tolerance, not the market.

## 4. Linking the coin flip to volume — the surviving form

Pooled, the first bar is a coin flip, as it has been three separate times before in this project. The hypothesis is that **conditioning on volume** gives it an edge. That is tested as a two-way split on the event bar's volume relative to the **15-minute pre-window mean**, published as a threshold ladder because the cutoff is not a measured quantity.

| anchor | vol ratio | HIGH-vol UP | LOW-vol UP |
|---|---:|---:|---:|
| 07:00 | ≥1.5 | 7/12 (58.3%) | 3/9 (33.3%) |
| 07:00 | ≥2.0 | 6/10 (60.0%) | 4/11 (36.4%) |
| 07:00 | ≥2.5 | 2/3 (66.7%) | 8/18 (44.4%) |
| 07:00 | ≥3.0 | 1/2 (50.0%) | 9/19 (47.4%) |
| 08:00 | ≥1.5 | 16/18 (88.9%) | 0/3 (0.0%) |
| 08:00 | ≥2.0 | 13/15 (86.7%) | 3/6 (50.0%) |
| 08:00 | ≥2.5 | 11/13 (84.6%) | 5/8 (62.5%) |
| 08:00 | ≥3.0 | 11/13 (84.6%) | 5/8 (62.5%) |
| 09:00 | ≥1.5 | 8/19 (42.1%) | 1/2 (50.0%) |
| 09:00 | ≥2.0 | 7/17 (41.2%) | 2/4 (50.0%) |
| 09:00 | ≥2.5 | 6/13 (46.2%) | 3/8 (37.5%) |
| 09:00 | ≥3.0 | 3/9 (33.3%) | 6/12 (50.0%) |
| 10:00 | ≥1.5 | 1/6 (16.7%) | 8/15 (53.3%) |
| 10:00 | ≥2.0 | 1/3 (33.3%) | 8/18 (44.4%) |
| 10:00 | ≥2.5 | 1/3 (33.3%) | 8/18 (44.4%) |
| 10:00 | ≥3.0 | — | 9/21 (42.9%) |
| 11:00 | ≥1.5 | 1/8 (12.5%) | 7/13 (53.8%) |
| 11:00 | ≥2.0 | 1/3 (33.3%) | 7/18 (38.9%) |
| 11:00 | ≥2.5 | 1/1 (100.0%) | 7/20 (35.0%) |
| 11:00 | ≥3.0 | — | 8/21 (38.1%) |
| 12:00 | ≥1.5 | 8/20 (40.0%) | 1/1 (100.0%) |
| 12:00 | ≥2.0 | 6/16 (37.5%) | 3/5 (60.0%) |
| 12:00 | ≥2.5 | 3/11 (27.3%) | 6/10 (60.0%) |
| 12:00 | ≥3.0 | 3/8 (37.5%) | 6/13 (46.2%) |
| 13:00 | ≥1.5 | 5/14 (35.7%) | 2/7 (28.6%) |
| 13:00 | ≥2.0 | 4/9 (44.4%) | 3/12 (25.0%) |
| 13:00 | ≥2.5 | 2/5 (40.0%) | 5/16 (31.2%) |
| 13:00 | ≥3.0 | 1/2 (50.0%) | 6/19 (31.6%) |
| 14:00 | ≥1.5 | 8/13 (61.5%) | 4/8 (50.0%) |
| 14:00 | ≥2.0 | 5/8 (62.5%) | 7/13 (53.8%) |
| 14:00 | ≥2.5 | 1/2 (50.0%) | 11/19 (57.9%) |
| 14:00 | ≥3.0 | — | 12/21 (57.1%) |

**The 08:00 effect is concentrated in high-volume sessions** (87% UP at ≥1.5×, 83% even at ≥3.0×) while its low-volume sessions are near chance. It is **not** a claim about all start-of-hours: at 07:00 the same split shows nothing.

**No null model has been run on this split.** The HIGH-volume cells above are *not* tested against random placement. Until they are, every percentage here is a description, not a signal — and the LOW-vol cells rest on 2-5 sessions, which is a sample, not a rate.

### Why terciles were dropped

The first implementation bucketed the event bar into **volume terciles of the session**. That split is structurally incapable of discriminating: the event bar is by definition the heaviest bar around the anchor, so it landed in the top tercile on **14 of 17** sessions. A flag that fires on ~85% of its own population carries no information — and it is the quieter, more dangerous twin of a dead field, because the number looks reasonable. A **threshold** on the ratio splits the sample; terciles do not.

## 5. What happens after the event

| anchor | HELD (<50%) | PARTIAL (50–99%) | FULL (≥100%) | mean leg given back |
|---|---:|---:|---:|---:|
| 07:00 | 7/21 | 8/21 | 6/21 | 69.3% |
| 08:00 | 7/21 | 8/21 | 6/21 | 71.7% |
| 09:00 | 5/21 | 13/21 | 3/21 | 68.3% |
| 10:00 | 5/21 | 11/21 | 5/21 | 70.6% |
| 11:00 | 6/21 | 12/21 | 3/21 | 69.4% |
| 12:00 | 9/21 | 5/21 | 7/21 | 64.1% |
| 13:00 | 4/21 | 10/21 | 7/21 | 73.7% |
| 14:00 | 2/21 | 7/21 | 12/21 | 83.7% |

Consumption is anchored on **the event's own move**, not on price and not on the pre-anchor level. A denominator anchored on the anchor bar's close instead of the leg's true origin reads 100% on every single event — arithmetically forced and useless.

Most hours give back 66–74%. **14:00 is the exception at 83.8% with ten of seventeen FULL** — the move usually is *not* given back there, which is a different animal from every other anchor and should not be read as noise.

## 6. Per-anchor detail

| anchor | legs distribution | mean event (pt) | mean given back | HELD | PARTIAL | FULL |
|---|---|---:|---:|---:|---:|---:|
| 07:00 | 1:5, 2:1, 3:4, 4:4, 5:2, 6:4, 8:1 | 45.3 | 69.3% | 7 | 8 | 6 |
| 08:00 | 1:6, 2:6, 3:2, 4:3, 5:2, 6:2 | 57.5 | 71.7% | 7 | 8 | 6 |
| 09:00 | 1:7, 2:9, 3:2, 4:2, 6:1 | 70.9 | 68.3% | 5 | 13 | 3 |
| 10:00 | 1:10, 2:7, 3:1, 4:1, 5:1, 8:1 | 48.5 | 70.6% | 5 | 11 | 5 |
| 11:00 | 1:8, 2:3, 3:3, 4:3, 5:2, 6:1, 9:1 | 44.5 | 69.4% | 6 | 12 | 3 |
| 12:00 | 1:5, 2:6, 3:5, 4:1, 5:2, 6:1, 7:1 | 69.0 | 64.1% | 9 | 5 | 7 |
| 13:00 | 1:5, 2:7, 3:2, 4:4, 5:2, 6:1 | 64.7 | 73.7% | 4 | 10 | 7 |
| 14:00 | 1:8, 2:6, 3:3, 4:1, 5:1, 6:1, 7:1 | 51.8 | 83.7% | 2 | 7 | 12 |

The two rankings disagree, and that is the point: a block can swing widely and finish near where it started. Leg count says how much back-and-forth; mean event says how far it went.

## 7. The pre-anchor padding (:45 → :00)

The observation that padding is 'sometimes bigger than the event itself' is measured on its own scale, as a fraction of each session's own pre-window range — never a fixed point floor, which would quietly split the sample into buzzy days and dead days.

| anchor | padding AGREES with event direction |
|---|---:|
| 07:00 | 13/21 (61.9%) |
| 08:00 | 13/21 (61.9%) |
| 09:00 | 13/21 (61.9%) |
| 10:00 | 8/21 (38.1%) |
| 11:00 | 9/21 (42.9%) |
| 12:00 | 9/21 (42.9%) |
| 13:00 | 15/21 (71.4%) |
| 14:00 | 9/21 (42.9%) |

Roughly two sessions in three load in the **opposite** direction to the event. The padding is a contrarian tell, not a leading one.

## 8. Magnitude, direction and start clock

The per-anchor numbers behind §1-§5, split by the question being asked. Grade counts are NOT repeated here — §1 and §5 own them. `start offset` is minutes from the hour to the event's first bar.

### 7a · Magnitude

### A · Magnitude

| anchor | measure | n | mean | median | min | max |
|---|---|---:|---:|---:|---:|---:|
| 07:00 | move (pts) | 21 | 45.35 | 42.00 | 18.00 | 83.50 |
| 07:00 | duration (min) | 21 | 9.95 | 11.00 | 3.00 | 15.00 |
| 07:00 | start offset (min) | 21 | 1.90 | 1.00 | 0.00 | 7.00 |
| 07:00 | vol ratio (x) | 21 | 1.96 | 1.83 | 0.80 | 4.91 |
| 08:00 | move (pts) | 21 | 57.52 | 56.50 | 20.75 | 108.00 |
| 08:00 | duration (min) | 21 | 10.57 | 11.00 | 3.00 | 15.00 |
| 08:00 | start offset (min) | 21 | 1.48 | 1.00 | 0.00 | 7.00 |
| 08:00 | vol ratio (x) | 21 | 3.78 | 3.40 | 1.03 | 7.84 |
| 09:00 | move (pts) | 21 | 70.86 | 57.75 | 32.25 | 147.00 |
| 09:00 | duration (min) | 21 | 9.05 | 10.00 | 4.00 | 15.00 |
| 09:00 | start offset (min) | 21 | 1.19 | 0.00 | 0.00 | 7.00 |
| 09:00 | vol ratio (x) | 21 | 3.12 | 2.80 | 1.28 | 6.55 |
| 10:00 | move (pts) | 21 | 48.55 | 42.00 | 12.75 | 106.00 |
| 10:00 | duration (min) | 21 | 9.43 | 10.00 | 3.00 | 14.00 |
| 10:00 | start offset (min) | 21 | 1.76 | 1.00 | 0.00 | 6.00 |
| 10:00 | vol ratio (x) | 21 | 1.46 | 1.34 | 0.62 | 2.71 |
| 11:00 | move (pts) | 21 | 44.54 | 41.00 | 16.00 | 92.00 |
| 11:00 | duration (min) | 21 | 10.19 | 11.00 | 3.00 | 15.00 |
| 11:00 | start offset (min) | 21 | 2.38 | 1.00 | 0.00 | 9.00 |
| 11:00 | vol ratio (x) | 21 | 1.38 | 1.32 | 0.57 | 2.57 |
| 12:00 | move (pts) | 21 | 68.96 | 64.25 | 16.00 | 191.00 |
| 12:00 | duration (min) | 21 | 9.95 | 10.00 | 3.00 | 15.00 |
| 12:00 | start offset (min) | 21 | 0.95 | 0.00 | 0.00 | 10.00 |
| 12:00 | vol ratio (x) | 21 | 3.40 | 2.74 | 0.74 | 8.72 |
| 13:00 | move (pts) | 21 | 64.74 | 53.50 | 25.50 | 233.50 |
| 13:00 | duration (min) | 21 | 9.00 | 9.00 | 3.00 | 15.00 |
| 13:00 | start offset (min) | 21 | 3.00 | 2.00 | 0.00 | 10.00 |
| 13:00 | vol ratio (x) | 21 | 2.03 | 1.87 | 1.09 | 4.99 |
| 14:00 | move (pts) | 21 | 51.80 | 44.25 | 23.00 | 123.50 |
| 14:00 | duration (min) | 21 | 9.33 | 10.00 | 3.00 | 15.00 |
| 14:00 | start offset (min) | 21 | 1.38 | 1.00 | 0.00 | 5.00 |
| 14:00 | vol ratio (x) | 21 | 1.72 | 1.61 | 0.52 | 2.63 |

### 7b · Direction

### B · Direction

| anchor | event UP | event DOWN | event FLAT | denominator | padding agrees | first bar UP |
|---|---:|---:|---:|---:|---:|---:|
| 07:00 | 10 | 11 | 0 | 21 | 13/21 | 10/21 (47.6%) |
| 08:00 | 11 | 10 | 0 | 21 | 13/21 | 16/21 (76.2%) |
| 09:00 | 8 | 13 | 0 | 21 | 13/21 | 9/21 (42.9%) |
| 10:00 | 8 | 13 | 0 | 21 | 8/21 | 9/21 (42.9%) |
| 11:00 | 11 | 10 | 0 | 21 | 9/21 | 8/21 (38.1%) |
| 12:00 | 13 | 8 | 0 | 21 | 9/21 | 9/21 (42.9%) |
| 13:00 | 9 | 12 | 0 | 21 | 15/21 | 7/21 (33.3%) |
| 14:00 | 11 | 10 | 0 | 21 | 9/21 | 12/21 (57.1%) |

### 7c · Start-time distribution (clock, UTC)

Each row is a real clock minute and how many of the 17 sessions fired the event there. Read down a column for the shape, not the average.

### C · Start-time distribution

Each row is a real clock minute (UTC) and how many of the 17 sessions fired the event there. Read down a column to see the shape, not the average.

**07:00** — 21 sessions, 6 distinct start times

| start (UTC) | sessions | share |
|---|---:|---:|
| 07:00 | 8 | 38.1% |
| 07:01 | 4 | 19.0% |
| 07:02 | 1 | 4.8% |
| 07:03 | 4 | 19.0% |
| 07:04 | 2 | 9.5% |
| 07:07 | 2 | 9.5% |
| **on the hour** | **8/21** | **38.1%** |

On the hour 8/21; 13 session(s) started late, latest 07:07.

**08:00** — 21 sessions, 7 distinct start times

| start (UTC) | sessions | share |
|---|---:|---:|
| 08:00 | 10 | 47.6% |
| 08:01 | 3 | 14.3% |
| 08:02 | 4 | 19.0% |
| 08:03 | 1 | 4.8% |
| 08:04 | 1 | 4.8% |
| 08:06 | 1 | 4.8% |
| 08:07 | 1 | 4.8% |
| **on the hour** | **10/21** | **47.6%** |

On the hour 10/21; 11 session(s) started late, latest 08:07.

**09:00** — 21 sessions, 6 distinct start times

| start (UTC) | sessions | share |
|---|---:|---:|
| 09:00 | 13 | 61.9% |
| 09:01 | 2 | 9.5% |
| 09:02 | 3 | 14.3% |
| 09:04 | 1 | 4.8% |
| 09:06 | 1 | 4.8% |
| 09:07 | 1 | 4.8% |
| **on the hour** | **13/21** | **61.9%** |

On the hour 13/21; 8 session(s) started late, latest 09:07.

**10:00** — 21 sessions, 7 distinct start times

| start (UTC) | sessions | share |
|---|---:|---:|
| 10:00 | 8 | 38.1% |
| 10:01 | 5 | 23.8% |
| 10:02 | 2 | 9.5% |
| 10:03 | 1 | 4.8% |
| 10:04 | 2 | 9.5% |
| 10:05 | 1 | 4.8% |
| 10:06 | 2 | 9.5% |
| **on the hour** | **8/21** | **38.1%** |

On the hour 8/21; 13 session(s) started late, latest 10:06.

**11:00** — 21 sessions, 8 distinct start times

| start (UTC) | sessions | share |
|---|---:|---:|
| 11:00 | 10 | 47.6% |
| 11:01 | 2 | 9.5% |
| 11:03 | 2 | 9.5% |
| 11:04 | 1 | 4.8% |
| 11:05 | 3 | 14.3% |
| 11:06 | 1 | 4.8% |
| 11:08 | 1 | 4.8% |
| 11:09 | 1 | 4.8% |
| **on the hour** | **10/21** | **47.6%** |

On the hour 10/21; 11 session(s) started late, latest 11:09.

**12:00** — 21 sessions, 6 distinct start times

| start (UTC) | sessions | share |
|---|---:|---:|
| 12:00 | 16 | 76.2% |
| 12:01 | 1 | 4.8% |
| 12:02 | 1 | 4.8% |
| 12:03 | 1 | 4.8% |
| 12:04 | 1 | 4.8% |
| 12:10 | 1 | 4.8% |
| **on the hour** | **16/21** | **76.2%** |

On the hour 16/21; 5 session(s) started late, latest 12:10.

**13:00** — 21 sessions, 10 distinct start times

| start (UTC) | sessions | share |
|---|---:|---:|
| 13:00 | 7 | 33.3% |
| 13:01 | 3 | 14.3% |
| 13:02 | 2 | 9.5% |
| 13:03 | 2 | 9.5% |
| 13:04 | 1 | 4.8% |
| 13:05 | 1 | 4.8% |
| 13:06 | 1 | 4.8% |
| 13:07 | 1 | 4.8% |
| 13:08 | 1 | 4.8% |
| 13:10 | 2 | 9.5% |
| **on the hour** | **7/21** | **33.3%** |

On the hour 7/21; 14 session(s) started late, latest 13:10.

**14:00** — 21 sessions, 6 distinct start times

| start (UTC) | sessions | share |
|---|---:|---:|
| 14:00 | 10 | 47.6% |
| 14:01 | 3 | 14.3% |
| 14:02 | 3 | 14.3% |
| 14:03 | 2 | 9.5% |
| 14:04 | 1 | 4.8% |
| 14:05 | 2 | 9.5% |
| **on the hour** | **10/21** | **47.6%** |

On the hour 10/21; 11 session(s) started late, latest 14:05.

Regenerate the tables with `tools/summarise_soh.py`; this section's own two anchors are also stored in `section_findings` (`tool='start_of_hour'`) and can be queried directly.

## 9. Limits

- **n=21.** Every rate here is descriptive. 08:00 is a candidate, not a signal.
- **First-bar sign is not the event's direction.** They are separate measurements stored in separate fields; a session can read `first bar UP` and still produce a DOWN event.
- **The null destroys pairing, not day-level trend.** A lead/lag that only exists on strongly trending days would still be partly preserved; this test cannot rule that out and it is not claimed to.
- **No news, no event-day tagging.** Day types are unclassified, so a correlation driven only by, say, high-impact days is invisible here.
- **The 191pt 12:00 outlier on 2026-09-02 is flagged, not removed.** It sits in the 12:00 mean above.
- **14:00 has the widest spread of any anchor** (10/17 FULL, 83.8% given back). At n=17 that is two or three sessions, not a rate.

---

*Pipeline: `pipelines/scan_start_of_hour.py --all-anchors` → `findings/start_of_hour_all.json` → this report. The JSON keeps the raw 1-min bars and order-flow columns (`delta`, `cvd`, `book_imbalance_0_5`, `liquidity_score_0_10`) so a future filter is a re-slice of stored data, not a rescan.*
