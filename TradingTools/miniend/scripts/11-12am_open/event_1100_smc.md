# Tool 3 — `event_1100_smc` — structure breaks (BOS / CHOCH)

**Independent of the atom census. Shares no threshold with it.**

| | |
|---|---|
| Engine | `pyvsmc` 0.3.7 (MIT) via `shared/smc_structure.py` |
| Data | `replaydata.duckdb`, `bars_1min`, NQ, 10:40–12:30 |
| Window | 10:40–12:30 scan, 11:00–12:00 tagged as in-frame |
| Break rule | `close` — a level must be **closed** through, not wicked |
| Scale knob | `window_size` (fractal lookback) |

## Why this tool exists at all

Every other tool in this section is **retrospective** — it describes a
stretch of bars *after* the fact. This one reports the **bar at which
the market actually broke structure**, which is the only signal we have
that answers "is a leg starting right now?"

That was the open problem in `what_i_noticed.md` §5. If these breaks
land where the turn is visible on the chart, the retrospective tools
gain a real-time trigger. If they do not, we drop the idea.

> **This is a test of that idea, not a finding.** n is small and every
> day here is a *named* example day — falsification only.

## 2026-07-30

- 110 bars, 10:40–12:30

### Rate across the fractal window ladder

| window | swings | BOS bull | BOS bear | CHOCH bull | CHOCH bear | total | in-frame |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 45 | 5 | 1 | 3 | 2 | 11 | 6 |
| 2 | 31 | 5 | 1 | 2 | 1 | 9 | 5 |
| 3 | 24 | 6 | 1 | 1 | 0 | 8 | 4 |
| 5 | 16 | 3 | 1 | 1 | 0 | 5 | 1 |

Larger `window` = coarser structure. Read the whole ladder, not one row.

`in-frame` column: **Y** = the break happened between 11:00 and 12:00,
inside the section we actually measure. **.** = it happened in the scan
context (10:40-11:00 or 12:00-12:30), outside the section but kept so you
can see what led into it.

<details><summary>Every break at window=2, in time order</summary>

| # | time | event | level | in-frame |
|---:|---|---|---:|---|
| 1 | 10:58 | BOS bear | 27539.25 | . |
| 2 | 11:05 | CHOCH bull | 27524.75 | Y |
| 3 | 11:17 | BOS bull | 27565.00 | Y |
| 4 | 11:26 | BOS bull | 27617.50 | Y |
| 5 | 11:40 | BOS bull | 27633.00 | Y |
| 6 | 11:53 | CHOCH bear | 27628.50 | Y |
| 7 | 12:03 | CHOCH bull | 27649.00 | . |
| 8 | 12:17 | BOS bull | 27687.50 | . |
| 9 | 12:25 | BOS bull | 27702.75 | . |

</details>

## 2026-08-03

- 110 bars, 10:40–12:30

### Rate across the fractal window ladder

| window | swings | BOS bull | BOS bear | CHOCH bull | CHOCH bear | total | in-frame |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 56 | 3 | 7 | 2 | 2 | 14 | 6 |
| 2 | 31 | 1 | 6 | 3 | 3 | 13 | 6 |
| 3 | 16 | 1 | 5 | 2 | 2 | 10 | 5 |
| 5 | 11 | 0 | 3 | 1 | 1 | 5 | 4 |

Larger `window` = coarser structure. Read the whole ladder, not one row.

`in-frame` column: **Y** = the break happened between 11:00 and 12:00,
inside the section we actually measure. **.** = it happened in the scan
context (10:40-11:00 or 12:00-12:30), outside the section but kept so you
can see what led into it.

<details><summary>Every break at window=2, in time order</summary>

| # | time | event | level | in-frame |
|---:|---|---|---:|---|
| 1 | 10:50 | BOS bear | 28543.50 | . |
| 2 | 10:58 | CHOCH bull | 28560.25 | . |
| 3 | 11:14 | CHOCH bear | 28529.00 | Y |
| 4 | 11:17 | BOS bear | 28529.00 | Y |
| 5 | 11:20 | BOS bear | 28520.00 | Y |
| 6 | 11:24 | BOS bear | 28496.50 | Y |
| 7 | 11:34 | CHOCH bull | 28512.00 | Y |
| 8 | 11:55 | BOS bull | 28536.50 | Y |
| 9 | 12:00 | CHOCH bear | 28514.00 | . |
| 10 | 12:06 | BOS bear | 28481.00 | . |
| 11 | 12:17 | CHOCH bull | 28504.00 | . |
| 12 | 12:25 | CHOCH bear | 28486.75 | . |
| 13 | 12:27 | BOS bear | 28486.75 | . |

