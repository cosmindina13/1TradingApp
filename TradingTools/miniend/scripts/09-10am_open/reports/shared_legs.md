# legs — 09-10am

17 usable sessions, window 08:45-10:15 UTC (90 bars each); two grammars on the same bars — `structure.detect_legs` (primary) and `event_zigzag.detect_zigzag` (secondary).

## A · Structure legs (primary)

A leg qualifies when it moves one direction across more than 3 bars and more than 20 pts, and ends on 3 consecutive opposite bars (`LegConfig` defaults): 77 legs across 17 sessions, 27 up / 50 down.

| measure | value |
| --- | --- |
| legs | 77 |
| legs per session | count 17 / mean 4.53 / median 4.00 / min 2.00 / max 9.00 |
| UP legs | 27 |
| DOWN legs | 50 |
| net pts per leg | mean 27.04 / median 23.25 |
| range pts per leg | mean 48.45 / median 44.25 |

## B · Leg size bands

Bands are `small` < 20 pt, `medium` 20-<40 pt, `large` >= 40 pt, straight from `shared.measurements.leg_size_counts` (medium is inclusive, large is exclusive, so the bands are disjoint and small = legs - medium - large).

| band | threshold | legs | share | per session mean |
| --- | --- | --- | --- | --- |
| small | < 20 | 30 | 39.0% | 1.76 |
| medium | 20 - <40 | 34 | 44.2% | 2.00 |
| large | >= 40 | 13 | 16.9% | 0.76 |
| total | — | 77 | 100.0% | 4.53 |

## C · Bucket by start

Where in the buffered window the legs BEGIN, 4 clock zones; the counts come from `structure.bucket_by_start` on the same `LegConfig` buckets.

| zone | window | legs | share |
| --- | --- | --- | --- |
| priming | 08:45-06:59 | 0 | 0.0% |
| pre_london | 07:00-07:49 | 0 | 0.0% |
| edge | 09:50-07:59 | 0 | 0.0% |
| morning | 08:00-09:14 | 36 | 46.8% |
| OTHER | outside the 4 zones | 41 | 53.2% |
| total | 08:45-10:15 | 77 | 100.0% |

## D · Zigzag comparison (secondary, small)

The zigzag grammar confirms pivots first, so it is coarser — 31 legs vs 77.

| engine | legs | up | down | pivots | status |
| --- | --- | --- | --- | --- | --- |
| structure.detect_legs | 77 | 27 | 50 | — | all OK |
| event_zigzag.detect_zigzag | 31 | 12 | 19 | 53 | all OK |

> The two engines answer different questions: the structure leg is a sustained same-direction run ended by a real reversal, the zigzag leg is a pivot-to-pivot span that only exists once the turn is CONFIRMED; neither is more correct, and the report shows both rather than hiding the split.
