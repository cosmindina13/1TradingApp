# Tool 5 — `event_1100_structures` — SMC-defined boxes / V / ladders

**SMC decides structure. The atom census is the record, not the authority.**

| | |
|---|---|
| Engine | `shared/smc_events.py` over `shared/smc_structure.py` (pyvsmc) |
| Data | `replaydata.duckdb`, `bars_1min`, NQ, 10:40–12:30 |
| Sessions | **17** with data |
| Fractal windows | 2 / 3 / 5 — read the whole ladder |
| Break rule | `close` — a level must be closed through, not wicked |
| Box threshold | published as a ladder, never one chosen value |

> **PROVISIONAL.** n is small and every day is a *named* example day —
> falsification only, never calibration. Rates carry numerator and
> denominator. The census `V`/`BOX`/`LADDER` grammar is **not** used
> here: it named ~6% of shapes because its grain is too fine.

## Why this tool exists

Two filters worked and gave different answers, and we cannot check every
day to see which is right. So structure is decided by the one filter that
survived the noise: **SMC.** It may be imprecise in the middle of a move —
acceptable, because the only question that matters is whether a real
give-back was *registered* or not.

Three consequences, all from the user's ruling:

1. **A structure is named only when it is a major event.** Micro-movements
   are reported as legs and never named — they do not repeat at the same
   place and time, so there is nothing to validate.
2. **The two numbers per event are length and value lost** versus the
   initial leg that initiated the event, as a percentage of that leg.
3. **A ladder is a count of same-direction steps**, not a named shape. Two
   V's that alternate direction are a zigzag, not a staircase.

## 1. The two basic validations (asked for first)

| Validation | Result |
|---|---|
| sessions with at least one named structure | **17/17** |
| named structures that are boxes | **195/327** |
| **BOX counted as a real give-back** (registered drop) | **yes** |

A session with no named structure is a result, not a gap. Its legs are
still counted in `sub_floor_legs`.

## 2. Market direction

Reported two ways because they can disagree — a market can have more UP
legs and still finish lower. Neither number alone is the answer.

| date | direction | UP legs | DOWN legs | UP pts | DOWN pts | net pts |
|---|---|---:|---:|---:|---:|---:|
| 2026-07-30 | **UP** | 8 | 8 | 395.25 | 285.5 | 109.75 |
| 2026-08-03 | **DOWN** | 8 | 8 | 257.75 | 289.25 | -31.5 |
| 2026-08-04 | **UP** | 8 | 8 | 301.5 | 220.5 | 81.0 |
| 2026-08-06 | **UP** | 8 | 6 | 280.75 | 279.5 | 1.25 |
| 2026-08-07 | **DOWN** | 12 | 13 | 206.25 | 208.0 | -1.75 |
| 2026-08-10 | **DOWN** | 7 | 6 | 179.5 | 200.5 | -21.0 |
| 2026-08-12 | **DOWN** | 10 | 12 | 195.25 | 238.0 | -42.75 |
| 2026-08-13 | **DOWN** | 10 | 15 | 115.25 | 176.25 | -61.0 |
| 2026-08-14 | **UP** | 13 | 10 | 199.5 | 126.0 | 73.5 |
| 2026-08-17 | **DOWN** | 10 | 11 | 202.5 | 213.5 | -11.0 |
| 2026-08-18 | **UP** | 10 | 13 | 280.75 | 275.75 | 5.0 |
| 2026-08-19 | **DOWN** | 12 | 12 | 313.0 | 316.0 | -3.0 |
| 2026-08-20 | **DOWN** | 8 | 8 | 258.75 | 312.0 | -53.25 |
| 2026-08-21 | **UP** | 10 | 9 | 251.75 | 189.5 | 62.25 |
| 2026-09-01 | **DOWN** | 9 | 9 | 315.5 | 329.0 | -13.5 |
| 2026-09-02 | **UP** | 8 | 8 | 441.5 | 389.5 | 52.0 |
| 2026-09-15 | **UP** | 10 | 10 | 259.0 | 192.75 | 66.25 |

## 3. Structure mix, and the BOX threshold ladder

A V and a ladder step are separated by **structure, not size** — the next
leg's direction. Size's only job is BOX-vs-V: a give-back at/above
`box_pct` of the initiating leg is a BOX, below it a V. Published as a
ladder; a result that only holds at one setting is a threshold artefact.

| box_pct | boxes | of named structures | sessions with >=1 box |
|---:|---:|---:|---:|
| 33% | 276/327 | 84% | 17/17 |
| 50% | 195/327 | 60% | 17/17 |
| 67% | 135/327 | 41% | 17/17 |
| 80% | 104/327 | 32% | 17/17 |

| counter_leg_frac | max steps, median across sessions | sessions with a ladder |
|---:|---:|---:|
| 0.4 | 2 | 0/17 |
| 0.5 | 2 | 2/17 |
| 0.6 | 2 | 5/17 |
| 0.75 | 3 | 12/17 |
## 4. Ladders — a count, not a label

| date | max same-direction steps | ladder? |
|---|---:|---|
| 2026-07-30 | 2 | no |
| 2026-08-03 | 2 | no |
| 2026-08-04 | 2 | no |
| 2026-08-06 | 3 | yes |
| 2026-08-07 | 3 | yes |
| 2026-08-10 | 2 | no |
| 2026-08-12 | 2 | no |
| 2026-08-13 | 2 | no |
| 2026-08-14 | 3 | yes |
| 2026-08-17 | 3 | yes |
| 2026-08-18 | 2 | no |
| 2026-08-19 | 2 | no |
| 2026-08-20 | 2 | no |
| 2026-08-21 | 2 | no |
| 2026-09-01 | 2 | no |
| 2026-09-02 | 2 | no |
| 2026-09-15 | 3 | yes |

## 5. Per-session detail

### 2026-07-30 — **UP**, 16 named of 26 legs

