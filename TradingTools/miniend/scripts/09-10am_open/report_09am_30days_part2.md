# 09–10am All-Available-Days — Secondary Analyzers

> Companion report for the three secondary analyzers. Each has its own declared UTC window,
> so its valid denominator is independent of the four primary 09–10am detectors.

## Coverage and valid denominators

Repository module keys are shown so each section maps back to `event_data/normalized/<module>/`.

| Analyzer | Module key | Declared window UTC | Candidate dates | Complete | Missing/partial | Valid denominator |
|---|---|---|---:|---:|---:|---:|
| Sustained legs (09:00–10:00 UTC) | `event_length` | 09:00–10:00 | 20 | 17 | 3 | 17 |
| Phase classifier (08:45–10:00 UTC) | `phase` | 08:45–10:00 | 20 | 17 | 3 | 17 |
| London-open engine (08:45–09:15 UTC) | `london_open` | 08:45–09:15 | 20 | 17 | 3 | 17 |

## Sustained legs — measurement evidence

A leg qualifies at 15+ ticks from the 09:00 baseline with 3+ consecutive bars.

| Phase | Count | Rate |
|---|---:|---:|
| `CLEAR_0900` | 8 | 47.1% |
| `LATE_BUILD` | 6 | 35.3% |
| `BUILDING` | 3 | 17.6% |

- Detected legs: **27** across **17** sessions (158.8% per session)
- Leg duration (minutes): mean 18.4 / median 13.0 / min 3.0 / max 58.0
- Peak-to-average volume ratio: mean 2.4 / median 2.3 / min 1.6 / max 4.2
- Leg direction: {'UP': 13, 'DOWN': 14}

## Phase classifier — structural evidence

Legs qualify at 20+ ticks net across 3+ same-direction bars; split only on 3 opposite bars.

Primary phase fired (first non-ignored leg class per session)

| Primary phase | Count | Rate |
|---|---:|---:|
| `EARLY_LEG` | 12 | 70.6% |
| `LATE_LEG` | 5 | 29.4% |

| Leg class | Legs | Sessions holding it |
|---|---:|---:|
| `OTHER` | 23 | 16 |
| `LATE_LEG` | 23 | 15 |
| `EARLY_LEG` | 20 | 12 |

- Legs detected: **66**
- Leg duration (minutes): mean 13.8 / median 11.0 / min 3.0 / max 39.0
- Leg range (points): mean 47.2 / median 42.6 / min 12.0 / max 151.2
- Sessions where EARLY_LEG/LATE_LEG fired: 100.0%
- Note: a session may hold several legs of the same class, because the classifier buckets legs by start time rather than by window exclusivity. Class counts above are therefore leg counts, not window counts.

## London-open engine — detection evidence

Engine run at 15sec bars (120 bars per session).
A completed London-open event requires a post-09:00 peak PLUS a sell scan that
terminates. Peak is anchored to the 08:45–09:15 opening window; the sell scan
runs to 09:35 so a fade starting after 09:15 is not truncated.

- Sessions with a post-open peak: **17 (100.0%)**
- Sessions with a sell bar AND a terminated event: **11 (64.7%)**
- Sessions with a fully confirmed event (peak + terminated sell): **11 (64.7%)**
- Sessions with no post-open peak: **0**

### Post-open peak timing

| Peak minute (UTC) | Sessions |
|---|---:|
| `09:00` | 4 |
| `09:01` | 2 |
| `09:02` | 1 |
| `09:03` | 1 |
| `09:04` | 1 |
| `09:05` | 2 |
| `09:06` | 2 |
| `09:10` | 1 |
| `09:11` | 1 |
| `09:12` | 1 |
| `09:14` | 1 |

### Sell-bar timing (confirmed fades only)

| Sell bar (UTC) | Sessions |
|---|---:|
| `09:00` | 2 |
| `09:01` | 1 |
| `09:07` | 1 |
| `09:14` | 1 |
| `09:15` | 1 |
| `09:17` | 1 |
| `09:21` | 1 |
| `09:27` | 1 |
| `09:30` | 2 |

### Measurement averages