</details>

## 2026-08-04

- 110 bars, 10:40–12:30

### Rate across the fractal window ladder

| window | swings | BOS bull | BOS bear | CHOCH bull | CHOCH bear | total | in-frame |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 51 | 5 | 2 | 2 | 2 | 11 | 5 |
| 2 | 27 | 3 | 1 | 1 | 1 | 6 | 4 |
| 3 | 18 | 3 | 0 | 1 | 1 | 5 | 3 |
| 5 | 12 | 3 | 0 | 1 | 1 | 5 | 3 |

Larger `window` = coarser structure. Read the whole ladder, not one row.

`in-frame` column: **Y** = the break happened between 11:00 and 12:00,
inside the section we actually measure. **.** = it happened in the scan
context (10:40-11:00 or 12:00-12:30), outside the section but kept so you
can see what led into it.

<details><summary>Every break at window=2, in time order</summary>

| # | time | event | level | in-frame |
|---:|---|---|---:|---|
| 1 | 11:06 | BOS bull | 29088.00 | Y |
| 2 | 11:34 | CHOCH bear | 29094.00 | Y |
| 3 | 11:36 | BOS bear | 29094.00 | Y |
| 4 | 11:44 | CHOCH bull | 29108.00 | Y |
| 5 | 12:19 | BOS bull | 29150.00 | . |
| 6 | 12:28 | BOS bull | 29167.00 | . |

</details>

## 2026-08-06

- 110 bars, 10:40–12:30

### Rate across the fractal window ladder

| window | swings | BOS bull | BOS bear | CHOCH bull | CHOCH bear | total | in-frame |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 41 | 5 | 3 | 4 | 4 | 16 | 9 |
| 2 | 27 | 4 | 0 | 4 | 4 | 12 | 8 |
| 3 | 16 | 2 | 2 | 1 | 1 | 6 | 2 |
| 5 | 9 | 0 | 2 | 1 | 0 | 3 | 1 |

Larger `window` = coarser structure. Read the whole ladder, not one row.

`in-frame` column: **Y** = the break happened between 11:00 and 12:00,
inside the section we actually measure. **.** = it happened in the scan
context (10:40-11:00 or 12:00-12:30), outside the section but kept so you
can see what led into it.

<details><summary>Every break at window=2, in time order</summary>

| # | time | event | level | in-frame |
|---:|---|---|---:|---|
| 1 | 10:47 | BOS bull | 29499.75 | . |
| 2 | 10:54 | BOS bull | 29509.50 | . |
| 3 | 11:08 | CHOCH bear | 29511.50 | Y |
| 4 | 11:20 | CHOCH bull | 29513.00 | Y |
| 5 | 11:22 | BOS bull | 29513.00 | Y |
| 6 | 11:28 | BOS bull | 29521.25 | Y |
| 7 | 11:35 | CHOCH bear | 29499.25 | Y |
| 8 | 11:47 | CHOCH bull | 29489.50 | Y |
| 9 | 11:57 | CHOCH bear | 29471.75 | Y |
| 10 | 11:59 | CHOCH bull | 29482.00 | Y |
| 11 | 12:00 | CHOCH bear | 29467.00 | . |
| 12 | 12:26 | CHOCH bull | 29462.50 | . |

</details>

## 2026-08-07

- 110 bars, 10:40–12:30

### Rate across the fractal window ladder

| window | swings | BOS bull | BOS bear | CHOCH bull | CHOCH bear | total | in-frame |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 48 | 4 | 4 | 3 | 3 | 14 | 9 |
| 2 | 32 | 2 | 6 | 2 | 1 | 11 | 8 |
| 3 | 27 | 2 | 7 | 2 | 1 | 12 | 9 |
| 5 | 12 | 1 | 4 | 1 | 0 | 6 | 3 |

Larger `window` = coarser structure. Read the whole ladder, not one row.

