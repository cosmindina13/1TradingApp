# 11-12am Open — Detection and Measurement Evidence

> Detail companion to `report_11am_30days_part1.md`. Every figure below is
> derived from normalized per-session JSON. Thresholds are **first estimates**
> carried from the 09-10am calibration and are not validated for this window.
> Nothing here is predictive.

## Valid denominators

Each module is measured on the same 17 complete sessions, so the denominators
are interchangeable *within this report*. The three sessions with no bar data
are excluded everywhere and are never counted as no-fire sessions.

| Module | Candidate | Complete | Missing | Denominator |
|---|---:|---:|---:|---:|
| Directional legs | 20 | 17 | 3 | 17 |
| Sustained runs | 20 | 17 | 3 | 17 |
| BOX / FLAG | 20 | 17 | 3 | 17 |
| Volume regime | 20 | 17 | 3 | 17 |

Missing-data sessions: `2026-07-31, 2026-08-05, 2026-08-11`

## Volume regime — read this first

| Measure | Value |
|---|---|
| Hour mean vs 10:00-13:00 session mean | mean 0.86 / median 0.86 / min 0.66 / max 1.18 |
| Sessions quieter than their own session average | 16/17 = 94.1% |
| Volume episodes total | 22 |
| Episodes per session | mean 1.29 / median 1.00 / min 0.00 / max 4.00 |
| Sessions with no episode | 5/17 |
| Peak ratio inside episodes | mean 3.05 / median 1.85 / min 1.42 / max 13.55 |

**11:00-12:00 is a below-average hour.** Treat any absolute volume number
here as meaningless on its own: the meaningful readings are the ratio against
the same session's own baseline, and the ratio of a bar against its trailing
30 minutes. A quiet hour can still contain the session's single largest
print, which is why the episode table below is the working filter.

## Recurring volume windows (cross-day)

Where volume expansion repeats across independent sessions. A single spike is
indistinguishable from news or a glitch; a window that expands on many days is a
candidate structural event. Spikes are marked at >= 1.3x the preceding
30 minutes, clustered within +/-10 min, and kept
only when seen on >= 3 distinct sessions.

- Spikes detected: **45** across **17** sessions
- Recurring windows: **5**
- Spikes inside a recurring window: **42**
- Isolated spikes discarded as non-recurring: **3**

| Window UTC | Center | Width | Sessions | Rate | Mean peak | Dates |
|---|---|---:|---:|---:|---:|---|
| `11:26-11:36` | `11:31` | 10 min | 10/17 | 58.8% | 3.16x | 08-04, 08-10, 08-12, 08-13, 08-17, 08-19, 08-20, 08-21, 09-02, 09-15 |
| `11:38-11:48` | `11:43` | 10 min | 9/17 | 52.9% | 1.97x | 07-30, 08-04, 08-06, 08-13, 08-14, 08-18, 09-01, 09-02, 09-15 |
| `11:12-11:22` | `11:18` | 10 min | 8/17 | 47.1% | 1.7x | 07-30, 08-03, 08-04, 08-06, 08-10, 08-12, 08-17, 08-18 |
| `11:49-11:58` | `11:53` | 9 min | 8/17 | 47.1% | 3.01x | 07-30, 08-07, 08-10, 08-12, 08-13, 08-14, 08-19, 08-21 |
| `11:01-11:11` | `11:06` | 10 min | 7/17 | 41.2% | 1.76x | 08-07, 08-12, 08-14, 08-21, 09-01, 09-02, 09-15 |

**These are candidates, not events.** The session counts are what justify chart
review; the rates are observed across this sample only and are not probabilities.

### Highest-volume episodes (where to chart first)

