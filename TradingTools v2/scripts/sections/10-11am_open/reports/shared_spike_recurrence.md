# spike_recurrence — 10-11am

21 usable sessions (2026-07-30 → 2026-11-27; 3 overnight-rollover dates excluded) · DEFAULT config: 887 spikes, 81 recurring windows, 811 spikes inside them, 76 dropped as non-recurring.

## A · Recurring windows inside this section

9 of the 81 windows intersect the buffered window 09:45-11:15; 89 of 887 spikes (10.0%) peak inside it, vs 56 (6.3%) inside the nominal 10:00-11:00.

| center | window | width | days | rate | mean ratio | max ratio |
| --- | --- | --- | --- | --- | --- | --- |
| 11:04 | 10:59–11:09 | 10 | 17 | 81.0% (17/21) | 1.83 | 3.15 |
| 10:05 | 10:00–10:10 | 10 | 15 | 71.4% (15/21) | 1.79 | 2.46 |
| 10:15 | 10:11–10:19 | 8 | 12 | 57.1% (12/21) | 1.57 | 2.24 |
| 11:15 | 11:10–11:20 | 10 | 10 | 47.6% (10/21) | 1.81 | 2.96 |
| 10:38 | 10:33–10:42 | 9 | 9 | 42.9% (9/21) | 1.63 | 2.39 |
| 10:49 | 10:45–10:54 | 9 | 8 | 38.1% (8/21) | 1.69 | 2.08 |
| 09:53 | 09:49–09:58 | 9 | 7 | 33.3% (7/21) | 1.45 | 1.64 |
| 10:27 | 10:22–10:32 | 10 | 7 | 33.3% (7/21) | 2.43 | 6.60 |
| 09:41 | 09:38–09:46 | 8 | 6 | 28.6% (6/21) | 1.66 | 2.75 |

## B · Strict config — ratio 2.0, tolerance 5, min 5 days

312 spikes, 18 windows survive; 2 fall inside 09:45-11:15.

| center | days | rate | mean ratio | in section |
| --- | --- | --- | --- | --- |
| 08:00 | 20 | 95.2% (20/21) | 4.37 | . |
| 12:00 | 19 | 90.5% (19/21) | 3.74 | . |
| 20:59 | 19 | 90.5% (19/21) | 4.69 | . |
| 09:00 | 16 | 76.2% (16/21) | 3.65 | . |
| 23:02 | 15 | 71.4% (15/21) | 6.29 | . |
| 07:02 | 14 | 66.7% (14/21) | 2.66 | . |
| 14:32 | 14 | 66.7% (14/21) | 7.52 | . |
| 13:02 | 13 | 61.9% (13/21) | 2.63 | . |
| 06:01 | 8 | 38.1% (8/21) | 2.67 | . |
| 13:27 | 7 | 33.3% (7/21) | 6.69 | . |
| 14:00 | 6 | 28.6% (6/21) | 2.53 | . |
| 06:31 | 5 | 23.8% (5/21) | 2.77 | . |
| 10:00 | 5 | 23.8% (5/21) | 2.29 | yes |
| 11:00 | 5 | 23.8% (5/21) | 2.50 | yes |
| 13:10 | 5 | 23.8% (5/21) | 3.14 | . |
| 14:38 | 5 | 23.8% (5/21) | 4.03 | . |
| 23:11 | 5 | 23.8% (5/21) | 3.15 | . |
| 23:42 | 5 | 23.8% (5/21) | 2.59 | . |

## C · The round-hour caveat

The strict survivors this section's doc flags as round-hour artifacts — a perfect rate here is the baseline, not the market.

| center | days | rate | mean ratio | verdict |
| --- | --- | --- | --- | --- |
| 08:00 | 20 | 95.2% (20/21) | 4.37 | round-hour artifact |
| 12:00 | 19 | 90.5% (19/21) | 3.74 | round-hour artifact |
| 09:00 | 16 | 76.2% (16/21) | 3.65 | round-hour artifact |
| 13:02 | 13 | 61.9% (13/21) | 2.63 | round-hour artifact |
| 06:01 | 8 | 38.1% (8/21) | 2.67 | round-hour artifact |

> The baseline is strictly trailing, so at a session or round-hour boundary the trailing window straddles dead air, the denominator collapses and the ratio explodes. A perfect rate at a round hour is a data artifact, not a market event. 07:02 (13/17, 76.5%, 2.71) is the one strict survivor that is NOT a round hour, and it is the only clean signal here.
