# Spike competition check — 11-12am_open (Phase 3, spec_finishing.md)

## Question

Does volume-spike capability already exist (shared or sibling) such that building a "D1
spike report" for 11-12am_open would duplicate it? Spec Phase 3: assess only, do NOT
build. Approved Option A = spike-leg-origin consumption via
`shared/consumption.detect_event7`.

## What exists in shared/

| path · symbol | what it does | spike-relevant? |
|---|---|---|
| `spike_builder.py :: build_spike_events(sessions, *, lo, hi, pre_roll, section_range…)` (L378) | ONE cross-day spike builder, lifted from `09-10am_open/pipelines/spike_measurements.py` (mirror of `07-09am_open/scan_07_09am.py`); only window literals differ. Spike = `volume >= SPIKE_X(2.0) × leave-one-out mean of the SAME clock minute on other days` + structure break within NEAR minutes; legs named via `smc_events`; clusters TOL=5 / MIN_DAYS=2. Returns events/totals/clusters/consumption/length. | yes — full engine |
| `spike_builder.py :: _leg_stats(sel, i)` (L76) | Measures the leg originating at bar `i`; anchors consumption via `cons.measure_wipe` on the leg's TRUE ORIGIN EXTREME (low-before-high for UP, high-before-low for DOWN); returns consumed_pct, `grade_wipe` status, `consumed_at_time` lag vs the leg peak. | yes — THIS IS spike-leg-origin consumption |
| `consumption.py :: detect_event7(bars, scan_lo=630, scan_hi=780,…)` (L375) | Full E7 record per session; takes bar-tuple list + minute-of-day windows. Anchors on the WIDEST RUN (`find_wide_event`) in 10:40-12:00, then `measure_wipe` from its own peak — NOT on a spike-originated leg. | partial — consumption engine, not leg-origin |
| `consumption.py :: measure_wipe / grade_wipe` (used at spike_builder.py:58, 114) | Wipe engine: 100% cap, post-consumption drift; reusable on any event dict. | yes — the primitive Option A needs |
| `spike_recurrence.py :: SpikeConfig, mark_spike_bars, session_spikes, episodes, find_recurring_windows, build` | Cross-day volume-spike recurrence: bars ≥ spike_ratio×baseline, collapse to highest-volume representative, cluster recurring clock windows. `episodes` lifted from `09-10am_open/pipelines/volume_context.py`. | yes — volume-only recurrence |
| `volume.py :: session_regime_metrics, build_prior_session_baselines, score_session_against_prior_baseline` | Regime volume totals/averages vs prior-session baselines. Not spike detection. | marginal |

## What exists in 11-12am_open/

Volume-based detection: **NONE**.

- `pipelines/measure_four_directions.py` has a four-phase `SPIKE` stage
  (SPIKE_LO=660, SPIKE_MAX_HI=667, PHASES="FLOW/PRIMING/SPIKE/POST") that is PURE
  PRICE/TIME: impulse measured to its extreme, ended by a price-reversal fraction or
  the 11:07 hard cap. `volume` appears only in the bars_1min SELECT (L256) and the
  column is **never read** (no `b[5]` access). It uses no volume at all.
- `event_1100_ladder/tests/test_pivot_separation.py:86-89` "spike" = a docstring
  naming a price-spike bar; no volume.
- Confirmed by `docs/KNOWN_ISSUES.md` **KI-7**: T2 (11:00 volume spike gate) never
  implemented — "no ~~`reports/11-12am_spike_measurements.md`~~, no pipeline, no renderer",
  open by decision, gated on G1.
- 11-12am already imports shared consumption: `pipelines/run_consumption.py:45`
  `from shared.consumption import (… detect_event7, window as _win)` producing
  `reports/event_1100_consumption.md` (Event 7, spec locked 2026-09-28).
- No `spike_builder` / `spike_recurrence` import anywhere in 11-12am_open.

## Sibling sections

