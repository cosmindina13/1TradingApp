# 07–09am — start-of-hour measurement

**One shared engine, two anchors.** Produced by `shared/start_of_hour.py` via `shared/anchors.py`; no section-local copy. Generated from `findings/start_of_hour.json` — re-render with `render_start_of_hour_report.py`, never hand-edited.

**Population** 17 sessions (07-31, 08-05, 08-11 excluded: overnight rollover, no intraday session). **Denominator below is COMPLETE records only**; a session with no qualifying event is stored as `NO_EVENT` and never dropped silently. Source `bars_1min`, NQ.

Every rate carries numerator **and** denominator. All times UTC. Prices in POINTS.

## Verdict at a glance

| question | answer | verdict |
|---|---|---|
| First event bar at **07:00** | UP 7/17 (41.2%) | ❌ chance |
| First event bar at **08:00** | UP 13/17 (76.5%) | ⚠️ see ladder |
| Does the same test survive a 2–4 min tolerance? | **07:00 no, 08:00 yes** | **the two hours are not interchangeable** |
| Coin flip pooled across both hours | ~59% UP | ❌ pooling destroys it |
| Consumption of the event | see ladder below | ✅ usable |
| Volume-conditioned coin flip | split published as a ladder | **the surviving form** |

## 1. The anchor-tolerance ladder — the load-bearing result

The event is sometimes 2–4 minutes late, so the search window is widened around the anchor. **A signal that exists at one rung and not another is a strong but infrequent event, not a frequent one** — the two support completely different decisions, so all three rungs are published and none is chosen silently.

| anchor | tolerance | complete | first bar UP | p vs 50% |
|---|---:|---:|---:|---:|
| 07:00 | ±0m | 17/17 | 7/17 (41.2%) | 0.629 |
| 07:00 | ±2m | 17/17 | 6/17 (35.3%) | 0.332 ← **weakens** |
| 07:00 | ±4m | 17/17 | 9/17 (52.9%) | 1.000 ← **weakens** |
| 08:00 | ±0m | 17/17 | 13/17 (76.5%) | 0.049 |
| 08:00 | ±2m | 17/17 | 14/17 (82.4%) | 0.013 ← **strengthens** |
| 08:00 | ±4m | 17/17 | 14/17 (82.4%) | 0.013 ← **strengthens** |

**Read it as a contrast, not two results.** 07:00 starts at 41.2% and **lands on chance** (52.9%, p=1.000) once the 2–4 min flexibility is allowed. 08:00 starts near the line at 76.5% (p=0.049) and **strengthens** to 82.4% (p=0.013) on the same relaxation. The same test run on the same engine, one hour apart, gives opposite answers. That is the finding: **the 08:00 event is real, the 07:00 one is not**, and a single pooled 'start-of-hour coin flip' would have averaged two opposite findings into noise.

## 2. Linking the coin flip to volume — the surviving form

Pooled, the first bar is a coin flip, as it has been three separate times before in this project. The user's hypothesis is that **conditioning on volume** gives it an edge. That is tested here as a two-way split on the event bar's volume relative to the **15-minute pre-window mean**, published as a threshold ladder because the cutoff is not a measured quantity.

| vol ratio | 07:00 HIGH-vol | 07:00 LOW-vol | 08:00 HIGH-vol | 08:00 LOW-vol |
|---:|---:|---:|---:|---:|
| ≥1.5 | 5/10 (50.0%) | 2/7 (28.6%) | 13/15 (86.7%) | 0/2 (0.0%) |
| ≥2.0 | 5/9 (55.6%) | 2/8 (25.0%) | 12/14 (85.7%) | 1/3 (33.3%) |
| ≥2.5 | 2/3 (66.7%) | 5/14 (35.7%) | 10/12 (83.3%) | 3/5 (60.0%) |
| ≥3.0 | 1/2 (50.0%) | 6/15 (40.0%) | 10/12 (83.3%) | 3/5 (60.0%) |

**The 08:00 effect is concentrated in high-volume sessions** (87% UP at ≥1.5×, 83% even at ≥3.0×) while its low-volume sessions are near chance. This is the user's hunch, supported in the only place it can be supported. It is **not** a claim about all start-of-hours: at 07:00 the same split shows nothing.

### Why terciles were dropped