| structure | window | dir | bars | leg pts | lost pts | lost % of leg | verdict |
|---|---|---|---:|---:|---:|---:|---|
| BOX _(sub-floor)_ | 10:45–10:48 | UP | 3 | 19.0 | 12.25 | 64.5 | — |
| BOX _(sub-floor)_ | 10:48–10:53 | DOWN | 5 | 16.75 | 16.75 | 100.0 | — |
| BOX _(sub-floor)_ | 10:53–10:54 | UP | 1 | 16.75 | 10.0 | 59.7 | — |
| BOX | 10:54–11:00 | DOWN | 6 | 68.0 | 36.25 | 53.3 | — |
| V | 11:00–11:02 | UP | 2 | 36.75 | 12.75 | 34.7 | — |
| BOX _(sub-floor)_ | 11:02–11:04 | DOWN | 2 | 20.75 | 27.0 | 130.1 | — |
| V | 11:04–11:10 | UP | 6 | 61.0 | 19.75 | 32.4 | — |
| V | 11:10–11:13 | DOWN | 3 | 30.75 | 10.0 | 32.5 | — |
| V | 11:13–11:21 | UP | 8 | 83.25 | 14.5 | 17.4 | — |
| BOX | 11:21–11:24 | DOWN | 3 | 21.5 | 21.0 | 97.7 | — |
| BOX | 11:24–11:26 | UP | 2 | 31.75 | 16.25 | 51.2 | bos_bullish |
| BOX _(sub-floor)_ | 11:26–11:28 | DOWN | 2 | 19.5 | 12.0 | 61.5 | — |
| BOX | 11:28–11:31 | UP | 3 | 30.75 | 17.75 | 57.7 | — |
| BOX | 11:31–11:34 | DOWN | 3 | 32.75 | 19.75 | 60.3 | — |
| BOX | 11:34–11:36 | UP | 2 | 26.75 | 16.25 | 60.7 | — |
| BOX _(sub-floor)_ | 11:36–11:39 | DOWN | 3 | 21.25 | 32.0 | 150.6 | — |
| BOX _(sub-floor)_ | 11:39–11:40 | UP | 1 | 32.0 | 27.0 | 84.4 | bos_bullish |
| BOX | 11:40–11:42 | DOWN | 2 | 28.5 | 33.0 | 115.8 | — |
| BOX _(sub-floor)_ | 11:42–11:43 | UP | 1 | 33.0 | 24.75 | 75.0 | — |
| BOX _(sub-floor)_ | 11:43–11:50 | DOWN | 7 | 19.75 | 17.0 | 86.1 | — |
| BOX _(sub-floor)_ | 11:50–11:52 | UP | 2 | 20.5 | 25.5 | 124.4 | — |
| V | 11:52–11:56 | DOWN | 4 | 38.75 | 13.25 | 34.2 | — |
| V | 11:56–12:10 | UP | 14 | 77.25 | 24.75 | 32.0 | — |
| V | 12:10–12:13 | DOWN | 3 | 32.5 | 12.25 | 37.7 | — |
| V | 12:13–12:18 | UP | 5 | 47.75 | 22.75 | 47.6 | — |
| BOX | 12:18–12:22 | DOWN | 4 | 32.75 | 60.0 | 183.2 | — |

**Boxes: median event length 3.0 bars, median value lost 60.5% of the initial leg.**

**What to verify against the chart:** do the BOX rows land where you
see a real give-back rather than a wick? The `lost % of leg` column is
the one to sanity-check — if it reads 90% for a 2pt wobble, the grain
is too fine and the grain is the problem, not the threshold.
### 2026-08-03 — **DOWN**, 16 named of 21 legs

| structure | window | dir | bars | leg pts | lost pts | lost % of leg | verdict |
|---|---|---|---:|---:|---:|---:|---|
| BOX | 10:42–10:44 | DOWN | 2 | 19.25 | 18.0 | 93.5 | — |
| V _(sub-floor)_ | 10:44–10:45 | UP | 1 | 18.0 | 7.75 | 43.1 | — |
| BOX | 10:45–10:53 | DOWN | 8 | 41.0 | 23.5 | 57.3 | — |
| BOX | 10:53–11:00 | UP | 7 | 44.75 | 29.25 | 65.4 | — |
| V | 11:00–11:17 | DOWN | 17 | 45.25 | 21.0 | 46.4 | bos_bearish |
| BOX _(sub-floor)_ | 11:17–11:18 | UP | 1 | 21.0 | 17.0 | 81.0 | — |
| V | 11:18–11:21 | DOWN | 3 | 44.5 | 12.75 | 28.7 | — |
| BOX | 11:21–11:24 | UP | 3 | 18.0 | 26.0 | 144.4 | bos_bearish |
| BOX _(sub-floor)_ | 11:24–11:25 | DOWN | 1 | 26.0 | 21.0 | 80.8 | — |
| V | 11:25–11:28 | UP | 3 | 23.5 | 10.75 | 45.7 | — |
| BOX | 11:28–11:32 | DOWN | 4 | 23.5 | 18.5 | 78.7 | — |
| V | 11:32–11:39 | UP | 7 | 44.0 | 18.75 | 42.6 | — |
| BOX _(sub-floor)_ | 11:39–11:40 | DOWN | 1 | 18.75 | 15.0 | 80.0 | — |
| BOX | 11:40–11:47 | UP | 7 | 22.75 | 15.5 | 68.1 | — |
| BOX | 11:47–11:52 | DOWN | 5 | 22.5 | 19.5 | 86.7 | — |
| BOX | 11:52–12:00 | UP | 8 | 33.75 | 55.75 | 165.2 | choch_bearish |
| V | 12:00–12:03 | DOWN | 3 | 66.75 | 21.25 | 31.8 | — |
| BOX | 12:03–12:06 | UP | 3 | 23.0 | 38.75 | 168.5 | bos_bearish |
| V _(sub-floor)_ | 12:06–12:07 | DOWN | 1 | 38.75 | 15.75 | 40.6 | — |
| V | 12:07–12:18 | UP | 11 | 48.0 | 13.75 | 28.6 | — |
| BOX | 12:18–12:21 | DOWN | 3 | 26.5 | 20.25 | 76.4 | — |

**Boxes: median event length 4.5 bars, median value lost 82.7% of the initial leg.**

**What to verify against the chart:** do the BOX rows land where you
see a real give-back rather than a wick? The `lost % of leg` column is
the one to sanity-check — if it reads 90% for a 2pt wobble, the grain
is too fine and the grain is the problem, not the threshold.
### 2026-08-04 — **UP**, 16 named of 19 legs

| structure | window | dir | bars | leg pts | lost pts | lost % of leg | verdict |
|---|---|---|---:|---:|---:|---:|---|
| BOX _(sub-floor)_ | 10:45–10:46 | DOWN | 1 | 29.75 | 20.25 | 68.1 | — |
| BOX | 10:46–10:49 | UP | 3 | 24.25 | 15.25 | 62.9 | — |
| BOX | 10:49–10:51 | DOWN | 2 | 26.75 | 14.5 | 54.2 | — |
| V | 10:51–11:03 | UP | 12 | 30.5 | 14.5 | 47.5 | — |
| BOX | 11:03–11:05 | DOWN | 2 | 16.0 | 19.25 | 120.3 | — |
| V | 11:05–11:14 | UP | 9 | 40.25 | 18.75 | 46.6 | — |
| BOX | 11:14–11:17 | DOWN | 3 | 26.75 | 16.75 | 62.6 | — |
| V | 11:17–11:24 | UP | 7 | 30.5 | 9.0 | 29.5 | — |
| BOX | 11:24–11:29 | DOWN | 5 | 22.0 | 17.75 | 80.7 | — |
| BOX _(sub-floor)_ | 11:29–11:30 | UP | 1 | 17.75 | 15.25 | 85.9 | — |
| V | 11:30–11:38 | DOWN | 8 | 39.0 | 15.25 | 39.1 | — |
| V | 11:38–11:49 | UP | 11 | 72.75 | 30.0 | 41.2 | — |
| V | 11:49–11:57 | DOWN | 8 | 42.5 | 20.25 | 47.6 | — |
| V | 11:57–12:03 | UP | 6 | 44.5 | 10.5 | 23.6 | — |
| V | 12:03–12:11 | DOWN | 8 | 28.5 | 11.5 | 40.4 | — |
| V | 12:11–12:14 | UP | 3 | 31.0 | 9.0 | 29.0 | — |
| BOX _(sub-floor)_ | 12:14–12:16 | DOWN | 2 | 10.75 | 9.75 | 90.7 | — |
| V | 12:16–12:22 | UP | 6 | 27.75 | 13.0 | 46.8 | — |
| BOX | 12:22–12:25 | DOWN | 3 | 19.0 | 23.75 | 125.0 | — |

