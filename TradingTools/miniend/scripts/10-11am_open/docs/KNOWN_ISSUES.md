# 10-11am Open — KNOWN ISSUES

Stated, not hidden. Times UTC. Instrument NQ.

## KI-1 — `range_pts` can go negative

**Status:** FIXED (Phase 2B-1, 2026-11-09)

**Evidence:** the retired `range = max(bars[k][1]) - min(bars[k][2])` was max(OPEN) -
min(HIGH), which is why the live artifact shipped `-0.25` on 2026-08-17
(`findings/aggregate_phase.json`, session 2026-08-17, `detected[1]`). That same leg now reads
`13.5`, and the current artifact has `0/66` legs with `range_pts < 0`.

**Owner:** `shared/structure.py::_build_leg` (`:86`, `max(high) - min(low)`); the classifier
(`tools/event_phase_classifier.py`) delegates to it and no longer computes a range itself.

**Decision:** fixed as a labelled bug fix — published `range_pts`/`range_ticks` values moved,
and that delta is stated in the report.

## KI-2 — late-hour population was hardcoded to 14 sessions

**Status:** FIXED (Phase 2A, 2026-11-09)

**Evidence:** old `DATE_START = date(2026,7,30)` / `DATE_STOP = date(2026,8,22)` measured 14
sessions instead of the canonical 17; now `shared/population.py::usable_sessions` → 17
sessions. `context/findings/late_hour_movement_all.json` went 14 → 17 sessions;
`cohort_sizes {UNRESISTED:13, RESISTED:1}` → `{UNRESISTED:16, RESISTED:1}`.

**Owner:** `pipelines/late_hour_cli.py` (was `context/late_hour_cli.py:27-28`)

**Decision:** done; nothing may be published from a 14-session artifact.

## KI-3 — two entrypoints

**Status:** FIXED (Phase 2B-1, 2026-11-09)

**Evidence:** the `10-11am` entry in `orchestrator/run_reports.py` now dispatches
`10-11am_open/run_section.py` with mode `section`; the old `context/late_hour_cli.py`
(now `pipelines/late_hour_cli.py`) dispatch with mode `"allflag"` is gone. `run_section.py`
is the section's only entrypoint.

**Owner:** `orchestrator/run_reports.py` (the `"10-11am"` tuple)

**Decision:** done; no second runner, no subfolder runner.

## KI-4 — stale docstring in `shared/`

**Status:** FIXED (2026-11-09)

**Evidence:** `shared/start_of_hour.py:19-25` now states that `event_phase_classifier.py`
is a *different* measurement (leg detector with priority suppression), NOT superseded,
and delegates leg segmentation to `shared/structure.py`. The old text claimed it was one
of four drifted implementations to be replaced here.

**Owner:** `shared/start_of_hour.py:19-25`

**Decision:** fixed; the fence between the start-of-hour engine and the leg classifier
stands.

## KI-5 — resistance outcome is not a STAGES entry

**Status:** OPEN

**Evidence:** `pipelines/resistance_outcome.py` is moved but not registered in
`run_section.py` STAGES. The V9 gate is closed — RESISTED cohort = 1 of 17
(`cohort_sizes {UNRESISTED:16, RESISTED:1}`). `future_likelihood_eligible` is hardcoded
False at `:132`; anchor/horizons at `:27-28`.

**Owner:** `pipelines/resistance_outcome.py`

**Decision:** runs standalone until the cohort gate opens (RESISTED >= 5 at each of 5/10/15
min AND total >= 17). Do not publish a resistance/outcome number until it opens.

## KI-6 — `net` was measured from the LOW, not the close

**Status:** FIXED (Phase 2B-1, 2026-11-09)

**Evidence:** the retired `build_event` read `last_close = bars[run[-1]][3]`; the bar contract is
`(bucket, open, high, low, close, volume)`, so index 3 is the LOW. `net` was
`low(last) - open(first)`. `net_pts` applied `abs()`, which hid the sign but shifted every leg's
magnitude by `close - low` of its final bar. The qualify rule consumes `net`, so legs sitting near
the 5.0-point floor crossed it in both directions. Comparison:
`.opencode/team/runs/20261109-1545-phase2b-code/legs_comparison.md` — 67 -> 66 legs, 8 sessions
change composition, 0 class flips on matched legs, every delta is the LOW->CLOSE re-anchoring at
the 5.0-pt qualify floor. Published leg counts: EVENT_1 21 -> 20, EVENT_2 24 -> 23, OTHER 22 -> 23
(`findings/aggregate_phase.json`).

**Owner:** `shared/structure.py::_build_leg` (`:85`, `last_close - first_open`); the classifier
(`tools/event_phase_classifier.py`) delegates to it and no longer builds a leg itself.

**Decision:** fixed as a bug fix. 66 legs is the correct count; 67 came from two wrong index reads
(range used index 1/2, net used index 3).

## KI-7 — `run_section.py --date` semantics differ between 10-11am and 09-10am

**Status:** OPEN

**Evidence:** under orchestrator mode `section`, `10-11am_open/run_section.py` passes `--date`
through to every STAGES entry, so `--date YYYY-MM-DD` REBUILDS that one session's artifacts.
`09-10am_open/run_section.py` treats `--date` as a READ-ONLY single-session view that writes
nothing (see its `--date IS A READ, NOT A REBUILD` note). Same flag, opposite write semantics.

**Owner:** `10-11am_open/run_section.py`

**Decision:** documented only; not fixed in Phase 2B-2. Do not reuse a one-date rebuild as if it
were a full-population read.

## Notes that are not defects

- 16 valid paired sessions out of 17 observed means one session has no previous day — not a
  missing session (`missing_previous_sessions = 1`, `missing_current_sessions = 0`).
- Two efficiency definitions by design: `tools/shape_0950_1020.py` = `|net| / path`;
  `shared/measurements.segment_metrics` = `|net| / range`. Do not substitute one for the
  other, and never feed a value into a threshold calibrated on the other definition.
- `shared/tests/test_population.py` has 8 known-failing false positives: its regex trips on
  explanatory comments. They are not regressions and are not fixed here.