`in-frame` column: **Y** = the break happened between 11:00 and 12:00,
inside the section we actually measure. **.** = it happened in the scan
context (10:40-11:00 or 12:00-12:30), outside the section but kept so you
can see what led into it.

<details><summary>Every break at window=2, in time order</summary>

| # | time | event | level | in-frame |
|---:|---|---|---:|---|
| 1 | 10:57 | BOS bear | 29621.50 | . |
| 2 | 11:08 | BOS bear | 29614.00 | Y |
| 3 | 11:14 | BOS bear | 29611.50 | Y |
| 4 | 11:16 | BOS bear | 29611.50 | Y |
| 5 | 11:21 | BOS bear | 29600.25 | Y |
| 6 | 11:25 | CHOCH bull | 29608.50 | Y |
| 7 | 11:28 | BOS bull | 29608.50 | Y |
| 8 | 11:46 | CHOCH bear | 29616.00 | Y |
| 9 | 11:53 | BOS bear | 29608.00 | Y |
| 10 | 12:00 | CHOCH bull | 29622.50 | . |
| 11 | 12:27 | BOS bull | 29652.50 | . |

</details>

## 2026-08-10

- 110 bars, 10:40–12:30

### Rate across the fractal window ladder

| window | swings | BOS bull | BOS bear | CHOCH bull | CHOCH bear | total | in-frame |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 42 | 1 | 6 | 4 | 3 | 14 | 7 |
| 2 | 23 | 3 | 2 | 2 | 2 | 9 | 5 |
| 3 | 17 | 3 | 1 | 2 | 2 | 8 | 5 |
| 5 | 10 | 1 | 1 | 1 | 2 | 5 | 4 |

Larger `window` = coarser structure. Read the whole ladder, not one row.

`in-frame` column: **Y** = the break happened between 11:00 and 12:00,
inside the section we actually measure. **.** = it happened in the scan
context (10:40-11:00 or 12:00-12:30), outside the section but kept so you
can see what led into it.

<details><summary>Every break at window=2, in time order</summary>

| # | time | event | level | in-frame |
|---:|---|---|---:|---|
| 1 | 10:50 | BOS bull | 29947.75 | . |
| 2 | 11:03 | BOS bull | 29950.50 | Y |
| 3 | 11:11 | CHOCH bear | 29932.00 | Y |
| 4 | 11:40 | BOS bear | 29915.75 | Y |
| 5 | 11:51 | CHOCH bull | 29925.50 | Y |
| 6 | 11:59 | CHOCH bear | 29916.75 | Y |
| 7 | 12:07 | BOS bear | 29883.25 | . |
| 8 | 12:21 | CHOCH bull | 29883.00 | . |
| 9 | 12:27 | BOS bull | 29892.00 | . |

</details>

## 2026-08-12

- 110 bars, 10:40–12:30

### Rate across the fractal window ladder

| window | swings | BOS bull | BOS bear | CHOCH bull | CHOCH bear | total | in-frame |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 49 | 3 | 3 | 3 | 3 | 12 | 6 |
| 2 | 33 | 2 | 2 | 3 | 3 | 10 | 4 |
| 3 | 23 | 2 | 0 | 1 | 2 | 5 | 2 |
| 5 | 13 | 1 | 0 | 1 | 1 | 3 | 2 |

Larger `window` = coarser structure. Read the whole ladder, not one row.

`in-frame` column: **Y** = the break happened between 11:00 and 12:00,
inside the section we actually measure. **.** = it happened in the scan
context (10:40-11:00 or 12:00-12:30), outside the section but kept so you
can see what led into it.

<details><summary>Every break at window=2, in time order</summary>

| # | time | event | level | in-frame |
|---:|---|---|---:|---|
| 1 | 10:51 | BOS bear | 29815.00 | . |
| 2 | 10:59 | CHOCH bull | 29816.00 | . |
| 3 | 11:10 | BOS bull | 29829.25 | Y |
| 4 | 11:38 | CHOCH bear | 29834.50 | Y |
| 5 | 11:42 | CHOCH bull | 29841.00 | Y |
| 6 | 11:48 | CHOCH bear | 29837.00 | Y |
| 7 | 12:00 | CHOCH bull | 29819.50 | . |
| 8 | 12:09 | BOS bull | 29832.00 | . |
| 9 | 12:15 | CHOCH bear | 29816.50 | . |
| 10 | 12:24 | BOS bear | 29806.75 | . |

