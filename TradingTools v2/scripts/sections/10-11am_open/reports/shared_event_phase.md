# event_phase — 10-11am

17 usable sessions (2026-07-30 → 2026-09-15; 3 overnight-rollover dates excluded). The 10:00 event read as a 5-phase sequence (FLOW → PRIMING → SPIKE → POST → RESIDUAL), every ratio normalised by the pre-10:00 window's own range.

## A · Phase windows present

17/17 sessions scalable; FLOW 09:45-10:00 (15 bars), event bar 10:00, POST 10:01-10:27 (26 bars).

| measure | value |
| --- | --- |
| sessions measured | 17 |
| status OK | 17 |
| INSUFFICIENT_DATA | 0 |
| UNSCALABLE | 0 |
| normalizer = pre-10:00 range (pts) | min 20.00 / median 29.00 / max 90.75 |
| FLOW bars per session | 15 |

## B · Phase outcome

FLOW and SPIKE set the direction, PRIMING and POST are the reaction around it; the counts below are what clears the module's own thresholds.

| phase | direction mix | mean pts | mean frac |
| --- | --- | --- | --- |
| FLOW | 10 UP / 7 DOWN | 29.13 | 0.722 |
| PRIMING | 7 UP / 10 DOWN | 2.56 | -0.076 |
| SPIKE | 5 UP / 12 DOWN | 13.87 | 0.392 |
| POST | signed by spike dir | 29.72 | 0.842 |
| RESIDUAL | 6 UP / 11 DOWN | -5.76 | -0.222 |

> POST is measured as the excursion from the event close in the SPIKE's direction, so its sign is fixed by construction — read `post is_real` and the mean frac, not the direction mix.

priming detected 11/17 · spike is_real 17/17 · post is_real 14/17 · mean recovery attempts 1.29.

## C · Phase sequence

7 distinct sequences across 17 sessions; the most common is FLOW-PRIMING-SPIKE-POST-RESIDUAL = UP-DOWN-DOWN-UP-DOWN on 5/17.

| sequence (FLOW-PRIMING-SPIKE-POST-RESIDUAL) | sessions | rate |
| --- | --- | --- |
| UP-DOWN-DOWN-UP-DOWN | 5 | 29.4% |
| DOWN-UP-DOWN-UP-DOWN | 3 | 17.6% |
| DOWN-UP-DOWN-UP-UP | 2 | 11.8% |
| DOWN-UP-UP-UP-DOWN | 2 | 11.8% |
| UP-DOWN-DOWN-UP-UP | 2 | 11.8% |
| UP-DOWN-UP-UP-UP | 2 | 11.8% |
| UP-DOWN-UP-UP-DOWN | 1 | 5.9% |
