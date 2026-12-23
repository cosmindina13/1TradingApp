# Event 11:00 opening — four-phase read

**NQ · 21 of 21 sessions · all times UTC**

Four phases, each with a direction and a magnitude. Magnitude is |move| divided by that session's own event range (10:40-11:27 high-low), so it is dimensionless and bounded 0-100% and can be averaged across days without one large session distorting the result.

## The four phases

| # | Phase | Window | Reads |
|---|---|---|---|
| 1 | FLOW | 10:40-11:00 | direction the market was going into 11:00 |
| 2 | PRIMING | flow extreme to 11:00 | counter-move into 11:00 that set up the event |
| 3 | SPIKE | 11:00 to first reversal | the initial impulse, measured to its extreme |
| 4 | POST | spike extreme to 11:27 | what the market did after the impulse |

SPIKE ends on **price**, not the clock: the first bar that gives the move back by 30% of the event range, or a hard cap at 11:07. It is measured to its **extreme**, not its close. Per-day spike end times are in the JSON storage, not here.

## Cumulative walk — the main result

Each phase starts where the previous one ended. **0% is the 10:40 open.** The sign carries direction. The final column is the running total after all four phases: where the event left the market.

| Date | FLOW | PRIMING | SPIKE | POST | **final** |
|---|---|---|---|---|---:|
| 2026-07-30 | -34% | +5% | -20% | +96% | **+48%** |
| 2026-08-03 | -41% | +48% | -28% | -38% | **-59%** |
| 2026-08-04 | +40% | -20% | -21% | +75% | **+75%** |
| 2026-08-06 | +84% | -10% | -24% | +10% | **+60%** |
| 2026-08-07 | -46% | +6% | +25% | -42% | **-58%** |
| 2026-08-10 | -27% | +8% | +26% | -17% | **-9%** |
| 2026-08-12 | -74% | +33% | +29% | +21% | **+9%** |
| 2026-08-13 | +84% | -8% | -31% | +12% | **+57%** |
| 2026-08-14 | +47% | -4% | +34% | -36% | **+40%** |
| 2026-08-17 | +62% | -27% | +11% | -1% | **+45%** |
| 2026-08-18 | -68% | +79% | -17% | -19% | **-25%** |
| 2026-08-19 | -57% | +28% | -26% | -33% | **-87%** |
| 2026-08-20 | +47% | -35% | -31% | +56% | **+37%** |
| 2026-08-21 | +47% | -16% | +40% | -39% | **+32%** |
| 2026-09-01 | +65% | -23% | +25% | +20% | **+87%** |
| 2026-09-02 | +43% | -3% | -22% | +43% | **+60%** |
| 2026-09-15 | +68% | -9% | +14% | +6% | **+78%** |
| 2026-11-24 | -78% | +46% | -16% | -1% | **-50%** |
| 2026-11-25 | -42% | +73% | -26% | -61% | **-55%** |
| 2026-11-26 | -52% | +1% | +25% | +51% | **+25%** |
| 2026-11-27 | -18% | +11% | -47% | -31% | **-84%** |

The running total is deliberately **not** clamped. Each phase's own move is bounded 0-100% because it cannot exceed the event range, but the total can exceed that: a market that runs to the high, back to the low, and up again has genuinely travelled more than one event range. A final value near zero means the event round-tripped.

## Final outcome distribution

| Final | Days |
|---|---:|
| <-50% | 5 |
| -50..-20% | 2 |
| -20..+20% | 2 |
| +20..+50% | 6 |
| >+50% | 6 |
| **total** | **21** |

## Raw points, for checking

Points are shown so the percentages can be verified against price. They are never averaged.

