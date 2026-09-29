# 09–10am Section Handoff

**Status:** Checkpoint complete for the current evidence/report scope  
**Primary time basis:** UTC  
**Primary detector resolution:** 1min  
**Optional comparison resolution:** 15sec via `bars_15sec`

## Start here

1. `docs/EVENT_INVENTORY.md` — named event identifiers, owners, thresholds, fixed defects, and reuse boundaries.
2. `docs/09-10AM_FEATURE_MATRIX.md` — global, general-event, and event-specific feature decisions.
3. `docs/EVENT_DATA_CONTRACT.md` — normalized repository layout and rules.
4. `event_data/reports/report_09am_30days_part1.md` — primary all-available-days report (four primary detectors).
5. `event_data/reports/report_09am_30days_part2.md` — companion report for the three secondary analyzers.
6. `event_data/normalized/` — per-session/per-module evidence for detailed inspection.
7. `event_data/context_diagnostics.json` — global volume-spike, 1-minute spike-episode, 15-second coverage, and prior-session association diagnostics.

## Repository scope

Seven event/measurement modules currently write normalized per-session records:

```text
0900_0910      primary detector          09:00–09:10
0915_1000      primary detector          09:15–10:00
0919_drop      primary detector          09:19 target, 09:15–09:21
box_flag       primary detector          09:15–10:00
event_length   secondary measurement     09:00–10:00
phase          secondary structural      08:45–10:00
london_open    secondary event engine    08:45–09:15
```

Each module declares its own window, so its valid denominator is independent. Every record is validated against `miniend.result/1.0`. Missing/partial records stay visible and are excluded from percentage denominators.

## Secondary analyzers

All three are active repository modules and are reported in `report_09am_30days_part2.md`.

### `event_directional_run_counter.py` (`event_length`)

A general event-relative measurement utility for sustained directional legs, duration, peak/trough, and aftermath over 09:00–10:00 UTC. Its reusable concept is `sustained_leg`; its thresholds and window remain local. Current evidence: 27 legs across 17 complete sessions, median duration 13 minutes, peak-to-average volume around 2.4x.

### `event_leg_segmenter.py` (`phase`)

A directional-leg and fixed-phase utility with `EARLY_LEG`, `LATE_LEG`, `OVERLAP_ZONE`, and `OTHER` windows over 08:45–10:00 UTC. Structural analyzer, not a new event family. Its fixed phase labels must not be copied into 11–12am unchanged.

### `event_london_opening.py` (`london_open`)

A multi-resolution 08:45–09:15 event engine with 5sec/15sec/1min support measuring buildup, peak, surge, sell, and recovery. The peak is now measured from 09:00 forward, so the pre-open window is context rather than a peak suppressor. A completed event requires a post-open peak **and** a sell scan that terminates; the sell thresholds are event-owned and were not tuned.

## Normalization tool

`utility_price_normalizer.py` is a reusable normalization methodology, not an event detector. See the "Reusable normalization tool" section below for its contract and verified real-data results.

It is intentionally **not** a repository module, because its window is caller-supplied rather than a fixed event.

## Reusable normalization tool

`utility_price_normalizer.py` is a normalization methodology, not an event detector. It rescales any caller-supplied UTC window as baseline 0% and peak 100%.

```python
normalize_surge(rows, start_utc=..., end_utc=..., baseline_utc=..., min_range_ticks=...)
normalize_sessions(days, table=..., config=...)
summarize(results)
```

Verified against real `bars_15sec` data across all 20 available sessions:

| Measure | Result |
|---|---|
| Complete | 16 |
| `NO_SURGE` (below noise floor) | 1 |
| `MISSING_DATA` | 3 |
| Broke below baseline | 10 of 16 |
| Event range | mean 111.5 ticks, median 107.5 |
| Time to peak | mean 7.4 min, median 6.5 |
| Within-range drop | mean 46.5%, median 46.6% (6 sessions) |
| Recovery of drop | mean 30.6%, median 23.9% |

Because a drop can exceed 100% of the event range when price moves back past the baseline, the summary separates `broke_below_baseline` sessions from ordinary retracement. Without that split the pooled mean was a misleading 329%.

## 15-second status

`bars_15sec` remains present in the canonical replay database. The current report includes a 15-second coverage overlay and a separate future option for resolution comparison. It does not mix 15-second-derived values into 1-minute detector labels or thresholds.

Future 15-second comparison should preserve:

```text
resolution = 15sec
window semantics
coverage
baseline policy
source table
```

and report differences from 1-minute results rather than overwriting them.

## Global volume-spike status

The report contains:

- 30-minute parent-window volume ratios;
- exact contiguous 1-minute spike episodes;
- UTC start/end;
- episode duration;
- peak and mean episode volume;
- a descriptive `1.3x` candidate boundary.

This is a visibility/context layer, not a trading filter. Threshold calibration remains future work.

## Prior-session association status

The report contains the immediately previous available replay session compared with the current 09:15–10:00 pattern. It reports association tables and Spearman summaries. These are descriptive only; the small sample does not justify predictive language.

## Defects fixed during this checkpoint

Regression tests live in `tests/test_analyzer_regressions.py`.

| Defect | File | Effect of the fix |
|---|---|---|
| `build_event()` read the wrong OHLC columns | `event_leg_segmenter.py` | Leg net, direction, and range are now correct; `range_pts` minimum moved from an impossible `-0.2` to a valid `12.0` |
| Peak searched across the pre-open window | `event_london_opening.py` | Added `find_peak_after(bars, "09:00")`; post-open peak detection moved from `0/17` to `17/17` sessions |
| Silent no-event result | `event_london_opening.py` | Returns explicit `status: NO_PEAK` with a reason instead of a coverage-complete record with no event |
| Adapter read a nonexistent field | `build_event_data.py` | Records `london_open_peak_detected`, `sell_event_ended`, `event_confirmed`, and `analyzer_status` |

### Open calibration finding

The London-open engine finds a post-open peak on every complete session (17/17), but its sell scan terminates in only 2 of those sessions, so 2/17 produce a fully confirmed event. The sell thresholds are event-owned and were **not** tuned. Read this as a calibration question, not as evidence that the London open never qualifies.

Peak timing alone is therefore not a confirmed-event signal. A future calibration study should decide whether the sell thresholds or the 08:45–09:15 window is the part that needs adjustment.

## Future section workflow (for example 11–12am)

```text
read EVENT_INVENTORY.md
    ↓
identify existing event concepts worth testing
    ↓
read FEATURE_MATRIX.md
    ↓
reuse only compatible global primitives/features
    ↓
define a new 11–12am event contract
    ↓
build separate event_data records
    ↓
write a separate report
```

The catalogue is a discovery and anti-duplication index. It does not authorize copying event windows, thresholds, or labels into another section.
