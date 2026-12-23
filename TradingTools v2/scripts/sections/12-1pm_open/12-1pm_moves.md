# 12–1pm — major market moves

**Fundamentals. Large movements only, named day by day.**

| | |
|---|---|
| Engine | `shared/smc_events.py` (same legs as 11–12am tool 5) |
| Data | `replaydata.duckdb`, `bars_1min`, NQ |
| Population | **21/24** (3 rollover days excluded) |
| Scan | 11:40–13:00 · section **12:00–13:00** |
| Windows | 11:40–12:00 is lead-in context, kept but not measured |
| Size gate | share of the session's own 12–1pm range (ladder) |
| Length gate | minutes (ladder) |
| Coverage | **21/21** sessions with a complete 12:00–13:00 hour |

> **PROVISIONAL.** Every day below is a *named* day — falsification
> only, never calibration. **No cross-session claim is made yet**; the
> all-days scan is deliberately the LAST step, not the first.

## AT A GLANCE

| read this | value |
|---|---|
| legs clearing both gates | **84/231** legs |
| sessions with ≥1 major move | **21/21** sessions |
| concluded at the working default 60% | **66/84** major moves |
| concluded at 40% (user's original) | **77/84** major moves |

**Read first:** the ladder — a conclusion at 40% is a pause, at 60%+ it is a turn.

## What counts as a major move

Two independent gates. Both must pass. There is no scoring system —
a leg is major or it is not, and **a zero is a result.**

| Gate | Rule | Why |
|---|---|---|
| **Size** | leg travel ≥ a share of *this session's own* 12–1pm range | day-relative, so a violent afternoon and a quiet one are both measurable |
| **Length** | leg duration ≥ N minutes | a 60pt move in 2 minutes and a 20pt move in 25 are different animals |

The denominator is **never** an absolute point value and **never** a
percentage of price. Mixing those two anchors is the error recorded in
`../11-12am_open/docs/KNOWN_ISSUES.md` #2.

Micro-movements are never named. They do not repeat at the same place
at the same time, so there is nothing to validate — the ruling from
11–12am on 2026-09-29, carried over.

## 1. Summary at window=2, size ≥30%, ≥5 min

| | |
|---|---|
| sessions measured | **21/21** |
| legs found in 12–1pm | **231** |
| **legs clearing BOTH gates** | **84/231** |
| sessions with ≥1 major move | **21/21** |

## 2. Market direction per session

Both measures reported because they disagree — more UP legs can still
finish lower. Neither alone is the answer.

| date | dir | UP legs | DOWN legs | UP pts | DOWN pts | net pts | section range | net over hour |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 2026-07-30 | **UP** | 5 | 5 | 239.25 | 181.25 | 58.0 | 133.75 | 108.75 |
| 2026-08-03 | **DOWN** | 4 | 5 | 146.5 | 248.75 | -102.25 | 144.75 | -123.0 |
| 2026-08-04 | **UP** | 5 | 6 | 192.75 | 118.25 | 74.5 | 132.5 | 121.0 |
| 2026-08-06 | **UP** | 5 | 4 | 249.0 | 136.5 | 112.5 | 152.5 | -18.0 |
| 2026-08-07 | **UP** | 6 | 5 | 131.5 | 88.25 | 43.25 | 69.0 | 7.0 |
| 2026-08-10 | **DOWN** | 6 | 6 | 169.5 | 176.5 | -7.0 | 81.75 | -42.0 |
| 2026-08-12 | **UP** | 5 | 5 | 92.25 | 89.75 | 2.5 | 41.5 | 29.25 |
| 2026-08-13 | **UP** | 6 | 5 | 98.75 | 87.0 | 11.75 | 40.0 | -11.5 |
| 2026-08-14 | **DOWN** | 6 | 7 | 97.75 | 103.25 | -5.5 | 31.25 | 13.0 |
| 2026-08-17 | **DOWN** | 6 | 5 | 84.75 | 94.25 | -9.5 | 40.5 | -28.75 |
| 2026-08-18 | **UP** | 7 | 6 | 145.5 | 136.5 | 9.0 | 48.75 | 10.25 |
| 2026-08-19 | **DOWN** | 5 | 6 | 100.75 | 173.25 | -72.5 | 72.5 | 13.75 |
| 2026-08-20 | **DOWN** | 5 | 5 | 141.0 | 270.0 | -129.0 | 235.0 | -205.75 |
| 2026-08-21 | **UP** | 6 | 5 | 190.75 | 131.0 | 59.75 | 87.25 | 19.5 |
| 2026-09-01 | **UP** | 4 | 4 | 168.75 | 156.75 | 12.0 | 92.5 | -34.25 |
| 2026-09-02 | **UP** | 5 | 5 | 329.25 | 143.75 | 185.5 | 254.75 | 94.25 |
| 2026-09-15 | **DOWN** | 7 | 7 | 158.25 | 158.75 | -0.5 | 39.5 | 24.0 |
| 2026-11-24 | **UP** | 6 | 6 | 382.5 | 379.5 | 3.0 | 191.25 | -80.5 |
| 2026-11-25 | **UP** | 5 | 5 | 253.25 | 223.25 | 30.0 | 97.0 | 5.0 |
| 2026-11-26 | **DOWN** | 7 | 7 | 204.25 | 211.5 | -7.25 | 103.0 | 48.0 |
| 2026-11-27 | **UP** | 6 | 5 | 246.0 | 168.75 | 77.25 | 137.25 | 88.0 |

## 3. Size ladder — how many legs clear the gate

Length fixed at 5 min. Published as a ladder: a result that only holds
at one setting is a threshold artefact.

| size ≥ | major legs | of all legs | sessions with ≥1 |
|---:|---:|---:|---:|
| 20% | 102/231 | 44% | 21/21 |
| 30% | 84/231 | 36% | 21/21 |
| 40% | 54/231 | 23% | 20/21 |
| 50% | 36/231 | 16% | 18/21 |

## 4. Length ladder — how many legs clear the gate

Size fixed at 30%.

| ≥ min | major legs | of all legs | sessions with ≥1 |
|---:|---:|---:|---:|
| 3 min | 117/231 | 51% | 21/21 |
| 5 min | 84/231 | 36% | 21/21 |
| 10 min | 18/231 | 8% | 13/21 |
| 15 min | 4/231 | 2% | 4/21 |

## 5. Fractal window ladder

| window | legs | major legs | sessions with ≥1 |
|---:|---:|---:|---:|
| 2 | 231 | 84/231 | 21/21 |
| 3 | 163 | 81/163 | 21/21 |
| 5 | 105 | 67/105 | 20/21 |

## 6. Per-session detail — the major moves only

### 2026-07-30 — **UP**, 133.75 pt range, 108.75 pt net

| # | leg | dir | min | pts | size % of section |
|---:|---|---|---:|---:|---:|
| 1 | 12:13–12:18 | UP | 6 | 47.75 | 35.7 |
| 2 | 12:22–12:28 | UP | 7 | 60.0 | 44.9 |
| 3 | 12:28–12:33 | DOWN | 6 | 57.5 | 43.0 |
| 4 | 12:33–12:39 | UP | 7 | 55.0 | 41.1 |
| 5 | 12:42–12:51 | UP | 10 | 51.0 | 38.1 |

### 2026-08-03 — **DOWN**, 144.75 pt range, -123.0 pt net

| # | leg | dir | min | pts | size % of section |
|---:|---|---|---:|---:|---:|
| 1 | 12:07–12:18 | UP | 12 | 48.0 | 33.2 |
| 2 | 12:21–12:30 | DOWN | 10 | 45.25 | 31.3 |
| 3 | 12:30–12:35 | UP | 6 | 47.0 | 32.5 |
| 4 | 12:35–12:41 | DOWN | 7 | 62.75 | 43.4 |
| 5 | 12:45–12:56 | DOWN | 12 | 75.5 | 52.2 |

### 2026-08-04 — **UP**, 132.5 pt range, 121.0 pt net

| # | leg | dir | min | pts | size % of section |
|---:|---|---|---:|---:|---:|
| 1 | 12:41–12:52 | UP | 12 | 95.5 | 72.1 |

### 2026-08-06 — **UP**, 152.5 pt range, -18.0 pt net

| # | leg | dir | min | pts | size % of section |
|---:|---|---|---:|---:|---:|
| 1 | 12:07–12:20 | UP | 14 | 98.25 | 64.4 |
| 2 | 12:23–12:31 | UP | 9 | 60.25 | 39.5 |
| 3 | 12:46–12:53 | DOWN | 8 | 74.5 | 48.9 |

### 2026-08-07 — **UP**, 69.0 pt range, 7.0 pt net

| # | leg | dir | min | pts | size % of section |
|---:|---|---|---:|---:|---:|
| 1 | 12:22–12:29 | UP | 8 | 29.25 | 42.4 |
| 2 | 12:31–12:37 | UP | 7 | 26.5 | 38.4 |
| 3 | 12:38–12:44 | UP | 7 | 23.75 | 34.4 |

### 2026-08-10 — **DOWN**, 81.75 pt range, -42.0 pt net

| # | leg | dir | min | pts | size % of section |
|---:|---|---|---:|---:|---:|
| 1 | 12:12–12:16 | UP | 5 | 31.75 | 38.8 |
| 2 | 12:25–12:30 | UP | 6 | 46.25 | 56.6 |
| 3 | 12:30–12:38 | DOWN | 9 | 29.5 | 36.1 |
| 4 | 12:49–12:57 | UP | 9 | 32.0 | 39.1 |

### 2026-08-12 — **UP**, 41.5 pt range, 29.25 pt net

| # | leg | dir | min | pts | size % of section |
|---:|---|---|---:|---:|---:|
| 1 | 12:03–12:09 | UP | 7 | 21.5 | 51.8 |
| 2 | 12:09–12:19 | DOWN | 11 | 31.25 | 75.3 |
| 3 | 12:20–12:24 | DOWN | 5 | 13.0 | 31.3 |
| 4 | 12:25–12:30 | DOWN | 6 | 13.5 | 32.5 |
| 5 | 12:30–12:34 | UP | 5 | 18.75 | 45.2 |
| 6 | 12:40–12:50 | DOWN | 11 | 13.0 | 31.3 |

### 2026-08-13 — **UP**, 40.0 pt range, -11.5 pt net

| # | leg | dir | min | pts | size % of section |
|---:|---|---|---:|---:|---:|
| 1 | 12:06–12:19 | DOWN | 14 | 30.25 | 75.6 |
| 2 | 12:34–12:38 | UP | 5 | 29.0 | 72.5 |
| 3 | 12:45–12:50 | DOWN | 6 | 27.75 | 69.4 |
| 4 | 12:50–12:57 | UP | 8 | 19.25 | 48.1 |

### 2026-08-14 — **DOWN**, 31.25 pt range, 13.0 pt net

| # | leg | dir | min | pts | size % of section |
|---:|---|---|---:|---:|---:|
| 1 | 12:12–12:16 | DOWN | 5 | 14.0 | 44.8 |
| 2 | 12:16–12:20 | UP | 5 | 9.75 | 31.2 |
| 3 | 12:21–12:27 | UP | 7 | 13.0 | 41.6 |
| 4 | 12:27–12:31 | DOWN | 5 | 15.75 | 50.4 |
| 5 | 12:31–12:37 | UP | 7 | 20.25 | 64.8 |
| 6 | 12:40–12:52 | UP | 13 | 31.25 | 100.0 |

### 2026-08-17 — **DOWN**, 40.5 pt range, -28.75 pt net

| # | leg | dir | min | pts | size % of section |
|---:|---|---|---:|---:|---:|
| 1 | 12:04–12:09 | UP | 6 | 17.0 | 42.0 |
| 2 | 12:09–12:19 | DOWN | 11 | 40.0 | 98.8 |
| 3 | 12:19–12:25 | UP | 7 | 21.5 | 53.1 |
| 4 | 12:35–12:49 | UP | 15 | 18.0 | 44.4 |
| 5 | 12:49–12:53 | DOWN | 5 | 19.25 | 47.5 |

### 2026-08-18 — **UP**, 48.75 pt range, 10.25 pt net

| # | leg | dir | min | pts | size % of section |
|---:|---|---|---:|---:|---:|
| 1 | 12:13–12:20 | UP | 8 | 17.25 | 35.4 |
| 2 | 12:26–12:33 | DOWN | 8 | 31.75 | 65.1 |
| 3 | 12:40–12:48 | UP | 9 | 48.75 | 100.0 |
| 4 | 12:48–12:54 | DOWN | 7 | 30.75 | 63.1 |

### 2026-08-19 — **DOWN**, 72.5 pt range, 13.75 pt net

| # | leg | dir | min | pts | size % of section |
|---:|---|---|---:|---:|---:|
| 1 | 12:21–12:27 | UP | 7 | 29.75 | 41.0 |
| 2 | 12:27–12:34 | DOWN | 8 | 48.5 | 66.9 |
| 3 | 12:37–12:43 | DOWN | 7 | 23.5 | 32.4 |

### 2026-08-20 — **DOWN**, 235.0 pt range, -205.75 pt net

| # | leg | dir | min | pts | size % of section |
|---:|---|---|---:|---:|---:|
| 1 | 12:16–12:30 | DOWN | 15 | 80.75 | 34.4 |
| 2 | 12:40–12:48 | DOWN | 9 | 81.75 | 34.8 |

### 2026-08-21 — **UP**, 87.25 pt range, 19.5 pt net

| # | leg | dir | min | pts | size % of section |
|---:|---|---|---:|---:|---:|
| 1 | 12:12–12:25 | UP | 14 | 65.0 | 74.5 |
| 2 | 12:36–12:41 | DOWN | 6 | 33.5 | 38.4 |
| 3 | 12:44–12:50 | DOWN | 7 | 32.0 | 36.7 |

### 2026-09-01 — **UP**, 92.5 pt range, -34.25 pt net

| # | leg | dir | min | pts | size % of section |
|---:|---|---|---:|---:|---:|
| 1 | 12:05–12:20 | UP | 16 | 79.0 | 85.4 |
| 2 | 12:20–12:24 | DOWN | 5 | 31.75 | 34.3 |
| 3 | 12:24–12:30 | UP | 7 | 35.75 | 38.6 |
| 4 | 12:34–12:39 | UP | 6 | 33.25 | 35.9 |
| 5 | 12:39–12:48 | DOWN | 10 | 37.25 | 40.3 |

### 2026-09-02 — **UP**, 254.75 pt range, 94.25 pt net

| # | leg | dir | min | pts | size % of section |
|---:|---|---|---:|---:|---:|
| 1 | 12:02–12:15 | UP | 14 | 192.5 | 75.6 |

### 2026-09-15 — **DOWN**, 39.5 pt range, 24.0 pt net

| # | leg | dir | min | pts | size % of section |
|---:|---|---|---:|---:|---:|
| 1 | 12:05–12:11 | UP | 7 | 33.25 | 84.2 |
| 2 | 12:11–12:17 | DOWN | 7 | 17.5 | 44.3 |
| 3 | 12:19–12:27 | DOWN | 9 | 27.0 | 68.4 |
| 4 | 12:28–12:32 | DOWN | 5 | 25.5 | 64.6 |
| 5 | 12:35–12:40 | DOWN | 6 | 22.25 | 56.3 |
| 6 | 12:40–12:47 | UP | 8 | 29.0 | 73.4 |

### 2026-11-24 — **UP**, 191.25 pt range, -80.5 pt net

| # | leg | dir | min | pts | size % of section |
|---:|---|---|---:|---:|---:|
| 1 | 12:03–12:07 | UP | 5 | 66.0 | 34.5 |
| 2 | 12:07–12:21 | DOWN | 15 | 130.75 | 68.4 |
| 3 | 12:39–12:45 | UP | 7 | 105.0 | 54.9 |
| 4 | 12:47–12:54 | UP | 8 | 58.5 | 30.6 |

### 2026-11-25 — **UP**, 97.0 pt range, 5.0 pt net

| # | leg | dir | min | pts | size % of section |
|---:|---|---|---:|---:|---:|
| 1 | 12:08–12:16 | UP | 9 | 49.0 | 50.5 |
| 2 | 12:16–12:21 | DOWN | 6 | 49.0 | 50.5 |
| 3 | 12:21–12:27 | UP | 7 | 71.0 | 73.2 |
| 4 | 12:27–12:32 | DOWN | 6 | 39.25 | 40.5 |
| 5 | 12:32–12:37 | UP | 6 | 65.25 | 67.3 |
| 6 | 12:37–12:42 | DOWN | 6 | 59.75 | 61.6 |

### 2026-11-26 — **DOWN**, 103.0 pt range, 48.0 pt net

| # | leg | dir | min | pts | size % of section |
|---:|---|---|---:|---:|---:|
| 1 | 12:08–12:12 | DOWN | 5 | 53.5 | 51.9 |
| 2 | 12:12–12:19 | UP | 8 | 50.25 | 48.8 |
| 3 | 12:19–12:25 | DOWN | 7 | 32.0 | 31.1 |
| 4 | 12:29–12:35 | DOWN | 7 | 37.5 | 36.4 |
| 5 | 12:35–12:41 | UP | 7 | 52.0 | 50.5 |

### 2026-11-27 — **UP**, 137.25 pt range, 88.0 pt net

| # | leg | dir | min | pts | size % of section |
|---:|---|---|---:|---:|---:|
| 1 | 12:10–12:18 | UP | 9 | 97.75 | 71.2 |
| 2 | 12:26–12:30 | DOWN | 5 | 43.25 | 31.5 |
| 3 | 12:30–12:36 | UP | 7 | 45.5 | 33.2 |


## 7. The conclusion rule — when is a major move over?

> **The user's rule:** *"if at least 40% of the first movement is**
> **consumed, it can be considered the reset and conclusion of that**
> **first measurement."*

> **Then refined:** 40% is not a hard rule — it is *"just a high**
> **enough % so it doesn't get confused for a ladder structure."***

That refinement is the real constraint, and it is a genuine one.
`shared/smc_events.COUNTER_LEG_LADDER` sits at **0.40 / 0.50 / 0.60 /
0.75**: a counter-leg at 0.40–0.50 of its neighbours' size is a **pause**
between staircase steps, and only at 0.60+ is it a real turn. So a 40%
conclusion threshold lands exactly on the ambiguous edge, and will
count pauses as conclusions. It is therefore published as a **ladder**,
never one value, printed next to the counter-leg ladder so the overlap
is visible rather than hidden.

### Two readings, never mixed

| field | what concludes the move | a 2-minute wick |
|---|---|---|
| `concluded` | **any** adverse excursion vs the move's own size | ✅ counts |
| `concluded_by_major` | only an **opposing major move** | ❌ cannot |

Conflating these is how a wick becomes a conclusion — the same class
of error as `E7_SECTION_WIPE` vs `E7_WIPE` in 11–12am. Both are
reported; neither is the answer alone.

### The ladder

At window=2, size ≥30%, ≥5 min. **21** sessions.

| consumed ≥ | concluded (adverse) | concluded (by a major move) | still being given back at 13:00 |
|---:|---:|---:|---:|
| 40%  ← user's original 40% | 77/84 | 9/84 | 7/84 |
| 50% | 72/84 | 9/84 | 12/84 |
| 60%  ← **working default** | 66/84 | 9/84 | 18/84 |
| 67% | 59/84 | 6/84 | 25/84 |
| 80% | 54/84 | 5/84 | 30/84 |

`84` is every major move across all measured sessions — the
denominator, stated once and used throughout.

### Per-session: how many major moves, and how many concluded

| date | major moves | concluded | by a major move | still given back |
|---|---:|---:|---:|---:|
| 2026-07-30 | 5 | 4 | 1 | 1 |
| 2026-08-03 | 5 | 3 | 0 | 2 |
| 2026-08-04 | 1 | 0 | 0 | 1 |
| 2026-08-06 | 3 | 1 | 0 | 2 |
| 2026-08-07 | 3 | 3 | 0 | 0 |
| 2026-08-10 | 4 | 3 | 1 | 1 |
| 2026-08-12 | 6 | 6 | 2 | 0 |
| 2026-08-13 | 4 | 4 | 1 | 0 |
| 2026-08-14 | 6 | 5 | 0 | 1 |
| 2026-08-17 | 5 | 4 | 0 | 1 |
| 2026-08-18 | 4 | 4 | 1 | 0 |
| 2026-08-19 | 3 | 2 | 0 | 1 |
| 2026-08-20 | 2 | 0 | 0 | 2 |
| 2026-08-21 | 3 | 1 | 0 | 2 |
| 2026-09-01 | 5 | 4 | 0 | 1 |
| 2026-09-02 | 1 | 0 | 0 | 1 |
| 2026-09-15 | 6 | 6 | 2 | 0 |
| 2026-11-24 | 4 | 3 | 0 | 1 |
| 2026-11-25 | 6 | 6 | 1 | 0 |
| 2026-11-26 | 5 | 5 | 0 | 0 |
| 2026-11-27 | 3 | 2 | 0 | 1 |

**Moves per session:** median **4**, range **1–6**.

**Your expectation was 2–4 per day.** Observed median **4** — inside that band.

### Every major move, with its conclusion

| date | leg | dir | min | pts | consumed pt | consumed % | concluded | by major |
|---|---|---|---:|---:|---:|---:|:--:|:--:|
| 2026-07-30 | 12:13–12:18 | UP | 6 | 47.75 | 32.75 | 68.6 | **YES** | YES |
| 2026-07-30 | 12:22–12:28 | UP | 7 | 60.0 | 57.5 | 95.8 | **YES** | no |
| 2026-07-30 | 12:28–12:33 | DOWN | 6 | 57.5 | 73.0 | 127.0 | **YES** | no |
| 2026-07-30 | 12:33–12:39 | UP | 7 | 55.0 | 39.0 | 70.9 | **YES** | no |
| 2026-07-30 | 12:42–12:51 | UP | 10 | 51.0 | 19.5 | 38.2 | no | no |
| 2026-08-03 | 12:07–12:18 | UP | 12 | 48.0 | 110.25 | 229.7 | **YES** | no |
| 2026-08-03 | 12:21–12:30 | DOWN | 10 | 45.25 | 47.0 | 103.9 | **YES** | no |
| 2026-08-03 | 12:30–12:35 | UP | 6 | 47.0 | 109.75 | 233.5 | **YES** | no |
| 2026-08-03 | 12:35–12:41 | DOWN | 7 | 62.75 | 28.5 | 45.4 | no | no |
| 2026-08-03 | 12:45–12:56 | DOWN | 12 | 75.5 | 20.5 | 27.2 | no | no |
| 2026-08-04 | 12:41–12:52 | UP | 12 | 95.5 | 23.75 | 24.9 | no | no |
| 2026-08-06 | 12:07–12:20 | UP | 14 | 98.25 | 24.5 | 24.9 | no | no |
| 2026-08-06 | 12:23–12:31 | UP | 9 | 60.25 | 65.75 | 109.1 | **YES** | no |
| 2026-08-06 | 12:46–12:53 | DOWN | 8 | 74.5 | 38.75 | 52.0 | no | no |
| 2026-08-07 | 12:22–12:29 | UP | 8 | 29.25 | 62.25 | 212.8 | **YES** | no |
| 2026-08-07 | 12:31–12:37 | UP | 7 | 26.5 | 69.0 | 260.4 | **YES** | no |
| 2026-08-07 | 12:38–12:44 | UP | 7 | 23.75 | 68.0 | 286.3 | **YES** | no |
| 2026-08-10 | 12:12–12:16 | UP | 5 | 31.75 | 38.0 | 119.7 | **YES** | no |
| 2026-08-10 | 12:25–12:30 | UP | 6 | 46.25 | 74.75 | 161.6 | **YES** | no |
| 2026-08-10 | 12:30–12:38 | DOWN | 9 | 29.5 | 18.5 | 62.7 | **YES** | YES |
| 2026-08-10 | 12:49–12:57 | UP | 9 | 32.0 | 18.25 | 57.0 | no | no |
| 2026-08-12 | 12:03–12:09 | UP | 7 | 21.5 | 32.75 | 152.3 | **YES** | YES |
| 2026-08-12 | 12:09–12:19 | DOWN | 11 | 31.25 | 40.0 | 128.0 | **YES** | no |
| 2026-08-12 | 12:20–12:24 | DOWN | 5 | 13.0 | 41.5 | 319.2 | **YES** | no |
| 2026-08-12 | 12:25–12:30 | DOWN | 6 | 13.5 | 40.75 | 301.9 | **YES** | no |
| 2026-08-12 | 12:30–12:34 | UP | 5 | 18.75 | 19.0 | 101.3 | **YES** | YES |
| 2026-08-12 | 12:40–12:50 | DOWN | 11 | 13.0 | 27.75 | 213.5 | **YES** | no |
| 2026-08-13 | 12:06–12:19 | DOWN | 14 | 30.25 | 38.0 | 125.6 | **YES** | YES |
| 2026-08-13 | 12:34–12:38 | UP | 5 | 29.0 | 18.5 | 63.8 | **YES** | no |
| 2026-08-13 | 12:45–12:50 | DOWN | 6 | 27.75 | 19.25 | 69.4 | **YES** | no |
| 2026-08-13 | 12:50–12:57 | UP | 8 | 19.25 | 19.25 | 100.0 | **YES** | no |
| 2026-08-14 | 12:12–12:16 | DOWN | 5 | 14.0 | 23.25 | 166.1 | **YES** | no |
| 2026-08-14 | 12:16–12:20 | UP | 5 | 9.75 | 17.75 | 182.1 | **YES** | no |
| 2026-08-14 | 12:21–12:27 | UP | 7 | 13.0 | 18.0 | 138.5 | **YES** | no |
| 2026-08-14 | 12:27–12:31 | DOWN | 5 | 15.75 | 29.0 | 184.1 | **YES** | no |
| 2026-08-14 | 12:31–12:37 | UP | 7 | 20.25 | 22.5 | 111.1 | **YES** | no |
| 2026-08-14 | 12:40–12:52 | UP | 13 | 31.25 | 12.75 | 40.8 | no | no |
| 2026-08-17 | 12:04–12:09 | UP | 6 | 17.0 | 40.5 | 238.2 | **YES** | no |
| 2026-08-17 | 12:09–12:19 | DOWN | 11 | 40.0 | 24.25 | 60.6 | **YES** | no |
| 2026-08-17 | 12:19–12:25 | UP | 7 | 21.5 | 22.0 | 102.3 | **YES** | no |
| 2026-08-17 | 12:35–12:49 | UP | 15 | 18.0 | 24.75 | 137.5 | **YES** | no |
| 2026-08-17 | 12:49–12:53 | DOWN | 5 | 19.25 | 8.5 | 44.2 | no | no |
| 2026-08-18 | 12:13–12:20 | UP | 8 | 17.25 | 47.0 | 272.5 | **YES** | YES |
| 2026-08-18 | 12:26–12:33 | DOWN | 8 | 31.75 | 37.5 | 118.1 | **YES** | no |
| 2026-08-18 | 12:40–12:48 | UP | 9 | 48.75 | 30.75 | 63.1 | **YES** | no |
| 2026-08-18 | 12:48–12:54 | DOWN | 7 | 30.75 | 19.5 | 63.4 | **YES** | no |
| 2026-08-19 | 12:21–12:27 | UP | 7 | 29.75 | 54.75 | 184.0 | **YES** | no |
| 2026-08-19 | 12:27–12:34 | DOWN | 8 | 48.5 | 25.25 | 52.1 | no | no |
| 2026-08-19 | 12:37–12:43 | DOWN | 7 | 23.5 | 30.0 | 127.7 | **YES** | no |
| 2026-08-20 | 12:16–12:30 | DOWN | 15 | 80.75 | 35.5 | 44.0 | no | no |
| 2026-08-20 | 12:40–12:48 | DOWN | 9 | 81.75 | 25.25 | 30.9 | no | no |
| 2026-08-21 | 12:12–12:25 | UP | 14 | 65.0 | 27.25 | 41.9 | no | no |
| 2026-08-21 | 12:36–12:41 | DOWN | 6 | 33.5 | 27.0 | 80.6 | **YES** | no |
| 2026-08-21 | 12:44–12:50 | DOWN | 7 | 32.0 | 11.0 | 34.4 | no | no |
| 2026-09-01 | 12:05–12:20 | UP | 16 | 79.0 | 59.75 | 75.6 | **YES** | no |
| 2026-09-01 | 12:20–12:24 | DOWN | 5 | 31.75 | 45.25 | 142.5 | **YES** | no |
| 2026-09-01 | 12:24–12:30 | UP | 7 | 35.75 | 63.75 | 178.3 | **YES** | no |
| 2026-09-01 | 12:34–12:39 | UP | 6 | 33.25 | 73.25 | 220.3 | **YES** | no |
| 2026-09-01 | 12:39–12:48 | DOWN | 10 | 37.25 | 20.75 | 55.7 | no | no |
| 2026-09-02 | 12:02–12:15 | UP | 14 | 192.5 | 39.25 | 20.4 | no | no |
| 2026-09-15 | 12:05–12:11 | UP | 7 | 33.25 | 37.75 | 113.5 | **YES** | YES |
| 2026-09-15 | 12:11–12:17 | DOWN | 7 | 17.5 | 19.25 | 110.0 | **YES** | YES |
| 2026-09-15 | 12:19–12:27 | DOWN | 9 | 27.0 | 22.0 | 81.5 | **YES** | no |
| 2026-09-15 | 12:28–12:32 | DOWN | 5 | 25.5 | 34.5 | 135.3 | **YES** | no |
| 2026-09-15 | 12:35–12:40 | DOWN | 6 | 22.25 | 31.75 | 142.7 | **YES** | no |
| 2026-09-15 | 12:40–12:47 | UP | 8 | 29.0 | 18.0 | 62.1 | **YES** | no |
| 2026-11-24 | 12:03–12:07 | UP | 5 | 66.0 | 130.75 | 198.1 | **YES** | no |
| 2026-11-24 | 12:07–12:21 | DOWN | 15 | 130.75 | 117.75 | 90.1 | **YES** | no |
| 2026-11-24 | 12:39–12:45 | UP | 7 | 105.0 | 53.5 | 51.0 | no | no |
| 2026-11-24 | 12:47–12:54 | UP | 8 | 58.5 | 50.0 | 85.5 | **YES** | no |
| 2026-11-25 | 12:08–12:16 | UP | 9 | 49.0 | 49.0 | 100.0 | **YES** | YES |
| 2026-11-25 | 12:16–12:21 | DOWN | 6 | 49.0 | 97.0 | 198.0 | **YES** | no |
| 2026-11-25 | 12:21–12:27 | UP | 7 | 71.0 | 45.5 | 64.1 | **YES** | no |
| 2026-11-25 | 12:27–12:32 | DOWN | 6 | 39.25 | 65.25 | 166.2 | **YES** | no |
| 2026-11-25 | 12:32–12:37 | UP | 6 | 65.25 | 71.5 | 109.6 | **YES** | no |
| 2026-11-25 | 12:37–12:42 | DOWN | 6 | 59.75 | 41.5 | 69.5 | **YES** | no |
| 2026-11-26 | 12:08–12:12 | DOWN | 5 | 53.5 | 67.75 | 126.6 | **YES** | no |
| 2026-11-26 | 12:12–12:19 | UP | 8 | 50.25 | 41.0 | 81.6 | **YES** | no |
| 2026-11-26 | 12:19–12:25 | DOWN | 7 | 32.0 | 49.5 | 154.7 | **YES** | no |
| 2026-11-26 | 12:29–12:35 | DOWN | 7 | 37.5 | 58.5 | 156.0 | **YES** | no |
| 2026-11-26 | 12:35–12:41 | UP | 7 | 52.0 | 43.5 | 83.7 | **YES** | no |
| 2026-11-27 | 12:10–12:18 | UP | 9 | 97.75 | 54.25 | 55.5 | no | no |
| 2026-11-27 | 12:26–12:30 | DOWN | 5 | 43.25 | 93.75 | 216.8 | **YES** | no |
| 2026-11-27 | 12:30–12:36 | UP | 7 | 45.5 | 38.75 | 85.2 | **YES** | no |

## What to verify against the chart

- Do the flagged legs land where you see a genuinely large move?
- **Direction first** — if the flagged moves disagree with the chart's
  direction, the leg detection is wrong, not the threshold.
- Is a 3-minute 60pt spike a major move or a wick? The length ladder
  exists precisely because that call is a judgement, not a fact.
- Any move you would call major that is missing here is a **grain**
  problem, not a threshold problem. Do not fix it by lowering a gate.

## Known limits

1. **No cross-session result yet.** By design — the scan is last.
2. **Legs are retrospective.** SMC BOS/CHOCH adds a causal verdict
   (`shared/smc_pyvsmc_package.py`); that is the next tool, not this one.
3. **No outcome grading beyond give-back.** Whether a major move is
   later given back is Event 7's question, and `shared/consumption.py`
   does **not** answer it: that module grades ONE wide 10:40–12:00
   event capped at 100% consumption, while this study grades per-leg
   12:00–13:00 major moves with no cap. Different question, different
   unit — reuse is not available, and this section must not claim it.
4. **Pure price geometry.** No volume, no news, no session context.
5. **Not a strategy.** It labels bars. It has no opinion about edges.

