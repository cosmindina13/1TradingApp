# legs — 07-09am

17 usable sessions, window 06:45-09:15 UTC (150 bars each); two grammars on the same bars — `structure.detect_legs` (primary) and `event_zigzag.detect_zigzag` (secondary).

## A · Structure legs (primary)

A leg qualifies when it moves one direction across more than 3 bars and more than 20 pts, and ends on 3 consecutive opposite bars (`LegConfig` defaults): 120 legs across 17 sessions, 58 up / 62 down.

| measure | value |
| --- | --- |
| legs | 120 |
| legs per session | count 17 / mean 7.06 / median 7.00 / min 4.00 / max 13.00 |
| UP legs | 58 |
| DOWN legs | 62 |
| net pts per leg | mean 23.95 / median 19.75 |
| range pts per leg | mean 44.73 / median 40.38 |

## B · Leg size bands

Bands are `small` < 20 pt, `medium` 20-<40 pt, `large` >= 40 pt, straight from `shared.measurements.leg_size_counts` (medium is inclusive, large is exclusive, so the bands are disjoint and small = legs - medium - large).

| band | threshold | legs | share | per session mean |
| --- | --- | --- | --- | --- |
| small | < 20 | 61 | 50.8% | 3.59 |
| medium | 20 - <40 | 42 | 35.0% | 2.47 |
| large | >= 40 | 17 | 14.2% | 1.00 |
| total | — | 120 | 100.0% | 7.06 |

## C · Bucket by start

Where in the buffered window the legs BEGIN, 4 clock zones; the counts come from `structure.bucket_by_start` on the same `LegConfig` buckets.

| zone | window | legs | share |
| --- | --- | --- | --- |
| priming | 06:45-06:59 | 20 | 16.7% |
| pre_london | 07:00-07:49 | 39 | 32.5% |
| edge | 07:50-07:59 | 6 | 5.0% |
| morning | 08:00-09:14 | 55 | 45.8% |
| OTHER | outside the 4 zones | 0 | 0.0% |
| total | 06:45-09:15 | 120 | 100.0% |

## D · Zigzag comparison (secondary, small)

The zigzag grammar confirms pivots first, so it is coarser — 60 legs vs 120.

| engine | legs | up | down | pivots | status |
| --- | --- | --- | --- | --- | --- |
| structure.detect_legs | 120 | 58 | 62 | — | all OK |
| event_zigzag.detect_zigzag | 60 | 33 | 27 | 87 | all OK |

> The two engines answer different questions: the structure leg is a sustained same-direction run ended by a real reversal, the zigzag leg is a pivot-to-pivot span that only exists once the turn is CONFIRMED; neither is more correct, and the report shows both rather than hiding the split.