**Boxes: median event length 3.0 bars, median value lost 71.8% of the initial leg.**

**What to verify against the chart:** do the BOX rows land where you
see a real give-back rather than a wick? The `lost % of leg` column is
the one to sanity-check — if it reads 90% for a 2pt wobble, the grain
is too fine and the grain is the problem, not the threshold.
### 2026-08-06 — **UP**, 14 named of 21 legs

| structure | window | dir | bars | leg pts | lost pts | lost % of leg | verdict |
|---|---|---|---:|---:|---:|---:|---|
| BOX _(sub-floor)_ | 10:43–10:44 | DOWN | 1 | 12.75 | 7.75 | 60.8 | — |
| V | 10:44–10:48 | UP | 4 | 22.5 | 5.75 | 25.6 | — |
| BOX _(sub-floor)_ | 10:48–10:51 | DOWN | 3 | 14.0 | 11.0 | 78.6 | — |
| V | 10:51–10:58 | UP | 7 | 35.5 | 9.75 | 27.5 | — |
| BOX | 10:58–11:01 | DOWN | 3 | 18.5 | 21.0 | 113.5 | — |
| BOX | 11:01–11:03 | UP | 2 | 22.25 | 19.75 | 88.8 | — |
| LADDER | 11:03–11:16 | DOWN | 13 | 41.75 | 19.25 | 46.1 | — |
| BOX _(sub-floor)_ | 11:16–11:22 | DOWN | 6 | 13.75 | 19.25 | 140.0 | bos_bullish |
| BOX | 11:22–11:29 | UP | 7 | 27.25 | 15.25 | 56.0 | — |
| V | 11:29–11:41 | DOWN | 12 | 53.5 | 12.25 | 22.9 | — |
| BOX _(sub-floor)_ | 11:41–11:44 | UP | 3 | 16.5 | 21.5 | 130.3 | — |
| BOX _(sub-floor)_ | 11:44–11:45 | DOWN | 1 | 21.5 | 17.0 | 79.1 | — |
| BOX | 11:45–11:49 | UP | 4 | 26.0 | 13.0 | 50.0 | — |
| V | 11:49–11:54 | DOWN | 5 | 22.25 | 8.25 | 37.1 | — |
| BOX _(sub-floor)_ | 11:54–11:56 | UP | 2 | 10.25 | 15.0 | 146.3 | — |
| BOX _(sub-floor)_ | 11:56–11:57 | DOWN | 1 | 15.0 | 8.5 | 56.7 | choch_bearish |
| BOX | 11:57–12:00 | UP | 3 | 21.75 | 82.75 | 380.5 | choch_bearish |
| V | 12:00–12:07 | DOWN | 7 | 124.5 | 46.75 | 37.6 | — |
| V | 12:07–12:20 | UP | 13 | 98.25 | 16.5 | 16.8 | — |
| BOX | 12:20–12:23 | DOWN | 3 | 19.0 | 13.25 | 69.7 | — |
| V | 12:23–12:26 | UP | 3 | 27.25 | 11.75 | 43.1 | choch_bullish |

**Boxes: median event length 3.0 bars, median value lost 79.2% of the initial leg.**

**What to verify against the chart:** do the BOX rows land where you
see a real give-back rather than a wick? The `lost % of leg` column is
the one to sanity-check — if it reads 90% for a 2pt wobble, the grain
is too fine and the grain is the problem, not the threshold.
### 2026-08-07 — **DOWN**, 25 named of 26 legs

| structure | window | dir | bars | leg pts | lost pts | lost % of leg | verdict |
|---|---|---|---:|---:|---:|---:|---|
| V | 10:42–10:45 | UP | 3 | 16.0 | 5.75 | 35.9 | — |
| V | 10:45–10:49 | DOWN | 4 | 14.75 | 6.75 | 45.8 | — |
| BOX | 10:49–10:52 | UP | 3 | 11.5 | 9.5 | 82.6 | — |
| BOX | 10:52–11:01 | DOWN | 9 | 19.0 | 14.0 | 73.7 | — |
| BOX | 11:01–11:03 | UP | 2 | 14.5 | 7.25 | 50.0 | — |
| BOX | 11:03–11:09 | DOWN | 6 | 17.0 | 11.5 | 67.6 | — |
| BOX | 11:09–11:14 | UP | 5 | 11.5 | 15.0 | 130.4 | bos_bearish |
| V | 11:14–11:17 | DOWN | 3 | 22.75 | 5.0 | 22.0 | — |
| BOX | 11:17–11:20 | UP | 3 | 8.25 | 11.25 | 136.4 | — |
| BOX | 11:20–11:22 | DOWN | 2 | 17.25 | 13.5 | 78.3 | — |
| V | 11:22–11:29 | UP | 7 | 31.0 | 7.5 | 24.2 | — |
| BOX | 11:29–11:32 | DOWN | 3 | 13.25 | 7.5 | 56.6 | — |
| BOX | 11:32–11:40 | UP | 8 | 16.75 | 9.0 | 53.7 | — |
| BOX | 11:40–11:42 | DOWN | 2 | 9.75 | 5.5 | 56.4 | — |
| BOX | 11:42–11:45 | UP | 3 | 9.0 | 15.75 | 175.0 | — |
| BOX | 11:45–11:48 | DOWN | 3 | 17.0 | 12.75 | 75.0 | — |
| V | 11:48–11:50 | UP | 2 | 14.5 | 6.0 | 41.4 | — |
| V | 11:50–11:55 | DOWN | 5 | 20.5 | 5.75 | 28.0 | — |
| V | 11:55–12:01 | UP | 6 | 40.0 | 18.25 | 45.6 | — |
| BOX | 12:01–12:06 | DOWN | 5 | 13.0 | 18.75 | 144.2 | — |
| BOX _(sub-floor)_ | 12:06–12:07 | UP | 1 | 18.75 | 15.25 | 81.3 | — |
| BOX | 12:07–12:09 | DOWN | 2 | 16.0 | 8.75 | 54.7 | — |
| BOX | 12:09–12:13 | UP | 4 | 17.0 | 12.0 | 70.6 | — |
| BOX | 12:13–12:15 | DOWN | 2 | 12.5 | 7.25 | 58.0 | — |
| BOX | 12:15–12:20 | UP | 5 | 16.25 | 15.0 | 92.3 | — |
| BOX | 12:20–12:22 | DOWN | 2 | 15.25 | 29.25 | 191.8 | — |

**Boxes: median event length 3.0 bars, median value lost 74.3% of the initial leg.**

**What to verify against the chart:** do the BOX rows land where you
see a real give-back rather than a wick? The `lost % of leg` column is
the one to sanity-check — if it reads 90% for a 2pt wobble, the grain
is too fine and the grain is the problem, not the threshold.
### 2026-08-10 — **DOWN**, 13 named of 16 legs