| Date | FLOW | PRIMING | SPIKE | POST | event range |
|---|---:|---:|---:|---:|---:|
| 2026-07-30 | -47.2 | +7.5 | -27.5 | +134.5 | 139.8 |
| 2026-08-03 | -31.8 | +37.2 | -21.8 | -28.8 | 76.8 |
| 2026-08-04 | +23.5 | -11.5 | -12.2 | +44.0 | 58.5 |
| 2026-08-06 | +46.0 | -5.5 | -13.0 | +5.2 | 54.8 |
| 2026-08-07 | -21.2 | +2.5 | +11.2 | -19.2 | 45.8 |
| 2026-08-10 | -11.8 | +3.8 | +11.5 | -7.5 | 44.0 |
| 2026-08-12 | -32.0 | +14.2 | +12.5 | +9.2 | 43.5 |
| 2026-08-13 | +29.0 | -2.8 | -10.8 | +4.2 | 34.5 |
| 2026-08-14 | +20.2 | -1.8 | +14.5 | -15.8 | 43.2 |
| 2026-08-17 | +21.8 | -9.5 | +4.0 | -0.5 | 35.2 |
| 2026-08-18 | -39.0 | +45.2 | -9.5 | -11.0 | 57.0 |
| 2026-08-19 | -37.0 | +18.5 | -16.8 | -21.5 | 65.0 |
| 2026-08-20 | +25.2 | -19.0 | -16.5 | +30.0 | 54.0 |
| 2026-08-21 | +26.8 | -9.2 | +22.8 | -22.0 | 57.0 |
| 2026-09-01 | +45.8 | -16.5 | +17.5 | +14.5 | 70.8 |
| 2026-09-02 | +29.5 | -2.2 | -15.2 | +29.0 | 68.0 |
| 2026-09-15 | +53.2 | -7.2 | +10.8 | +4.5 | 78.8 |
| 2026-11-24 | -139.2 | +81.5 | -29.0 | -1.8 | 178.2 |
| 2026-11-25 | -40.5 | +70.5 | -24.8 | -58.5 | 96.5 |
| 2026-11-26 | -63.8 | +1.5 | +30.5 | +63.0 | 123.8 |
| 2026-11-27 | -16.5 | +10.5 | -44.2 | -28.8 | 93.8 |

## Direction counts

| Phase | UP | DOWN | FLAT |
|---|---:|---:|---:|
| FLOW | 10 | 11 | 0 |
| PRIMING | 11 | 10 | 0 |
| SPIKE | 9 | 12 | 0 |
| POST | 10 | 11 | 0 |
| **denominator** | 21 | 21 | 21 |

## Average percentage per phase

| Phase | median | mean | min | max | mean when UP | mean when DOWN |
|---|---:|---:|---:|---:|---:|---:|
| FLOW | 47% | 53% | 18% | 84% | 59% (n=10) | 49% (n=11) |
| PRIMING | 16% | 24% | 1% | 79% | 31% (n=11) | 16% (n=10) |
| SPIKE | 25% | 26% | 11% | 47% | 25% (n=9) | 26% (n=12) |
| POST | 33% | 34% | 1% | 96% | 39% (n=10) | 29% (n=11) |

## Stage 1 — up/down per session

Direction only, one row per day, kept separate from the normalized magnitudes above.

| Date | FLOW | PRIMING | SPIKE | POST |
|---|---|---|---|---|
| 2026-07-30 | DOWN | UP | DOWN | UP |
| 2026-08-03 | DOWN | UP | DOWN | DOWN |
| 2026-08-04 | UP | DOWN | DOWN | UP |
| 2026-08-06 | UP | DOWN | DOWN | UP |
| 2026-08-07 | DOWN | UP | UP | DOWN |
| 2026-08-10 | DOWN | UP | UP | DOWN |
| 2026-08-12 | DOWN | UP | UP | UP |
| 2026-08-13 | UP | DOWN | DOWN | UP |
| 2026-08-14 | UP | DOWN | UP | DOWN |
| 2026-08-17 | UP | DOWN | UP | DOWN |
| 2026-08-18 | DOWN | UP | DOWN | DOWN |
| 2026-08-19 | DOWN | UP | DOWN | DOWN |
| 2026-08-20 | UP | DOWN | DOWN | UP |
| 2026-08-21 | UP | DOWN | UP | DOWN |
| 2026-09-01 | UP | DOWN | UP | UP |
| 2026-09-02 | UP | DOWN | DOWN | UP |
| 2026-09-15 | UP | DOWN | UP | UP |
| 2026-11-24 | DOWN | UP | DOWN | DOWN |
| 2026-11-25 | DOWN | UP | DOWN | DOWN |
| 2026-11-26 | DOWN | UP | UP | UP |
| 2026-11-27 | DOWN | UP | DOWN | DOWN |

## Limits

- n=21, descriptive only. The recurrence gate is 30.
- PRIMING's direction never varies across the available sessions, so a direction-conditioned average for it is not meaningful by construction.
- The event range is a definition, not a discovery. It is stable across these sessions but it is still a choice.
- No predictive claim is made anywhere in this report.