| section | spike report | producing tool |
|---|---|---|
| 09-10am_open | YES — `reports/09-10am_spike_measurements.md` (17 sessions; spike+break & vol-only cluster tables, H/P/F, give-back start times) | `09-10am_open/pipelines/spike_measurements.py` → `shared.spike_builder.build_spike_events` (L56) + `shared.spike_recurrence.episodes` (L55); renderer `renderers/render_spike_measurements.py`; `findings/spike_measurements_0910.json` |
| 10-11am_open | YES — `reports/10-11am_spike_measurements.md` (17 of 20; same three-block layout) | `10-11am_open/pipelines/spike_measurements.py` → `shared.spike_builder` (L79) + `shared.spike_recurrence.episodes` (L83); renderer + `tests/test_spike_measurements.py` |
| 12-1pm_open | NO — `find "*spike*"` returns nothing | n/a |
| 07-09am_open | lineage root: `pipelines/scan_07_09am.py` was the original; now wrapped by `shared/start_of_hour.py` (L40-42 joins consumption `find_wide_event/measure_wipe/grade_wipe` + `spike_recurrence.session_spikes`) | shared/start_of_hour.py |

## Overlap / competition

No duplication **inside 11-12am**: the section has zero volume-spike code and no spike
report; a new report creates the first one here. The genuine overlap is with the
existing **`event_1100_consumption.md`** (report 2c): its consumption anchors on
`detect_event7`'s widest event (10:40-12:00), whereas Option A anchors on each
spike-leg's own origin extreme. The spec wording is wrong on one point:
**`detect_event7` is NOT the leg-origin tool** — the leg-origin anchor lives in
`shared/spike_builder._leg_stats` (calls `cons.measure_wipe` on a leg event dict).
`KNOWN_ISSUES.md` KI-7 flags exactly this as gate **G1**: the two consumptions "will
not agree". The canonical implementation should pull leg-origin consumption into one
place and reconcile the two reports' prose.

## Recommendation

**BUILD D1 Option A.**

- The engine exists and is proven in TWO sibling sections (both `spike_measurements.py`
  pipelines call `shared.spike_builder.build_spike_events`); 11-12am adds only a
  window + renderer — the exact intended reuse pattern.
- Zero section-local duplication: grep proves no volume logic and KI-7 documents the
  absence, so a new report fills a recorded gap rather than duplicating anything.
- 11-12am already imports `shared.consumption` (`run_consumption.py:45`); E7 engine
  rails are in place, spec locked 2026-09-28.
- Implement as `build_spike_events` → `_leg_stats` leg-origin anchor
  (`cons.measure_wipe`), **not** `detect_event7`, whose anchor is the widest event.
- HOLD trigger (precondition that flips the answer): if the user explicitly wants a
  standalone `detect_event7`-anchored volume report (wide-event anchor, not leg), that
  WOULD duplicate `event_1100_consumption.md` + volume — re-scope instead of building.

## Evidence

- `grep -n "def detect_event7" -A 20 shared/consumption.py` → L375; takes `bars` + minute-of-day windows; anchors `find_wide_event` (wide event, not a leg).
- `sed -n "1,60p;76,170p" shared/spike_builder.py` → SPIKE_X=2.0 leave-one-out volume rule; `_leg_stats` anchors the leg's true origin extreme; LIFTED from 09-10am.
- `grep -rni "spike|volume|SPIKE" 11-12am_open --include=*.py` → only the price-only SPIKE phase + one test docstring; SELECTed volume never read.
- `grep -rn "consumption" 11-12am_open --include=*.py` → `run_consumption.py:45` imports `detect_event7` from shared.
- `find 09-10am_open 10-11am_open 12-1pm_open -iname "*spike*"` → spike_measurements.py + reports in 09-10am & 10-11am; nothing in 12-1pm.
- `grep -rn "spike_builder\|spike_recurrence" 09-10am_open 10-11am_open 12-1pm_open 11-12am_open` → both sibling pipelines import both modules; 11-12am imports neither.
- `grep -rn -i "spike" 11-12am_open/docs --include=*.md` → KI-7: no spike pipeline/renderer/report in this section; gated on G1.

<!-- doc-ref-status: live -->
## Dead reference status

Generated by `tools/apply_doc_ref_status.py`. These referenced files no longer exist.

| reference | status |
|---|---|
| `reports/11-12am_spike_measurements.md` | never existed in any commit |