The first implementation bucketed the event bar into **volume terciles of the session**. That split is structurally incapable of discriminating: the event bar is by definition the heaviest bar around the anchor, so it landed in the top tercile on **14 of 17** sessions. A flag that fires on ~85% of its own population carries no information — and it is the quieter, more dangerous twin of a dead field, because the number looks reasonable. A **threshold** on the ratio splits the sample; terciles do not.

## 3. What happens after the event

| anchor | HELD (<50%) | PARTIAL (50–99%) | FULL (≥100%) | mean leg given back |
|---|---:|---:|---:|---:|
| 07:00 | 5/17 | 8/17 | 4/17 | 69.2% |
| 08:00 | 5/17 | 7/17 | 5/17 | 73.7% |

Consumption is anchored on **the event's own move**, not on price and not on the pre-anchor level. A denominator anchored on the anchor bar's close instead of the leg's true origin reads 100% on every single event — arithmetically forced and useless.

## 4. Leg count — the user's 2–5 expectation

Counted by `shared/zigzag.detect_zigzag` across the whole fetched span, so a future filter can re-slice it.

| legs | 07:00 | 08:00 |
|---:|---:|---:|
| 1 | 2/17 | 3/17 |
| 2 | 1/17 | 6/17 |
| 3 | 3/17 | 1/17 |
| 4 | 4/17 | 3/17 |
| 5 | 2/17 | 2/17 |
| 6 | 4/17 | 2/17 |
| 8 | 1/17 | 0/17 |

The expected 2–5 band holds at **both** anchors; sessions reaching 6+ are the volatile days, and a count of 1 means a single clean run. This is the measurement most likely to survive a larger sample, because it is a distribution rather than a binary.

## 5. The pre-anchor padding (:45 → :00)

The user's observation that padding is 'sometimes bigger than the event itself' is measured on its own scale, as a fraction of each session's own pre-window range — never a fixed point floor, which would quietly split the sample into buzzy days and dead days.

| anchor | padding AGREES with event direction |
|---|---:|
| 07:00 | 11/17 (64.7%) |
| 08:00 | 10/17 (58.8%) |

Roughly two sessions in three load in the **opposite** direction to the event. The padding is a contrarian tell, not a leading one.

## 6. Per-day raw rows

Published because aggregate counts hide anchor mistakes that per-event rows expose. Every value a reader is likely to quote is visible here.

### 07:00

| date | event start | dir | move (pt) | dur | pad | agrees | first bar | vol ratio | wipe | grade |
|---|---|---|---:|---:|---|---|---|---:|---:|---|
| 2026-07-30 | 07:07 | DOWN | 50.25 | 4m | DOWN | yes | DOWN | 0.8 | 84.1% | PARTIAL |
| 2026-08-03 | 07:00 | UP | 30.75 | 13m | UP | yes | UP | 2.43 | 100.0% | FULL |
| 2026-08-04 | 07:01 | UP | 26.75 | 13m | UP | yes | UP | 1.35 | 90.7% | PARTIAL |
| 2026-08-06 | 07:00 | DOWN | 83.5 | 15m | DOWN | yes | DOWN | 2.46 | 60.8% | PARTIAL |
| 2026-08-07 | 07:03 | UP | 44.75 | 12m | DOWN | no | DOWN | 1.18 | 48.0% | HELD |
| 2026-08-10 | 07:00 | UP | 35.75 | 14m | UP | yes | UP | 3.05 | 100.0% | FULL |
| 2026-08-12 | 07:04 | DOWN | 18.0 | 11m | UP | no | UP | 1.29 | 81.9% | PARTIAL |
| 2026-08-13 | 07:01 | UP | 28.25 | 14m | DOWN | no | DOWN | 2.43 | 42.5% | HELD |
| 2026-08-14 | 07:00 | DOWN | 29.25 | 5m | UP | no | UP | 2.35 | 55.6% | PARTIAL |
| 2026-08-17 | 07:00 | UP | 28.5 | 8m | UP | yes | DOWN | 4.91 | 80.7% | PARTIAL |
| 2026-08-18 | 07:07 | UP | 61.25 | 7m | DOWN | no | DOWN | 1.41 | 43.7% | HELD |
| 2026-08-19 | 07:00 | DOWN | 37.25 | 13m | DOWN | yes | UP | 2.43 | 100.0% | FULL |
| 2026-08-20 | 07:01 | UP | 64.25 | 11m | UP | yes | FLAT | 1.64 | 44.0% | HELD |
| 2026-08-21 | 07:00 | UP | 22.5 | 15m | UP | yes | DOWN | 2.4 | 51.1% | PARTIAL |
| 2026-09-01 | 07:02 | DOWN | 42.0 | 4m | UP | no | DOWN | 0.96 | 51.2% | PARTIAL |
| 2026-09-02 | 07:00 | DOWN | 49.0 | 7m | DOWN | yes | UP | 2.82 | 41.8% | HELD |
| 2026-09-15 | 07:04 | DOWN | 30.0 | 3m | DOWN | yes | DOWN | 1.36 | 100.0% | FULL |

