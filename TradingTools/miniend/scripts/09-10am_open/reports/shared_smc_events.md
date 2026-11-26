# smc_events — 09-10am

17 usable sessions (2026-07-30 → 2026-09-15), window 08:45-10:15 UTC (90 bars each), fractal window=2, box threshold 50% of the initiating leg.

## A · Structure mix

259 of 266 legs are named; 7 fall below the floor (>=2 bars AND >=10% of the window's range).

| structure | legs | share of named |
| --- | --- | --- |
| BOX | 150 | 57.9% |
| V | 107 | 41.3% |
| LADDER | 2 | 0.8% |
| named total | 259 | 100.0% |
| sub-floor (not named) | 7 | — |

verdicts 127 → BOS 79 / CHOCH 48.

## B · Market direction

11 DOWN / 6 UP / 0 FLAT; in 9 of 17 sessions the LEG-COUNT direction disagrees with the POINT direction — both are reported because they can.

| direction by net pts | sessions | mean net pts | mean up legs | mean down legs |
| --- | --- | --- | --- | --- |
| DOWN | 11 | -79.16 | 7.45 | 7.82 |
| UP | 6 | 53.38 | 7.83 | 7.33 |
| FLAT | 0 | — | — | — |

## C · Ladder counts

A ladder is a COUNT of same-direction steps, not a label; 6 of 17 sessions reach the 3-step threshold.

| max steps reached | sessions | is a ladder |
| --- | --- | --- |
| 1 | 1 | . |
| 2 | 10 | . |
| 3 | 5 | yes |
| 4 | 1 | yes |

Consecutive pivot legs always alternate, so a naive "two legs the same direction" test returns 0 forever — that is why a step is measured as same-direction legs separated by a SMALL counter-leg (frac 0.60).

## D · Per-phase legs

Every one of the 259 named structures bucketed by its leg's own start time into 4 clock zones of the buffered window.

| phase | window | legs | BOX | V | LADDER |
| --- | --- | --- | --- | --- | --- |
| priming | 08:45-08:59 | 42 | 24 | 17 | 1 |
| pre_london | 09:00-09:14 | 53 | 31 | 22 | 0 |
| edge | 09:15-09:29 | 46 | 24 | 21 | 1 |
| morning | 09:30-10:14 | 118 | 71 | 47 | 0 |
| total | 08:45-10:14 | 259 | 150 | 107 | 2 |