</details>

## 2026-08-13

- 110 bars, 10:40–12:30

### Rate across the fractal window ladder

| window | swings | BOS bull | BOS bear | CHOCH bull | CHOCH bear | total | in-frame |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 51 | 6 | 4 | 2 | 3 | 15 | 7 |
| 2 | 34 | 4 | 3 | 2 | 3 | 12 | 5 |
| 3 | 24 | 5 | 3 | 1 | 2 | 11 | 5 |
| 5 | 12 | 5 | 1 | 0 | 1 | 7 | 4 |

Larger `window` = coarser structure. Read the whole ladder, not one row.

`in-frame` column: **Y** = the break happened between 11:00 and 12:00,
inside the section we actually measure. **.** = it happened in the scan
context (10:40-11:00 or 12:00-12:30), outside the section but kept so you
can see what led into it.

<details><summary>Every break at window=2, in time order</summary>

| # | time | event | level | in-frame |
|---:|---|---|---:|---|
| 1 | 10:51 | BOS bull | 29865.75 | . |
| 2 | 10:57 | BOS bull | 29874.75 | . |
| 3 | 11:02 | CHOCH bear | 29870.50 | Y |
| 4 | 11:17 | CHOCH bull | 29878.50 | Y |
| 5 | 11:22 | BOS bull | 29881.25 | Y |
| 6 | 11:24 | CHOCH bear | 29874.75 | Y |
| 7 | 11:47 | CHOCH bull | 29878.50 | Y |
| 8 | 12:00 | BOS bull | 29885.50 | . |
| 9 | 12:05 | CHOCH bear | 29877.75 | . |
| 10 | 12:10 | BOS bear | 29875.00 | . |
| 11 | 12:13 | BOS bear | 29874.00 | . |
| 12 | 12:25 | BOS bear | 29857.25 | . |

</details>

## 2026-08-14

- 110 bars, 10:40–12:30

### Rate across the fractal window ladder

| window | swings | BOS bull | BOS bear | CHOCH bull | CHOCH bear | total | in-frame |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 44 | 4 | 2 | 3 | 4 | 13 | 10 |
| 2 | 28 | 4 | 2 | 1 | 2 | 9 | 6 |
| 3 | 21 | 3 | 1 | 1 | 1 | 6 | 5 |
| 5 | 12 | 4 | 0 | 1 | 1 | 6 | 4 |

Larger `window` = coarser structure. Read the whole ladder, not one row.

`in-frame` column: **Y** = the break happened between 11:00 and 12:00,
inside the section we actually measure. **.** = it happened in the scan
context (10:40-11:00 or 12:00-12:30), outside the section but kept so you
can see what led into it.

<details><summary>Every break at window=2, in time order</summary>

| # | time | event | level | in-frame |
|---:|---|---|---:|---|
| 1 | 10:51 | BOS bull | 30226.75 | . |
| 2 | 10:59 | BOS bull | 30231.75 | . |
| 3 | 11:15 | CHOCH bear | 30240.25 | Y |
| 4 | 11:28 | BOS bear | 30228.00 | Y |
| 5 | 11:42 | BOS bear | 30225.75 | Y |
| 6 | 11:44 | CHOCH bull | 30235.25 | Y |
| 7 | 11:52 | BOS bull | 30241.50 | Y |
| 8 | 11:59 | BOS bull | 30248.75 | Y |
| 9 | 12:15 | CHOCH bear | 30251.50 | . |

</details>

## 2026-08-17

- 110 bars, 10:40–12:30

### Rate across the fractal window ladder

| window | swings | BOS bull | BOS bear | CHOCH bull | CHOCH bear | total | in-frame |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 53 | 3 | 3 | 4 | 4 | 14 | 7 |
| 2 | 32 | 3 | 1 | 2 | 3 | 9 | 7 |
| 3 | 22 | 2 | 1 | 2 | 3 | 8 | 6 |
| 5 | 17 | 3 | 1 | 1 | 2 | 7 | 5 |

Larger `window` = coarser structure. Read the whole ladder, not one row.

