# NQ 10:00–11:00 UTC — Daily Event Evidence Notebook

Date started: 2026-09-21 UTC
Instrument: NQ
Primary window: **10:00–11:00 UTC**
Discovery envelope: **09:45–11:15 UTC** (±15 minutes around the requested window)
Data authority: `E:/1TradingApp/TradingTools v2/data/duckdb/replaydata.duckdb`

## Purpose

Use this notebook to collect repeatable evidence before calling anything a recurring 10–11am event.

The timetable is a hypothesis, not a law. A real event may start or finish up to 15 minutes outside the requested window, so the discovery envelope is allowed to move while the core window remains 10:00–11:00 UTC.

## First stop: documented daily events

Current `Daily_Events_UTC.md` has no named event specifically inside 10:00–11:00 UTC. It labels **09:30–13:30 UTC as the digestion zone**, with a transition period beginning at 11:30 UTC.

Therefore the initial status is:

- **Named daily event in 10:00–11:00:** not documented
- **Empirical event:** untested
- **Working hypothesis:** there may be a recurring movement or phase hidden inside the nominal digestion period
- **Do not assume:** “digestion” means flat, low-volume, or event-free

The first research question is:

> Does NQ show a repeatable movement, phase change, volume change, or direction change between 10:00 and 11:00 UTC, allowing the event boundary to drift within 09:45–11:15 UTC?

## Evidence rules

1. Record observations from bar data, not from the timetable alone.
2. Use UTC timestamps everywhere.
3. Use 1-minute bars for the hour-scale scan; use 15-second bars to resolve a candidate’s exact start/end; use 5-second bars only for very fast flips.
4. Measure movement direction-blind first: range, duration, and bar count matter before UP/DOWN direction.
5. Preserve absolute price only as context. Compare movement in points and ticks.
6. Record volume and, where available, delta/CVD/book context for candidate events.
7. Separate **detection** from **prediction**. A repeated shape is not automatically a trade signal.
8. Do not promote a pattern from one or a few sessions.
9. Keep failed and ambiguous sessions; they are evidence too.

## Candidate event definition

A candidate event should have:

- A start time and end time in UTC
- A direction-neutral movement signature
- A minimum magnitude and duration
- A recognizable phase or shape
- A baseline or preceding context
- A follow-up outcome after the event
- A clear rule for when the event did **not** fire

Suggested working fields:

| Field | Meaning |
|---|---|
| Date | Session date in UTC |
| Coverage | Bars available for the date/resolution |
| Candidate start | First qualifying movement time |
| Candidate end | Reversal, exhaustion, or window end |
| Duration | Wall time or correctly labeled bar count |
| Net points/ticks | Directional close-to-close movement |
| Range points/ticks | High-to-low movement, direction-blind |
| Volume ratio | Candidate volume versus trailing/context baseline |
| Delta/CVD | Initiative or absorption context, if available |
| Shape | Surge, reversal, chop, box/flag, drop, recovery, etc. |
| Follow-up | What happened after the candidate |
| Confidence | NONE, WATCH, PARTIAL, HIGH |
| Notes | Evidence, ambiguity, or data issue |

## Daily evidence log

Add one row per session. Do not erase old rows when the definition changes; create a new definition version instead.

| Date | Coverage | Candidate start | Candidate end | Shape | Range | Net | Volume ratio | Follow-up | Confidence | Notes |
|---|---|---|---|---|---:|---:|---:|---|---|---|
| YYYY-MM-DD | 1m / 15s / 5s | HH:MM | HH:MM |  |  |  |  |  |  |  |

### Session note block

```markdown
## YYYY-MM-DD — candidate review

- Coverage:
- Pre-event context:
- Candidate start/end:
- Direction-neutral movement:
- Volume/delta/CVD:
- Shape:
- Follow-up:
- Ambiguities:
- Definition version:
```

## Recurrence ladder

| Stage | Minimum evidence | Decision |
|---|---|---|
| Observation | 1–9 sessions | Record only; no event name |
| Candidate | 10–29 sessions | Test timing, shape, and thresholds |
| Recurrent candidate | ≥30 sessions | Calculate frequency, precision, and recall |
| Recurrent event | ≥30 sessions plus repeatable shape/timing | Define event and keep validating |
| Tradeable signal | Separate out-of-sample and risk validation | Do not infer from recurrence alone |

A practical promotion gate is:

- At least 30 valid sessions
- Candidate appears in a meaningful share of sessions
- Precision ≥40% **or** recall ≥40% for the proposed trigger/outcome
- Failure cases and no-call cases are included in the denominator
- Definition is stable enough to reproduce on a new date

## Current hypotheses to test

These are questions, not conclusions:

- A recurring directional leg begins near 10:00 UTC.
- A direction change occurs somewhere in the 10:00–11:00 window.
- A volume or delta expansion marks a hidden event inside the digestion zone.
- A chop/box/flag phase forms and then resolves before 11:15 UTC.
- The most useful event boundary is not exactly 10:00 or 11:00, but a shifted interval inside the ±15-minute envelope.

## 1-minute volume baseline and recurring spike scan

Analysis source: `E:/1TradingApp/TradingTools v2/data/duckdb/replaydata.duckdb`
Resolution: `bars_1min`, instrument `NQ`
Time zone: UTC
Sample: 17 complete sessions from 2026-07-30 through 2026-09-15. A session was included only when all 60 bars were present in each hour.

