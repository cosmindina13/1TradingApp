# 09–10am Event Inventory

**Status:** Checkpoint inventory  
**Scope:** Existing 09–10am event identifiers and evidence boundaries  
**Time basis:** UTC

## Purpose

This inventory prevents duplicate event identifiers and separates reusable calculations from event-specific definitions. Existing detectors remain authoritative until they are deliberately adapted or replaced.

## Event identifiers

| Identifier | Owner | Window | Definition | Measurements | Labels | Global reuse |
|---|---|---|---|---|---|---|
| `OPEN_FH` | `tools/event_0900_0910_patterns.py` | 09:00–09:05 UTC | First five bars of the 09:00 opening window | net points/ticks, direction, average volume | `UP`, `DOWN`, `FLAT` | Direction calculation only |
| `OPEN_SH` | `tools/event_0900_0910_patterns.py` | 09:05–09:10 UTC | Second five bars of the opening window | net points/ticks, direction, average volume | `UP`, `DOWN`, `FLAT` | Direction calculation only |
| `OPEN_CONTINUATION` | `tools/event_0900_0910_patterns.py` | 09:00–09:10 UTC | FH and SH are non-flat and have the same direction | FH/SH/full net, volume ratio | `CONTINUATION` | No; event-specific |
| `OPEN_V_SHAPE` | `tools/event_0900_0910_patterns.py` | 09:00–09:10 UTC | FH down and SH up | FH/SH/full net, volume ratio | `V_SHAPE` | No; event-specific |
| `OPEN_REV_V_SHAPE` | `tools/event_0900_0910_patterns.py` | 09:00–09:10 UTC | FH up and SH down | FH/SH/full net, volume ratio | `REV_V_SHAPE` | No; event-specific |
| `OPEN_RESISTANCE` | `tools/event_0900_0910_patterns.py` | 09:05–09:10 UTC | Largest-range SH bar whose direction opposes FH | time, range, net, volume | `RESISTANCE` evidence | Opposing-bar selector is a candidate |
| `OPEN_FLOW` | `tools/event_0900_0910_patterns.py` | 09:05–09:10 UTC | Largest-range SH bar whose direction aligns with FH | time, range, net, volume | `FLOW` evidence | Aligned-bar selector is a candidate |
| `W1`…`W9` | `tools/event_0915_1000_patterns.py` | 09:15–10:00 UTC | Nine five-minute windows | net points/ticks, direction, chop | `CHOP` or directional window | Chop test is a candidate |
| `A_TREND_CONTINUATION` | `tools/event_0915_1000_patterns.py` | 09:15–10:00 UTC | Full result continues the 09:00–09:10 direction, with one or more chop windows | early/full net, chop count, final-drop timing | `A_TREND_CONTINUATION` | No; event-specific |
| `B_CHOP_RECOVERY_DROP` | `tools/event_0915_1000_patterns.py` | 09:15–10:00 UTC | Full result reverses early direction with chop/recovery evidence | early/full net, chop count, final-drop timing | `B_CHOP_RECOVERY_DROP` | No; event-specific |
| `C_STRONG_TREND` | `tools/event_0915_1000_patterns.py` | 09:15–10:00 UTC | No chop windows and full result continues early direction | early/full net, chop count | `C_STRONG_TREND` | No; event-specific |
| `D_REVERSAL` | `tools/event_0915_1000_patterns.py` | 09:15–10:00 UTC | No chop windows and full result reverses early direction | early/full net, chop count | `D_REVERSAL` | No; event-specific |
| `DROP_0919` | `tools/event_0919_drop_scanner.py` | 09:19 UTC target; 09:15–09:21 context | Target bar move relative to drop thresholds | net ticks, range points, volume ratio, nearby volume | `BIG`, `MODERATE`, `SMALL`, `NONE` | Magnitude bucket calculation is a candidate |
| `NARROW_ABSORPTION` | `tools/event_0919_drop_scanner.py` | 09:19 UTC | Target range below the scanner's narrow threshold | range points | `NARROW` | Range-width bucket calculation is a candidate |
| `WIDE_INITIATIVE` | `tools/event_0919_drop_scanner.py` | 09:19 UTC | Target range at or above the scanner's wide threshold | range points | `WIDE` | Range-width bucket calculation is a candidate |
| `AFTERMATH_0919` | `tools/event_0919_drop_scanner.py` | 09:20–09:21 UTC | Two-bar aftermath direction | post-event net/signs | `REVERSAL_UP`, `CONTINUES_DOWN`, `MIXED` | No; event-specific |
| `EARLY_AFTERMATH_HYPOTHESIS` | `tools/event_0919_drop_scanner.py` | 09:00–09:21 UTC | Legacy early-direction rule for big drops | early direction, drop category | `prediction` | No; descriptive/legacy only |
| `BOX_FLAG` | `tools/event_box_pattern_scanner.py` | 09:15–10:00 UTC | Drop → bounded box → recovery | drop, body, height, recovery, timing | box record | No; event-specific |
| `SUSTAINED_LEG` | `tools/legs.py` (`measure_session`/`detect_events`, 15-tick set) | 09:00–10:00 UTC | Directional move of 15+ ticks from the 09:00 baseline sustained over 3+ consecutive bars | start/end, duration, direction, peak, trough, drop, volume at peak | `UP`, `DOWN`, phase tags | Leg concept is a general candidate; thresholds are local |
| `LONDON_OPEN_PEAK` | `tools/event_london_opening.py` | 08:45–09:15 UTC; peak measured from 09:00 | Highest post-09:00 high inside the window | peak time/height, buildup, surge, first move, sell scan | `london_open_peak_detected`, `sell_event_ended`, `event_confirmed` | Event-specific; no global reuse |
| `PHASE_CLASSIFIER` | `tools/legs.py` (`classify_session`/`detect_legs`, 20-tick set) | 08:45–10:00 UTC | Directional-leg phase labels | legs, duration, net, range | `EARLY_LEG`, `LATE_LEG`, `OVERLAP_ZONE`, `OTHER` | Leg measurement only; labels remain local |
| `NORMALIZED_SURGE` | `shared/price_normalizer.py` | Caller-supplied (default 08:58–09:15) | Rescales an arbitrary window's move as baseline 0% and peak 100% | baseline, peak, time to peak, drop %, recovery % | `COMPLETE`, `NO_SURGE`, `MISSING_DATA` | Reusable normalization tool; not an event |