`in-frame` column: **Y** = the break happened between 11:00 and 12:00,
inside the section we actually measure. **.** = it happened in the scan
context (10:40-11:00 or 12:00-12:30), outside the section but kept so you
can see what led into it.

<details><summary>Every break at window=2, in time order</summary>

| # | time | event | level | in-frame |
|---:|---|---|---:|---|
| 1 | 11:05 | BOS bull | 30286.00 | Y |
| 2 | 11:08 | CHOCH bear | 30278.75 | Y |
| 3 | 11:14 | CHOCH bull | 30293.00 | Y |
| 4 | 11:27 | CHOCH bear | 30284.75 | Y |
| 5 | 11:29 | CHOCH bull | 30303.50 | Y |
| 6 | 11:41 | BOS bull | 30306.00 | Y |
| 7 | 11:59 | BOS bull | 30314.00 | Y |
| 8 | 12:00 | CHOCH bear | 30305.50 | . |
| 9 | 12:11 | BOS bear | 30309.00 | . |

</details>

## 2026-08-18

- 110 bars, 10:40–12:30

### Rate across the fractal window ladder

| window | swings | BOS bull | BOS bear | CHOCH bull | CHOCH bear | total | in-frame |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 51 | 2 | 5 | 5 | 5 | 17 | 10 |
| 2 | 32 | 1 | 4 | 4 | 4 | 13 | 7 |
| 3 | 23 | 2 | 2 | 2 | 1 | 7 | 4 |
| 5 | 13 | 3 | 0 | 0 | 0 | 3 | 2 |

Larger `window` = coarser structure. Read the whole ladder, not one row.

`in-frame` column: **Y** = the break happened between 11:00 and 12:00,
inside the section we actually measure. **.** = it happened in the scan
context (10:40-11:00 or 12:00-12:30), outside the section but kept so you
can see what led into it.

<details><summary>Every break at window=2, in time order</summary>

| # | time | event | level | in-frame |
|---:|---|---|---:|---|
| 1 | 10:51 | BOS bear | 29695.00 | . |
| 2 | 10:56 | CHOCH bull | 29724.00 | . |
| 3 | 11:11 | CHOCH bear | 29723.50 | Y |
| 4 | 11:19 | BOS bear | 29717.00 | Y |
| 5 | 11:25 | BOS bear | 29707.75 | Y |
| 6 | 11:28 | CHOCH bull | 29718.50 | Y |
| 7 | 11:41 | CHOCH bear | 29732.25 | Y |
| 8 | 11:48 | CHOCH bull | 29746.50 | Y |
| 9 | 11:57 | CHOCH bear | 29743.00 | Y |
| 10 | 12:01 | CHOCH bull | 29751.00 | . |
| 11 | 12:10 | BOS bull | 29767.25 | . |
| 12 | 12:21 | CHOCH bear | 29761.25 | . |
| 13 | 12:23 | BOS bear | 29761.25 | . |

</details>

## 2026-08-19

- 110 bars, 10:40–12:30

### Rate across the fractal window ladder

| window | swings | BOS bull | BOS bear | CHOCH bull | CHOCH bear | total | in-frame |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 48 | 4 | 7 | 3 | 4 | 18 | 10 |
| 2 | 30 | 2 | 4 | 4 | 3 | 13 | 7 |
| 3 | 22 | 3 | 4 | 2 | 1 | 10 | 5 |
| 5 | 11 | 1 | 1 | 2 | 1 | 5 | 3 |

Larger `window` = coarser structure. Read the whole ladder, not one row.

`in-frame` column: **Y** = the break happened between 11:00 and 12:00,
inside the section we actually measure. **.** = it happened in the scan
context (10:40-11:00 or 12:00-12:30), outside the section but kept so you
can see what led into it.

<details><summary>Every break at window=2, in time order</summary>

