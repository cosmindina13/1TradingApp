# Late-Hour MVP Roadmap

## Goal

Build a small, editable 1-minute measurement tool for the 10:20–11:15 UTC path. It must measure before labeling and must never present observed recurrence as future likelihood.

## Current boundary

- Data: `E:/1TradingApp/TradingTools/data/replaydata.duckdb`, table `bars_1min`, instrument `NQ`.
- Discovery envelope: 10:15–11:15 UTC.
- Volume denominator: 10:00–10:59 UTC session average.
- Existing volume evidence is read-only input.
- Existing V1 and Layer 2 scripts remain frozen.
- No 15-second data, prediction model, trading recommendation, or unified orchestrator in the MVP.

## MVP files

1. `context/late_hour_core.py`
   - Bar loading and half-open UTC coverage.
   - Segment metrics: net, range, path, efficiency, excursion, volume, direction, strength.
   - Flexible 2–6 minute V/reverse-V candidate scan in 10:20–10:35.
   - Contest/resistance proxy for 10:48–10:55.
   - Follow-through measurements through 11:15.
   - Compact session result only; no raw bars in normal output.

2. `context/late_hour_cli.py`
   - `--date` / `--all-dates` entry point.
   - JSON and compact Markdown output.
   - Aggregate counts with explicit denominators.
   - Separate fields: `observed_recurrence`, `conditional_rate`, and `future_likelihood_eligible`.

3. `context/tests/test_late_hour_core.py`
   - Half-open boundaries and missing timestamps.
   - Segment metrics and volume ratios.
   - V/reverse-V direction and recovery.
   - Contest proxy and follow-through separation.
   - Compact output invariants.

4. `LATE_HOUR_ROADMAP.md`
   - This resume map.

## MVP behavior

### Prior context

Measure 09:50–10:20 as `prior_direction`, `prior_strength`, `prior_net_points`, `prior_range_points`, and `prior_efficiency`.

### Shape candidates

Scan 10:20–10:35 for short local turns using 2–6 bars per leg. Report:

- `shape`: `V`, `REVERSE_V`, or `NONE`;
- turn timestamp;
- leg directions, durations, ranges, and net points;
- recovery ratio;
- candidate confidence as `MEASURED`, `PARTIAL`, or `NONE`.

These are candidate measurements, not validated event probabilities.

### Movement and resistance

Measure fixed interpretation spans without stretching them into unrelated events:

- 10:35–10:48: continuation/exhaustion;
- 10:48–10:55: contest/resistance proxy;
- 10:55–11:00: pre-transition resolution;
- 11:00–11:15: follow-through.

The contest proxy requires all three:

1. volume ratio to the trailing local average is at least 1.30;
2. efficiency is at most 0.40;
3. price fails to make a new segment excursion beyond its initial boundary.

Report the three raw inputs even when the combined proxy is false.

### Volume

For each interpretation span report:

- total and average volume;
- ratio to the session 10:00–10:59 average;
- ratio to the preceding 10 one-minute bars when available.

### Statistics guardrail

With the current 17-session sample:

- report counts and denominators;
- use `observed_recurrence` for appearances;
- use `conditional_rate` only for explicitly defined subgroups;
- set `future_likelihood_eligible` to `false`;
- do not emit a future-likelihood percentage.

## Development sequence

### Step 1 — Roadmap and contracts

Create this file and lock the MVP boundary.

**Done:** yes.

### Step 2 — Core metrics and failing tests

Write focused tests first for coverage, segment metrics, volume ratios, and half-open windows. Implement only enough core code to pass.

**Exit gate:** focused tests pass; no database integration yet.

### Step 3 — Shape and contest measurements

Add the short V/reverse-V scan and contest proxy. Test synthetic UP, DOWN, flat, incomplete, and ambiguous sessions.

**Exit gate:** labels always retain their raw measurements and cannot outrun coverage.

### Step 4 — Database CLI and compact reports

Add DuckDB loading, `--date` / `--all-dates`, JSON, and Markdown output. Keep normal JSON free of per-bar arrays.

**Exit gate:** one known-good pilot produces valid JSON and a readable report; raw pilot bars are inspected separately if needed.

### Step 5 — All-date run and evidence review

Run all available dates, validate counts/denominators and output invariants, then inspect representative V, reverse-V, contested, and unresisted sessions.

**Exit gate:** measurement layer is frozen or returned to the user for threshold review. Do not add prediction features in this step.

## Future expansion map

Each item remains outside the MVP until separately approved.

### A. Resistance outcome study

1. Define resisted and unresisted cohorts from stored raw proxy inputs.
2. Measure post-contest travel in points for 5, 10, and 15 minutes.
3. Compare cohort distributions with counts, medians, ranges, and denominators.
4. Add a separate outcome module; do not alter MVP labels.
5. Require at least 30 valid sessions before recurrent-event language.

### B. Market tempo

1. Create `market_tempo.py`.
2. Count legs and direction changes across the whole 10:00–11:15 path.
3. Measure time to major excursions and range accrued before turns.
4. Classify fast-impulse/slow-consolidation versus slow-build/fast-resolution.
5. Keep tempo session-level and separate from clock events.

### C. Calibration and validation

1. Review pilot distributions before changing thresholds.
2. Record every threshold change and reason.
3. Split calibration and evaluation dates.
4. Measure precision/recall only after definitions stabilize.
5. Require out-of-sample evidence before likelihood fields become eligible.

### D. Unified orchestrator — separate plan; not active

This item is intentionally excluded from the late-hour workstream. Do not start it here.

- The separate architecture/section plan owns any future shared entry point or cross-module integration.
- Late-hour work continues through outcome analysis, tempo measurement, and validation as independently scoped features.
- Existing late-hour outputs remain separate until that separate plan explicitly approves integration.

## Pause recommendation

Continue through Step 5 because the MVP should fit within roughly 4–5 working steps. Pause after the all-date evidence review before adding outcome modeling, tempo, calibration, or orchestration. If the core exceeds roughly 350–400 lines, split database/report concerns immediately rather than forcing another large file.
