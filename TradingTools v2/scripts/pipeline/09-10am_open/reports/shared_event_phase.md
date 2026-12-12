# event_phase — 09-10am

17 usable sessions (2026-07-30 → 2026-09-15; 3 overnight-rollover dates excluded). The 09:00 event read as a 5-phase sequence (FLOW → PRIMING → SPIKE → POST → RESIDUAL), every ratio normalised by the pre-09:00 window's own range.

## A · Phase windows present

17/17 sessions scalable; FLOW 08:45-09:00 (15 bars), event bar 09:00, POST 09:01-09:27 (26 bars).

| measure | value |
| --- | --- |
| sessions measured | 17 |
| status OK | 17 |
| INSUFFICIENT_DATA | 0 |
| UNSCALABLE | 0 |
| normalizer = pre-09:00 range (pts) | min 12.75 / median 36.25 / max 55.25 |
| FLOW bars per session | 15 |

## B · Phase outcome

FLOW and SPIKE set the direction, PRIMING and POST are the reaction around it; the counts below are what clears the module's own thresholds.

| phase | direction mix | mean pts | mean frac |
| --- | --- | --- | --- |
| FLOW | 7 UP / 10 DOWN | 24.84 | 0.727 |
| PRIMING | 10 UP / 7 DOWN | -2.13 | 0.020 |
| SPIKE | 9 UP / 8 DOWN | 21.25 | 0.676 |
| POST | signed by spike dir | 43.56 | 1.225 |
| RESIDUAL | 8 UP / 9 DOWN | -11.35 | -0.245 |

> POST is measured as the excursion from the event close in the SPIKE's direction, so its sign is fixed by construction — read `post is_real` and the mean frac, not the direction mix.

priming detected 10/17 · spike is_real 17/17 · post is_real 15/17 · mean recovery attempts 0.94.

## C · Phase sequence

7 distinct sequences across 17 sessions; the most common is FLOW-PRIMING-SPIKE-POST-RESIDUAL = DOWN-UP-UP-UP-UP on 4/17.

| sequence (FLOW-PRIMING-SPIKE-POST-RESIDUAL) | sessions | rate |
| --- | --- | --- |
| DOWN-UP-UP-UP-UP | 4 | 23.5% |
| DOWN-UP-DOWN-UP-DOWN | 3 | 17.6% |
| UP-DOWN-DOWN-UP-DOWN | 3 | 17.6% |
| DOWN-UP-DOWN-UP-UP | 2 | 11.8% |
| UP-DOWN-UP-UP-DOWN | 2 | 11.8% |
| UP-DOWN-UP-UP-UP | 2 | 11.8% |
| DOWN-UP-UP-UP-DOWN | 1 | 5.9% |
