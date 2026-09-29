# NQ 09:50-10:20 UTC shape scan

# NQ 09:50-10:20 UTC movement-shape scan

- Resolution: 1min
- Valid sessions: 17
- Excluded sessions: 3
- Core: 09:50:00-10:20:00 UTC
- Context: 09:45:00-10:25:00 UTC

## Scenario distribution

| Scenario | Sessions | Percent |
|---|---:|---:|
| ACCELERATION_THEN_CONSOLIDATION | 1 | 5.9% |
| CHOPPY_NO_CLEAR_LEG | 7 | 41.2% |
| CONTINUATION_WITH_COUNTER | 2 | 11.8% |
| COUNTER_REVERSAL | 4 | 23.5% |
| MIXED | 3 | 17.6% |

## Construct frequencies

| Construct | Sessions | Percent | Avg duration (min) |
|---|---:|---:|---:|
| ACCELERATION | 9 | 52.9% | 4.29 |
| BREAKOUT | 4 | 23.5% | 3.0 |
| CONSOLIDATION | 12 | 70.6% | 3.82 |
| CONTINUATION | 8 | 47.1% | 2.0 |
| COUNTER_LEG | 8 | 47.1% | 2.83 |
| IMPULSE | 5 | 29.4% | 3.25 |
| REJECTION | 10 | 58.8% | 3.4 |
| REVERSAL | 8 | 47.1% | 2.83 |

## Anchor metrics

- **initial**: net avg 6.06 ticks, range avg 90.06 ticks.
- **response**: net avg 2.24 ticks, range avg 51.65 ticks.
- **follow**: net avg -14.35 ticks, range avg 156.0 ticks.
- **counter**: net avg -22.94 ticks, range avg 86.71 ticks.
- **bridge**: net avg -0.76 ticks, range avg 97.53 ticks.
- **late**: net avg -6.35 ticks, range avg 97.53 ticks.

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
- Valid sessions: 17
- Excluded sessions: 3
- Core: 09:50:00-10:20:00 UTC
- Context: 09:45:00-10:25:00 UTC

## Scenario distribution

| Scenario | Sessions | Percent |
|---|---:|---:|
| ACCELERATION_THEN_CONSOLIDATION | 3 | 17.6% |
| CHOPPY_NO_CLEAR_LEG | 4 | 23.5% |
| COUNTER_REVERSAL | 4 | 23.5% |
| MIXED | 6 | 35.3% |

## Construct frequencies

| Construct | Sessions | Percent | Avg duration (min) |
|---|---:|---:|---:|
| ACCELERATION | 15 | 88.2% | 1.62 |
| BREAKOUT | 2 | 11.8% | 1.62 |
| CONSOLIDATION | 15 | 88.2% | 3.95 |
| CONTINUATION | 2 | 11.8% | 1.62 |
| COUNTER_LEG | 10 | 58.8% | 0.66 |
| IMPULSE | 1 | 5.9% | 2.25 |
| REJECTION | 14 | 82.4% | 3.35 |
| REVERSAL | 10 | 58.8% | 0.66 |

## Anchor metrics

- **initial**: net avg 6.06 ticks, range avg 90.06 ticks.
- **response**: net avg 2.24 ticks, range avg 51.65 ticks.
- **follow**: net avg -14.35 ticks, range avg 156.0 ticks.
- **counter**: net avg -22.94 ticks, range avg 86.71 ticks.
- **bridge**: net avg -0.76 ticks, range avg 97.53 ticks.
- **late**: net avg -6.35 ticks, range avg 97.53 ticks.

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
