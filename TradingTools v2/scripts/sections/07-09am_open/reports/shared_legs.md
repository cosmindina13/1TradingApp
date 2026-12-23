# legs — 07-09am

21 usable sessions, window 06:45-09:15 UTC (150 bars each); two grammars on the same bars — `structure.detect_legs` (primary) and `event_zigzag.detect_zigzag` (secondary).

## A · Structure legs (primary)

A leg qualifies when it moves one direction across more than 3 bars and more than 20 pts, and ends on 3 consecutive opposite bars (`LegConfig` defaults): 155 legs across 21 sessions, 72 up / 83 down.

| measure | value |
| --- | --- |
| legs | 155 |
| legs per session | count 21 / mean 7.38 / median 7.00 / min 4.00 / max 13.00 |
| UP legs | 72 |
| DOWN legs | 83 |
| net pts per leg | mean 29.79 / median 22.25 |
| range pts per leg | mean 53.53 / median 45.25 |

## B · Leg size bands

Bands are `small` < 20 pt, `medium` 20-<40 pt, `large` >= 40 pt, straight from `shared.measurements.leg_size_counts` (medium is inclusive, large is exclusive, so the bands are disjoint and small = legs - medium - large).

| band | threshold | legs | share | per session mean |
| --- | --- | --- | --- | --- |
| small | < 20 | 67 | 43.2% | 3.19 |
| medium | 20 - <40 | 56 | 36.1% | 2.67 |
| large | >= 40 | 32 | 20.6% | 1.52 |
| total | — | 155 | 100.0% | 7.38 |

## C · Bucket by start

Where in the buffered window the legs BEGIN, 4 clock zones; the counts come from `structure.bucket_by_start` on the same `LegConfig` buckets.

| zone | window | legs | share |
| --- | --- | --- | --- |
| priming | 06:45-06:59 | 25 | 16.1% |
| pre_london | 07:00-07:49 | 49 | 31.6% |
| edge | 07:50-07:59 | 9 | 5.8% |
| morning | 08:00-09:14 | 72 | 46.5% |
| OTHER | outside the 4 zones | 0 | 0.0% |
| total | 06:45-09:15 | 155 | 100.0% |

## D · Zigzag comparison (secondary, small)

The zigzag grammar confirms pivots first, so it is coarser — 66 legs vs 155.

| engine | legs | up | down | pivots | status |
| --- | --- | --- | --- | --- | --- |
| structure.detect_legs | 155 | 72 | 83 | — | all OK |
| event_zigzag.detect_zigzag | 66 | 35 | 31 | 97 | all OK |

> The two engines answer different questions: the structure leg is a sustained same-direction run ended by a real reversal, the zigzag leg is a pivot-to-pivot span that only exists once the turn is CONFIRMED; neither is more correct, and the report shows both rather than hiding the split.
