# smc_events — 07-09am

17 usable sessions (2026-07-30 → 2026-09-15), window 06:45-09:15 UTC (150 bars each), fractal window=2, box threshold 50% of the initiating leg.

## A · Structure mix

438 of 500 legs are named; 62 fall below the floor (>=2 bars AND >=10% of the window's range).

| structure | legs | share of named |
| --- | --- | --- |
| BOX | 265 | 60.5% |
| V | 168 | 38.4% |
| LADDER | 5 | 1.1% |
| named total | 438 | 100.0% |
| sub-floor (not named) | 62 | — |

verdicts 234 → BOS 129 / CHOCH 105.

## B · Market direction

8 DOWN / 9 UP / 0 FLAT; in 6 of 17 sessions the LEG-COUNT direction disagrees with the POINT direction — both are reported because they can.

| direction by net pts | sessions | mean net pts | mean up legs | mean down legs |
| --- | --- | --- | --- | --- |
| DOWN | 8 | -128.59 | 11.75 | 13.12 |
| UP | 9 | 76.53 | 14.11 | 12.44 |
| FLAT | 0 | — | — | — |

## C · Ladder counts

A ladder is a COUNT of same-direction steps, not a label; 8 of 17 sessions reach the 3-step threshold.

| max steps reached | sessions | is a ladder |
| --- | --- | --- |
| 2 | 9 | . |
| 3 | 8 | yes |

Consecutive pivot legs always alternate, so a naive "two legs the same direction" test returns 0 forever — that is why a step is measured as same-direction legs separated by a SMALL counter-leg (frac 0.60).

## D · Per-phase legs

Every one of the 438 named structures bucketed by its leg's own start time into 4 clock zones of the buffered window.

| phase | window | legs | BOX | V | LADDER |
| --- | --- | --- | --- | --- | --- |
| priming | 06:45-06:59 | 33 | 19 | 13 | 1 |
| pre_london | 07:00-07:49 | 152 | 85 | 66 | 1 |
| edge | 07:50-07:59 | 28 | 19 | 9 | 0 |
| morning | 08:00-09:14 | 225 | 142 | 80 | 3 |
| total | 06:45-09:14 | 438 | 265 | 168 | 5 |


## E · Parity with the spike report (6-minute bins)

Same bins, same population and same denominator rule as `07-09am_spike_measurements.md` §1-§3 — but counted in STRUCTURES rather than volume. A dash means no named structure started in that bin on any session; it is a zero, not missing data.

**E1 · All named structures (the §1 equivalent)**

| structure | 06:45 | 06:51 | 06:57 | 07:03 | 07:09 | 07:15 | 07:21 | 07:27 | 07:33 | 07:39 | 07:45 | 07:51 | 07:57 | 08:03 | 08:09 | 08:15 | 08:21 | 08:27 | 08:33 | 08:39 | 08:45 | 08:51 | 08:57 | 09:03 | 09:09 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ANY | 10/17 | 11/17 | 13/17 | 14/17 | 12/17 | 14/17 | 13/17 | 13/17 | 12/17 | 14/17 | 13/17 | 12/17 | 12/17 | 12/17 | 15/17 | 9/17 | 13/17 | 15/17 | 12/17 | 15/17 | 14/17 | 13/17 | 10/17 | 12/17 | 5/17 |

**E2 · BOX only (the §2 equivalent — the market accepts the move)**

| structure | 06:45 | 06:51 | 06:57 | 07:03 | 07:09 | 07:15 | 07:21 | 07:27 | 07:33 | 07:39 | 07:45 | 07:51 | 07:57 | 08:03 | 08:09 | 08:15 | 08:21 | 08:27 | 08:33 | 08:39 | 08:45 | 08:51 | 08:57 | 09:03 | 09:09 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BOX | 5/17 | 5/17 | 8/17 | 9/17 | 8/17 | 8/17 | 6/17 | 6/17 | 9/17 | 8/17 | 10/17 | 7/17 | 9/17 | 9/17 | 8/17 | 7/17 | 10/17 | 7/17 | 7/17 | 10/17 | 10/17 | 7/17 | 5/17 | 12/17 | 4/17 |

**E3 · V only (the §3 equivalent — the market rejects it)**

| structure | 06:45 | 06:51 | 06:57 | 07:03 | 07:09 | 07:15 | 07:21 | 07:27 | 07:33 | 07:39 | 07:45 | 07:51 | 07:57 | 08:03 | 08:09 | 08:15 | 08:21 | 08:27 | 08:33 | 08:39 | 08:45 | 08:51 | 08:57 | 09:03 | 09:09 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| V | 6/17 | 6/17 | 7/17 | 6/17 | 4/17 | 9/17 | 8/17 | 9/17 | 7/17 | 7/17 | 6/17 | 6/17 | 8/17 | 4/17 | 10/17 | 4/17 | 4/17 | 9/17 | 6/17 | 8/17 | 7/17 | 8/17 | 6/17 | 3/17 | 1/17 |

Read across a row for the shape of the session, down a column for what an hour does. `n/days` is sessions-with-at-least-one, so a session with five BOX legs counts once — the same rule the spike report uses.
