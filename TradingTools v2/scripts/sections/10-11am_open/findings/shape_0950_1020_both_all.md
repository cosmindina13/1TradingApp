# NQ 09:50-10:20 UTC shape scan

# NQ 09:50-10:20 UTC movement-shape scan

- Resolution: 1min
- Valid sessions: 21
- Excluded sessions: 3
- Core: 09:50:00-10:20:00 UTC
- Context: 09:45:00-10:25:00 UTC

## Scenario distribution

| Scenario | Sessions | Percent |
|---|---:|---:|
| ACCELERATION_THEN_CONSOLIDATION | 1 | 4.8% |
| CHOPPY_NO_CLEAR_LEG | 7 | 33.3% |
| CONTINUATION_WITH_COUNTER | 3 | 14.3% |
| COUNTER_REVERSAL | 7 | 33.3% |
| MIXED | 3 | 14.3% |

## Construct frequencies

| Construct | Sessions | Percent | Avg duration (min) |
|---|---:|---:|---:|
| ACCELERATION | 13 | 61.9% | 3.4 |
| BREAKOUT | 4 | 19.0% | 3.0 |
| CONSOLIDATION | 14 | 66.7% | 3.92 |
| CONTINUATION | 9 | 42.9% | 1.89 |
| COUNTER_LEG | 12 | 57.1% | 3.0 |
| IMPULSE | 6 | 28.6% | 3.2 |
| REJECTION | 12 | 57.1% | 2.5 |
| REVERSAL | 12 | 57.1% | 2.4 |

## Anchor metrics

- **initial**: net avg 5.67 ticks, range avg 113.57 ticks.
- **response**: net avg 5.67 ticks, range avg 61.48 ticks.
- **follow**: net avg -19.71 ticks, range avg 161.62 ticks.
- **counter**: net avg -18.38 ticks, range avg 92.9 ticks.
- **bridge**: net avg 2.1 ticks, range avg 107.24 ticks.
- **late**: net avg -6.57 ticks, range avg 111.67 ticks.

## Definitions

- `IMPULSE`: sustained one-sided displacement meeting the calibrated net and efficiency floor.
- `REJECTION`: opposing probe with a small body and a meaningful opposing wick.
- `CONTINUATION`: follow-through in the prior direction with sufficient net excursion.
- `REVERSAL`: opposing displacement that clears the configured retracement condition.
- `CONSOLIDATION`: bounded overlap within the configured price band.
- `ACCELERATION`: bar expansion above the resolution-specific large-bar threshold.
- `COUNTER_LEG`: opposing leg that has not yet proven a reversal.
- `BREAKOUT`: exit from a detected consolidation band with follow-through.

Direction is secondary; frequencies use the session denominator and include no-fire/ambiguous sessions.


# NQ 09:50-10:20 UTC movement-shape scan

- Resolution: 15sec
- Valid sessions: 21
- Excluded sessions: 3
- Core: 09:50:00-10:20:00 UTC
- Context: 09:45:00-10:25:00 UTC

## Scenario distribution

| Scenario | Sessions | Percent |
|---|---:|---:|
| ACCELERATION_THEN_CONSOLIDATION | 2 | 9.5% |
| CHOPPY_NO_CLEAR_LEG | 5 | 23.8% |
| COUNTER_REVERSAL | 7 | 33.3% |
| MIXED | 7 | 33.3% |

## Construct frequencies

| Construct | Sessions | Percent | Avg duration (min) |
|---|---:|---:|---:|
| ACCELERATION | 18 | 85.7% | 1.71 |
| BREAKOUT | 2 | 9.5% | 1.5 |
| CONSOLIDATION | 17 | 81.0% | 3.24 |
| CONTINUATION | 2 | 9.5% | 1.5 |
| COUNTER_LEG | 14 | 66.7% | 0.6 |
| IMPULSE | 1 | 4.8% | 2.25 |
| REJECTION | 18 | 85.7% | 2.86 |
| REVERSAL | 14 | 66.7% | 0.6 |

## Anchor metrics

- **initial**: net avg 5.67 ticks, range avg 113.57 ticks.
- **response**: net avg 5.67 ticks, range avg 61.48 ticks.
- **follow**: net avg -19.71 ticks, range avg 161.62 ticks.
- **counter**: net avg -18.38 ticks, range avg 92.9 ticks.
- **bridge**: net avg 2.1 ticks, range avg 107.24 ticks.
- **late**: net avg -6.57 ticks, range avg 111.67 ticks.

## Definitions

- `IMPULSE`: sustained one-sided displacement meeting the calibrated net and efficiency floor.
- `REJECTION`: opposing probe with a small body and a meaningful opposing wick.
- `CONTINUATION`: follow-through in the prior direction with sufficient net excursion.
- `REVERSAL`: opposing displacement that clears the configured retracement condition.
- `CONSOLIDATION`: bounded overlap within the configured price band.
- `ACCELERATION`: bar expansion above the resolution-specific large-bar threshold.
- `COUNTER_LEG`: opposing leg that has not yet proven a reversal.
- `BREAKOUT`: exit from a detected consolidation band with follow-through.

Direction is secondary; frequencies use the session denominator and include no-fire/ambiguous sessions.
