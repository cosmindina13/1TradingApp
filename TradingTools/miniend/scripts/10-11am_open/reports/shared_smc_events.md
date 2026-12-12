# smc_events — 10-11am

17 usable sessions (2026-07-30 → 2026-09-15), window 09:45-11:15 UTC (90 bars each), fractal window=2, box threshold 50% of the initiating leg.

## A · Structure mix

276 of 280 legs are named; 4 fall below the floor (>=2 bars AND >=10% of the window's range).

| structure | legs | share of named |
| --- | --- | --- |
| BOX | 174 | 63.0% |
| V | 102 | 37.0% |
| LADDER | 0 | 0.0% |
| named total | 276 | 100.0% |
| sub-floor (not named) | 4 | — |

verdicts 120 → BOS 81 / CHOCH 39.

## B · Market direction

6 DOWN / 11 UP / 0 FLAT; in 9 of 17 sessions the LEG-COUNT direction disagrees with the POINT direction — both are reported because they can.

| direction by net pts | sessions | mean net pts | mean up legs | mean down legs |
| --- | --- | --- | --- | --- |
| DOWN | 6 | -41.04 | 8.33 | 9.00 |
| UP | 11 | 37.07 | 7.82 | 7.82 |
| FLAT | 0 | — | — | — |

## C · Ladder counts

A ladder is a COUNT of same-direction steps, not a label; 5 of 17 sessions reach the 3-step threshold.

| max steps reached | sessions | is a ladder |
| --- | --- | --- |
| 1 | 1 | . |
| 2 | 11 | . |
| 3 | 4 | yes |
| 4 | 1 | yes |

Consecutive pivot legs always alternate, so a naive "two legs the same direction" test returns 0 forever — that is why a step is measured as same-direction legs separated by a SMALL counter-leg (frac 0.60).

## D · Per-phase legs

Every one of the 276 named structures bucketed by its leg's own start time into 4 clock zones of the buffered window.

| phase | window | legs | BOX | V | LADDER |
| --- | --- | --- | --- | --- | --- |
| pre | 09:45-09:59 | 41 | 20 | 21 | 0 |
| event_1 | 10:00-10:24 | 80 | 50 | 30 | 0 |
| event_2 | 10:25-10:59 | 121 | 79 | 42 | 0 |
| post | 11:00-11:15 | 34 | 25 | 9 | 0 |
| total | 09:45-11:15 | 276 | 174 | 102 | 0 |


## E · Parity with the spike report (6-minute bins)

Same bins, same population and same denominator rule as `10-11am_spike_measurements.md` §1-§3 — but counted in STRUCTURES rather than volume. A dash means no named structure started in that bin on any session; it is a zero, not missing data.

**E1 · All named structures (the §1 equivalent)**

| structure | 09:45 | 09:51 | 09:57 | 10:03 | 10:09 | 10:15 | 10:21 | 10:27 | 10:33 | 10:39 | 10:45 | 10:51 | 10:57 | 11:03 | 11:09 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ANY | 13/17 | 13/17 | 13/17 | 11/17 | 16/17 | 15/17 | 12/17 | 15/17 | 15/17 | 11/17 | 16/17 | 16/17 | 14/17 | 12/17 | — |

**E2 · BOX only (the §2 equivalent — the market accepts the move)**

| structure | 09:45 | 09:51 | 09:57 | 10:03 | 10:09 | 10:15 | 10:21 | 10:27 | 10:33 | 10:39 | 10:45 | 10:51 | 10:57 | 11:03 | 11:09 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BOX | 8/17 | 8/17 | 6/17 | 9/17 | 11/17 | 10/17 | 6/17 | 11/17 | 11/17 | 6/17 | 14/17 | 10/17 | 10/17 | 10/17 | — |

**E3 · V only (the §3 equivalent — the market rejects it)**

| structure | 09:45 | 09:51 | 09:57 | 10:03 | 10:09 | 10:15 | 10:21 | 10:27 | 10:33 | 10:39 | 10:45 | 10:51 | 10:57 | 11:03 | 11:09 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| V | 6/17 | 8/17 | 9/17 | 3/17 | 8/17 | 8/17 | 6/17 | 7/17 | 7/17 | 10/17 | 7/17 | 7/17 | 6/17 | 3/17 | — |

Read across a row for the shape of the session, down a column for what a phase does. `n/days` is sessions-with-at-least-one, so a session with five BOX legs counts once.
