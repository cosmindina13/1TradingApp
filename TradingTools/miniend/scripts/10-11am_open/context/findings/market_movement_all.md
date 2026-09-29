# NQ 09:50-10:30 UTC Market-Movement Layer

Generated: `2026-09-24T04:30:15.274302Z`  
Database: `E:\1TradingApp\TradingTools\data\replaydata.duckdb`  
Timezone: UTC; all windows are half-open.

## Scope

This Layer 2 report measures basic market movement around the frozen V1 event. It does not alter V1 labels or make trading predictions.

| Item | Count |
|---|---:|
| Scanner sessions | 17 |
| Complete previous/current pairs | 16 |
| Missing previous day | 1 |
| Missing current coverage | 0 |

## Descriptive Heuristics

- Flat direction: absolute net movement is at most max(0.25 points, 0.05 x range).
- Moderate/strong: directional efficiency reaches 0.4 / 0.6.
- Strength is scale-relative and intentionally coarse.

## Current Full-Movement Direction

| Direction | Sessions | Percent | Denominator |
|---|---:|---:|---:|
| DOWN | 10 | 62.5% | 16 |
| FLAT | 1 | 6.2% | 16 |
| UP | 5 | 31.2% | 16 |

## Previous -> Current Direction

| Transition | Sessions | Percent | Denominator |
|---|---:|---:|---:|
| DIRECTIONAL_TO_FLAT | 1 | 6.2% | 16 |
| FLIPPED | 5 | 31.2% | 16 |
| SAME_DOWN | 7 | 43.8% | 16 |
| SAME_UP | 3 | 18.8% | 16 |

## Current Full-Movement Strength

| Strength | Sessions | Percent | Denominator |
|---|---:|---:|---:|
| FLAT | 1 | 6.2% | 16 |
| MODERATE | 4 | 25.0% | 16 |
| STRONG | 3 | 18.8% | 16 |
| WEAK | 8 | 50.0% | 16 |

## V1 Scenario By Current Direction

| Current direction | V1 1-minute scenario | Sessions | Percent | Denominator |
|---|---|---:|---:|---:|
| DOWN | ACCELERATION_THEN_CONSOLIDATION | 1 | 10.0% | 10 |
| DOWN | CHOPPY_NO_CLEAR_LEG | 5 | 50.0% | 10 |
| DOWN | CONTINUATION_WITH_COUNTER | 1 | 10.0% | 10 |
| DOWN | COUNTER_REVERSAL | 3 | 30.0% | 10 |
| FLAT | COUNTER_REVERSAL | 1 | 100.0% | 1 |
| UP | CHOPPY_NO_CLEAR_LEG | 1 | 20.0% | 5 |
| UP | CONTINUATION_WITH_COUNTER | 1 | 20.0% | 5 |
| UP | MIXED | 3 | 60.0% | 5 |

## V1 Scenario By Current Strength

| Current strength | V1 1-minute scenario | Sessions | Percent | Denominator |
|---|---|---:|---:|---:|
| FLAT | COUNTER_REVERSAL | 1 | 100.0% | 1 |
| MODERATE | CHOPPY_NO_CLEAR_LEG | 1 | 25.0% | 4 |
| MODERATE | COUNTER_REVERSAL | 1 | 25.0% | 4 |
| MODERATE | MIXED | 2 | 50.0% | 4 |
| STRONG | ACCELERATION_THEN_CONSOLIDATION | 1 | 33.3% | 3 |
| STRONG | COUNTER_REVERSAL | 1 | 33.3% | 3 |
| STRONG | MIXED | 1 | 33.3% | 3 |
| WEAK | CHOPPY_NO_CLEAR_LEG | 5 | 62.5% | 8 |
| WEAK | CONTINUATION_WITH_COUNTER | 2 | 25.0% | 8 |
| WEAK | COUNTER_REVERSAL | 1 | 12.5% | 8 |

## Resolution Agreement

8/16 = 50.0% across complete pairs.

## Per-Session Read

| Date | Previous date | Current | Transition | V1 1-minute | V1 15-second | Reversals | Alignment |
|---|---|---|---|---|---|---:|---:|
| 2026-07-30 | - | UP/STRONG | - | CHOPPY_NO_CLEAR_LEG | MIXED | 0 | 4 |
| 2026-08-03 | 2026-07-30 | UP/WEAK | SAME_UP | CONTINUATION_WITH_COUNTER | MIXED | 1 | 2 |
| 2026-08-04 | 2026-08-03 | DOWN/WEAK | FLIPPED | COUNTER_REVERSAL | COUNTER_REVERSAL | 2 | 2 |
| 2026-08-06 | 2026-08-04 | DOWN/WEAK | SAME_DOWN | CONTINUATION_WITH_COUNTER | MIXED | 2 | 3 |
| 2026-08-07 | 2026-08-06 | UP/WEAK | FLIPPED | CHOPPY_NO_CLEAR_LEG | MIXED | 2 | 2 |
| 2026-08-10 | 2026-08-07 | UP/MODERATE | SAME_UP | MIXED | CHOPPY_NO_CLEAR_LEG | 2 | 3 |
| 2026-08-12 | 2026-08-10 | UP/MODERATE | SAME_UP | MIXED | CHOPPY_NO_CLEAR_LEG | 2 | 3 |
| 2026-08-13 | 2026-08-12 | DOWN/WEAK | FLIPPED | CHOPPY_NO_CLEAR_LEG | CHOPPY_NO_CLEAR_LEG | 1 | 3 |
| 2026-08-14 | 2026-08-13 | DOWN/WEAK | SAME_DOWN | CHOPPY_NO_CLEAR_LEG | ACCELERATION_THEN_CONSOLIDATION | 1 | 2 |
| 2026-08-17 | 2026-08-14 | DOWN/MODERATE | SAME_DOWN | CHOPPY_NO_CLEAR_LEG | ACCELERATION_THEN_CONSOLIDATION | 1 | 3 |
| 2026-08-18 | 2026-08-17 | DOWN/WEAK | SAME_DOWN | CHOPPY_NO_CLEAR_LEG | MIXED | 1 | 3 |
| 2026-08-19 | 2026-08-18 | DOWN/STRONG | SAME_DOWN | ACCELERATION_THEN_CONSOLIDATION | ACCELERATION_THEN_CONSOLIDATION | 0 | 4 |
| 2026-08-20 | 2026-08-19 | UP/STRONG | FLIPPED | MIXED | MIXED | 2 | 3 |
| 2026-08-21 | 2026-08-20 | DOWN/WEAK | FLIPPED | CHOPPY_NO_CLEAR_LEG | CHOPPY_NO_CLEAR_LEG | 3 | 2 |
| 2026-09-01 | 2026-08-21 | DOWN/STRONG | SAME_DOWN | COUNTER_REVERSAL | COUNTER_REVERSAL | 0 | 4 |
| 2026-09-02 | 2026-09-01 | DOWN/MODERATE | SAME_DOWN | COUNTER_REVERSAL | COUNTER_REVERSAL | 2 | 3 |
| 2026-09-15 | 2026-09-02 | FLAT/FLAT | DIRECTIONAL_TO_FLAT | COUNTER_REVERSAL | COUNTER_REVERSAL | 1 | 2 |

## Interpretation Guardrail

These are conditional frequencies from a small exploratory sample. A percentage is not a prediction, and no relationship is promoted without more data and out-of-sample testing.