| structure | window | dir | bars | leg pts | lost pts | lost % of leg | verdict |
|---|---|---|---:|---:|---:|---:|---|
| V | 10:46–10:51 | UP | 5 | 17.75 | 7.75 | 43.7 | — |
| V | 10:51–11:01 | DOWN | 10 | 21.0 | 10.0 | 47.6 | — |
| V | 11:01–11:05 | UP | 4 | 27.75 | 9.75 | 35.1 | — |
| V | 11:05–11:16 | DOWN | 11 | 44.0 | 8.75 | 19.9 | — |
| V | 11:16–11:24 | UP | 8 | 36.75 | 8.5 | 23.1 | — |
| V | 11:24–11:43 | DOWN | 19 | 43.0 | 11.5 | 26.7 | — |
| V | 11:43–11:45 | UP | 2 | 16.0 | 5.5 | 34.4 | — |
| BOX _(sub-floor)_ | 11:45–11:48 | DOWN | 3 | 8.75 | 6.25 | 71.4 | — |
| V | 11:48–11:52 | UP | 4 | 21.5 | 8.5 | 39.5 | — |
| V | 11:52–12:01 | DOWN | 9 | 55.0 | 23.75 | 43.2 | — |
| BOX _(sub-floor)_ | 12:01–12:11 | UP | 10 | 0.75 | 32.75 | 4366.7 | — |
| V _(sub-floor)_ | 12:11–12:12 | DOWN | 1 | 32.75 | 12.75 | 38.9 | — |
| V | 12:12–12:16 | UP | 4 | 31.75 | 13.0 | 40.9 | — |
| BOX | 12:16–12:19 | DOWN | 3 | 19.0 | 18.5 | 97.4 | — |
| BOX | 12:19–12:22 | UP | 3 | 28.0 | 16.5 | 58.9 | — |
| BOX | 12:22–12:25 | DOWN | 3 | 18.5 | 39.5 | 213.5 | — |

**Boxes: median event length 3 bars, median value lost 97.4% of the initial leg.**

**What to verify against the chart:** do the BOX rows land where you
see a real give-back rather than a wick? The `lost % of leg` column is
the one to sanity-check — if it reads 90% for a 2pt wobble, the grain
is too fine and the grain is the problem, not the threshold.
### 2026-08-12 — **DOWN**, 22 named of 25 legs

| structure | window | dir | bars | leg pts | lost pts | lost % of leg | verdict |
|---|---|---|---:|---:|---:|---:|---|
| V | 10:43–10:48 | DOWN | 5 | 22.5 | 6.0 | 26.7 | — |
| BOX | 10:48–10:50 | UP | 2 | 19.75 | 22.75 | 115.2 | — |
| V | 10:50–10:55 | DOWN | 5 | 32.5 | 13.75 | 42.3 | — |
| V | 10:55–11:03 | UP | 8 | 26.75 | 5.75 | 21.5 | — |
| BOX | 11:03–11:05 | DOWN | 2 | 10.5 | 10.0 | 95.2 | — |
| BOX | 11:05–11:07 | UP | 2 | 10.75 | 6.0 | 55.8 | — |
| BOX | 11:07–11:09 | DOWN | 2 | 6.75 | 15.25 | 225.9 | — |
| V | 11:09–11:14 | UP | 5 | 20.5 | 9.75 | 47.6 | — |
| V _(sub-floor)_ | 11:14–11:15 | DOWN | 1 | 9.75 | 4.5 | 46.2 | — |
| BOX | 11:15–11:20 | UP | 5 | 12.5 | 7.75 | 62.0 | — |
| BOX | 11:20–11:25 | DOWN | 5 | 12.5 | 7.75 | 62.0 | — |
| BOX | 11:25–11:34 | UP | 9 | 7.75 | 4.5 | 58.1 | — |
| BOX | 11:34–11:38 | DOWN | 4 | 9.0 | 6.0 | 66.7 | choch_bearish |
| V | 11:38–11:42 | UP | 4 | 12.5 | 5.75 | 46.0 | choch_bullish |
| BOX | 11:42–11:49 | DOWN | 7 | 59.5 | 38.0 | 63.9 | — |
| V | 11:49–11:53 | UP | 4 | 34.5 | 4.75 | 13.8 | — |
| BOX | 11:53–11:55 | DOWN | 2 | 8.75 | 7.0 | 80.0 | — |
| BOX | 11:55–11:59 | DOWN | 4 | 16.25 | 28.5 | 175.4 | — |
| V | 11:59–12:01 | UP | 2 | 28.75 | 13.5 | 47.0 | — |
| V | 12:01–12:03 | DOWN | 2 | 15.5 | 7.0 | 45.2 | — |
| V | 12:03–12:09 | UP | 6 | 21.5 | 4.75 | 22.1 | bos_bullish |
| V | 12:09–12:19 | DOWN | 10 | 31.25 | 11.5 | 36.8 | — |
| BOX _(sub-floor)_ | 12:19–12:20 | UP | 1 | 11.5 | 8.75 | 76.1 | — |
| BOX | 12:20–12:24 | DOWN | 4 | 13.0 | 14.25 | 109.6 | bos_bearish |
| BOX _(sub-floor)_ | 12:24–12:25 | UP | 1 | 14.25 | 11.0 | 77.2 | — |

**Boxes: median event length 4.0 bars, median value lost 73.3% of the initial leg.**

**What to verify against the chart:** do the BOX rows land where you
see a real give-back rather than a wick? The `lost % of leg` column is
the one to sanity-check — if it reads 90% for a 2pt wobble, the grain
is too fine and the grain is the problem, not the threshold.
### 2026-08-13 — **DOWN**, 25 named of 31 legs

| structure | window | dir | bars | leg pts | lost pts | lost % of leg | verdict |
|---|---|---|---:|---:|---:|---:|---|
| BOX | 10:46–10:49 | DOWN | 3 | 8.5 | 9.0 | 105.9 | — |
| V | 10:49–10:53 | UP | 4 | 17.5 | 5.5 | 31.4 | — |
| BOX | 10:53–10:57 | DOWN | 4 | 4.25 | 7.75 | 182.4 | bos_bullish |
| BOX | 10:57–10:59 | UP | 2 | 9.5 | 9.25 | 97.4 | — |
| BOX | 10:59–11:05 | DOWN | 6 | 17.5 | 14.75 | 84.3 | — |
| V _(sub-floor)_ | 11:05–11:06 | UP | 1 | 14.75 | 6.25 | 42.4 | — |
| BOX | 11:06–11:10 | DOWN | 4 | 9.0 | 8.25 | 91.7 | — |
| V | 11:10–11:13 | UP | 3 | 10.25 | 5.0 | 48.8 | — |
| BOX | 11:13–11:15 | DOWN | 2 | 5.25 | 5.75 | 109.5 | — |
| BOX | 11:15–11:18 | UP | 3 | 8.0 | 4.75 | 59.4 | — |
| BOX | 11:18–11:20 | DOWN | 2 | 6.5 | 6.0 | 92.3 | — |
| BOX | 11:20–11:22 | UP | 2 | 9.75 | 8.5 | 87.2 | bos_bullish |
| V | 11:22–11:25 | DOWN | 3 | 20.75 | 7.25 | 34.9 | — |
| BOX | 11:25–11:27 | UP | 2 | 15.25 | 9.25 | 60.7 | — |
| BOX | 11:27–11:29 | DOWN | 2 | 11.0 | 13.25 | 120.5 | — |
| BOX _(sub-floor)_ | 11:29–11:30 | UP | 1 | 13.25 | 12.0 | 90.6 | — |
| V | 11:30–11:36 | DOWN | 6 | 13.25 | 6.25 | 47.2 | — |
| BOX | 11:36–11:39 | UP | 3 | 10.5 | 6.5 | 61.9 | — |
| BOX | 11:39–11:41 | DOWN | 2 | 6.75 | 5.5 | 81.5 | — |
| BOX | 11:41–11:49 | UP | 8 | 13.75 | 10.5 | 76.4 | — |
| BOX _(sub-floor)_ | 11:49–11:50 | DOWN | 1 | 10.5 | 10.5 | 100.0 | — |
| V | 11:50–11:52 | UP | 2 | 11.75 | 4.75 | 40.4 | — |
| BOX | 11:52–11:55 | DOWN | 3 | 7.0 | 5.75 | 82.1 | — |
| BOX _(sub-floor)_ | 11:55–11:56 | UP | 1 | 5.75 | 4.75 | 82.6 | — |
| BOX | 11:56–12:00 | DOWN | 4 | 7.75 | 14.75 | 190.3 | bos_bullish |
| BOX _(sub-floor)_ | 12:00–12:01 | UP | 1 | 14.75 | 14.75 | 100.0 | — |
| BOX | 12:01–12:05 | DOWN | 4 | 17.5 | 12.5 | 71.4 | choch_bearish |
| BOX _(sub-floor)_ | 12:05–12:06 | UP | 1 | 12.5 | 8.5 | 68.0 | — |
| V | 12:06–12:19 | DOWN | 13 | 30.25 | 8.25 | 27.3 | — |
| BOX | 12:19–12:22 | UP | 3 | 9.0 | 5.5 | 61.1 | — |
| BOX | 12:22–12:25 | DOWN | 3 | 11.0 | 9.0 | 81.8 | bos_bearish |

