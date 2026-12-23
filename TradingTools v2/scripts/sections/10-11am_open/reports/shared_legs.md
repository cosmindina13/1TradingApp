# legs — 10-11am

21 usable sessions, window 09:45-11:15 UTC (90 bars each); two grammars on the same bars — `structure.detect_legs` (primary) and `event_zigzag.detect_zigzag` (secondary).

## A · Structure legs (primary)

A leg qualifies when it moves one direction across more than 3 bars and more than 20 pts, and ends on 3 consecutive opposite bars (`LegConfig` defaults): 98 legs across 21 sessions, 44 up / 54 down.

| measure | value |
| --- | --- |
| legs | 98 |
| legs per session | count 21 / mean 4.67 / median 5.00 / min 2.00 / max 7.00 |
| UP legs | 44 |
| DOWN legs | 54 |
| net pts per leg | mean 24.25 / median 19.12 |
| range pts per leg | mean 45.52 / median 38.88 |

## B · Leg size bands

Bands are `small` < 20 pt, `medium` 20-<40 pt, `large` >= 40 pt, straight from `shared.measurements.leg_size_counts` (medium is inclusive, large is exclusive, so the bands are disjoint and small = legs - medium - large).

| band | threshold | legs | share | per session mean |
| --- | --- | --- | --- | --- |
| small | < 20 | 50 | 51.0% | 2.38 |
| medium | 20 - <40 | 34 | 34.7% | 1.62 |
| large | >= 40 | 14 | 14.3% | 0.67 |
| total | — | 98 | 100.0% | 4.67 |

## C · Bucket by start

Where in the buffered window the legs BEGIN, 4 clock zones that tile 09:45-11:15 with no gap and no overlap; the counts come from `structure.bucket_by_start` on the same `LegConfig` buckets.

| zone | window | legs | share |
| --- | --- | --- | --- |
| pre | 09:45-09:59 | 28 | 28.6% |
| event_1 | 10:00-10:24 | 26 | 26.5% |
| event_2 | 10:25-10:59 | 30 | 30.6% |
| post | 11:00-11:15 | 14 | 14.3% |
| OTHER | outside the 4 zones | 0 | 0.0% |
| total | 09:45-11:15 | 98 | 100.0% |

## D · Zigzag comparison (secondary, small)

The zigzag grammar confirms pivots first, so it is coarser — 54 legs vs 98.

| engine | legs | up | down | pivots | status |
| --- | --- | --- | --- | --- | --- |
| structure.detect_legs | 98 | 44 | 54 | — | all OK |
| event_zigzag.detect_zigzag | 54 | 26 | 28 | 80 | all OK |

> The two engines answer different questions: the structure leg is a sustained same-direction run ended by a real reversal, the zigzag leg is a pivot-to-pivot span that only exists once the turn is CONFIRMED; neither is more correct, and the report shows both rather than hiding the split.