### Baseline

For each session:

- `09:00–09:59 average volume = sum(volume) / 60`
- `10:00–10:59 average volume = sum(volume) / 60`

The reported baseline is the mean of the 17 session averages. Because every included session has exactly 60 bars per hour, the pooled-bar result is the same.

| Measure | Result |
|---|---:|
| Average session-average volume, 09:00–10:00 UTC | **6,225.59 per 1-min bar** |
| Average session-average volume, 10:00–11:00 UTC | **4,355.34 per 1-min bar** |
| Difference | **-1,870.25 per bar** |
| 10:00–11:00 versus 09:00–10:00 | **-30.04%** |
| Sessions where 10:00–11:00 was higher | **1/17 (5.9%)** |
| Sessions where 10:00–11:00 was lower | **16/17 (94.1%)** |

The only higher-volume session in this sample was **2026-08-12**. Therefore, the general 10–11am hour is not higher-volume than 9–10am in the current database; it is materially quieter.

### Spike definitions

Two views are retained because they answer different questions:

1. **Local spike:** minute volume divided by the mean of up to 10 immediately preceding 1-minute bars, with a threshold of `>=1.30x`. This finds a sudden expansion relative to nearby activity.
2. **Hour-baseline spike:** minute volume divided by that session's 09:00–09:59 average, with a threshold of `>=1.30x`. This is stricter against the requested 9–10am baseline.

A recurring candidate area requires a local spike at one or more minutes in at least **3 sessions**. This is the user's limited-database candidate gate; it is not yet proof of a recurrent event.

### Recurring local-spike areas

| Candidate area UTC | Sessions with >=1 qualifying minute | Strongest minute (qualifying sessions) | Mean volume in area | Mean local ratio in area |
|---|---:|---|---:|---:|
| **10:00–10:06** | **17/17** | 10:00 (13/17) | 5,506.2 | 1.21x |
| **10:30–10:33** | **10/17** | 10:31 (6/17) | 4,591.7 | 1.10x |
| **10:19–10:20** | **6/17** | 10:19 (5/17) | 4,850.6 | 1.05x |
| **10:50–10:52** | **6/17** | 10:52 (4/17) | 4,290.4 | 1.13x |
| 10:36 | 4/17 | 10:36 (4/17) | 4,218.0 | 1.06x |
| 10:45 | 4/17 | 10:45 (4/17) | 4,191.3 | 1.18x |
| 10:40 | 3/17 | 10:40 (3/17) | 4,181.5 | 1.03x |
| 10:47 | 3/17 | 10:47 (3/17) | 3,604.5 | 0.95x |
| 10:55 | 3/17 | 10:55 (3/17) | 3,869.8 | 0.99x |
| 10:59 | 3/17 | 10:59 (3/17) | 3,458.0 | 0.96x |

The first four areas are the strongest investigation queue. The last four meet the literal three-session recurrence gate but are weaker because their area-wide average local ratio is near or below 1.0x; they should be treated as watch-list areas rather than primary events.

### Date evidence for the strongest areas

- **10:00–10:06:** local-spike union covers all 17 sessions; 10:00 itself qualifies on 13 sessions: 2026-07-30, 08-03, 08-06, 08-07, 08-10, 08-12, 08-13, 08-14, 08-18, 08-20, 08-21, 09-01, 09-02.
- **10:19–10:20:** 2026-07-30, 08-07, 08-10, 08-17, 08-18, 08-19.
- **10:30–10:33:** 2026-08-03, 08-07, 08-10, 08-14, 08-17, 08-18, 08-19, 08-20, 08-21, 09-02.
- **10:50–10:52:** 2026-07-30, 08-07, 08-12, 08-17, 08-20, 09-15.

Against the stricter 09:00–09:59 hour baseline, only **10:00** reaches three qualifying sessions: 5/17 sessions are at least 1.30x, 4/17 are at least 1.50x, and 2/17 are at least 2.00x. This makes 10:00 the clearest baseline-relative volume event; the later areas are primarily local expansions inside an otherwise quieter hour.

### Interpretation boundary

- **10:00–10:06:** highest-priority hidden-event area; likely the transition from the 9–10am regime into the 10–11am regime.
- **10:19–10:20, 10:30–10:33, 10:50–10:52:** recurring local expansions worth checking for reversals, chop/box resolution, or delayed follow-through.
- These are volume-only candidate areas. Next work should measure direction-blind range, leg structure, delta/CVD, and post-spike follow-up before assigning an event name.

## Data and script notes

Reusable scripts are in `10-11am_open/`, but they still contain 09–10 constants and must not be treated as calibrated 10–11 tools yet.

Before running aggregates:

1. Check NQ coverage at 1-minute, 15-second, and 5-second resolution.
2. Choose one representative date.
3. Run a single-day pilot.
4. Compare detected legs with the raw bars.
5. Adjust only the window, anchor, thresholds, and labels supported by the pilot.
6. Then run the multi-day aggregate.

## Status

- [x] Primary window and flexible discovery envelope defined
- [x] Current documented daily-event timeline checked
- [x] Evidence fields and recurrence ladder defined
- [x] 1-minute volume baseline and 10:00–11:00 comparison completed
- [x] Recurring local-spike areas identified with a 3-session candidate gate
- [ ] Check 15-second and 5-second coverage
- [ ] Run first single-day movement verification
- [ ] Log the first session
- [ ] Repeat across enough sessions to test recurrence