**Boxes: median event length 3 bars, median value lost 84.3% of the initial leg.**

**What to verify against the chart:** do the BOX rows land where you
see a real give-back rather than a wick? The `lost % of leg` column is
the one to sanity-check — if it reads 90% for a 2pt wobble, the grain
is too fine and the grain is the problem, not the threshold.
### 2026-08-14 — **UP**, 23 named of 25 legs

| structure | window | dir | bars | leg pts | lost pts | lost % of leg | verdict |
|---|---|---|---:|---:|---:|---:|---|
| V | 10:43–10:48 | UP | 5 | 20.0 | 6.25 | 31.2 | — |
| BOX | 10:48–10:51 | DOWN | 3 | 6.75 | 11.75 | 174.1 | bos_bullish |
| V | 10:51–11:05 | UP | 14 | 29.5 | 8.25 | 28.0 | — |
| BOX | 11:05–11:07 | DOWN | 2 | 9.25 | 5.5 | 59.5 | — |
| BOX | 11:07–11:11 | UP | 4 | 9.75 | 7.0 | 71.8 | — |
| V | 11:11–11:20 | DOWN | 9 | 22.0 | 6.25 | 28.4 | — |
| BOX | 11:20–11:24 | UP | 4 | 11.0 | 5.5 | 50.0 | — |
| V | 11:24–11:28 | DOWN | 4 | 17.0 | 7.75 | 45.6 | bos_bearish |
| BOX | 11:28–11:34 | UP | 6 | 15.75 | 10.25 | 65.1 | — |
| V | 11:34–11:37 | DOWN | 3 | 12.0 | 5.25 | 43.8 | — |
| BOX | 11:37–11:41 | UP | 4 | 9.5 | 12.5 | 131.6 | — |
| BOX _(sub-floor)_ | 11:41–11:42 | DOWN | 1 | 12.5 | 6.75 | 54.0 | bos_bearish |
| V | 11:42–11:46 | UP | 4 | 18.75 | 8.5 | 45.3 | — |
| BOX | 11:46–11:49 | DOWN | 3 | 9.25 | 6.5 | 70.3 | — |
| V | 11:49–11:53 | UP | 4 | 16.5 | 5.75 | 34.8 | — |
| BOX | 11:53–11:58 | DOWN | 5 | 10.25 | 14.0 | 136.6 | — |
| BOX | 11:58–12:02 | UP | 4 | 22.5 | 13.75 | 61.1 | — |
| BOX | 12:02–12:04 | DOWN | 2 | 14.75 | 14.0 | 94.9 | — |
| V | 12:04–12:06 | UP | 2 | 16.0 | 7.25 | 45.3 | — |
| BOX | 12:06–12:08 | DOWN | 2 | 10.75 | 6.25 | 58.1 | — |
| BOX | 12:08–12:12 | UP | 4 | 7.5 | 4.75 | 63.3 | — |
| BOX | 12:12–12:16 | DOWN | 4 | 14.0 | 8.0 | 57.1 | — |
| BOX | 12:16–12:20 | UP | 4 | 9.75 | 12.75 | 130.8 | — |
| BOX _(sub-floor)_ | 12:20–12:21 | DOWN | 1 | 12.75 | 6.5 | 51.0 | — |
| BOX | 12:21–12:27 | UP | 6 | 13.0 | 8.25 | 63.5 | — |

**Boxes: median event length 4 bars, median value lost 65.1% of the initial leg.**

**What to verify against the chart:** do the BOX rows land where you
see a real give-back rather than a wick? The `lost % of leg` column is
the one to sanity-check — if it reads 90% for a 2pt wobble, the grain
is too fine and the grain is the problem, not the threshold.
### 2026-08-17 — **DOWN**, 21 named of 23 legs

| structure | window | dir | bars | leg pts | lost pts | lost % of leg | verdict |
|---|---|---|---:|---:|---:|---:|---|
| BOX | 10:45–10:54 | DOWN | 9 | 15.75 | 13.25 | 84.1 | — |
| BOX | 10:54–10:58 | UP | 4 | 14.25 | 10.0 | 70.2 | — |
| BOX | 10:58–11:00 | DOWN | 2 | 11.25 | 7.25 | 64.4 | — |
| BOX _(sub-floor)_ | 11:00–11:01 | UP | 1 | 7.25 | 5.0 | 69.0 | — |
| BOX | 11:01–11:04 | DOWN | 3 | 7.25 | 13.0 | 179.3 | — |
| BOX | 11:04–11:06 | UP | 2 | 14.25 | 14.5 | 101.8 | — |
| V | 11:06–11:08 | DOWN | 2 | 17.0 | 5.75 | 33.8 | choch_bearish |
| BOX | 11:08–11:18 | UP | 10 | 27.5 | 14.25 | 51.8 | — |
| V | 11:18–11:27 | DOWN | 9 | 25.0 | 10.0 | 40.0 | choch_bearish |
| BOX | 11:27–11:29 | UP | 2 | 64.5 | 47.5 | 73.6 | choch_bullish |
| V | 11:29–11:35 | DOWN | 6 | 51.0 | 10.5 | 20.6 | — |
| V | 11:35–11:38 | UP | 3 | 14.0 | 5.0 | 35.7 | — |
| BOX | 11:38–11:40 | DOWN | 2 | 7.75 | 10.75 | 138.7 | — |
| BOX | 11:40–11:44 | UP | 4 | 13.75 | 7.0 | 50.9 | — |
| BOX _(sub-floor)_ | 11:44–11:45 | DOWN | 1 | 7.0 | 6.5 | 92.9 | — |
| BOX | 11:45–11:47 | UP | 2 | 6.75 | 4.25 | 63.0 | — |
| BOX | 11:47–11:49 | DOWN | 2 | 6.75 | 5.75 | 85.2 | — |
| BOX | 11:49–11:52 | UP | 3 | 9.0 | 8.5 | 94.4 | — |
| BOX | 11:52–12:00 | DOWN | 8 | 18.0 | 20.0 | 111.1 | choch_bearish |
| BOX | 12:00–12:04 | DOWN | 4 | 13.75 | 9.0 | 65.5 | — |
| BOX | 12:04–12:09 | UP | 5 | 17.0 | 14.75 | 86.8 | — |
| V | 12:09–12:19 | DOWN | 10 | 40.0 | 6.75 | 16.9 | — |
| BOX | 12:19–12:25 | UP | 6 | 21.5 | 13.5 | 62.8 | — |

