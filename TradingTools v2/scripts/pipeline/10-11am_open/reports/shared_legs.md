# legs — 10-11am

17 usable sessions, window 09:45-11:15 UTC (90 bars each); two grammars on the same bars — `structure.detect_legs` (primary) and `event_zigzag.detect_zigzag` (secondary).

## A · Structure legs (primary)

A leg qualifies when it moves one direction across more than 3 bars and more than 20 pts, and ends on 3 consecutive opposite bars (`LegConfig` defaults): 78 legs across 17 sessions, 37 up / 41 down.

| measure | value |
| --- | --- |
| legs | 78 |
| legs per session | count 17 / mean 4.59 / median 5.00 / min 2.00 / max 7.00 |
| UP legs | 37 |
| DOWN legs | 41 |
| net pts per leg | mean 21.13 / median 17.12 |
| range pts per leg | mean 39.23 / median 37.75 |

## B · Leg size bands

Bands are `small` < 20 pt, `medium` 20-<40 pt, `large` >= 40 pt, straight from `shared.measurements.leg_size_counts` (medium is inclusive, large is exclusive, so the bands are disjoint and small = legs - medium - large).

| band | threshold | legs | share | per session mean |
| --- | --- | --- | --- | --- |
| small | < 20 | 42 | 53.8% | 2.47 |
| medium | 20 - <40 | 28 | 35.9% | 1.65 |
| large | >= 40 | 8 | 10.3% | 0.47 |
| total | — | 78 | 100.0% | 4.59 |

## C · Bucket by start

Where in the buffered window the legs BEGIN, 4 clock zones that tile 09:45-11:15 with no gap and no overlap; the counts come from `structure.bucket_by_start` on the same `LegConfig` buckets.

| zone | window | legs | share |
| --- | --- | --- | --- |
| pre | 09:45-09:59 | 24 | 30.8% |
| event_1 | 10:00-10:24 | 19 | 24.4% |
| event_2 | 10:25-10:59 | 23 | 29.5% |
| post | 11:00-11:15 | 12 | 15.4% |
| OTHER | outside the 4 zones | 0 | 0.0% |
| total | 09:45-11:15 | 78 | 100.0% |

## D · Zigzag comparison (secondary, small)

The zigzag grammar confirms pivots first, so it is coarser — 48 legs vs 78.

| engine | legs | up | down | pivots | status |
| --- | --- | --- | --- | --- | --- |
| structure.detect_legs | 78 | 37 | 41 | — | all OK |
| event_zigzag.detect_zigzag | 48 | 24 | 24 | 70 | all OK |

> The two engines answer different questions: the structure leg is a sustained same-direction run ended by a real reversal, the zigzag leg is a pivot-to-pivot span that only exists once the turn is CONFIRMED; neither is more correct, and the report shows both rather than hiding the split.
