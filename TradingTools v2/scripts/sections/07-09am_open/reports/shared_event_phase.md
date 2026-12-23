# event_phase — 07-09am

17 usable sessions (2026-07-30 → 2026-09-15; 3 overnight-rollover dates excluded). The 07:50 event read as a 5-phase sequence (FLOW → PRIMING → SPIKE → POST → RESIDUAL), every ratio normalised by the pre-07:50 window's own range.

## A · Phase windows present

17/17 sessions scalable; FLOW 06:45-07:50 (65 bars), event bar 07:50, POST 07:51-08:17 (26 bars).

| measure | value |
| --- | --- |
| sessions measured | 17 |
| status OK | 17 |
| INSUFFICIENT_DATA | 0 |
| UNSCALABLE | 0 |
| normalizer = pre-07:50 range (pts) | min 33.25 / median 64.25 / max 118.75 |
| FLOW bars per session | 65 |

## B · Phase outcome

FLOW and SPIKE set the direction, PRIMING and POST are the reaction around it; the counts below are what clears the module's own thresholds.

| phase | direction mix | mean pts | mean frac |
| --- | --- | --- | --- |
| FLOW | 9 UP / 8 DOWN | 55.60 | 0.768 |
| PRIMING | 8 UP / 9 DOWN | -1.44 | -0.058 |
| SPIKE | 11 UP / 6 DOWN | 8.78 | 0.128 |
| POST | signed by spike dir | 30.85 | 0.449 |
| RESIDUAL | 11 UP / 6 DOWN | 11.22 | 0.177 |

> POST is measured as the excursion from the event close in the SPIKE's direction, so its sign is fixed by construction — read `post is_real` and the mean frac, not the direction mix.

priming detected 8/17 · spike is_real 12/17 · post is_real 12/17 · mean recovery attempts 1.00.

## C · Phase sequence

6 distinct sequences across 17 sessions; the most common is FLOW-PRIMING-SPIKE-POST-RESIDUAL = UP-DOWN-UP-UP-UP on 5/17.

| sequence (FLOW-PRIMING-SPIKE-POST-RESIDUAL) | sessions | rate |
| --- | --- | --- |
| UP-DOWN-UP-UP-UP | 5 | 29.4% |
| DOWN-UP-UP-UP-DOWN | 4 | 23.5% |
| DOWN-UP-DOWN-UP-UP | 2 | 11.8% |
| DOWN-UP-UP-UP-UP | 2 | 11.8% |
| UP-DOWN-DOWN-UP-DOWN | 2 | 11.8% |
| UP-DOWN-DOWN-UP-UP | 2 | 11.8% |