**Boxes: median event length 3.5 bars, median value lost 78.8% of the initial leg.**

**What to verify against the chart:** do the BOX rows land where you
see a real give-back rather than a wick? The `lost % of leg` column is
the one to sanity-check — if it reads 90% for a 2pt wobble, the grain
is too fine and the grain is the problem, not the threshold.
### 2026-08-18 — **UP**, 23 named of 27 legs

| structure | window | dir | bars | leg pts | lost pts | lost % of leg | verdict |
|---|---|---|---:|---:|---:|---:|---|
| BOX _(sub-floor)_ | 10:46–10:47 | UP | 1 | 29.0 | 18.5 | 63.8 | — |
| V | 10:47–10:51 | DOWN | 4 | 37.0 | 12.5 | 33.8 | bos_bearish |
| V | 10:51–10:58 | UP | 7 | 51.25 | 7.5 | 14.6 | — |
| V | 10:58–11:01 | DOWN | 3 | 23.25 | 11.25 | 48.4 | — |
| V | 11:01–11:03 | UP | 2 | 29.0 | 12.5 | 43.1 | — |
| BOX | 11:03–11:08 | DOWN | 5 | 20.5 | 15.5 | 75.6 | — |
| BOX | 11:08–11:10 | UP | 2 | 16.25 | 20.25 | 124.6 | — |
| V | 11:10–11:14 | DOWN | 4 | 22.75 | 7.5 | 33.0 | — |
| BOX | 11:14–11:18 | UP | 4 | 26.25 | 32.0 | 121.9 | — |
| V | 11:18–11:20 | DOWN | 2 | 35.5 | 10.5 | 29.6 | — |
| BOX | 11:20–11:23 | UP | 3 | 10.75 | 13.5 | 125.6 | — |
| BOX | 11:23–11:26 | DOWN | 3 | 15.25 | 12.5 | 82.0 | — |
| V | 11:26–11:33 | UP | 7 | 41.5 | 8.25 | 19.9 | — |
| BOX | 11:33–11:36 | DOWN | 3 | 12.5 | 14.25 | 114.0 | — |
| BOX _(sub-floor)_ | 11:36–11:37 | UP | 1 | 14.25 | 14.25 | 100.0 | — |
| V | 11:37–11:43 | DOWN | 6 | 26.75 | 11.25 | 42.1 | — |
| V | 11:43–11:50 | UP | 7 | 33.0 | 8.25 | 25.0 | — |
| BOX | 11:50–11:52 | DOWN | 2 | 9.75 | 8.0 | 82.1 | — |
| BOX _(sub-floor)_ | 11:52–11:55 | UP | 3 | 8.0 | 10.5 | 131.2 | — |
| BOX | 11:55–12:00 | DOWN | 5 | 22.5 | 32.5 | 144.4 | — |
| V | 12:00–12:07 | UP | 7 | 38.75 | 9.5 | 24.5 | — |
| BOX | 12:07–12:09 | DOWN | 2 | 12.75 | 18.75 | 147.1 | — |
| BOX _(sub-floor)_ | 12:09–12:10 | UP | 1 | 18.75 | 10.75 | 57.3 | bos_bullish |
| BOX | 12:10–12:13 | DOWN | 3 | 16.5 | 15.25 | 92.4 | — |
| BOX | 12:13–12:20 | UP | 7 | 17.25 | 15.0 | 87.0 | — |
| V | 12:20–12:23 | DOWN | 3 | 20.75 | 7.0 | 33.7 | bos_bearish |
| BOX | 12:23–12:26 | UP | 3 | 16.75 | 15.75 | 94.0 | — |

**Boxes: median event length 3.0 bars, median value lost 104.0% of the initial leg.**

**What to verify against the chart:** do the BOX rows land where you
see a real give-back rather than a wick? The `lost % of leg` column is
the one to sanity-check — if it reads 90% for a 2pt wobble, the grain
is too fine and the grain is the problem, not the threshold.
### 2026-08-19 — **DOWN**, 24 named of 25 legs

| structure | window | dir | bars | leg pts | lost pts | lost % of leg | verdict |
|---|---|---|---:|---:|---:|---:|---|
| BOX _(sub-floor)_ | 10:46–10:47 | UP | 1 | 15.5 | 11.75 | 75.8 | — |
| V | 10:47–10:55 | DOWN | 8 | 27.75 | 10.5 | 37.8 | bos_bearish |
| BOX | 10:55–11:00 | UP | 5 | 22.0 | 20.25 | 92.0 | — |
| V | 11:00–11:05 | DOWN | 5 | 39.75 | 10.75 | 27.0 | — |
| BOX | 11:05–11:07 | UP | 2 | 12.5 | 17.5 | 140.0 | — |
| BOX | 11:07–11:10 | DOWN | 3 | 20.75 | 28.0 | 134.9 | choch_bullish |
| V | 11:10–11:13 | UP | 3 | 34.75 | 9.5 | 27.3 | — |
| V | 11:13–11:16 | DOWN | 3 | 22.75 | 9.0 | 39.6 | — |
| BOX | 11:16–11:19 | UP | 3 | 19.0 | 20.0 | 105.3 | — |
| BOX | 11:19–11:21 | DOWN | 2 | 24.5 | 16.0 | 65.3 | — |
| BOX | 11:21–11:23 | UP | 2 | 18.75 | 14.25 | 76.0 | — |
| BOX | 11:23–11:28 | DOWN | 5 | 23.75 | 30.25 | 127.4 | choch_bullish |
| V | 11:28–11:30 | UP | 2 | 30.5 | 9.5 | 31.1 | — |
| BOX | 11:30–11:32 | DOWN | 2 | 13.5 | 11.0 | 81.5 | — |
| V | 11:32–11:39 | UP | 7 | 29.5 | 8.5 | 28.8 | — |
| BOX | 11:39–11:43 | DOWN | 4 | 12.5 | 11.5 | 92.0 | — |
| BOX | 11:43–11:45 | UP | 2 | 13.75 | 12.75 | 92.7 | — |
| BOX | 11:45–12:00 | DOWN | 15 | 50.5 | 43.0 | 85.1 | — |
| V | 12:00–12:08 | UP | 8 | 69.75 | 33.5 | 48.0 | — |
| V | 12:08–12:10 | DOWN | 2 | 35.5 | 10.75 | 30.3 | — |
| BOX | 12:10–12:13 | UP | 3 | 13.5 | 13.0 | 96.3 | — |
| V | 12:13–12:16 | DOWN | 3 | 22.5 | 9.5 | 42.2 | — |
| BOX | 12:16–12:19 | UP | 3 | 19.25 | 14.5 | 75.3 | — |
| BOX | 12:19–12:21 | DOWN | 2 | 22.25 | 28.25 | 127.0 | — |
| BOX | 12:21–12:27 | UP | 6 | 29.75 | 27.75 | 93.3 | — |

