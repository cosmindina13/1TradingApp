# Tool 5 — `event_1100_structures` — SMC-defined boxes / V / ladders

**SMC decides structure. The atom census is the record, not the authority.**

**Status: ANALYSIS TOOL, not a standing report — deploy for a requested day instead of reading all sessions.**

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

Full per-session detail for every session is in `findings/event_1100_structures.json`; request a date and it will be rendered on demand.

## Known limits

1. **The sub-floor count is a design choice, not a finding.** Legs under
   the floor are counted, never deleted, so nothing disappears.
2. **`box_pct` is uncalibrated.** It is published as a ladder. The only
   available calibration remains chart verification on named days.
3. **pyvsmc is pure price geometry** — no volume, no clock, no notion of
   what 'big' means today. The day-relative yardstick is the census's;
   this tool uses the *event's own leg* as the yardstick instead.
4. **Not a strategy.** It labels bars. It has no opinion about edges.

