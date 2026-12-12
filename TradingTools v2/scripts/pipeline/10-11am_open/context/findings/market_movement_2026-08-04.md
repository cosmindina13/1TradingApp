# NQ 09:50-10:30 UTC Market-Movement Layer

Generated: `2026-09-24T04:25:53.910232Z`  
Database: `E:\1TradingApp\TradingTools\data\replaydata.duckdb`  
Timezone: UTC; all windows are half-open.

## Scope

This Layer 2 report measures basic market movement around the frozen V1 event. It does not alter V1 labels or make trading predictions.

| Item | Count |
|---|---:|
| Scanner sessions | 1 |
| Complete previous/current pairs | 1 |
| Missing previous day | 0 |
| Missing current coverage | 0 |

## Descriptive Heuristics

- Flat direction: absolute net movement is at most max(0.25 points, 0.05 x range).
- Moderate/strong: directional efficiency reaches 0.4 / 0.6.
- Strength is scale-relative and intentionally coarse.

## Current Full-Movement Direction

| Direction | Sessions | Percent | Denominator |
|---|---:|---:|---:|
| DOWN | 1 | 100.0% | 1 |

## Previous -> Current Direction

| Transition | Sessions | Percent | Denominator |
|---|---:|---:|---:|
| FLIPPED | 1 | 100.0% | 1 |

## Current Full-Movement Strength

| Strength | Sessions | Percent | Denominator |
|---|---:|---:|---:|
| WEAK | 1 | 100.0% | 1 |

## V1 Scenario By Current Direction

| Current direction | V1 1-minute scenario | Sessions | Percent | Denominator |
|---|---|---:|---:|---:|
| DOWN | COUNTER_REVERSAL | 1 | 100.0% | 1 |

## V1 Scenario By Current Strength

| Current strength | V1 1-minute scenario | Sessions | Percent | Denominator |
|---|---|---:|---:|---:|
| WEAK | COUNTER_REVERSAL | 1 | 100.0% | 1 |

## Resolution Agreement

1/1 = 100.0% across complete pairs.

## Per-Session Read

| Date | Previous date | Current | Transition | V1 1-minute | V1 15-second | Reversals | Alignment |
|---|---|---|---|---|---|---:|---:|
| 2026-08-04 | 2026-08-03 | DOWN/WEAK | FLIPPED | COUNTER_REVERSAL | COUNTER_REVERSAL | 2 | 2 |

## Interpretation Guardrail

These are conditional frequencies from a small exploratory sample. A percentage is not a prediction, and no relationship is promoted without more data and out-of-sample testing.