| # | time | event | level | in-frame |
|---:|---|---|---:|---|
| 1 | 10:51 | BOS bear | 29548.25 | . |
| 2 | 10:55 | BOS bear | 29548.25 | . |
| 3 | 11:03 | BOS bear | 29536.00 | Y |
| 4 | 11:08 | BOS bear | 29518.25 | Y |
| 5 | 11:10 | CHOCH bull | 29530.75 | Y |
| 6 | 11:26 | CHOCH bear | 29516.50 | Y |
| 7 | 11:28 | CHOCH bull | 29535.25 | Y |
| 8 | 11:36 | BOS bull | 29542.00 | Y |
| 9 | 11:49 | CHOCH bear | 29546.50 | Y |
| 10 | 12:04 | CHOCH bull | 29559.25 | . |
| 11 | 12:07 | BOS bull | 29559.25 | . |
| 12 | 12:15 | CHOCH bear | 29543.00 | . |
| 13 | 12:24 | CHOCH bull | 29553.25 | . |

</details>

## 2026-08-20

- 110 bars, 10:40–12:30

### Rate across the fractal window ladder

| window | swings | BOS bull | BOS bear | CHOCH bull | CHOCH bear | total | in-frame |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 51 | 2 | 3 | 4 | 5 | 14 | 8 |
| 2 | 26 | 3 | 2 | 1 | 2 | 8 | 5 |
| 3 | 20 | 2 | 2 | 1 | 2 | 7 | 4 |
| 5 | 13 | 3 | 1 | 1 | 2 | 7 | 5 |

Larger `window` = coarser structure. Read the whole ladder, not one row.

`in-frame` column: **Y** = the break happened between 11:00 and 12:00,
inside the section we actually measure. **.** = it happened in the scan
context (10:40-11:00 or 12:00-12:30), outside the section but kept so you
can see what led into it.

<details><summary>Every break at window=2, in time order</summary>

| # | time | event | level | in-frame |
|---:|---|---|---:|---|
| 1 | 11:00 | BOS bull | 29536.25 | Y |
| 2 | 11:08 | BOS bull | 29540.00 | Y |
| 3 | 11:35 | CHOCH bear | 29526.50 | Y |
| 4 | 11:47 | CHOCH bull | 29543.00 | Y |
| 5 | 11:59 | BOS bull | 29560.75 | Y |
| 6 | 12:00 | CHOCH bear | 29538.25 | . |
| 7 | 12:13 | BOS bear | 29477.50 | . |
| 8 | 12:20 | BOS bear | 29463.25 | . |

</details>

## 2026-08-21

- 110 bars, 10:40–12:30

### Rate across the fractal window ladder

| window | swings | BOS bull | BOS bear | CHOCH bull | CHOCH bear | total | in-frame |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 49 | 5 | 4 | 3 | 3 | 15 | 9 |
| 2 | 26 | 4 | 3 | 2 | 2 | 11 | 6 |
| 3 | 20 | 3 | 2 | 2 | 2 | 9 | 5 |
| 5 | 14 | 1 | 2 | 1 | 1 | 5 | 3 |

Larger `window` = coarser structure. Read the whole ladder, not one row.

`in-frame` column: **Y** = the break happened between 11:00 and 12:00,
inside the section we actually measure. **.** = it happened in the scan
context (10:40-11:00 or 12:00-12:30), outside the section but kept so you
can see what led into it.

<details><summary>Every break at window=2, in time order</summary>

| # | time | event | level | in-frame |
|---:|---|---|---:|---|
| 1 | 10:51 | BOS bull | 29483.50 | . |
| 2 | 11:00 | BOS bull | 29493.00 | Y |
| 3 | 11:13 | CHOCH bear | 29484.00 | Y |
| 4 | 11:20 | BOS bear | 29476.25 | Y |
| 5 | 11:28 | CHOCH bull | 29488.00 | Y |
| 6 | 11:52 | BOS bull | 29483.50 | Y |
| 7 | 11:58 | CHOCH bear | 29474.75 | Y |
| 8 | 12:00 | BOS bear | 29474.75 | . |
| 9 | 12:12 | BOS bear | 29467.25 | . |
| 10 | 12:18 | CHOCH bull | 29480.75 | . |
| 11 | 12:21 | BOS bull | 29480.75 | . |

</details>

## 2026-09-01

- 110 bars, 10:40–12:30

### Rate across the fractal window ladder

| window | swings | BOS bull | BOS bear | CHOCH bull | CHOCH bear | total | in-frame |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 56 | 1 | 2 | 2 | 3 | 8 | 6 |
| 2 | 31 | 2 | 1 | 0 | 1 | 4 | 3 |
| 3 | 23 | 2 | 2 | 0 | 1 | 5 | 4 |
| 5 | 15 | 2 | 3 | 0 | 1 | 6 | 4 |

