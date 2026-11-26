# spike_recurrence — 09-10am

17 usable sessions (2026-07-30 → 2026-09-15; 3 overnight-rollover dates excluded) · DEFAULT config: 742 spikes, 79 recurring windows, 679 spikes inside them, 63 dropped as non-recurring.

## A · Recurring windows inside this section

9 of the 79 windows intersect the buffered window 08:45-10:15; 65 of 742 spikes (8.8%) peak inside it, vs 82 (11.1%) inside the nominal 07:00-09:00.

| center | window | width | days | rate | mean ratio | max ratio |
| --- | --- | --- | --- | --- | --- | --- |
| 09:03 | 09:00–09:06 | 6 | 17 | 100.0% (17/17) | 3.63 | 6.02 |
| 10:05 | 10:00–10:10 | 10 | 14 | 82.4% (14/17) | 1.81 | 2.46 |
| 10:15 | 10:11–10:19 | 8 | 10 | 58.8% (10/17) | 1.55 | 2.24 |
| 08:42 | 08:36–08:46 | 10 | 7 | 41.2% (7/17) | 1.75 | 3.47 |
| 09:17 | 09:14–09:21 | 7 | 7 | 41.2% (7/17) | 1.50 | 1.79 |
| 09:31 | 09:27–09:36 | 9 | 7 | 41.2% (7/17) | 1.47 | 1.72 |
| 09:52 | 09:49–09:58 | 9 | 6 | 35.3% (6/17) | 1.44 | 1.64 |
| 08:49 | 08:47–08:52 | 5 | 4 | 23.5% (4/17) | 1.83 | 2.27 |
| 09:42 | 09:38–09:46 | 8 | 3 | 17.6% (3/17) | 1.43 | 1.54 |

## B · Strict config — ratio 2.0, tolerance 5, min 5 days

274 spikes, 12 windows survive; 2 fall inside 08:45-10:15.

| center | days | rate | mean ratio | in section |
| --- | --- | --- | --- | --- |
| 20:59 | 17 | 100.0% (17/17) | 4.96 | . |
| 08:00 | 16 | 94.1% (16/17) | 4.79 | . |
| 12:00 | 16 | 94.1% (16/17) | 3.99 | . |
| 09:00 | 14 | 82.4% (14/17) | 3.85 | yes |
| 07:02 | 13 | 76.5% (13/17) | 2.71 | . |
| 14:32 | 13 | 76.5% (13/17) | 7.90 | . |
| 23:02 | 13 | 76.5% (13/17) | 5.91 | . |
| 13:02 | 11 | 64.7% (11/17) | 2.60 | . |
| 06:01 | 8 | 47.1% (8/17) | 2.67 | . |
| 13:27 | 7 | 41.2% (7/17) | 6.69 | . |
| 14:00 | 6 | 35.3% (6/17) | 2.53 | . |
| 10:00 | 5 | 29.4% (5/17) | 2.29 | yes |

## C · The round-hour caveat

The strict survivors this section's doc flags as round-hour artifacts — a perfect rate here is the baseline, not the market.

| center | days | rate | mean ratio | verdict |
| --- | --- | --- | --- | --- |
| 08:00 | 16 | 94.1% (16/17) | 4.79 | round-hour artifact |
| 12:00 | 16 | 94.1% (16/17) | 3.99 | round-hour artifact |
| 09:00 | 14 | 82.4% (14/17) | 3.85 | round-hour artifact |
| 13:02 | 11 | 64.7% (11/17) | 2.60 | round-hour artifact |
| 06:01 | 8 | 47.1% (8/17) | 2.67 | round-hour artifact |

> The baseline is strictly trailing, so at a session or round-hour boundary the trailing window straddles dead air, the denominator collapses and the ratio explodes. A perfect rate at a round hour is a data artifact, not a market event. 07:02 (13/17, 76.5%, 2.71) is the one strict survivor that is NOT a round hour, and it is the only clean signal here.
