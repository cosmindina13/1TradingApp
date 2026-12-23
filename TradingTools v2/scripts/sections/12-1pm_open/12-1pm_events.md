# 12–1pm — the named events

| | |
|---|---|
| Engine | `shared/smc_events.py` + `shared/returns.py` |
| Data | `replaydata.duckdb`, `bars_1min`, NQ |
| Scan | 11:50–13:10 · section **12:00–13:00** |
| Coverage | **21/21** sessions |
| Box gate | (33.0, 50.0, 67.0, 80.0) % of the opening leg |
| Return tolerance | (0.5, 1.0, 2.0, 3.0) pt |
| Hold required | **15 min** (user-set) |

> **PROVISIONAL.** Every day is a *named* day — falsification only.
> **No cross-session claim.** The all-days scan is the last step.

## AT A GLANCE

| read this | value |
|---|---|
| openings OK | **21/21** sessions |
| reversal reached the origin | **9/21** reversals |
| reversal held ≥15 min (**success**) | **1/21** reversals |
| close event readable | **21/21** sessions |

**Read first:** section 2 (the reversal) — it is the only place the section returns to its own origin.

## 1. The opening, 12:00

The user's ruling: this shape is not optional. The variation between
one opening and another is mostly **scale and speed** — one decisive
bar, or a drift over 5–8 minutes. Both are reported.

| opening shape | sessions |
|---|---:|
| `V` | 11/21 |
| `BOX` | 10/21 |