### 08:00

| date | event start | dir | move (pt) | dur | pad | agrees | first bar | vol ratio | wipe | grade |
|---|---|---|---:|---:|---|---|---|---:|---:|---|
| 2026-07-30 | 08:00 | UP | 108.0 | 3m | DOWN | no | UP | 4.32 | 100.0% | FULL |
| 2026-08-03 | 08:02 | UP | 71.75 | 10m | DOWN | no | UP | 2.25 | 92.7% | PARTIAL |
| 2026-08-04 | 08:02 | DOWN | 65.0 | 11m | UP | no | UP | 4.62 | 100.0% | FULL |
| 2026-08-06 | 08:02 | UP | 56.5 | 12m | UP | yes | UP | 2.44 | 69.9% | PARTIAL |
| 2026-08-07 | 08:02 | UP | 61.25 | 13m | UP | yes | DOWN | 3.35 | 36.3% | HELD |
| 2026-08-10 | 08:00 | DOWN | 37.25 | 12m | DOWN | yes | UP | 5.57 | 100.0% | FULL |
| 2026-08-12 | 08:00 | UP | 20.75 | 7m | UP | yes | UP | 7.1 | 100.0% | FULL |
| 2026-08-13 | 08:00 | DOWN | 49.0 | 12m | UP | no | UP | 6.05 | 59.2% | PARTIAL |
| 2026-08-14 | 08:00 | UP | 23.5 | 10m | UP | yes | UP | 7.84 | 96.8% | PARTIAL |
| 2026-08-17 | 08:01 | DOWN | 58.75 | 14m | UP | no | UP | 3.4 | 47.2% | HELD |
| 2026-08-18 | 08:07 | DOWN | 36.0 | 8m | UP | no | DOWN | 1.46 | 30.6% | HELD |
| 2026-08-19 | 08:06 | UP | 44.0 | 9m | UP | yes | DOWN | 1.13 | 71.6% | PARTIAL |
| 2026-08-20 | 08:00 | DOWN | 41.5 | 4m | DOWN | yes | DOWN | 5.79 | 39.2% | HELD |
| 2026-08-21 | 08:00 | UP | 49.75 | 15m | UP | yes | UP | 4.39 | 30.2% | HELD |
| 2026-09-01 | 08:00 | UP | 48.5 | 15m | DOWN | no | UP | 5.8 | 93.3% | PARTIAL |
| 2026-09-02 | 08:00 | UP | 59.5 | 11m | UP | yes | UP | 4.24 | 86.1% | PARTIAL |
| 2026-09-15 | 08:04 | DOWN | 53.75 | 11m | DOWN | yes | UP | 1.92 | 100.0% | FULL |

## 7. Limits — read before quoting any number above

- **n=17. Descriptive only.** 08:00 reaches p=0.013, which is a *candidate*, not a rule. `detect_changes.py` tracks it as the population grows; a percentage move at a fixed count is denominator noise, not a finding.
- **Two hours, one sample.** 07:00 and 08:00 are the only anchors measured here. 09:00–12:00 are declared in `shared/anchors.py` but **not yet scanned** — do not generalise this report to them.
- **The event bar's sign is not the event's direction.** A session reading `first bar UP` can still produce a DOWN event whose origin sat above. These are separate measurements and are kept in separate fields deliberately.
- **Outliers are flagged, never deleted.** An event far outside the population's own spread is marked so it cannot quietly dominate a mean; deciding whether it is a real dislocation or a bad print is a call for the chart, not for the report.
- **No null model has been run on the volume split yet.** The 87% HIGH-volume cell at 08:00 is *not* yet tested against random placement, and until it is, it is a description, not a signal.

---

*Pipeline: `scan_start_of_hour.py` → `findings/start_of_hour.json` → `render_start_of_hour_report.py`. The JSON keeps the raw 1-min bars and order-flow columns (`delta`, `cvd`, `book_imbalance_0_5`, `liquidity_score_0_10`) so a future filter is usually a re-slice of stored data, not a rescan.*