## Thresholds and ownership

| Rule | Current owner | Current unit/value | Decision |
|---|---|---|---|
| Open flat threshold | `tools/event_0900_0910_patterns.py` | 10 ticks | Frozen event threshold |
| W1–W9 chop threshold | `tools/event_0915_1000_patterns.py` | 15 ticks | Frozen event threshold |
| 09:19 big/moderate drop | `tools/event_0919_drop_scanner.py` | 20 / 15 ticks | Frozen event threshold |
| 09:19 narrow/wide range | `tools/event_0919_drop_scanner.py` | 14 points | Frozen event threshold; units must be preserved |
| Box drop | `tools/event_box_pattern_scanner.py` | -20 ticks | Frozen event threshold |
| Box band | `tools/event_box_pattern_scanner.py` | 15 points | Frozen event threshold |
| Box body minimum | `tools/event_box_pattern_scanner.py` | 3 bars | Frozen event threshold |
| Box recovery | `tools/event_box_pattern_scanner.py` | 20 ticks / 5 bars | Frozen event threshold |
| Sustained-leg threshold | `tools/legs.py` (`measure_session`/`detect_events`) | 15 ticks / 3 bars from 09:00 baseline | Event-owned |
| Sustained-leg settle | `tools/legs.py` (`measure_session`/`detect_events`) | 10 ticks from baseline | Event-owned |
| Phase leg qualification | `tools/legs.py` (`classify_session`/`detect_legs`) | >20 ticks net and >3 same-direction bars | Event-owned |
| Phase leg end | `tools/legs.py` (`classify_session`/`detect_legs`) | 3 consecutive opposite bars | Event-owned |
| London sell-bar range | `tools/event_london_opening.py` | 2.0x buildup average range | Event-owned; not tuned |
| London sell-bar volume | `tools/event_london_opening.py` | 2.0x buildup average volume | Event-owned; not tuned |
| London sell continuation | `tools/event_london_opening.py` | 10 ticks over 6-bar scan windows | Event-owned; not tuned |
| Normalized-surge noise floor | `shared/price_normalizer.py` | 14 ticks minimum event range | Reusable parameter, caller-owned |

Thresholds do not move into `shared/` merely because their formulas are reusable.

## Repository status

All nine module directories under `event_data/normalized/` are produced by the section's stages:

```text
0900_0910      primary detector
0915_1000      primary detector
0919_drop      primary detector
box_flag       primary detector (adapter over shared/structure.py::detect_boxes)
event_length   secondary measurement (tools/legs.py, 15-tick sustained set)
phase          secondary structural (tools/legs.py, 20-tick phase set)
london_open    secondary event engine
outcomes       outcomes stage (consumption / post-09:35 resolution / give-back timing)
spike_recurrence  cross-day aggregate (0910.json, not a per-session record)
```

`shared/price_normalizer.py` (the promoted form of the old root-level normalizer) is intentionally **not** a repository module: it normalizes a caller-supplied window rather than a fixed event.

### Outcomes layer

`pipelines/outcomes.py` writes `findings/outcomes_0910.json` and
`event_data/normalized/outcomes/<day>.json`. It produces three blocks:

- **consumption** — imports `shared/consumption.py::detect_event7` unchanged, over 17 usable sessions
- **post-09:35 resolution** — how the session resolves after 09:35
- **give-back timing** — when the move is given back

Windows are imported from `tools/consumption_0910.py`, which is the single owner (one
owner, no duplicated window literals). `tools/phase_decompose.py` is an adapter over
`shared/event_phase.py` and carries no threshold of its own.

## Reuse boundary

### Safe global candidates