| Session | Start | End | Min | Peak ratio | Mean vol | Hour/regime |
|---|---|---|---:|---:|---:|---:|
| `2026-08-17` | `11:29` | `11:32` | 4 | 13.55x | 20786.8 | 1.178 |
| `2026-08-12` | `11:48` | `11:53` | 6 | 11.43x | 10866.2 | 0.901 |
| `2026-08-04` | `11:44` | `11:49` | 6 | 4.37x | 19370.3 | 0.974 |
| `2026-08-04` | `11:30` | `11:34` | 5 | 4.28x | 10418.2 | 0.974 |
| `2026-09-01` | `11:47` | `11:51` | 5 | 3.03x | 945.6 | 0.735 |
| `2026-08-21` | `11:57` | `11:59` | 3 | 2.39x | 4423.0 | 0.676 |
| `2026-08-10` | `11:58` | `11:59` | 2 | 2.38x | 7976.0 | 0.841 |
| `2026-08-20` | `11:25` | `11:26` | 2 | 2.35x | 11006.5 | 0.779 |
| `2026-07-30` | `11:15` | `11:16` | 2 | 2.05x | 12092.0 | 0.995 |
| `2026-08-07` | `11:09` | `11:10` | 2 | 2.0x | 6197.0 | 0.873 |
| `2026-08-10` | `11:35` | `11:37` | 3 | 1.96x | 6180.3 | 0.841 |
| `2026-08-21` | `11:08` | `11:09` | 2 | 1.74x | 6648.5 | 0.676 |

## Directional legs

A leg is a qualifying directional move (>20 ticks net across more than 3
same-direction 1-min bars) that ends on 3 consecutive opposite bars.

- Legs detected: **40** across **17** sessions (2.35 per session)
- Legs per session: mean 2.35 / median 3.00 / min 0.00 / max 4.00
- Sessions with at least one leg: **15/17 (88.2%)**
- Leg duration (minutes): mean 17.32 / median 15.00 / min 3.00 / max 57.00
- Leg net (ticks): mean 111.75 / median 91.50 / min 60.00 / max 485.00
- Leg range (ticks): mean 203.70 / median 169.00 / min 96.00 / max 636.00
- Direction: {'DOWN': 20, 'UP': 20}

### Start-time buckets

| Bucket | Legs | Share |
|---|---:|---:|
| `LATE_LEG` | 18 | 45.0% |
| `EARLY_LEG` | 12 | 30.0% |
| `OTHER` | 10 | 25.0% |

Bucket totals sum to 40 against 40 legs; the buckets are mutually exclusive, so this is an identity check, not a coincidence.

### Leg start-minute distribution

| Minute | Legs |
|---|---:|
| `10:50` | 5 |
| `10:51` | 1 |
| `10:54` | 1 |
| `11:07` | 4 |
| `11:08` | 3 |
| `11:10` | 1 |
| `11:17` | 1 |
| `11:18` | 1 |
| `11:27` | 1 |
| `11:28` | 1 |
| `11:32` | 1 |
| `11:34` | 1 |
| `11:35` | 1 |
| `11:37` | 1 |
| `11:41` | 2 |
| `11:44` | 1 |
| `11:45` | 2 |
| `11:46` | 1 |
| `11:47` | 2 |
| `11:50` | 2 |
| `11:52` | 2 |
| `11:55` | 1 |
| `11:57` | 1 |
| `12:01` | 1 |
| `12:02` | 2 |

## Sustained directional runs

Maximal same-direction sequences of at least 3 bars whose close sits
at least 60 ticks from the 11:00 close (40 ticks counts as back home).

- Runs detected: **32** (1.88 per session)
- Runs per session: mean 1.88 / median 2.00 / min 0.00 / max 5.00
- Sessions with at least one run: **15/17 (88.2%)**
- Run duration (minutes): mean 12.72 / median 7.50 / min 2.00 / max 54.00
- Run length (bars): mean 13.72 / median 8.50 / min 3.00 / max 55.00
- Run displacement from its own first open (ticks): mean 18.16 / median -1.50 / min -62.00 / max 451.00
- Direction: {'UP': 16, 'DOWN': 16}

Note on the two direction fields: `direction` is measured close-vs-the-11:00
close, which is how the run qualifies. The displacement above is measured from
the run's OWN first open to its last close, so a run that qualified as DOWN
can still show a small positive displacement when it started well below the
baseline. The two fields answer different questions and are not expected to
share a sign on every run. A near-zero median displacement with a balanced
UP/DOWN split is what a choppy, non-committal hour looks like.