**One-bar openings** (a single bar ≥50% of the window's range): **9/21**. The rest drifted.

| date | shape | first leg | min | pts | % of window | biggest bar |
|---|---|---|---:|---:|---:|---|
| 2026-07-30 | `V` | DOWN 12:10–12:13 | 4 | 32.5 | 68.1 | 12:00 (26.8%) |
| 2026-08-03 | `BOX` | UP 12:03–12:06 | 4 | 23.0 | 47.9 | 12:00 (47.0%) |
| 2026-08-04 | `V` | DOWN 12:03–12:11 | 9 | 28.5 | 59.4 | 12:00 (37.2%) |
| 2026-08-06 | `V` | UP 12:07–12:20 | 14 | 98.25 | 92.3 | 12:00 (55.2%) |
| 2026-08-07 | `BOX` | UP 12:06–12:07 | 2 | 18.75 | 79.8 | 12:00 (46.9%) |
| 2026-08-10 | `V` | DOWN 12:11–12:12 | 2 | 32.75 | 80.4 | 12:00 (44.7%) |
| 2026-08-12 | `V` | UP 12:03–12:09 | 7 | 21.5 | 65.6 | 12:00 (55.0%) |
| 2026-08-13 | `BOX` | UP 12:05–12:06 | 2 | 12.5 | 38.8 | 12:00 (33.6%) |
| 2026-08-14 | `BOX` | DOWN 12:02–12:04 | 3 | 14.75 | 72.8 | 12:05 (63.0%) |
| 2026-08-17 | `BOX` | UP 12:04–12:09 | 6 | 17.0 | 42.5 | 12:00 (66.9%) |
| 2026-08-18 | `BOX` | UP 12:06–12:07 | 2 | 11.75 | 56.6 | 12:00 (50.5%) |
| 2026-08-19 | `V` | DOWN 12:08–12:10 | 3 | 35.5 | 74.7 | 12:09 (42.3%) |
| 2026-08-20 | `BOX` | UP 12:09–12:11 | 3 | 17.5 | 48.6 | 12:00 (44.8%) |
| 2026-08-21 | `V` | UP 12:03–12:05 | 3 | 34.75 | 47.8 | 12:22 (34.0%) |
| 2026-09-01 | `BOX` | DOWN 12:03–12:05 | 3 | 64.0 | 81.0 | 12:05 (76.3%) |
| 2026-09-02 | `V` | UP 12:02–12:15 | 14 | 192.5 | 100.0 | 12:02 (56.4%) |
| 2026-09-15 | `V` | DOWN 12:02–12:05 | 4 | 28.0 | 80.0 | 12:00 (54.8%) |
| 2026-11-24 | `BOX` | UP 12:03–12:07 | 5 | 66.0 | 50.5 | 12:01 (31.1%) |
| 2026-11-25 | `V` | UP 12:08–12:16 | 9 | 49.0 | 69.0 | 12:22 (59.5%) |
| 2026-11-26 | `V` | DOWN 12:08–12:12 | 5 | 53.5 | 100.0 | 12:01 (33.8%) |
| 2026-11-27 | `BOX` | UP 12:05–12:08 | 4 | 26.25 | 26.9 | 12:15 (40.7%) |

## 2. The section reversal, 12:30

**The definition is a price-level return, not a retracement ratio.**
`smc_events` asks *how much of the move was given back*; this asks
*did price come back to the level it left from*. A V that gives back
99% passes one and fails the other — that is the user's distinction.

- Turned within 12:30 ±5 min: **gate dropped** — see the two turn
  definitions below. No pass/fail is published, because both
  definitions were window-edge artifacts in opposite directions.
- Returned to the origin: **9/21**
- Returned AND held ≥15 min (**success**): **1/21**
- Median bars from the turn to the return: **7** (n=9)
- Extra swings beyond the simple V: median **9**, max **12**

### Where the turn actually is — two definitions, no verdict

**Why no gate.** Two definitions were tried and both failed as
*tests*, in opposite directions:

| definition | where the turn lands | why it cannot be a gate |
|---|---|---|
| the section's extreme | 12:41–12:59 | the biggest excursion of a whole hour is nearly always late in it |
| the first leg's end *(kept)* | 12:04–12:20 | the first leg of an hour begins at the window edge by construction |

A test that reads 0/17 by construction is a **structural artifact** —
the same class as the 10-minute anchor grid in 11–12am. So the
±5-minute gate is dropped, and the turn is reported instead.

The second definition is kept because it is the better *measurement**
(it raised returns 6/17 → 9/17 and shortened median turn→return from
10.5 to 7 bars), not because it lands near 12:30. It does not.

**A third, clock-free definition** is reported alongside it: the first
bar at which price has covered **half the section's own range** from
the origin. It depends on how far price travelled, not on where the
window starts or ends, so it has no edge bias by construction.

| definition | median offset from 12:30 | range |
|---|---:|---|
| first leg's end | **-21 min** | -26 to -10 |
| half-range covered | **+7 min** | -30 to +29 |

The two definitions land on the same bar in **2/21**
sessions. Where they disagree, the disagreement is the signal: the
leg ended early, or the range was covered early.

| date | leg | turn (leg end) | offset | half-range | offset | agree |
|---|---|---|---:|---|---:|:--:|
| 2026-07-30 | DOWN 32.5pt (24.3%) | 12:13 | -17 | 12:00 | -30 
| no |
| 2026-08-03 | UP 23.0pt (15.9%) | 12:06 | -24 | 12:00 | -30 
| no |
| 2026-08-04 | DOWN 28.5pt (21.5%) | 12:11 | -19 | 12:00 | -30 
| no |
| 2026-08-06 | UP 98.25pt (64.4%) | 12:20 | -10 | 12:41 | +11 
| no |
| 2026-08-07 | UP 18.75pt (27.2%) | 12:07 | -23 | 12:37 | +7 
| no |
| 2026-08-10 | DOWN 32.75pt (40.1%) | 12:12 | -18 | 12:49 | +19 
| no |
| 2026-08-12 | UP 21.5pt (51.8%) | 12:09 | -21 | 12:59 | +29 
| no |
| 2026-08-13 | UP 12.5pt (31.2%) | 12:06 | -24 | 12:45 | +15 
| no |
| 2026-08-14 | DOWN 14.75pt (47.2%) | 12:04 | -26 | 12:40 | +10 
| no |
| 2026-08-17 | UP 17.0pt (42.0%) | 12:09 | -21 | 12:09 | -21 
| yes |
| 2026-08-18 | UP 11.75pt (24.1%) | 12:07 | -23 | 12:48 | +18 
| no |
| 2026-08-19 | DOWN 35.5pt (49.0%) | 12:10 | -20 | 12:48 | +18 
| no |
| 2026-08-20 | UP 17.5pt (7.4%) | 12:11 | -19 | 12:00 | -30 
| no |
| 2026-08-21 | UP 34.75pt (39.8%) | 12:05 | -25 | 12:36 | +6 
| no |
| 2026-09-01 | DOWN 64.0pt (69.2%) | 12:05 | -25 | 12:05 | -25 
| yes |
| 2026-09-02 | UP 192.5pt (75.6%) | 12:15 | -15 | 12:59 | +29 
| no |
| 2026-09-15 | DOWN 28.0pt (70.9%) | 12:05 | -25 | 12:32 | +2 
| no |
| 2026-11-24 | UP 66.0pt (34.5%) | 12:07 | -23 | 12:00 | -30 
| no |
| 2026-11-25 | UP 49.0pt (50.5%) | 12:16 | -14 | 12:37 | +7 
| no |
| 2026-11-26 | DOWN 53.5pt (51.9%) | 12:12 | -18 | 12:00 | -30 
| no |
| 2026-11-27 | UP 26.25pt (19.1%) | 12:08 | -22 | 12:59 | +29 
| no |

### Return and hold

A day with extra swings still counts as a success if it returns and
holds — extra legs are reported, never used to disqualify it.

`level hold` = bars within 1pt of the origin. `side hold` = bars on
the recovered side of it. The 15-minute rule thresholds the **side**
hold: it asks whether the reversal held, not whether price parked.

| date | returned | at | bars | level hold | side hold | SUCCESS | extra swings |
|---|:--:|---|---:|---:|---:|:--:|---:|
| 2026-07-30 | no | — | — | 0 | 0 | no | 8 |
| 2026-08-03 | yes | 12:17 | 11 | 1 | 1 | no | 7 |
| 2026-08-04 | no | — | — | 0 | 0 | no | 9 |
| 2026-08-06 | no | — | — | 0 | 0 | no | 7 |
| 2026-08-07 | yes | 12:08 | 1 | 1 | 1 | no | 9 |
| 2026-08-10 | no | — | — | 0 | 0 | no | 10 |
| 2026-08-12 | yes | 12:12 | 3 | 1 | 29 | **YES** | 8 |
| 2026-08-13 | no | — | — | 0 | 0 | no | 9 |
| 2026-08-14 | yes | 12:07 | 3 | 1 | 1 | no | 11 |
| 2026-08-17 | yes | 12:13 | 4 | 2 | 1 | no | 9 |
| 2026-08-18 | yes | 12:32 | 25 | 1 | 1 | no | 11 |
| 2026-08-19 | yes | 12:58 | 48 | 2 | 1 | no | 9 |
| 2026-08-20 | no | — | — | 0 | 0 | no | 8 |
| 2026-08-21 | no | — | — | 0 | 0 | no | 9 |
| 2026-09-01 | yes | 12:12 | 7 | 1 | 3 | no | 6 |
| 2026-09-02 | no | — | — | 0 | 0 | no | 8 |
| 2026-09-15 | yes | 12:25 | 20 | 1 | 1 | no | 12 |
| 2026-11-24 | no | — | — | 0 | 0 | no | 10 |
| 2026-11-25 | no | — | — | 0 | 0 | no | 8 |
| 2026-11-26 | no | — | — | 0 | 0 | no | 12 |
| 2026-11-27 | no | — | — | 0 | 0 | no | 9 |

## 3. The 12:45–13:10 close event

Direction is an **output** here, never a gate. The user's ruling:
*detect movement first, direction is irrelevant* — so every question
below is phrased about the movement, and direction is what we compare
it against afterwards.

### Q4 — the first-bar coin flip

| first bar | sessions |
|---|---:|
| UP | 11/21 |
| DOWN | 10/21 |
| FLAT | 0/21 |

A coin flip on 21 sessions is expected to read near 10.5/21. It is reported with its denominator and **no inference is drawn from it** — see rule 3.

### Q1 / Q5 — against the last-30-min market direction

- First bar **with** the 12:15–12:45 direction: **12/21**
- First bar **against** it: **9/21**

| date | market dir (12:15–12:45) | first bar | with? | leg | min | biggest bar |
|---|---|---|:--:|---|---:|---|
| 2026-07-30 | DOWN | UP | no | DOWN 12:51 | 2 | 13:03 (46.5%) |
| 2026-08-03 | DOWN | DOWN | yes | UP 12:56 | 4 | 12:48 (26.4%) |
| 2026-08-04 | DOWN | DOWN | yes | DOWN 12:52 | 11 | 12:51 (38.2%) |
| 2026-08-06 | UP | UP | yes | UP 12:53 | 5 | 12:48 (51.6%) |
| 2026-08-07 | UP | DOWN | no | UP 12:58 | 6 | 13:00 (40.8%) |
| 2026-08-10 | UP | UP | yes | UP 12:49 | 9 | 12:48 (70.0%) |
| 2026-08-12 | UP | DOWN | no | UP 12:50 | 12 | 13:01 (38.0%) |
| 2026-08-13 | UP | UP | yes | UP 12:50 | 8 | 12:50 (37.3%) |
| 2026-08-14 | DOWN | UP | no | DOWN 12:52 | 4 | 13:04 (59.7%) |
| 2026-08-17 | UP | UP | yes | DOWN 12:49 | 5 | 13:04 (37.1%) |
| 2026-08-18 | DOWN | UP | no | DOWN 12:48 | 7 | 13:04 (68.2%) |
| 2026-08-19 | DOWN | UP | no | DOWN 12:47 | 2 | 13:01 (61.8%) |
| 2026-08-20 | DOWN | DOWN | yes | UP 12:48 | 4 | 13:04 (36.1%) |
| 2026-08-21 | DOWN | DOWN | yes | UP 12:50 | 7 | 12:46 (27.4%) |
| 2026-09-01 | UP | DOWN | no | UP 12:48 | 6 | 12:56 (36.0%) |
| 2026-09-02 | UP | UP | yes | DOWN 12:47 | 3 | 12:59 (29.7%) |
| 2026-09-15 | DOWN | UP | no | DOWN 12:47 | 2 | 12:47 (61.5%) |
| 2026-11-24 | DOWN | DOWN | yes | UP 12:47 | 8 | 13:08 (91.9%) |
| 2026-11-25 | UP | DOWN | no | DOWN 12:48 | 7 | 13:09 (91.5%) |
| 2026-11-26 | UP | UP | yes | UP 12:49 | 5 | 13:00 (34.3%) |
| 2026-11-27 | DOWN | DOWN | yes | DOWN 13:00 | 3 | 13:08 (33.9%) |

### Q2 — how long before the market tries to recover

- Recovered to the leg's own origin: **10/21**
- Median bars to recovery: **7.5** (n=10)

### Q3 — the 1–2 minute delay

Delay measured from the first **structural break** in the leg's own
direction: **2/21** sessions have one; median **9.5** bars.

**Why not from the biggest bar.** If the delay were measured from the
largest bar of the move, it would find a delay on *every* day — the
biggest bar of a move is always a few bars after the move began.
That is a tautology, not a finding. Measured from a structural break
instead, the question is falsifiable and the answer is the one above.

## 4. Ladders — every result above, re-run at each setting

A result that holds at one setting only is a threshold artefact.

### Box gate (opening) × return tolerance (reversal)

| box_pct \ tol | 0.5pt | 1pt | 2pt | 3pt |
|---|---:|---:|---:|---:|
| 33% | 1/21 | 1/21 | 1/21 | 1/21 |
| 50% | 1/21 | 1/21 | 1/21 | 1/21 |
| 67% | 1/21 | 1/21 | 1/21 | 1/21 |
| 80% | 1/21 | 1/21 | 1/21 | 1/21 |

Hold ≥15 min counted, per cell. The hold does not depend on `box_pct`,
so the row repeats by construction — that is a **structural artifact**,
not evidence, and it is the same class as the 10-minute anchor grid in
11–12am. The tolerance column is the live one.

### Fractal window

| window | openings OK | reversals OK | reversals successful | close OK |
|---:|---:|---:|---:|---:|
| 2 | 21/21 | 21/21 | 1/21 | 21/21 |
| 3 | 21/21 | 21/21 | 1/21 | 21/21 |
| 5 | 17/21 | 21/21 | 0/21 | 21/21 |

## 5. The minute census — the direction-free table

The user asked for movement detection first, with direction left to
be read off the chart afterwards. A detector cannot answer that
without assuming the answer, so this table does not: it emits one
row per minute and **labels nothing**. `range_vs_day_median` and
`volume_vs_day_median` are the columns to read — a moment of
movement is a row where they spike.

Full census for every session is in `reports/event_1200_events.json`
under `<date>.census`. One session shown in full:

### 2026-07-30 — 12:00–13:00

| time | range pt | vs day median | body pt | volume | vs median | delta |
|---|---:|---:|---:|---:|---:|---:|
| 12:00 | 31.75 | 2.27 | 20.5 | 14422 | 1.95 | None |
| 12:01 | 17.25 | 1.23 | 8.25 | 9882 | 1.33 | None |
| 12:02 | 14.75 | 1.05 | 1.0 | 10712 | 1.45 | None |
| 12:03 | 19.0 | 1.36 | 10.75 | 11528 | 1.56 | None |
| 12:04 | 10.5 | 0.75 | 3.5 | 10199 | 1.38 | None |
| 12:05 | 13.25 | 0.95 | 5.5 | 9900 | 1.34 | None |
| 12:06 | 21.5 | 1.54 | 14.5 | 9878 | 1.33 | None |
| 12:07 | 10.0 | 0.71 | 1.5 | 6343 | 0.86 | None |
| 12:08 | 12.25 | 0.88 | 0.5 | 7829 | 1.06 | None |
| 12:09 | 11.5 | 0.82 | 4.5 | 5590 | 0.75 | None |
| 12:10 | 17.5 | 1.25 | 7.0 | 9138 | 1.23 | None |
| 12:11 | 9.75 | 0.7 | 0.5 | 9285 | 1.25 | None |
| 12:12 | 15.0 | 1.07 | 3.75 | 9863 | 1.33 | None |
| 12:13 | 20.5 | 1.46 | 13.25 | 9452 | 1.28 | None |
| 12:14 | 8.75 | 0.62 | 3.5 | 5750 | 0.78 | None |
| 12:15 | 13.75 | 0.98 | 5.5 | 6617 | 0.89 | None |
| 12:16 | 19.5 | 1.39 | 13.5 | 7420 | 1.0 | None |
| 12:17 | 12.0 | 0.86 | 6.5 | 6522 | 0.88 | None |
| 12:18 | 15.0 | 1.07 | 1.5 | 7275 | 0.98 | None |
| 12:19 | 14.0 | 1.0 | 7.25 | 6987 | 0.94 | None |
| 12:20 | 12.75 | 0.91 | 2.0 | 6809 | 0.92 | None |
| 12:21 | 9.75 | 0.7 | 0.25 | 7464 | 1.01 | None |
| 12:22 | 13.0 | 0.93 | 1.5 | 7564 | 1.02 | None |
| 12:23 | 8.75 | 0.62 | 0.5 | 7184 | 0.97 | None |
| 12:24 | 25.0 | 1.79 | 20.75 | 10318 | 1.39 | None |
| 12:25 | 12.25 | 0.88 | 5.5 | 7406 | 1.0 | None |
| 12:26 | 7.75 | 0.55 | 2.75 | 4636 | 0.63 | None |
| 12:27 | 10.75 | 0.77 | 0.25 | 4506 | 0.61 | None |
| 12:28 | 23.25 | 1.66 | 1.25 | 6012 | 0.81 | None |
| 12:29 | 9.75 | 0.7 | 4.5 | 5463 | 0.74 | None |
| 12:30 | 11.5 | 0.82 | 5.5 | 7541 | 1.02 | None |
| 12:31 | 14.75 | 1.05 | 10.25 | 6145 | 0.83 | None |
| 12:32 | 27.5 | 1.96 | 18.75 | 10986 | 1.48 | None |
| 12:33 | 10.5 | 0.75 | 2.75 | 9392 | 1.27 | None |
| 12:34 | 16.0 | 1.14 | 2.0 | 10840 | 1.46 | None |
| 12:35 | 12.0 | 0.86 | 7.75 | 7590 | 1.02 | None |
| 12:36 | 17.25 | 1.23 | 14.5 | 10675 | 1.44 | None |
| 12:37 | 17.25 | 1.23 | 10.5 | 7360 | 0.99 | None |
| 12:38 | 11.25 | 0.8 | 9.5 | 5472 | 0.74 | None |
| 12:39 | 28.75 | 2.05 | 26.0 | 5808 | 0.78 | None |
| 12:40 | 14.25 | 1.02 | 6.0 | 5832 | 0.79 | None |
| 12:41 | 20.75 | 1.48 | 16.75 | 6159 | 0.83 | None |
| 12:42 | 21.0 | 1.5 | 14.75 | 7427 | 1.0 | None |
| 12:43 | 19.25 | 1.38 | 13.75 | 7049 | 0.95 | None |
| 12:44 | 20.75 | 1.48 | 17.0 | 7995 | 1.08 | None |
| 12:45 | 20.5 | 1.46 | 18.0 | 9026 | 1.22 | None |
| 12:46 | 10.5 | 0.75 | 1.0 | 5828 | 0.79 | None |
| 12:47 | 13.25 | 0.95 | 3.0 | 5442 | 0.73 | None |
| 12:48 | 16.5 | 1.18 | 14.5 | 8175 | 1.1 | None |
| 12:49 | 8.75 | 0.62 | 1.25 | 5957 | 0.8 | None |
| 12:50 | 14.0 | 1.0 | 9.0 | 7021 | 0.95 | None |
| 12:51 | 17.0 | 1.21 | 12.0 | 8345 | 1.13 | None |
| 12:52 | 15.5 | 1.11 | 0.5 | 8339 | 1.13 | None |
| 12:53 | 14.75 | 1.05 | 11.5 | 6269 | 0.85 | None |
| 12:54 | 13.0 | 0.93 | 7.0 | 7038 | 0.95 | None |
| 12:55 | 17.0 | 1.21 | 10.25 | 5828 | 0.79 | None |
| 12:56 | 11.5 | 0.82 | 2.5 | 6919 | 0.93 | None |
| 12:57 | 9.75 | 0.7 | 2.25 | 6222 | 0.84 | None |
| 12:58 | 13.0 | 0.93 | 0.75 | 6293 | 0.85 | None |
| 12:59 | 12.0 | 0.86 | 3.5 | 8355 | 1.13 | None |

## 6. Undecided / flux — containment

A quiet window is contained **by construction**, so this never
returns a bare `contained: yes`. It returns the fraction of bars
inside the band, the band as a share of the window's own range, and
the first escape — three numbers that can disagree.

| band | sessions with an escape | median inside % |
|---:|---:|---:|
| ±2pt | 21/21 | 13.3% |
| ±5pt | 21/21 | 25% |
| ±10pt | 21/21 | 46.7% |

### Day-relative bands — the comparable ladder

`FUTURE_UPDATES.md` §2.2: express the band as a share of **each
session's own** 12:00–13:00 range. A fixed point band is not
comparable across a quiet and a violent afternoon; a fraction of
the session's own range is.

| band | sessions with an escape | median inside % |
|---:|---:|---:|
| ±10% of own range | 21/21 | 41.7% |
| ±20% of own range | 21/21 | 68.3% |
| ±30% of own range | 21/21 | 85% |

**The absolute table is not day-relative** — a 5pt band is loose on
a 30pt afternoon and tight on a 250pt one, so those escape counts are
not comparable across sessions. The **share-of-own-range** table above
is the comparable one; read it before calling any session "flux".
Both are published so the disagreement stays visible (rule 5).

## Known limits

1. **No cross-session claim.** n is small and every day is named.
2. **Legs are retrospective.** Only the structural break is causal.
3. **The 40% consumption rule is not implemented here** — it belongs
   to the major-moves tool, which already exists. Not rebuilt.
4. **The census labels nothing by design.** It cannot be wrong, and
   it cannot answer a question until a human reads it.
5. **Containment is not yet day-relative.** Stated above, not hidden.