- 30-minute volume and same-window baselines
- net points, range, path, efficiency
- direction calculation with caller-supplied flat policy
- generic segment duration and coverage
- prior-session comparisons

### Candidate general-event primitives

- `chop_test`
- `opposing_bar_selector`
- `aligned_bar_selector`
- `magnitude_bucket`
- `range_width_bucket`

These need focused definitions and at least two compatible use cases before extraction.

### Non-candidates

- `OPEN_V_SHAPE`
- `OPEN_RESISTANCE`
- `OPEN_FLOW`
- `A_TREND_CONTINUATION`
- `B_CHOP_RECOVERY_DROP`
- `DROP_0919`
- `BOX_FLAG`
- `PHASE_CLASSIFIER`
- any fixed UTC event grammar

## Known limitations

- Existing scanner field names mix points and ticks.
- Several scanners use inclusive end timestamps; adapters must preserve and document this.
- `tools/event_box_pattern_scanner.py::find_boxes` now delegates to `shared/structure.py::detect_boxes` (2026-11-05, R6); the old `# noop rollback` self-assignment is gone. Box COUNTS are unchanged; box heights now stop at the first bar that breaks the band.
- The 09:19 scanner contains a legacy `prediction` field; it must remain under `legacy` or a clearly marked feature until a separate outcome study is approved.
- The London-open, phase, and length analyzers declare their own UTC windows, so their denominators are independent of the four primary 09–10am detectors.

## Fixed defects

These were found by the secondary-analyzer report and fixed with regression tests in `tests/test_analyzer_regressions.py`.

| Defect | File | Symptom | Fix |
|---|---|---|---|
| Wrong OHLC column indices | `tools/event_leg_segmenter.py` | `build_event()` read low as close and open/high as high/low, producing wrong net, wrong direction, and negative `range_pts` | Use `high - low` for range and `last close - first open` for net |
| Peak searched across the pre-open window | `tools/event_london_opening.py` | A pre-09:00 high suppressed the real post-open peak, returning `no peak found` on every session | Added `find_peak_after(bars, "09:00")`; the pre-event window is context only |
| Silent no-event result | `tools/event_london_opening.py` | A coverage-complete record with no event and no explanation | Returns explicit `status: NO_PEAK` with a reason |
| Adapter read a nonexistent field | `build_event_data.py` | `london_open_detected` was always false because the engine never returns `detected` | Records `london_open_peak_detected`, `sell_event_ended`, `event_confirmed`, and `analyzer_status` |

### Verified effect of the fixes

- Phase leg `range_pts` minimum moved from an impossible `-0.2` to a valid `12.0` points.
- London-open post-09:00 peak detection moved from `0/17` to `17/17` sessions.
- Sessions with a fully confirmed London-open event (peak plus a terminated sell scan) is now reported honestly rather than being hidden.

## Open calibration finding

The London-open engine finds a post-open peak on every available session, but the sell scan returns `event_ended: false` on all but a small number of sessions. The sell thresholds (2.0x buildup range, 2.0x buildup volume, 10-tick continuation) are event-owned and were **not** tuned. Treat the low confirmation rate as a calibration question, not as evidence that the London open never qualifies.

## Related documents

- ~~`docs/09-10AM_MODERNIZATION_PLAN.md`~~ — **retired 2026-09-25**; the modernization it described is complete.
- `docs/FEATURE_MATRIX.md`
- `docs/DATA_CONTRACT.md`

---

## Spike recurrence — ownership restored 2026-09-30

`run_section.py` used to build this stage by reaching **across sections** into
`11-12am_open/build_spike_recurrence.py`, which no longer exists. The call was
wrapped in try/except, so the failure printed a `[warn]` and the build
continued with evidence **frozen at 2026-09-25** while the report kept quoting
it. `--check` only asserted the file existed, so the stale artifact passed as
current evidence.

| Before (stale artifact) | After (rebuilt) |
|---|---|
| 24 spikes | **65 spikes** |
| 3 recurring windows | **9 recurring windows** |
| no population stamp | canonical 17 sessions, stamped |

- **Owner:** `09-10am_open/build_spike_recurrence.py` — local, no cross-section reach
- **Run:** `python build_spike_recurrence.py`, or automatically as a stage of `run_section.py`
- **Evidence:** `event_data/normalized/spike_recurrence/0910.json`
- **Gate:** `--check` now fails on a missing population stamp, a population that
  differs from the canonical 17, or a report older than its evidence. The
  staleness guard was **observed failing** before being trusted.

## Population corrected 2026-09-30

Seven 09–10am tools carried their own copy of `2026-07-30 … 2026-08-22`.
That range returns 17 dates **but the wrong 17** — it swaps three
overnight-rollover days (zero bars) for 09-01, 09-02 and 09-15, and the tools
reported *"Done. 14 sessions"*. All now read `shared/population.py`. Pinned by
`shared/tests/test_population.py`.

**Any figure in this document computed before 2026-09-30 used 14 sessions and
is not directly comparable to a canonical 17-session figure.**

