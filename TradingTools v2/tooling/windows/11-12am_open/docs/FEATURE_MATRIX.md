# 11-12am_open — FEATURE MATRIX

Window **11:00–12:00 UTC**, 60 expected bars, 17 usable sessions.
Every row below names a file that exists on disk; a row without a file is not
a feature, it is an intention.

## 1. Event families (what this section actually detects)

Five families, all present in `findings/`, all ported into
`chart/build_1110_payload.py` as `family`-tagged markers.

| id | family | evidence file | rows (measured) | key field | port route |
|----|--------|---------------|-----------------|-----------|------------|
| `five_event_families` | consumption | `findings/event_1100_consumption.json` | 17 session rows | `start`, `status` | marker, kind = status |
| | ladder | `findings/event_1100_ladder_<DATE>.json` × 17 | 707 in-window segments | `start_time`, `label` | marker, kind = LEG_UP/LEG_DOWN/CONFLICT/FLAT |
| | opening | `findings/event_1100_opening.json` | 17 sessions | `directions{FLOW,PRIMING,SPIKE,POST}` | per-session summary, no timed marker |
| | smc | `findings/event_1100_smc.json` | 353 in-frame events | `kind` (bos/choch), `time`, `in_frame` | marker, kind = bos_bullish/… |
| | structures | `findings/event_1100_structures.json` | 51 depth rows | `direction.direction`, `ladder.is_ladder` | per-session summary |

Measured 2026-11-16 by running the emitter: `events=1072`,
`family_counts={consumption:12, ladder:707, opening:17, smc:353, structures:51}`.
`consumption:12` is the count of rows whose `start` falls inside 11:00–12:00,
not the count of rows in the file.

## 2. Fractal depths — do not read the inner keys as sessions

`event_1100_smc.json` and `event_1100_structures.json` are shaped
`{date: {depth: {...}}}`. The inner keys are **integer-like strings**
(`"1"`, `"2"`, `"3"`, `"5"`) and they are **fractal depths of the same
session** — not session indices, not windows, not dates.

Reading them as sessions multiplies one trading day into several and inflates
every rate published from them. `build_1110_payload.py` records the depth on
each row and keys the summary by DATE.

## 3. Windows and bands

`findings/event_1100_consumption.json` publishes its own `windows` map, and
`event_1100_opening.json` publishes `event_window_utc`. The emitter reads both
and emits 5 bands — it never restates the times as literals:

| kind | start | end | source |
|------|-------|-----|--------|
| scan | 10:30 | 13:00 | consumption.windows |
| search | 10:40 | 12:00 | consumption.windows |
| pre | 10:30 | 11:00 | consumption.windows |
| res | 12:00 | 12:45 | consumption.windows |
| opening | 10:40 | 11:27 | opening.event_window_utc |

## 4. Spike mask

`build_spike_events(sessions, lo=time(11,0), hi=time(12,0), pre_roll=time(10,30))`
— the shared cross-day leave-one-out builder. `SPIKE_X` is **imported** from
`shared/spike_builder.py`, never written as a literal in this section. A
trailing baseline at a round hour is starved and manufactures positives, so
the trailing mask is deliberately not used here.

Measured: `spikes_total=81` across 17 in-window sessions.

## 5. Chart payload

`chart/build_1110_payload.py` → `chart/1110_chart_payload.json`.
Schema `miniend.chart_payload/1`, same 16 top-level keys as the 12-1pm and
10-11am payloads, so one global figure draws all three without a branch.

Budget: **122.5 KB** measured (target < 250, hard fail 400).

## 6. Not tracked here — deliberate

| thing | why absent |
|-------|------------|
| `open`/`high`/`low` per bar | no panel draws them; dropped to stay under budget |
| per-bar minute array | stored once as `minutes` |
| 15s overlay | all panels are 1-minute |
| swing counts, leg geometry, price levels | stay in `findings/`; markers carry only `(minute, family, kind, in_frame, depth?)` |
| named-window recurrence axis | that is 07-09am's feature; this section has no published named windows |
| 4-panel per-session stacking | not inherited — the global tool stacks panes per session |