## BOX / FLAG structures

Drop, then a shelf held inside a band including wicks, then a recovery back
out. Without the recovery it is continued selling and is not counted.

- Boxes detected: **20** (1.18 per session)
- Sessions with at least one box: **12/17 (70.6%)**
- Sessions with none: **5/17 (29.4%)**
- Box height (points): mean 14.04 / median 14.50 / min 11.20 / max 15.00
- Shelf length (bars): mean 6.25 / median 5.00 / min 3.00 / max 15.00
- Drop size (ticks): mean -23.35 / median -21.00 / min -36.00 / max -20.00
- Recovery size (ticks): mean 38.65 / median 31.50 / min 23.00 / max 112.00

### Drop start-minute distribution

| Minute | Boxes |
|---|---:|
| `10:50` | 1 |
| `10:51` | 1 |
| `10:52` | 1 |
| `10:55` | 1 |
| `10:56` | 1 |
| `11:02` | 1 |
| `11:04` | 1 |
| `11:11` | 1 |
| `11:12` | 1 |
| `11:15` | 1 |
| `11:27` | 1 |
| `11:28` | 1 |
| `11:31` | 1 |
| `11:33` | 1 |
| `11:34` | 1 |
| `11:39` | 1 |
| `11:48` | 1 |
| `11:53` | 2 |
| `11:55` | 1 |

## Per-session evidence

| Session | Legs | Runs | Boxes | Episodes | Peak ratio | Hour/regime |
|---|---:|---:|---:|---:|---:|---:|
| `2026-07-30` | 4 | 1 | 0 | 3 | 2.05 | 0.995 |
| `2026-08-03` | 3 | 1 | 0 | 2 | 1.66 | 0.864 |
| `2026-08-04` | 2 | 2 | 1 | 2 | 4.37 | 0.974 |
| `2026-08-06` | 1 | 1 | 1 | 0 | - | 0.662 |
| `2026-08-07` | 2 | 2 | 3 | 1 | 2.0 | 0.873 |
| `2026-08-10` | 4 | 4 | 2 | 4 | 2.38 | 0.841 |
| `2026-08-12` | 1 | 2 | 0 | 1 | 11.43 | 0.901 |
| `2026-08-13` | 0 | 0 | 3 | 0 | - | 0.86 |
| `2026-08-14` | 2 | 0 | 2 | 2 | 1.66 | 0.893 |
| `2026-08-17` | 0 | 2 | 1 | 1 | 13.55 | 1.178 |
| `2026-08-18` | 3 | 2 | 2 | 0 | - | 0.804 |
| `2026-08-19` | 3 | 5 | 1 | 1 | 1.52 | 0.959 |
| `2026-08-20` | 3 | 2 | 2 | 1 | 2.35 | 0.779 |
| `2026-08-21` | 4 | 2 | 1 | 3 | 2.39 | 0.676 |
| `2026-09-01` | 3 | 2 | 0 | 1 | 3.03 | 0.735 |
| `2026-09-02` | 3 | 2 | 0 | 0 | - | 0.745 |
| `2026-09-15` | 2 | 2 | 1 | 0 | - | 0.835 |

## Interpretation limits

- **n=17 complete sessions.** The recurrent-event gate is n>=30. Every rate above is descriptive.
- Thresholds are first estimates carried from 09-10am and are **not** calibrated for this window.
- A zero is a result. A pattern that does not occur in this hour must be reported with its denominator, never tuned until it fires.
- Leg and run thresholds are in TICKS; box bands are in POINTS. Units are not interchangeable.
- Volume is judged against a per-session baseline. No cross-session or predictive claim is made; prior-session comparison is not performed here.
- `OTHER` legs start outside the measured hour, in the 10:50-11:00 and 12:00-12:05 scan context.
- BOX/FLAG is a directional structure only; a shelf that recovers downward is not counted.
- The overlap start-time bucket was removed because contiguous exclusive zones make it either double-counting or unreachable. See `KNOWN_ISSUES.md` #1.
- Nothing in this report is predictive.
