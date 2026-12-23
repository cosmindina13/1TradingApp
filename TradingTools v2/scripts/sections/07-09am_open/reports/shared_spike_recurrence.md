# spike_recurrence — 07-09am

21 usable sessions (2026-07-30 → 2026-11-27; 3 overnight-rollover dates excluded) · DEFAULT config: 887 spikes, 81 recurring windows, 811 spikes inside them, 76 dropped as non-recurring.

## A · Recurring windows inside this section

13 of the 81 windows intersect the buffered window 06:45-09:15; 131 of 887 spikes (14.8%) peak inside it, vs 106 (12.0%) inside the nominal 07:00-09:00.

| center | window | width | days | rate | mean ratio | max ratio |
| --- | --- | --- | --- | --- | --- | --- |
| 09:04 | 09:00–09:07 | 7 | 21 | 100.0% (21/21) | 3.30 | 6.02 |
| 08:05 | 08:00–08:09 | 9 | 19 | 90.5% (19/21) | 4.13 | 7.00 |
| 06:59 | 06:53–07:03 | 10 | 18 | 85.7% (18/21) | 2.28 | 6.14 |
| 07:33 | 07:30–07:37 | 7 | 15 | 71.4% (15/21) | 1.91 | 3.44 |
| 07:20 | 07:15–07:24 | 9 | 10 | 47.6% (10/21) | 1.56 | 2.33 |
| 07:49 | 07:43–07:53 | 10 | 8 | 38.1% (8/21) | 1.46 | 1.80 |
| 08:18 | 08:13–08:23 | 10 | 8 | 38.1% (8/21) | 1.97 | 3.33 |
| 08:42 | 08:36–08:46 | 10 | 8 | 38.1% (8/21) | 1.71 | 3.47 |
| 09:18 | 09:14–09:22 | 8 | 8 | 38.1% (8/21) | 1.48 | 1.79 |
| 08:31 | 08:25–08:35 | 10 | 5 | 23.8% (5/21) | 1.59 | 2.02 |
| 08:50 | 08:47–08:53 | 6 | 5 | 23.8% (5/21) | 1.74 | 2.27 |
| 06:45 | 06:41–06:50 | 9 | 4 | 19.0% (4/21) | 1.55 | 1.80 |
| 07:06 | 07:04–07:10 | 6 | 4 | 19.0% (4/21) | 1.90 | 2.20 |

## B · Strict config — ratio 2.0, tolerance 5, min 5 days

312 spikes, 18 windows survive; 3 fall inside 06:45-09:15.

| center | days | rate | mean ratio | in section |
| --- | --- | --- | --- | --- |
| 08:00 | 20 | 95.2% (20/21) | 4.37 | yes |
| 12:00 | 19 | 90.5% (19/21) | 3.74 | . |
| 20:59 | 19 | 90.5% (19/21) | 4.69 | . |
| 09:00 | 16 | 76.2% (16/21) | 3.65 | yes |
| 23:02 | 15 | 71.4% (15/21) | 6.29 | . |
| 07:02 | 14 | 66.7% (14/21) | 2.66 | yes |
| 14:32 | 14 | 66.7% (14/21) | 7.52 | . |
| 13:02 | 13 | 61.9% (13/21) | 2.63 | . |
| 06:01 | 8 | 38.1% (8/21) | 2.67 | . |
| 13:27 | 7 | 33.3% (7/21) | 6.69 | . |
| 14:00 | 6 | 28.6% (6/21) | 2.53 | . |
| 06:31 | 5 | 23.8% (5/21) | 2.77 | . |
| 10:00 | 5 | 23.8% (5/21) | 2.29 | . |
| 11:00 | 5 | 23.8% (5/21) | 2.50 | . |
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