Larger `window` = coarser structure. Read the whole ladder, not one row.

`in-frame` column: **Y** = the break happened between 11:00 and 12:00,
inside the section we actually measure. **.** = it happened in the scan
context (10:40-11:00 or 12:00-12:30), outside the section but kept so you
can see what led into it.

<details><summary>Every break at window=2, in time order</summary>

| # | time | event | level | in-frame |
|---:|---|---|---:|---|
| 1 | 11:21 | BOS bull | 29522.75 | Y |
| 2 | 11:34 | BOS bull | 29540.00 | Y |
| 3 | 11:44 | CHOCH bear | 29525.00 | Y |
| 4 | 12:00 | BOS bear | 29494.50 | . |

</details>

## 2026-09-02

- 110 bars, 10:40–12:30

### Rate across the fractal window ladder

| window | swings | BOS bull | BOS bear | CHOCH bull | CHOCH bear | total | in-frame |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 51 | 4 | 1 | 3 | 3 | 11 | 5 |
| 2 | 31 | 3 | 0 | 2 | 2 | 7 | 3 |
| 3 | 24 | 3 | 0 | 2 | 2 | 7 | 3 |
| 5 | 16 | 4 | 0 | 1 | 1 | 6 | 2 |

Larger `window` = coarser structure. Read the whole ladder, not one row.

`in-frame` column: **Y** = the break happened between 11:00 and 12:00,
inside the section we actually measure. **.** = it happened in the scan
context (10:40-11:00 or 12:00-12:30), outside the section but kept so you
can see what led into it.

<details><summary>Every break at window=2, in time order</summary>

| # | time | event | level | in-frame |
|---:|---|---|---:|---|
| 1 | 10:56 | BOS bull | 29258.75 | . |
| 2 | 11:04 | CHOCH bear | 29240.00 | Y |
| 3 | 11:15 | CHOCH bull | 29272.00 | Y |
| 4 | 11:59 | BOS bull | 29269.75 | Y |
| 5 | 12:01 | CHOCH bear | 29244.25 | . |
| 6 | 12:14 | CHOCH bull | 29285.50 | . |
| 7 | 12:27 | BOS bull | 29313.00 | . |

</details>

## 2026-09-15

- 110 bars, 10:40–12:30

### Rate across the fractal window ladder

| window | swings | BOS bull | BOS bear | CHOCH bull | CHOCH bear | total | in-frame |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 47 | 10 | 0 | 2 | 3 | 15 | 10 |
| 2 | 28 | 8 | 1 | 0 | 1 | 10 | 5 |
| 3 | 20 | 6 | 1 | 0 | 1 | 8 | 4 |
| 5 | 13 | 5 | 1 | 0 | 1 | 7 | 4 |

Larger `window` = coarser structure. Read the whole ladder, not one row.

`in-frame` column: **Y** = the break happened between 11:00 and 12:00,
inside the section we actually measure. **.** = it happened in the scan
context (10:40-11:00 or 12:00-12:30), outside the section but kept so you
can see what led into it.

<details><summary>Every break at window=2, in time order</summary>

| # | time | event | level | in-frame |
|---:|---|---|---:|---|
| 1 | 10:46 | BOS bull | 29301.75 | . |
| 2 | 11:00 | BOS bull | 29346.50 | Y |
| 3 | 11:11 | BOS bull | 29350.00 | Y |
| 4 | 11:24 | BOS bull | 29354.75 | Y |
| 5 | 11:32 | BOS bull | 29363.50 | Y |
| 6 | 11:50 | BOS bull | 29376.50 | Y |
| 7 | 12:00 | BOS bull | 29396.25 | . |
| 8 | 12:10 | BOS bull | 29420.50 | . |
| 9 | 12:16 | CHOCH bear | 29412.00 | . |
| 10 | 12:25 | BOS bear | 29408.25 | . |

</details>

## Cross-day summary (window=2)