- Buildup length (minutes): mean 20.3 / median 19.2 / min 15.2 / max 30.0
- Surge volume ratio vs pre-open: mean 6.0 / median 5.9 / min 2.5 / max 9.4
- First move after 09:00: {'DN': 12, 'UP': 5}
- Sell-bar range (ticks): mean 58.2 / median 52.0 / min 30.0 / max 113.0
- Sell-bar volume ratio vs trailing: mean 2.7 / median 2.2 / min 2.0 / max 7.1
- Sell as % of buildup: mean 133.5 / median 97.8 / min 15.3 / max 250.0 (suppressed as below-noise on 1 session(s))
- Continuation windows per fade: mean 2.0 / median 2.0 / min 1.0 / max 3.0
- Fade end reason: {'no_sell_bar': 5, 'stopped': 11, 'window_exhausted': 1}

**Interpretation note:** a post-open peak is NOT an event. Every complete session has a highest point after 09:00, so peak detection is structural and only proves the session has data. The event signal is the confirmed fade (peak + terminating sell scan). Read the confirmation rate, not the peak count, as the frequency of the London-open surge-and-fade pattern.

## Recurring volume windows (cross-day)

Where volume expansion repeats across independent sessions. A single spike is
indistinguishable from news or a glitch; a window that expands on many days is a
candidate structural event. Spikes are marked at >= 1.3x the preceding
30 minutes, clustered within +/-10 min, and kept
only when seen on >= 3 distinct sessions.

- Spikes detected: **65** across **17** sessions
- Recurring windows: **9**
- Spikes inside a recurring window: **62**
- Isolated spikes discarded as non-recurring: **3**

| Window UTC | Center | Width | Sessions | Rate | Mean peak | Dates |
|---|---|---:|---:|---:|---:|---|
| `09:00-09:06` | `09:03` | 6 min | 17/17 | 100.0% | 3.63x | 07-30, 08-03, 08-04, 08-06, 08-07, 08-10, 08-12, 08-13, 08-14, 08-17, 08-18, 08-19, 08-20, 08-21, 09-01, 09-02, 09-15 |
| `09:49-09:58` | `09:53` | 9 min | 8/17 | 47.1% | 1.5x | 08-07, 08-10, 08-12, 08-18, 08-19, 08-21, 09-01, 09-02 |
| `08:36-08:46` | `08:42` | 10 min | 7/17 | 41.2% | 1.75x | 08-06, 08-10, 08-12, 08-17, 08-19, 08-20, 09-01 |
| `09:14-09:21` | `09:17` | 7 min | 7/17 | 41.2% | 1.5x | 07-30, 08-03, 08-07, 08-12, 08-20, 09-01, 09-15 |
| `09:27-09:36` | `09:31` | 9 min | 7/17 | 41.2% | 1.47x | 08-03, 08-07, 08-12, 08-17, 08-21, 09-01, 09-15 |
| `08:13-08:23` | `08:17` | 10 min | 5/17 | 29.4% | 1.71x | 08-03, 08-04, 08-17, 08-18, 08-20 |
| `08:25-08:33` | `08:30` | 8 min | 4/17 | 23.5% | 1.66x | 08-18, 08-19, 08-20, 08-21 |
| `08:47-08:52` | `08:49` | 5 min | 4/17 | 23.5% | 1.83x | 08-13, 08-14, 08-17, 09-15 |
| `09:38-09:46` | `09:42` | 8 min | 3/17 | 17.6% | 1.43x | 08-04, 08-20, 09-15 |

**These are candidates, not events.** The session counts are what justify chart
review; the rates are observed across this sample only and are not probabilities.

## Interpretation limits

- These analyzers declare different UTC windows, so their denominators are not interchangeable.
- `EARLY_LEG` and `LATE_LEG` are start-time buckets specific to this section's leg window.
- London-open detection thresholds are event-owned and not global. The sell gate uses a trailing baseline (1.5x range AND 2.0x volume) calibrated on 17 complete sessions; it is a working calibration, not a promoted rule.
- `sell_pct_of_buildup` divides a reversal size by a buildup size. It is emitted as null when the buildup is under 14 ticks (near-zero denominator) and clamped to +/-250% above that.
- `event_ended=False` alone is ambiguous; read `end_reason` (`stopped` / `window_exhausted` / `no_sell_bar`).
- Sustained-leg thresholds are event-owned; the leg concept is the reusable part.
- Nothing in this report is a predictive claim.
