# 10–11am Open — General-purpose Script Base

Date: 2026-09-21 UTC
Source: `../09-10am_open/`
Destination: `TradingTools/miniend/scripts/10-11am_open/`

## Purpose

This folder is the **reusable starting base** for the next NQ 10:00–11:00 UTC pattern pass. The original `09-10am_open` folder remains frozen and unchanged.

The copied scripts are not yet calibrated for 10:00–11:00. They preserve the proven 09–10 algorithms, constants, and output shapes so the next phase can change only the window, anchor, thresholds, and labels that need evidence-based adjustment.

## Copied scripts

### `event_london_open_v1.py`

**Why copied:** the most reusable event-measurement engine in the source folder.

Features:

- Runs the same event analysis at 5-sec, 15-sec, and 1-min resolution.
- Supports single-day and multi-day runs, optional aggregate output, and normalized event-range percentages.
- Uses resolution-specific threshold overlays rather than forcing one threshold across every bar size.
- Measures buildup, peak, volume surge, sell/continuation behavior, first direction, and per-resolution results.
- Gracefully returns an error/no-data result when a table or date is unavailable.

10–11 adaptation work:

- Replace the 08:45–09:15 scan window and 09:00 event anchor.
- Decide whether the 10:00–10:10 early context or another anchor should define the event baseline.
- Recheck resolution thresholds against NQ 10–11 behavior before running aggregates.
- ✅ **DONE 2026-09-30.** The fixed 2026-07-30–2026-08-22 date range is gone. Population now comes from `shared/population.py::usable_sessions()`, which returns the **17 usable sessions** and excludes the three overnight-rollover dates (07-31, 08-05, 08-11). The old range returned the WRONG 17 — it swapped those rollover days in for 09-01, 09-02 and 09-15, and the tools then reported "Done. 14 sessions". Pinned by `shared/tests/test_population.py`.

### `event_phase_classifier.py`

**Why copied:** reusable full-range leg/state-machine logic.

Features:

- Scans the complete range before applying time buckets, avoiding artificial edge-splitting.
- Detects directional legs from open-to-close bar direction.
- Uses a magnitude gate plus same-direction bar count for event qualification.
- Ends a leg on three consecutive opposite-direction bars.
- Reports start/end, duration, bars, direction, net points/ticks, and range points/ticks.
- Supports per-day output, aggregate counts, verbose inspection, and JSON export.
- Has priority handling for overlapping candidate windows and marks persistent whole-window legs as `OTHER`.

10–11 adaptation work:

- Replace the 08:45–10:00 scan range and the current 09:00–09:24 / 09:25–09:59 buckets.
- Define the new event labels and start-time buckets only after inspecting 10–11 leg distributions.
- Revalidate the 20-tick, three-bar, three-opposite-bar, and 15-point reporting thresholds.
- Keep the full-range-first rule; do not scan each candidate hour independently.

### `event_length_measurer.py`

**Why copied:** a focused duration and event-count measurement utility.

Features:

- Uses 1-min bars and a baseline-relative event definition.
- Detects sustained upward/downward events and a second event after settling near baseline.
- Reports event start/end, length in bars/minutes, direction, peak, post-peak trough, drop, and volume.
- Produces per-session JSON and aggregate phase/duration statistics.
- Useful as an independent cross-check against the phase classifier.

10–11 adaptation work:

- Move the 09:00–10:00 fetch window and 09:00 baseline to the chosen 10–11 context.
- Decide whether “settle near baseline” should remain part of the event definition.
- Recheck the 15-tick event gate, 10-tick settle gate, and three-bar minimum.
- Correct the current peak-only orientation if 10–11 analysis requires direction-neutral movement; the phase classifier is the safer primary detector for that case.

## Deliberately not copied

These remain in `09-10am_open` because they are calibrated to exact 09–10 structures rather than serving as clean general-purpose bases:

- `event_0900_0910_patterns.py` — hard-coded 10-bar halfway split and 09:06–09:09 resistance/flow observations.
- `event_0915_1000_patterns.py` — hard-coded 09:00 early anchor and 09:15–10:00 five-minute windows.
- `event_0919_drop_scanner.py` — hard-coded 09:19 target, 09:15–09:21 zone, and 09:00–09:10 early predictor.
- `event_box_pattern_scanner.py` — hard-coded 09:15–10:00 box scan and follow-up horizon; its source also contains a known band-height rollback defect that should not be carried forward silently.
- `event_london_open_normalized.py` — specialized duplicate normalized view with a fixed 08:58–09:15 window and no CLI. ⚠️ **its stated base, `event_london_open_v1.py --normalized`, is SUPERSEDED as of 2026-09-30** — do not invoke it. The replacement is `shared/start_of_hour.py` with the anchor declared in `shared/anchors.py`.
- `run_all_open.py` — unfinished 09–10 consolidator with mixed scanner contracts, placeholder cross-window fields, and 09–10 report wiring. It should be rebuilt only after the 10–11 scanners have stable return shapes.

Markdown findings and the old `PLAN.md` / `STATUS.md` were not copied because they are historical 09–10 records, not reusable code.

## Verification record

The three copied Python files were copied byte-for-byte and matched their source SHA-256 hashes:

| Script | Source SHA-256 | Destination SHA-256 |
|---|---|---|
| `event_london_open_v1.py` | `ecb9bd0588bd2ab529264a2071a51ac3c9efa883198453b100b773e78a2ed81c` | same |
| `event_phase_classifier.py` | `cdfd6fd5fdacb13759bf8af4cd80c185d30d0bec82099c0766c0ac1b411fa292` | same |
| `event_length_measurer.py` | `e183a6a8b478946edd2a3ea250cc85c08cbc953f674b5d44cbb38b225a19cfa8` | same |

## Next phase

1. Inspect NQ bar coverage and representative 10:00–11:00 sessions.
2. Pilot one date in single-day mode before changing any copied script.
3. Define the 10–11 event window, baseline/anchor, phase labels, and resolution.
4. Adapt the three copied cores in one coherent pass, then compile and run a bounded comparison.
5. Only after the pilot is stable, run multi-day aggregation and promote repeatable findings.