**Boxes: median event length 3 bars, median value lost 92.7% of the initial leg.**

**What to verify against the chart:** do the BOX rows land where you
see a real give-back rather than a wick? The `lost % of leg` column is
the one to sanity-check — if it reads 90% for a 2pt wobble, the grain
is too fine and the grain is the problem, not the threshold.
### 2026-08-20 — **DOWN**, 16 named of 17 legs

| structure | window | dir | bars | leg pts | lost pts | lost % of leg | verdict |
|---|---|---|---:|---:|---:|---:|---|
| V | 10:45–10:52 | DOWN | 7 | 34.75 | 12.5 | 36.0 | — |
| V | 10:52–10:54 | UP | 2 | 24.0 | 9.75 | 40.6 | — |
| BOX | 10:54–11:00 | DOWN | 6 | 24.75 | 25.5 | 103.0 | bos_bullish |
| V | 11:00–11:12 | UP | 12 | 52.5 | 12.75 | 24.3 | — |
| BOX | 11:12–11:17 | DOWN | 5 | 25.25 | 13.0 | 51.5 | — |
| BOX | 11:17–11:25 | UP | 8 | 16.0 | 28.25 | 176.6 | — |
| BOX _(sub-floor)_ | 11:25–11:26 | DOWN | 1 | 28.25 | 20.5 | 72.6 | — |
| BOX | 11:26–11:33 | UP | 7 | 23.25 | 21.75 | 93.5 | — |
| BOX | 11:33–11:36 | DOWN | 3 | 34.75 | 26.0 | 74.8 | — |
| V | 11:36–11:41 | DOWN | 5 | 32.0 | 12.5 | 39.1 | — |
| V | 11:41–11:48 | UP | 7 | 44.25 | 8.75 | 19.8 | — |
| V | 11:48–11:55 | DOWN | 7 | 22.75 | 8.75 | 38.5 | — |
| BOX | 11:55–12:00 | UP | 5 | 45.25 | 75.75 | 167.4 | choch_bearish |
| V | 12:00–12:09 | DOWN | 9 | 106.0 | 14.0 | 13.2 | — |
| BOX | 12:09–12:11 | UP | 2 | 17.5 | 15.75 | 90.0 | — |
| BOX | 12:11–12:13 | DOWN | 2 | 31.75 | 27.75 | 87.4 | bos_bearish |
| BOX | 12:13–12:16 | UP | 3 | 36.0 | 77.75 | 216.0 | — |

**Boxes: median event length 5 bars, median value lost 93.5% of the initial leg.**

**What to verify against the chart:** do the BOX rows land where you
see a real give-back rather than a wick? The `lost % of leg` column is
the one to sanity-check — if it reads 90% for a 2pt wobble, the grain
is too fine and the grain is the problem, not the threshold.
### 2026-08-21 — **UP**, 19 named of 20 legs

| structure | window | dir | bars | leg pts | lost pts | lost % of leg | verdict |
|---|---|---|---:|---:|---:|---:|---|
| BOX | 10:43–10:47 | DOWN | 4 | 19.5 | 10.5 | 53.8 | — |
| BOX | 10:47–10:52 | UP | 5 | 31.0 | 17.0 | 54.8 | — |
| BOX | 10:52–10:59 | DOWN | 7 | 11.0 | 24.5 | 222.7 | — |
| BOX | 10:59–11:06 | UP | 7 | 34.5 | 22.5 | 65.2 | — |
| V | 11:06–11:13 | DOWN | 7 | 42.25 | 12.5 | 29.6 | choch_bearish |
| BOX | 11:13–11:17 | UP | 4 | 11.75 | 10.0 | 85.1 | — |
| V | 11:17–11:20 | DOWN | 3 | 18.0 | 8.0 | 44.4 | bos_bearish |
| V | 11:20–11:30 | UP | 10 | 25.25 | 12.25 | 48.5 | — |
| V | 11:30–11:37 | DOWN | 7 | 23.0 | 9.75 | 42.4 | — |
| V | 11:37–11:40 | UP | 3 | 12.0 | 5.5 | 45.8 | — |
| BOX | 11:40–11:44 | DOWN | 4 | 10.5 | 8.0 | 76.2 | — |
| BOX | 11:44–11:48 | UP | 4 | 9.75 | 6.25 | 64.1 | — |
| BOX | 11:48–11:50 | DOWN | 2 | 8.75 | 5.25 | 60.0 | — |
| BOX | 11:50–11:57 | UP | 7 | 14.25 | 18.25 | 128.1 | — |
| V | 11:57–12:03 | DOWN | 6 | 36.75 | 15.75 | 42.9 | — |
| V | 12:03–12:05 | UP | 2 | 34.75 | 15.25 | 43.9 | — |
| BOX | 12:05–12:08 | DOWN | 3 | 19.75 | 11.25 | 57.0 | — |
| BOX | 12:08–12:11 | UP | 3 | 13.5 | 20.75 | 153.7 | — |
| V _(sub-floor)_ | 12:11–12:12 | DOWN | 1 | 20.75 | 6.0 | 28.9 | bos_bearish |
| V | 12:12–12:25 | UP | 13 | 65.0 | 18.25 | 28.1 | — |

**Boxes: median event length 4 bars, median value lost 65.2% of the initial leg.**

**What to verify against the chart:** do the BOX rows land where you
see a real give-back rather than a wick? The `lost % of leg` column is
the one to sanity-check — if it reads 90% for a 2pt wobble, the grain
is too fine and the grain is the problem, not the threshold.
### 2026-09-01 — **DOWN**, 18 named of 21 legs

| structure | window | dir | bars | leg pts | lost pts | lost % of leg | verdict |
|---|---|---|---:|---:|---:|---:|---|
| BOX | 10:46–10:53 | DOWN | 7 | 21.0 | 16.75 | 79.8 | — |
| BOX | 10:53–10:56 | UP | 3 | 17.5 | 12.25 | 70.0 | — |
| BOX | 10:56–11:00 | DOWN | 4 | 21.25 | 25.75 | 121.2 | — |
| V _(sub-floor)_ | 11:00–11:01 | UP | 1 | 25.75 | 12.0 | 46.6 | — |
| BOX | 11:01–11:04 | DOWN | 3 | 32.75 | 27.0 | 82.4 | — |
| V | 11:04–11:16 | UP | 12 | 32.75 | 16.25 | 49.6 | — |
| BOX | 11:16–11:18 | DOWN | 2 | 25.5 | 21.25 | 83.3 | — |
| V | 11:18–11:25 | UP | 7 | 47.25 | 11.75 | 24.9 | — |
| BOX | 11:25–11:29 | DOWN | 4 | 22.25 | 17.75 | 79.8 | — |
| V | 11:29–11:34 | UP | 5 | 27.75 | 13.75 | 49.5 | bos_bullish |
| V | 11:34–11:45 | DOWN | 11 | 44.75 | 19.75 | 44.1 | — |
| BOX | 11:45–11:47 | UP | 2 | 44.75 | 46.0 | 102.8 | — |
| V | 11:47–11:52 | DOWN | 5 | 65.75 | 18.25 | 27.8 | — |
| BOX | 11:52–11:55 | UP | 3 | 26.75 | 16.5 | 61.7 | — |
| BOX _(sub-floor)_ | 11:55–11:56 | DOWN | 1 | 16.5 | 13.5 | 81.8 | — |
| BOX | 11:56–12:00 | UP | 4 | 15.0 | 33.5 | 223.3 | bos_bearish |
| BOX _(sub-floor)_ | 12:00–12:01 | DOWN | 1 | 33.5 | 21.25 | 63.4 | — |
| BOX | 12:01–12:03 | UP | 2 | 24.75 | 19.5 | 78.8 | — |
| BOX | 12:03–12:05 | DOWN | 2 | 64.0 | 55.25 | 86.3 | — |
| V | 12:05–12:20 | UP | 15 | 79.0 | 27.5 | 34.8 | — |
| BOX | 12:20–12:24 | DOWN | 4 | 31.75 | 23.75 | 74.8 | — |

