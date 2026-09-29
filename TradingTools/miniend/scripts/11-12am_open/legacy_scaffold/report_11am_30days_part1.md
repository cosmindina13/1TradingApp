# 11-12am Open — All-Available-Days Evidence

> Descriptive evidence from generic structural detectors and volume
> measurement. Not predictive. Thresholds are first estimates carried from
> the 09-10am calibration and are **not validated for this window**.

## Coverage and denominators

| Module | Candidate dates | Complete | Missing/partial | Valid denominator |
|---|---:|---:|---:|---:|
| Directional legs | 20 | 17 | 3 | 17 |
| Sustained directional runs | 20 | 17 | 3 | 17 |
| BOX / FLAG structures | 20 | 17 | 3 | 17 |
| Volume regime and spikes | 20 | 17 | 3 | 17 |

Missing-data sessions (excluded from every denominator): `2026-07-31, 2026-08-05, 2026-08-11`

## Volume regime and spikes

Local expansion = bar volume / preceding 30 minutes. Hour-regime ratio = 11:00-12:00 mean / 10:00-13:00 mean, same session.

- Hour vs session regime ratio: mean 0.9 / median 0.9 / min 0.7 / max 1.2
- Sessions quieter than the session average: **16/17 (94.1%)**
- Volume episodes (>=2 contiguous bars at >=1.3x local mean): **22** total, mean 1.3/session, zero-fire sessions 5/17
- Peak spike ratio within episodes: mean 3.1 / median 1.9 / min 1.4 / max 13.6

**Interpretation:** 11:00-12:00 is a **below-average hour** relative to the
surrounding 10:00-13:00 session. Absolute volume is not comparable to a
different day's absolute volume, and a quiet hour can still contain the
largest single-bar prints of the session. Read the episode table, not the
raw counts.

### Highest-volume episodes

| Session | Start | End | Minutes | Peak ratio | Mean volume |
|---|---|---|---:|---:|---:|
| `2026-08-17` | `11:29` | `11:32` | 4 | 13.55x | 20786.8 |
| `2026-08-12` | `11:48` | `11:53` | 6 | 11.43x | 10866.2 |
| `2026-08-04` | `11:44` | `11:49` | 6 | 4.37x | 19370.3 |
| `2026-08-04` | `11:30` | `11:34` | 5 | 4.28x | 10418.2 |
| `2026-09-01` | `11:47` | `11:51` | 5 | 3.03x | 945.6 |
| `2026-08-21` | `11:57` | `11:59` | 3 | 2.39x | 4423.0 |
| `2026-08-10` | `11:58` | `11:59` | 2 | 2.38x | 7976.0 |
| `2026-08-20` | `11:25` | `11:26` | 2 | 2.35x | 11006.5 |
| `2026-07-30` | `11:15` | `11:16` | 2 | 2.05x | 12092.0 |
| `2026-08-07` | `11:09` | `11:10` | 2 | 2.0x | 6197.0 |

## Directional legs

A leg is a qualifying directional move that ends on 3 opposite bars. Buckets are mutually exclusive start-time zones, so bucket totals sum to the leg count.

- Total legs: **40** across **17** sessions (2.4/session)
- Legs per session: mean 2.4 / median 3.0 / min 0.0 / max 4.0
- Sessions with no leg: **2/17 (11.8%)**
- Direction split: {'DOWN': 20, 'UP': 20}
- Longest leg per session (minutes): mean 23.4 / median 20.0 / min 0.0 / max 57.0

| Start-time bucket | Legs | Share of legs |
|---|---:|---:|
| `LATE_LEG` | 18 | 45.0% |
| `EARLY_LEG` | 12 | 30.0% |
| `OTHER` | 10 | 25.0% |

## Sustained directional runs

- Total runs: **32** (1.9/session)
- Runs per session: mean 1.9 / median 2.0 / min 0.0 / max 5.0
- Sessions with no run: **2/17 (11.8%)**
- Direction split: {'UP': 16, 'DOWN': 16}
- Longest run per session (minutes): mean 18.8 / median 13.0 / min 0.0 / max 54.0

## BOX / FLAG structures

Drop, then a horizontal shelf held inside a band, then a recovery back out. Without the recovery it is continued selling, not a box.

- Total boxes: **20** (1.2/session)
- Sessions with at least one box: **12/17 (70.6%)**
- Sessions with none: **5/17**
- Box height (points): mean 14.0 / median 14.5 / min 11.2 / max 15.0
- Shelf length (bars): mean 6.2 / median 5.0 / min 3.0 / max 15.0

## Per-session matrix

| Session | Coverage | Legs | Runs | Boxes | Episodes | Hour/regime |
|---|---|---:|---:|---:|---:|---:|
| `2026-07-30` | COMPLETE | 4 | | 1 | | 0 | | 3 | 0.995 |
| `2026-08-03` | COMPLETE | 3 | | 1 | | 0 | | 2 | 0.864 |
| `2026-08-04` | COMPLETE | 2 | | 2 | | 1 | | 2 | 0.974 |
| `2026-08-06` | COMPLETE | 1 | | 1 | | 1 | | 0 | 0.662 |
| `2026-08-07` | COMPLETE | 2 | | 2 | | 3 | | 1 | 0.873 |
| `2026-08-10` | COMPLETE | 4 | | 4 | | 2 | | 4 | 0.841 |
| `2026-08-12` | COMPLETE | 1 | | 2 | | 0 | | 1 | 0.901 |
| `2026-08-13` | COMPLETE | 0 | | 0 | | 3 | | 0 | 0.86 |
| `2026-08-14` | COMPLETE | 2 | | 0 | | 2 | | 2 | 0.893 |
| `2026-08-17` | COMPLETE | 0 | | 2 | | 1 | | 1 | 1.178 |
| `2026-08-18` | COMPLETE | 3 | | 2 | | 2 | | 0 | 0.804 |
| `2026-08-19` | COMPLETE | 3 | | 5 | | 1 | | 1 | 0.959 |
| `2026-08-20` | COMPLETE | 3 | | 2 | | 2 | | 1 | 0.779 |
| `2026-08-21` | COMPLETE | 4 | | 2 | | 1 | | 3 | 0.676 |
| `2026-09-01` | COMPLETE | 3 | | 2 | | 0 | | 1 | 0.735 |
| `2026-09-02` | COMPLETE | 3 | | 2 | | 0 | | 0 | 0.745 |
| `2026-09-15` | COMPLETE | 2 | | 2 | | 1 | | 0 | 0.835 |

## Interpretation limits

- **n=17 complete sessions.** The recurrent-event gate is n>=30. Everything above is descriptive.
- Thresholds are first estimates carried from 09-10am and are **not** calibrated for this window.
- A zero is a result, not a failure. A pattern that does not occur in this hour must be reported as such, not tuned until it fires.
- Buckets are mutually exclusive, so their totals sum to the leg count.
- BOX/FLAG is a directional structure only; a shelf that recovers downward is not counted.
- Volume is judged against a per-session baseline. Cross-session claims require prior-session comparison, which this report does not make.
- Nothing here is predictive.
