# 8–9am Event Contract

**Status:** Step 5 proposed contract  
**Time basis:** UTC  
**Instrument:** NQ

## Decision

The 8–9am module will measure a **fixed descriptive 08:00–09:00 session movement** and relate it to prior 7–8am context. It will not assume that every session has a reversal, continuation, or tradeable event.

This is deliberately a measurement contract first. Event labels are optional descriptive classifications after raw measurements and coverage are recorded.

## Windows

| Name | Window | Purpose | Expected 1m bars |
|---|---|---|---:|
| `prior_context` | 06:45–07:50 | Frozen pre-London baseline context | 65 |
| `pre_boundary` | 07:50–08:00 | Transition between sections | 10 |
| `core` | 08:00–09:00 | Primary descriptive movement | 60 |
| `context` | 07:30–09:15 | Volume and structure context | 105 |
| `follow_through` | 09:00–09:15 | Separate descriptive follow-up; not detection input | 15 |

All normalized windows are half-open `[start, end)`. The existing 7–8am scanner uses inclusive SQL end timestamps; its adapter must preserve and document that legacy difference.

## Validity

A session is eligible for core aggregates only when:

- NQ 1-minute data exists for every expected `core` timestamp.
- No duplicate core timestamps exist.
- At least the declared context and prior windows meet the required coverage policy.
- The session date is an actual replay trading date, not merely a calendar date with overnight data.

Ineligible sessions remain in the result with a reason and are excluded from the core denominator. No silent date filtering.

## Raw measurements

For `prior_context`, `pre_boundary`, `core`, and `follow_through`, retain where available:

- start/end timestamps and bar count;
- net movement in points;
- high-low range in points;
- path length in points;
- up/down excursion in points;
- efficiency ratio;
- direction and strength under an explicit documented policy;
- volume total and average;
- local and session-baseline volume ratios;
- open, high, low, and close boundary prices;
- prior 7–8am phase/confidence and sell status when available from the baseline adapter.

The 8–9am module must not use the 09:15 follow-through to create a label for the 08:00–09:00 event. Follow-through is descriptive and evaluated separately.

## Features and labels

Features are evidence derived from measurements, such as:

- `core_direction_aligned_with_prior`
- `core_direction_reversed_from_prior`
- `core_efficiency_high`
- `core_volume_expanded`
- `core_flat`
- `boundary_expansion`
- `insufficient_coverage`

Optional descriptive labels, only when rules are explicitly calibrated:

- `EARLY_EXPANSION`
- `EARLY_CONSERVATION`
- `EARLY_REVERSAL`
- `EARLY_CONTINUATION`
- `NO_CLEAR_EARLY_MOVE`
- `INCOMPLETE`

No label is a prediction or trading recommendation. `UNKNOWN`/`null` is preferred over forced classification.

## Prior 7–8am linkage

The prior context is descriptive context, not a guaranteed predictor. The result must retain the prior scanner's:

- phase;
- confidence;
- buildup and sell evidence;
- resistance evidence;
- source date and window semantics.

The 8–9am label must not claim that the prior 7–8am state predicts the 8–9am result unless a separate approved study with sufficient denominator exists.

## Volume baseline

Use a declared baseline rather than an implicit global baseline:

- target: 08:00–09:00;
- preceding baseline: 07:00–08:00, subject to coverage;
- context comparison: 07:30–08:00 and 09:00–09:15;
- retain baseline bar count and missing timestamps.

The exact baseline policy must be recorded in the result and reused consistently for all sessions.

## Output requirements

The normalized adapter should produce `miniend.result/1.0` with:

- module `early_london_measurement`;
- `session_date`;
- `resolution = 1min`;
- `aggregation_period = 1d`;
- coverage for each window;
- `measurements` for raw values;
- `features` for derived evidence;
- `labels` for optional descriptive classifications;
- `comparisons` only for prior/session relationships;
- `warnings` for incomplete or legacy-mapped data;
- `source` identifying the replay database and baseline result.

## Exit criteria

The contract is approved for implementation when:

- the primary object is fixed descriptive 08:00–09:00 movement;
- context and core windows are explicit;
- invalid sessions cannot enter the denominator;
- no future follow-through data is needed for detection;
- no predictive language is implied;
- all units and denominators are defined.