**Boxes: median event length 3.0 bars, median value lost 81.1% of the initial leg.**

**What to verify against the chart:** do the BOX rows land where you
see a real give-back rather than a wick? The `lost % of leg` column is
the one to sanity-check — if it reads 90% for a 2pt wobble, the grain
is too fine and the grain is the problem, not the threshold.
### 2026-09-02 — **UP**, 16 named of 19 legs

| structure | window | dir | bars | leg pts | lost pts | lost % of leg | verdict |
|---|---|---|---:|---:|---:|---:|---|
| BOX | 10:42–10:47 | DOWN | 5 | 21.25 | 23.5 | 110.6 | — |
| BOX _(sub-floor)_ | 10:47–10:51 | DOWN | 4 | 15.75 | 11.0 | 69.8 | — |
| BOX | 10:51–11:00 | UP | 9 | 32.0 | 23.25 | 72.7 | — |
| V | 11:00–11:05 | DOWN | 5 | 40.0 | 14.75 | 36.9 | — |
| V | 11:05–11:15 | UP | 10 | 46.25 | 18.5 | 40.0 | choch_bullish |
| BOX _(sub-floor)_ | 11:15–11:16 | DOWN | 1 | 18.5 | 14.5 | 78.4 | — |
| BOX _(sub-floor)_ | 11:16–11:21 | UP | 5 | 18.25 | 12.5 | 68.5 | — |
| BOX | 11:21–11:24 | DOWN | 3 | 21.0 | 23.75 | 113.1 | — |
| BOX | 11:24–11:26 | UP | 2 | 43.0 | 27.5 | 64.0 | — |
| V | 11:26–11:32 | DOWN | 6 | 51.75 | 23.0 | 44.4 | — |
| V | 11:32–11:35 | UP | 3 | 27.5 | 12.25 | 44.5 | — |
| BOX | 11:35–11:41 | DOWN | 6 | 31.75 | 17.5 | 55.1 | — |
| V | 11:41–11:49 | UP | 8 | 25.75 | 9.75 | 37.9 | — |
| BOX | 11:49–11:53 | DOWN | 4 | 25.5 | 21.5 | 84.3 | — |
| BOX | 11:53–11:59 | UP | 6 | 39.75 | 44.0 | 110.7 | bos_bullish |
| BOX | 11:59–12:02 | DOWN | 3 | 159.0 | 107.0 | 67.3 | — |
| V | 12:02–12:15 | UP | 13 | 192.5 | 18.5 | 9.6 | — |
| BOX | 12:15–12:19 | DOWN | 4 | 39.25 | 29.25 | 74.5 | — |
| V | 12:19–12:23 | UP | 4 | 34.75 | 14.25 | 41.0 | — |

**Boxes: median event length 4 bars, median value lost 74.5% of the initial leg.**

**What to verify against the chart:** do the BOX rows land where you
see a real give-back rather than a wick? The `lost % of leg` column is
the one to sanity-check — if it reads 90% for a 2pt wobble, the grain
is too fine and the grain is the problem, not the threshold.
### 2026-09-15 — **UP**, 20 named of 21 legs

| structure | window | dir | bars | leg pts | lost pts | lost % of leg | verdict |
|---|---|---|---:|---:|---:|---:|---|
| BOX | 10:52–10:58 | DOWN | 6 | 16.0 | 10.25 | 64.1 | — |
| BOX | 10:58–11:00 | UP | 2 | 19.5 | 10.0 | 51.3 | bos_bullish |
| BOX | 11:00–11:04 | DOWN | 4 | 19.0 | 10.0 | 52.6 | — |
| BOX | 11:04–11:11 | UP | 7 | 36.75 | 26.0 | 70.7 | bos_bullish |
| V | 11:11–11:17 | DOWN | 6 | 33.75 | 9.25 | 27.4 | — |
| BOX | 11:17–11:20 | UP | 3 | 20.75 | 11.5 | 55.4 | — |
| BOX | 11:20–11:22 | DOWN | 2 | 14.75 | 15.75 | 106.8 | — |
| V | 11:22–11:25 | UP | 3 | 21.75 | 9.5 | 43.7 | — |
| BOX | 11:25–11:27 | DOWN | 2 | 10.75 | 7.5 | 69.8 | — |
| BOX | 11:27–11:29 | UP | 2 | 12.5 | 7.25 | 58.0 | — |
| BOX | 11:29–11:31 | DOWN | 2 | 10.25 | 16.0 | 156.1 | — |
| BOX | 11:31–11:36 | UP | 5 | 22.75 | 12.25 | 53.8 | — |
| BOX _(sub-floor)_ | 11:36–11:37 | DOWN | 1 | 12.25 | 11.25 | 91.8 | — |
| BOX | 11:37–11:42 | UP | 5 | 12.75 | 14.5 | 113.7 | — |
| BOX | 11:42–11:48 | DOWN | 6 | 15.75 | 17.25 | 109.5 | — |
| V | 11:48–12:02 | UP | 14 | 59.75 | 18.25 | 30.5 | — |
| V | 12:02–12:05 | DOWN | 3 | 28.0 | 10.75 | 38.4 | — |
| V | 12:05–12:11 | UP | 6 | 33.25 | 13.75 | 41.4 | — |
| BOX | 12:11–12:17 | DOWN | 6 | 17.5 | 18.25 | 104.3 | — |
| BOX | 12:17–12:19 | UP | 2 | 19.25 | 13.75 | 71.4 | — |
| V | 12:19–12:27 | DOWN | 8 | 27.0 | 13.0 | 48.1 | — |

**Boxes: median event length 3.5 bars, median value lost 70.2% of the initial leg.**

**What to verify against the chart:** do the BOX rows land where you
see a real give-back rather than a wick? The `lost % of leg` column is
the one to sanity-check — if it reads 90% for a 2pt wobble, the grain
is too fine and the grain is the problem, not the threshold.

## Known limits

1. **The sub-floor count is a design choice, not a finding.** Legs under
   the floor are counted, never deleted, so nothing disappears.
2. **`box_pct` is uncalibrated.** It is published as a ladder. The only
   available calibration remains chart verification on named days.
3. **pyvsmc is pure price geometry** — no volume, no clock, no notion of
   what 'big' means today. The day-relative yardstick is the census's;
   this tool uses the *event's own leg* as the yardstick instead.
4. **Not a strategy.** It labels bars. It has no opinion about edges.