| date | bars | swings | BOS bull | BOS bear | CHOCH bull | CHOCH bear | total |
|---|---:|---:|---|---|---|---|---:|
| 2026-07-30 | 110 | 31 | 5 (4.5%) | 1 (0.9%) | 2 (1.8%) | 1 (0.9%) | 9 |
| 2026-08-03 | 110 | 31 | 1 (0.9%) | 6 (5.5%) | 3 (2.7%) | 3 (2.7%) | 13 |
| 2026-08-04 | 110 | 27 | 3 (2.7%) | 1 (0.9%) | 1 (0.9%) | 1 (0.9%) | 6 |
| 2026-08-06 | 110 | 27 | 4 (3.6%) | 0 (0.0%) | 4 (3.6%) | 4 (3.6%) | 12 |
| 2026-08-07 | 110 | 32 | 2 (1.8%) | 6 (5.5%) | 2 (1.8%) | 1 (0.9%) | 11 |
| 2026-08-10 | 110 | 23 | 3 (2.7%) | 2 (1.8%) | 2 (1.8%) | 2 (1.8%) | 9 |
| 2026-08-12 | 110 | 33 | 2 (1.8%) | 2 (1.8%) | 3 (2.7%) | 3 (2.7%) | 10 |
| 2026-08-13 | 110 | 34 | 4 (3.6%) | 3 (2.7%) | 2 (1.8%) | 3 (2.7%) | 12 |
| 2026-08-14 | 110 | 28 | 4 (3.6%) | 2 (1.8%) | 1 (0.9%) | 2 (1.8%) | 9 |
| 2026-08-17 | 110 | 32 | 3 (2.7%) | 1 (0.9%) | 2 (1.8%) | 3 (2.7%) | 9 |
| 2026-08-18 | 110 | 32 | 1 (0.9%) | 4 (3.6%) | 4 (3.6%) | 4 (3.6%) | 13 |
| 2026-08-19 | 110 | 30 | 2 (1.8%) | 4 (3.6%) | 4 (3.6%) | 3 (2.7%) | 13 |
| 2026-08-20 | 110 | 26 | 3 (2.7%) | 2 (1.8%) | 1 (0.9%) | 2 (1.8%) | 8 |
| 2026-08-21 | 110 | 26 | 4 (3.6%) | 3 (2.7%) | 2 (1.8%) | 2 (1.8%) | 11 |
| 2026-09-01 | 110 | 31 | 2 (1.8%) | 1 (0.9%) | 0 (0.0%) | 1 (0.9%) | 4 |
| 2026-09-02 | 110 | 31 | 3 (2.7%) | 0 (0.0%) | 2 (1.8%) | 2 (1.8%) | 7 |
| 2026-09-15 | 110 | 28 | 8 (7.3%) | 1 (0.9%) | 0 (0.0%) | 1 (0.9%) | 10 |

### How to read these columns

```
swings        = swing highs + swing lows found (the turning points)
BOS bull      = upward breaks, trend CONTINUING
BOS bear      = downward breaks, trend CONTINUING
CHOCH bull    = upward breaks AGAINST a downtrend -> the trend FLIPPED
CHOCH bear    = downward breaks AGAINST an uptrend -> the trend FLIPPED
total         = every event above combined
```

**A BOS means the trend kept going. A CHOCH means the trend turned.**
If you only care about reversals, read the two CHOCH columns.

Rates below are printed as `n events (x.x% of scanned bars)`. A rate is
NEVER events per single bar — the percentage is of the whole scan window.
n is far below 30, so **nothing here is a recurrence claim.**

## What to verify against the chart

- Do the breaks land where you see the turn?
- **Especially the in-frame ones** — 11:00 to 12:00 is the section.
- Is a CHOCH earlier than your own read of the turn? That is the only
  thing that makes this worth having.
- Where it fires early and wrongly, is `break_mode="close"` the wrong
  setting, or is `window` too small?

## Known limits

1. **No clock, no context.** pyvsmc never sees 11:00, the date, or the
   day before. Every window and tag here is ours.
2. **No day-relative yardstick.** It has no notion of what 'a big move'
   means today, so it cannot be trusted across a violent and a quiet day
   without the census's relative measures.
3. **Not a strategy.** It labels bars. It has no opinion about edges,
   entries or direction bias, and neither should anyone read into it.
4. **Still no candles at 11:20 or 11:30 are explained by this.** It finds
   breaks, not causes.

