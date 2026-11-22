# Shared Tool Census — miniend/scripts/shared vs. every section

**Question answered:** which global tools in `TradingTools/miniend/scripts/shared/` does each section import, which section runs a *modified/local fork* instead, and which section uses none of them.

**Generated:** 2026-11-16 · **Source of truth:** AST parse of every `.py` under `scripts/` (retired/ and __pycache__ excluded) · **Companion data:** `_shared_usage.json`

**Scope:** 7 sections · 20 shared modules (4,580 lines) · 70 import sites · 8 shared test files excluded

---

## 1. How to read the matrix

| Mark | Meaning |
|---|---|
| `●` | Section **imports** the shared module |
| `◐` | Section runs a **modified / local fork** instead of the shared one |
| `○` | Section does **not** use it |

Section key: **A** = 07-09am · **B** = 09-10am · **C** = 10-11am · **D** = 11-12am · **E** = 12-1pm · **F** = 1-230pm · **G** = 30min map prototype

### Section inventory

| Key | Section dir | .py files (excl. .retired) | Shared imports |
|---|---|---|---|
| **A** | `07-09am_open/` | 42 | 6 |
| **B** | `09-10am_open/` | 39 | 26 |
| **C** | `10-11am_open/` | 18 | 14 |
| **D** | `11-12am_open/` | 13 | 10 |
| **E** | `12-1pm_open/` | 9 | 8 |
| **F** | `1-230pm_open/` | 20 | 6 |
| **G** | `shared_features/` | 6 | 3 |

> `shared_features/` is **not a section** — it claims no window and bars any section from citing it until a claim survives its null model. Superseded `30min_map_prototype/` on 2026-11-22 (1 measurer, 15 windows 07:00-14:30, 6 tables, 3 renderers).

---

## 2. Master matrix — all 20 global tools × 7 sections

| # | Shared module | LOC | A | B | C | D | E | F | G | Import sites |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `anchors.py` | 174 | ● | ○ | ● | ○ | ○ | ○ | ○ | **3** |
| 2 | `consumption.py` | 414 | ○ | ● | ○ | ● | ○ | ● | ○ | **5** |
| 3 | `coverage.py` | 23 | ○ | ● | ◐ | ◐ | ◐ | ● | ○ | **3** |
| 4 | `event_phase.py` | 297 | ○ | ● | ○ | ○ | ○ | ● | ○ | **2** |
| 5 | `measurements.py` | 19 | ○ | ● | ● | ○ | ○ | ● | ○ | **5** |
| 6 | `population.py` | 71 | ○ | ● | ● | ● | ● | ● | ○ | **25** |
| 7 | `price_normalizer.py` — **RETIRED 2026-11-17** → merged into `measurements.py` | 279 | ○ | ● | ○ | ○ | ○ | ● | ○ | **3** |
| 8 | `query_market_features_30m.py` | 112 | ○ | ○ | ○ | ○ | ○ | ○ | ○ | **1** |
| 9 | `returns.py` | 247 | ○ | ○ | ○ | ○ | ● | ○ | ○ | **3** |
| 10 | `smc_events.py` | 378 | ● | ● | ● | ● | ● | ○ | ○ | **6** |
| 11 | `smc_structure.py` | 110 | ○ | ○ | ○ | ● | ○ | ○ | ○ | **1** |
| 12 | `spike_builder.py` | 418 | ● | ● | ● | ● | ● | ○ | ○ | **6** |
| 13 | `spike_measurement.py` | 223 | ○ | ◐ | ◐ | ◐ | ◐ | ◐ | ○ | **0** |
| 14 | `spike_recurrence.py` | 311 | ● | ● | ● | ○ | ○ | ○ | ○ | **3** |
| 15 | `start_of_hour.py` | 368 | ○ | ○ | ● | ○ | ○ | ○ | ○ | **1** |
| 16 | `structure.py` | 332 | ○ | ● | ● | ○ | ○ | ○ | ○ | **3** |
| 17 | `trend.py` | 157 | ○ | ○ | ○ | ○ | ○ | ○ | ○ | **0** |
| 18 | `volume.py` | 160 | ○ | ○ | ○ | ○ | ○ | ○ | ○ | **0** |
| 19 | `window_registry.py` | 190 | ○ | ○ | ○ | ○ | ○ | ○ | ○ | **0** |
| 20 | `zigzag.py` | 310 | ● | ○ | ○ | ○ | ○ | ○ | ○ | **1** |

### Same matrix, grouped by adoption

**Tier 1 — universal (5+ sections)**

- `population.py` — 5/7 sections, 25 call sites
- `smc_events.py` — 5/7 sections, 6 call sites
- `spike_builder.py` — 5/7 sections, 6 call sites

**Tier 2 — established (2–4 sections)**

- `anchors.py` — 2/7 sections, 3 call sites
- `consumption.py` — 3/7 sections, 5 call sites
- `coverage.py` — 2/7 sections, 3 call sites
- `event_phase.py` — 2/7 sections, 2 call sites
- `measurements.py` — 3/7 sections, 5 call sites
- `price_normalizer.py` — 2/7 sections, 3 call sites — **RETIRED 2026-11-17** → `normalize_surge` now in `measurements.py`
- `spike_recurrence.py` — 3/7 sections, 3 call sites
- `structure.py` — 2/7 sections, 3 call sites

**Tier 3 — single-section specialists (1 section)**

- `returns.py` — only **12-1** (3 call site)
- `smc_structure.py` — only **11-12** (1 call site)
- `start_of_hour.py` — only **10-11** (1 call site)
- `zigzag.py` — only **07-09** (1 call site)

**Tier 4 — ORPHANED (0 sections import them)**

- `query_market_features_30m.py` — 112 lines, 2 public defs, **zero section importers** (one `tools/` caller: `tools/volume_regime_diagnostics.py`)
- `spike_measurement.py` — 223 lines, 8 public defs, **zero importers**
- `trend.py` — 157 lines, 8 public defs, **zero importers**
- `volume.py` — 160 lines, 6 public defs, **zero importers**
- `window_registry.py` — 190 lines, 9 public defs, **zero importers**

---

## 3. Module-by-module detail

Each entry: what it owns → exactly which files call it → what it is missing.

### 3.1 `anchors.py` — 174 lines

**Owns:** StartOfHour anchor table — `ANCHORS`, `TOLERANCE_LADDER`, `anchor_for`

**Public constants:** `TOLERANCE_LADDER`

**Public defs:** `StartOfHourConfig:`, `_hm`, `anchor_for`

**Used by 3 file(s) in 2 section(s):**

| Section | File | Symbols imported |
|---|---|---|
| 07-09 | `07-09am_open/pipelines/scan_start_of_hour.py` | `ANCHORS`, `TOLERANCE_LADDER`, `anchor_for` |
| 07-09 | `07-09am_open/tests/live_check_start_of_hour.py` | `ANCHORS`, `TOLERANCE_LADDER`, `anchor_for` |
| 10-11 | `10-11am_open/tools/start_of_hour_cli.py` | `ANCHORS` |

---

### 3.2 `consumption.py` — 414 lines

**Owns:** Wide-event detection + wipe grading (`HELD/PARTIAL/FULL`), `detect_event7`, `count_secondary_attempts`

**Public constants:** `NOT_FOUND`, `HELD`, `PARTIAL`, `FULL`, `GRADES`, `NOTABLE_PCT`, `FULL_PCT`

**Public defs:** `minute_of`, `window`, `_extreme`, `_origin_before`, `find_wide_event`, `measure_wipe`, `grade_wipe`, `section_wipe`, `count_secondary_attempts`, `measure_event_geometry`, `detect_event7`

**Used by 5 file(s) in 3 section(s):**

| Section | File | Symbols imported |
|---|---|---|
| 09-10 | `09-10am_open/pipelines/outcomes.py` | `FULL`, `FULL_PCT`, `HELD`, `NOTABLE_PCT`, `PARTIAL`, `detect_event7`, `grade_wipe` |
| 09-10 | `09-10am_open/tests/test_outcomes.py` | `FULL`, `FULL_PCT`, `HELD`, `NOTABLE_PCT`, `PARTIAL`, `detect_event7`, `grade_wipe` |
| 09-10 | `09-10am_open/tools/consumption_0910.py` | `FULL`, `FULL_PCT`, `HELD`, `NOTABLE_PCT`, `PARTIAL`, `detect_event7`, `grade_wipe` |
| 11-12 | `11-12am_open/pipelines/run_consumption.py` | `FULL`, `HELD`, `NOT_FOUND`, `PARTIAL`, `count_secondary_attempts`, `detect_event7`, `window` |
| 1-230 | `1-230pm_open/pipelines/build_event_data.py` | `NOT_FOUND`, `find_wide_event`, `grade_wipe`, `measure_wipe`, `window` |

---

### 3.3 `coverage.py` — 23 lines

**Owns:** Half-open UTC coverage: `expected_timestamps`, `coverage`, `coverage_from_counts`

**Public defs:** `expected_timestamps`, `coverage`, `coverage_from_counts`

**Used by 3 file(s) in 2 section(s):**

| Section | File | Symbols imported |
|---|---|---|
| 09-10 | `09-10am_open/pipelines/build_context_buffer.py` | `coverage`, `coverage_from_counts` |
| 09-10 | `09-10am_open/pipelines/build_event_data.py` | `coverage`, `coverage_from_counts` |
| 1-230 | `1-230pm_open/pipelines/build_event_data.py` | `coverage_from_counts` |

---

### 3.4 `event_phase.py` — 297 lines

**Owns:** `PhaseWindows` + `decompose` — priming / flow / post phase split

**Public constants:** `TICK`, `DEFAULT_WINDOWS`, `FLOW_LO`, `FLOW_HI`, `EVENT_MIN`, `POST_LO`, `POST_HI`, `PRIMING_LO`

**Public defs:** `PhaseWindows:`, `PhaseConfig:`, `_m`, `_win`, `_dir`, `_hhmm`, `decompose`, `_count_recoveries`

**Used by 2 file(s) in 2 section(s):**

| Section | File | Symbols imported |
|---|---|---|
| 09-10 | `09-10am_open/tools/phase_decompose.py` | `PhaseWindows`, `decompose` |
| 1-230 | `1-230pm_open/pipelines/build_event_data.py` | `PhaseWindows`, `decompose` |

---

### 3.5 `measurements.py` — 19 lines

**Owns:** `segment_metrics` (net/range/path), `ticks_to_points`, `points_to_ticks`, TICK=0.25

**Public constants:** `TICK`

**Public defs:** `segment_metrics`, `ticks_to_points`, `points_to_ticks`

**Used by 5 file(s) in 3 section(s):**

| Section | File | Symbols imported |
|---|---|---|
| 09-10 | `09-10am_open/pipelines/build_context_buffer.py` | `segment_metrics` |
| 09-10 | `09-10am_open/tools/event_0919_drop_scanner.py` | `segment_metrics` |
| 09-10 | `09-10am_open/tools/legs.py` | `segment_metrics` |
| 10-11 | `10-11am_open/tools/shape_0950_1020.py` | `segment_metrics` |
| 1-230 | `1-230pm_open/pipelines/build_event_data.py` | `points_to_ticks` |

---

### 3.6 `population.py` — 71 lines

**Owns:** `usable_sessions`, `stamp_population`, `ROLLOVER_SESSIONS` — the session roster

**Public constants:** `ROLLOVER_SESSIONS`, `INSTRUMENT`

**Public defs:** `usable_sessions`, `stamp_population`

**Used by 25 file(s) in 5 section(s):**

| Section | File | Symbols imported |
|---|---|---|
| 09-10 | `09-10am_open/pipelines/outcomes.py` | `ROLLOVER_SESSIONS`, `usable_sessions` |
| 09-10 | `09-10am_open/pipelines/spike_measurements.py` | `ROLLOVER_SESSIONS`, `usable_sessions` |
| 09-10 | `09-10am_open/tools/consumption_0910.py` | `ROLLOVER_SESSIONS`, `usable_sessions` |
| 09-10 | `09-10am_open/tools/event_0900_0910_patterns.py` | `ROLLOVER_SESSIONS`, `usable_sessions` |
| 09-10 | `09-10am_open/tools/event_0915_1000_patterns.py` | `ROLLOVER_SESSIONS`, `usable_sessions` |
| 09-10 | `09-10am_open/tools/event_0919_drop_scanner.py` | `ROLLOVER_SESSIONS`, `usable_sessions` |
| 09-10 | `09-10am_open/tools/event_box_pattern_scanner.py` | `ROLLOVER_SESSIONS`, `usable_sessions` |
| 09-10 | `09-10am_open/tools/event_london_opening.py` | `ROLLOVER_SESSIONS`, `usable_sessions` |
| 09-10 | `09-10am_open/tools/legs.py` | `ROLLOVER_SESSIONS`, `usable_sessions` |
| 09-10 | `09-10am_open/tools/phase_decompose.py` | `ROLLOVER_SESSIONS`, `usable_sessions` |
| 10-11 | `10-11am_open/pipelines/late_hour_cli.py` | `usable_sessions` |
| 10-11 | `10-11am_open/pipelines/spike_measurements.py` | `usable_sessions` |
| 10-11 | `10-11am_open/tools/event_length_measurer.py` | `usable_sessions` |
| 10-11 | `10-11am_open/tools/event_phase_classifier.py` | `usable_sessions` |
| 10-11 | `10-11am_open/tools/shape_0950_1020.py` | `usable_sessions` |
| 10-11 | `10-11am_open/tools/start_of_hour_cli.py` | `usable_sessions` |
| 11-12 | `11-12am_open/pipelines/measure_four_directions.py` | `stamp_population`, `usable_sessions` |
| 11-12 | `11-12am_open/pipelines/run_ab.py` | `stamp_population`, `usable_sessions` |
| 11-12 | `11-12am_open/pipelines/run_consumption.py` | `stamp_population`, `usable_sessions` |
| 11-12 | `11-12am_open/pipelines/run_pilot.py` | `stamp_population`, `usable_sessions` |
| 11-12 | `11-12am_open/pipelines/run_smc.py` | `stamp_population`, `usable_sessions` |
| 11-12 | `11-12am_open/pipelines/run_structures.py` | `stamp_population`, `usable_sessions` |
| 12-1 | `12-1pm_open/pipelines/run_events.py` | `stamp_population`, `usable_sessions` |
| 12-1 | `12-1pm_open/pipelines/run_major_moves.py` | `stamp_population`, `usable_sessions` |
| 1-230 | `1-230pm_open/pipelines/build_event_data.py` | `usable_sessions` |

---

### 3.7 `price_normalizer.py` — 279 lines — RETIRED 2026-11-17 → `shared/measurements.py`

**Retirement:** `normalize_surge`, `_hhmm`, `_clock`, `TICK` moved **verbatim** into `shared/measurements.py`; `SURGE_DEFAULTS` and the dead CLI (`normalize_sessions`, `available_days`, `summarize`, `_print_table`, `main`) were dropped as unused, and the file was archived to `shared/.retired/20261117_price_normalizer/`. The census below is the measured pre-retirement state.

**Owns:** `normalize_surge`, `normalize_sessions`, `available_days` — cross-day clock normalisation

**Public constants:** `DB_PATH`, `TICK`

**Public defs:** `_hhmm`, `_clock`, `normalize_surge`, `normalize_sessions`, `available_days`, `summarize`, `_print_table`, `main`

**Used by 3 file(s) in 2 section(s):**

| Section | File | Symbols imported |
|---|---|---|
| 09-10 | `09-10am_open/pipelines/build_event_data.py` | `normalize_surge` |
| 09-10 | `09-10am_open/tools/event_london_opening.py` | `normalize_surge` |
| 1-230 | `1-230pm_open/pipelines/build_event_data.py` | `normalize_surge` |

---

### 3.8 `query_market_features_30m.py` — 112 lines

**Owns:** `query_feature_rows`, `query_prior_session_rows` — read helpers for the derived `market_features_30m` table **only**. Not a bar loader: never reads `bars_1min` / `bars_15sec`.

**Public defs:** `ALLOWED_TABLES`, `FEATURE_TABLE`, `query_feature_rows`, `query_prior_session_rows`. Renamed from `query.py` on 2026-11-17; `resolve_period` and `query_period_rows` were deleted with it (zero callers). `query_prior_session_rows` also has no caller and is kept solely for its "a session never enters its own causal baseline" clamp.

**Used by: exactly ONE live caller — `tools/volume_regime_diagnostics.py`** (`:24` import, call at `:51-58`). The old "Used by: NOBODY" was a false negative, corrected 2026-11-17.

---

### 3.9 `returns.py` — 247 lines

**Owns:** `return_to_origin`, `containment`, `minute_census` — return-to-origin arithmetic

**Public constants:** `RETURN_TOL_PTS`, `RETURN_TOL_LADDER`

**Public defs:** `return_to_origin`, `containment`, `minute_census`

**Used by 3 file(s) in 1 section(s):**

| Section | File | Symbols imported |
|---|---|---|
| 12-1 | `12-1pm_open/pipelines/run_events.py` | `containment`, `minute_census`, `return_to_origin` |
| 12-1 | `12-1pm_open/renderers/render_events.py` | `containment`, `minute_census`, `return_to_origin` |
| 12-1 | `12-1pm_open/tests/test_events.py` | `containment`, `minute_census`, `return_to_origin` |

---

### 3.10 `smc_events.py` — 378 lines

**Owns:** `build_legs`, `analyse`, `retrace`, `classify`, `market_direction`, `ladder_count`

**Public constants:** `BOX_PCT_LADDER`, `MIN_LEG_BARS`, `LEG_RANGE_FRAC`, `COUNTER_LEG_FRAC`, `COUNTER_LEG_LADDER`, `BOX`, `LADDER_STEP`

**Public defs:** `_hm`, `_pivots`, `build_legs`, `_verdicts`, `retrace`, `classify`, `market_direction`, `ladder_count`, `analyse`

**Used by 6 file(s) in 5 section(s):**

| Section | File | Symbols imported |
|---|---|---|
| 07-09 | `07-09am_open/pipelines/scan_07_09am.py` | `LEG_RANGE_FRAC`, `MIN_LEG_BARS` |
| 09-10 | `09-10am_open/pipelines/spike_measurements.py` | `LEG_RANGE_FRAC`, `MIN_LEG_BARS` |
| 10-11 | `10-11am_open/pipelines/spike_measurements.py` | `LEG_RANGE_FRAC`, `MIN_LEG_BARS` |
| 11-12 | `11-12am_open/pipelines/run_structures.py` | `BOX`, `BOX_PCT_LADDER`, `COUNTER_LEG_LADDER`, `LADDER_STEP`, `V`, `analyse`, `ladder_count` |
| 12-1 | `12-1pm_open/pipelines/run_events.py` | `analyse`, `build_legs`, `market_direction`, `retrace` |
| 12-1 | `12-1pm_open/pipelines/run_major_moves.py` | `analyse`, `build_legs`, `market_direction`, `retrace` |

---

### 3.11 `smc_structure.py` — 110 lines

**Owns:** `swings`, `structure_breaks` — pivot structure (needs smc_events)

**Public defs:** `_require`, `swings`, `structure_breaks`, `_as_dict`

**Used by 1 file(s) in 1 section(s):**

| Section | File | Symbols imported |
|---|---|---|
| 11-12 | `11-12am_open/pipelines/run_smc.py` | `structure_breaks`, `swings` |

---

### 3.12 `spike_builder.py` — 418 lines

**Owns:** `build_spike_events` — THE cross-day leave-one-out spike builder (SPIKE_X=2.0)

**Public constants:** `FLOOR`, `SPIKE_X`, `NEAR`, `LEG_BARS`, `TOL`, `MIN_DAYS`, `KEYS`

**Public defs:** `_m`, `_hm`, `_leg_stats`, `_scan`, `_consumption_stats`, `cluster`, `build_spike_events`

**Used by 6 file(s) in 5 section(s):**

| Section | File | Symbols imported |
|---|---|---|
| 07-09 | `07-09am_open/pipelines/scan_07_09am.py` | `build_spike_events` |
| 09-10 | `09-10am_open/pipelines/spike_measurements.py` | `build_spike_events` |
| 10-11 | `10-11am_open/chart/build_1010_payload.py` | `FLOOR`, `LEG_BARS`, `MIN_DAYS`, `NEAR`, `SPIKE_X`, `TOL`, `build_spike_events` |
| 10-11 | `10-11am_open/pipelines/spike_measurements.py` | `FLOOR`, `LEG_BARS`, `MIN_DAYS`, `NEAR`, `SPIKE_X`, `TOL`, `build_spike_events` |
| 11-12 | `11-12am_open/chart/build_1110_payload.py` | `SPIKE_X`, `build_spike_events` |
| 12-1 | `12-1pm_open/chart/build_1200_payload.py` | `SPIKE_X`, `build_spike_events` |

---

### 3.13 `spike_measurement.py` — 223 lines

**Owns:** `spike_minutes_by_date`, `recurrence_table`, `published_rate` — spike reporting arithmetic

**Public defs:** `minute_of`, `hhmm`, `window_minutes`, `in_window`, `spike_minutes_by_date`, `published_rate`, `recurrence_table`, `_selftest`

**Used by: NOBODY.** No section imports this module.

---

### 3.14 `spike_recurrence.py` — 311 lines

**Owns:** `SpikeConfig`, `episodes`, `session_spikes`, `find_recurring_windows`

**Public defs:** `SpikeConfig:`, `mark_spike_bars`, `_representative`, `session_spikes`, `episodes`, `_cluster_minutes`, `find_recurring_windows`, `_fmt`, `build`

**Used by 3 file(s) in 3 section(s):**

| Section | File | Symbols imported |
|---|---|---|
| 07-09 | `07-09am_open/pipelines/scan_07_09am.py` | `SpikeConfig`, `episodes` |
| 09-10 | `09-10am_open/pipelines/spike_measurements.py` | `SpikeConfig`, `episodes` |
| 10-11 | `10-11am_open/pipelines/spike_measurements.py` | `SpikeConfig`, `episodes` |

---

### 3.15 `start_of_hour.py` — 368 lines

**Owns:** `measure`, `measure_ladder`, `locate_event` + padding/aftermath/coin-flip

**Public constants:** `ST_COMPLETE`, `ST_NO_EVENT`, `ST_NO_BARS`, `ST_UNSCALABLE`

**Public defs:** `_dir`, `_mean`, `_safe_median`, `_terciles`, `locate_event`, `measure_paddding`, `measure_aftermath`, `measure_coin_flip`, `measure`, `measure_ladder`

**Used by 1 file(s) in 1 section(s):**

| Section | File | Symbols imported |
|---|---|---|
| 10-11 | `10-11am_open/tools/start_of_hour_cli.py` | `measure_ladder` |

---

### 3.16 `structure.py` — 332 lines

**Owns:** `LegConfig/RunConfig/BoxConfig`, `detect_legs`, `detect_boxes`, `bucket_by_start`

**Public constants:** `TICK`

**Public defs:** `LegConfig:`, `RunConfig:`, `BoxConfig:`, `bar_sign`, `_build_leg`, `detect_legs`, `bucket_by_start`, `filter_by_report_floor`, `detect_runs`, `detect_boxes`

**Used by 3 file(s) in 2 section(s):**

| Section | File | Symbols imported |
|---|---|---|
| 09-10 | `09-10am_open/tools/event_box_pattern_scanner.py` | `BoxConfig`, `LegConfig`, `detect_boxes`, `detect_legs` |
| 09-10 | `09-10am_open/tools/legs.py` | `BoxConfig`, `LegConfig`, `detect_boxes`, `detect_legs` |
| 10-11 | `10-11am_open/tools/event_phase_classifier.py` | `LegConfig`, `bucket_by_start`, `detect_legs` |

---

### 3.17 `trend.py` — 157 lines

**Owns:** `measure_hours`, `classify_trend`, `persistence`, `rollup` — hourly trend

**Public constants:** `TICK`

**Public defs:** `TrendConfig:`, `_minute`, `slice_hour`, `hour_move`, `classify_trend`, `measure_hours`, `persistence`, `rollup`

**Used by: NOBODY.** No section imports this module.

---

### 3.18 `volume.py` — 160 lines

**Owns:** `session_regime_metrics`, `build_prior_session_baselines`, `score_session_against_prior_baseline`

**Public defs:** `_minutes`, `_in_window`, `_expected_minutes`, `session_regime_metrics`, `build_prior_session_baselines`, `score_session_against_prior_baseline`

**Used by: NOBODY.** No section imports this module.

---

### 3.19 `window_registry.py` — 190 lines

**Owns:** `load`, `window_for`, `window_at`, `catalog_rows`, `view_sql` — section window registry

**Public constants:** `HERE`, `SCRIPTS`, `REGISTRY`, `INSTRUMENT`

**Public defs:** `Window:`, `minutes`, `load`, `window_for`, `window_at`, `catalog_rows`, `view_sql`, `check`, `main`

**Used by: NOBODY.** No section imports this module.

---

### 3.20 `zigzag.py` — 310 lines

**Owns:** `ZigzagConfig`, `detect_zigzag`, `classify_legs`, `measure_retraces`

**Public defs:** `_minute_of_day`, `ZigzagConfig:`, `_wick_ok`, `_confirmed_pivots`, `_zone_for`, `classify_legs`, `measure_retraces`, `detect_zigzag`

**Used by 1 file(s) in 1 section(s):**

| Section | File | Symbols imported |
|---|---|---|
| 07-09 | `07-09am_open/pipelines/scan_start_of_hour.py` | `ZigzagConfig`, `detect_zigzag` |

---

## PART II — Modification forensics

## 4. Local forks of shared tools (`◐`)

Every row is a section re-implementing or wrapping something `shared/` already owns. **Adapter** = thin call-site wrapper, thresholds owned by caller, correct. **Wrapper** = 1-line delegate, correct. **Copy** = duplicated body, consolidation candidate.

| Shared owner | Section | Local site | Kind | Note |
|---|---|---|---|---|
| `coverage.coverage_from_counts` | 09-10 | `pipelines/build_event_data.py:91` | Wrapper | `coverage(status,expected,observed)` → delegates. 1 line. |
| `coverage.coverage_from_counts` | 1-230 | `pipelines/build_event_data.py:287` | Wrapper | Byte-identical to 09-10's wrapper. |
| `structure.detect_legs` | 09-10 | `tools/legs.py:359` | Adapter | Owns `start_ticks`/`start_min_bars`/`end_opp_bars`; calls `LegConfig`. Correct. |
| `structure.detect_legs` | 10-11 | `tools/event_phase_classifier.py:116` | Adapter | Docstring confirms the old line-by-line copy was deleted; passes `LEG_CONFIG`. |
| `coverage.expected_timestamps` | 10-11 | `tools/late_hour_windows.py:49` | **Copy** | Verbatim duplicate of shared/coverage.py. |
| `coverage.expected_timestamps` | 10-11 | `tools/market_movement_layer.py:105` | **Copy** | Verbatim duplicate — second copy in the same section. |
| `coverage.coverage_for_rows` | 10-11 | `late_hour_windows.py:59` + `market_movement_layer.py:115` | **Copy ×2** | Hand-rolled coverage; shared has `coverage()` already. |
| `spike_measurement.spike_minutes_by_date` | 10-11 | `chart/build_1010_payload.py:246` | **Copy** | 17 lines. Shared module exists and is imported by NOBODY. |
| `spike_measurement.spike_minutes_by_date` | 11-12 | `chart/build_1110_payload.py:330` | **Copy** | 17 lines. |
| `spike_measurement.spike_minutes_by_date` | 12-1 | `chart/build_1200_payload.py:119` | **Copy** | 17 lines. |
| `spike_measurement.in_window` | 10-11 | `tools/shape_0950_1020.py:164` | **Copy** | Shared has `in_window(minute,lo,hi)`. |
| `spike_measurement.hhmm` | 07-09 ×3, 09-10, 1-230 | `chart/report_parser.py:30`, `docs/Tutorials/normalize_trades.py:83`, `tools/measure_event_extension.py:75`, `pipelines/outcomes.py:86`, `pipelines/build_event_data.py:176` | **Copy ×5** | 5 local `hhmm`/`_hhmm` across 3 sections. |
| `spike_builder._hm` | 10-11, 12-1, 1-230, 07-09 | 4 payload builders + report_parts/common.py | **Copy ×5** | Minute→HH:MM formatter, 5 copies. |
| `population.usable_sessions` | 10-11 | `pipelines/late_hour_cli.py:17` | Adapter | Direct import, own SQL filter. Fine. |

### Verdict on the forks

- **Healthy adapters:** 09-10 `tools/legs.py`, 10-11 `event_phase_classifier.py`, both `coverage()` wrappers. These are correct call-site shims — leave them.
- **Real duplication:** the three `spike_minutes_by_date` copies and the two `expected_timestamps` copies. **5 functions, ~90 duplicated lines.**
- **Root cause:** `shared/spike_measurement.py` is complete and tested but has **zero importers**. Sections were written before it existed and never migrated.

---

## 5. Clone families — duplicated blocks, measured

Whitespace-normalised, comment-stripped, `difflib` ratio > 0.86, same function name, across sections. These are **not** shared-tool failures — no shared module owns them at all.

| Family | Copies | Similarity | Where |
|---|---|---|---|
| `load_stage()` (297 lines) | 2 | — | `09-10am_open/run_section.py:108`; `1-230pm_open/run_section.py:98` |
| `stage_build()` (274 lines) | 2 | — | `09-10am_open/run_section.py:131`; `1-230pm_open/run_section.py:121` |
| `check_consistency()` (152 lines) | 2 | — | `09-10am_open/run_section.py:253`; `1-230pm_open/run_section.py:316` |
| `report_stale_check()` (107 lines) | 2 | — | `09-10am_open/run_section.py:298`; `1-230pm_open/run_section.py:365` |
| `run_single_session()` (90 lines) | 2 | — | `09-10am_open/run_section.py:315`; `1-230pm_open/run_section.py:382` |
| `main()` (45 lines) | 2 | — | `09-10am_open/run_section.py:360`; `1-230pm_open/run_section.py:427` |
| `_hhmm()` (139 lines) | 2 | — | `09-10am_open/chart/build_section_chart.py:17`; `1-230pm_open/chart/build_section_chart.py:17` |
| `_trailing_mean()` (134 lines) | 2 | — | `09-10am_open/chart/build_section_chart.py:22`; `1-230pm_open/chart/build_section_chart.py:22` |
| `build()` (126 lines) | 2 | — | `09-10am_open/chart/build_section_chart.py:30`; `1-230pm_open/chart/build_section_chart.py:30` |
| `_prose()` (473 lines) | 2 | — | `09-10am_open/chart/render_report_html.py:65`; `1-230pm_open/chart/render_report_html.py:66` |
| `inline_md()` (465 lines) | 2 | — | `09-10am_open/chart/render_report_html.py:73`; `1-230pm_open/chart/render_report_html.py:74` |
| `_cells()` (449 lines) | 2 | — | `09-10am_open/chart/render_report_html.py:89`; `1-230pm_open/chart/render_report_html.py:90` |
| `_align_class()` (440 lines) | 2 | — | `09-10am_open/chart/render_report_html.py:98`; `1-230pm_open/chart/render_report_html.py:99` |
| `_cell_class()` (431 lines) | 2 | — | `09-10am_open/chart/render_report_html.py:107`; `1-230pm_open/chart/render_report_html.py:108` |
| `_table()` (420 lines) | 2 | — | `09-10am_open/chart/render_report_html.py:118`; `1-230pm_open/chart/render_report_html.py:119` |
| `_plain()` (396 lines) | 2 | — | `09-10am_open/chart/render_report_html.py:142`; `1-230pm_open/chart/render_report_html.py:143` |
| `_ul()` (391 lines) | 2 | — | `09-10am_open/chart/render_report_html.py:147`; `1-230pm_open/chart/render_report_html.py:148` |
| `_is_block()` (369 lines) | 2 | — | `09-10am_open/chart/render_report_html.py:169`; `1-230pm_open/chart/render_report_html.py:170` |
| `render_blocks()` (359 lines) | 2 | — | `09-10am_open/chart/render_report_html.py:179`; `1-230pm_open/chart/render_report_html.py:180` |
| `plotly_tag()` (133 lines) | 2 | — | `09-10am_open/chart/render_report_html.py:405`; `1-230pm_open/chart/render_report_html.py:406` |
| `build_page()` (112 lines) | 2 | — | `09-10am_open/chart/render_report_html.py:426`; `1-230pm_open/chart/render_report_html.py:427` |
| `build_chart()` (83 lines) | 2 | — | `09-10am_open/chart/render_report_html.py:455`; `1-230pm_open/chart/render_report_html.py:456` |
| `render()` (64 lines) | 2 | — | `09-10am_open/chart/render_report_html.py:474`; `1-230pm_open/chart/render_report_html.py:475` |
| `write()` (39 lines) | 2 | — | `09-10am_open/chart/render_report_html.py:499`; `1-230pm_open/chart/render_report_html.py:500` |
| `main()` (28 lines) | 2 | — | `09-10am_open/chart/render_report_html.py:510`; `1-230pm_open/chart/render_report_html.py:511` |
| `hm()` (161 lines) | 2 | — | `09-10am_open/chart/report_parser.py:45`; `1-230pm_open/chart/report_parser.py:45` |
| `_cell()` (155 lines) | 2 | — | `09-10am_open/chart/report_parser.py:51`; `1-230pm_open/chart/report_parser.py:51` |
| `_sep_row()` (150 lines) | 2 | — | `09-10am_open/chart/report_parser.py:56`; `1-230pm_open/chart/report_parser.py:56` |
| `parse_recurring_windows()` (146 lines) | 2 | — | `09-10am_open/chart/report_parser.py:60`; `1-230pm_open/chart/report_parser.py:60` |
| `parse_spike_totals()` (89 lines) | 2 | — | `09-10am_open/chart/report_parser.py:117`; `1-230pm_open/chart/report_parser.py:117` |
| `parse_report()` (79 lines) | 2 | — | `09-10am_open/chart/report_parser.py:127`; `1-230pm_open/chart/report_parser.py:127` |
| `load()` (23 lines) | 2 | — | `09-10am_open/chart/report_parser.py:183`; `1-230pm_open/chart/report_parser.py:183` |
| `render()` (112 lines) | 2 | — | `09-10am_open/renderers/compose_report.py:78`; `1-230pm_open/renderers/compose_report.py:71` |
| `write()` (103 lines) | 2 | — | `09-10am_open/renderers/compose_report.py:87`; `1-230pm_open/renderers/compose_report.py:80` |
| `read_day()` (77 lines) | 2 | — | `09-10am_open/renderers/compose_report.py:113`; `1-230pm_open/renderers/compose_report.py:106` |
| `render_report()` (69 lines) | 2 | — | `09-10am_open/renderers/compose_report.py:121`; `1-230pm_open/renderers/compose_report.py:114` |
| `main()` (24 lines) | 2 | — | `09-10am_open/renderers/compose_report.py:166`; `1-230pm_open/renderers/compose_report.py:159` |
| `main()` (74 lines) | 2 | — | `10-11am_open/chart/build_1010_payload.py:405`; `12-1pm_open/chart/build_1200_payload.py:317` |

### Headline clone pairs (direct diff)

| Function | Sections | Measured similarity |
|---|---|---|
| `load_bars()` | 10 vs 12 | **100%** |
| `spike_minutes_by_date()` | 10 vs 12 | **100%** |
| `payload_kb()` | 10 vs 12 | **100%** |
| `to_sessions()` | 10 vs 12 | **94%** |
| `check_payload()` | 10 vs 12 | **98%** |
| `build_payload()` | 10 vs 11 | **~88%** |

### The two biggest carcasses

**1. `09-10am_open` ≡ `1-230pm_open`** — near-clones. Identical or near-identical:

| File | Functions duplicated | Lines each |
|---|---|---|
| `chart/render_report_html.py` | `render_blocks`, `inline_md`, `plotly_tag`, `build_page`, `build_chart`, `render`, `main` | ~224 (render_blocks alone) |
| `chart/report_parser.py` | `parse_report`, `parse_recurring_windows`, `load` | 55 + 54 + 23 |
| `chart/build_section_chart.py` | `build` | 126 |
| `renderers/compose_report.py` | `render_report`, `write`, `main` | 43 + 24 + 24 |
| `run_section.py` | `load_stage`, `stage_buffer`, `stage_volume_context`, `render_one`, `check_consistency`, `report_stale_check`, `run_single_session`, `main` | 8 funcs |

**2. `10-11am` ≡ `12-1pm` chart payloads** — `load_bars` and `spike_minutes_by_date` at **100%**, `payload_kb` **100%** across all three of 10/11/12.

---

## 6. Per-section adoption profile

| Section | Imports | Forks | Orphans it could adopt | Note |
|---|---|---|---|---|
| 07-09 | `anchors`, `zigzag`, `smc_events`, `spike_builder`, `spike_recurrence` | 5× `hhmm`/`_hm` | `spike_measurement`, `query`, `coverage` | Zigzag + anchors are unique to this section. |
| 09-10 | 10 modules — widest | `coverage` wrapper, `detect_legs` adapter | `spike_measurement`, `window_registry` | Self-maintaining per README; the reference section. |
| 10-11 | `population`, `spike_builder`, `measurements`, `structure`, `anchors`, `start_of_hour` | 2× `expected_timestamps`, 1× `spike_minutes_by_date`, 1× `in_window` | `spike_measurement`, `coverage`, `query` | Most forks of any section. Only user of `start_of_hour`. |
| 11-12 | `population`, `smc_events`, `smc_structure`, `spike_builder`, `consumption` | 1× `spike_minutes_by_date` | `structure` (has own), `coverage`, `query` | Only user of `smc_structure`. |
| 12-1 | `population`, `returns`, `smc_events`, `spike_builder` | 1× `spike_minutes_by_date` | `spike_measurement`, `coverage`, `consumption` | Only user of `returns`. Thinnest section (9 files). |
| 1-230 | `population`, `consumption`, `coverage`, `event_phase`, `measurements` | `coverage` wrapper | `spike_builder`, `spike_measurement`, `returns` | Clone twin of 09-10. No spike_builder! (`price_normalizer` dropped 2026-11-17 — merged into `measurements`.) |
| 30map | **none** | n/a | all 20 | Not a section. Closed island, own duckdb. |

---

## 7. Implementation backlog — where to drop a global tool next

Ranked by ROI (duplicated lines removed ÷ effort).

| # | Action | Tool to use | Sections touched | Lines removed | Effort |
|---|---|---|---|---|---|
| 1 | Replace 3× `spike_minutes_by_date` + `load_bars` + `to_sessions` + `payload_kb` with imports | `spike_measurement` | 10-11, 11-12, 12-1 | ~150 | **Low** |
| 2 | Wire `window_registry` into every `run_section.py`; delete hard-coded windows | `window_registry` | all 6 | ~80 | Low |
| 3 | Collapse the 2 `expected_timestamps` + `coverage_for_rows` copies | `coverage` | 10-11 | ~70 | **Very low** |
| 4 | Merge `render_report_html.py` + `report_parser.py` + `compose_report.py` between 09-10 and 1-230 | new shared `report_parts` | 09-10, 1-230 | **~600** | Medium |
| 5 | Merge the 8-function `run_section.py` stage machinery | new shared `section_runner` | 09-10, 1-230 | ~200 | Medium |
| ~~6~~ | ~~Route section SQL through `query_feature_rows`~~ | — | — | — | **WITHDRAWN 2026-11-17** — measured: a general hub would serve 4 tables while 6 have zero readers and 75 files re-declare the DB path. The real fix is ONE `DB_PATH` constant, tracked separately. |
| 7 | Replace local hour-move math with `measure_hours` | `trend` | 07-09, 1-230 | ~90 | Medium |
| 8 | Adopt `spike_builder` in 1-230 (currently has no spike detection at all) | `spike_builder` | 1-230 | new capability | Medium |

### Orphan rescue order

| Tool | LOC | Why it is free real estate |
|---|---|---|
| `spike_measurement.py` | 223 | Complete, tested, **0 importers** — and cloned 3× by hand. Pure waste. |
| `window_registry.py` | 190 | Built today (2026-11-16). All 6 sections still hard-code windows. |
| ~~`query.py`~~ → `query_market_features_30m.py` | 112 | Renamed + narrowed 2026-11-17. Only `tools/volume_regime_diagnostics.py` uses it; sections write raw SQL for `bars_1min` by design (hub rejected). |
| `trend.py` | 157 | Only `tools/migrate_derived.py`. No section measures hourly trend. |
| `volume.py` | 160 | Only `tools/` writers. 09-10 has its own `volume_context.py`. |

---

## 8. Method — how this was produced

```
1. os.walk every .py under scripts/  (skip .retired/, __pycache__)
2. ast.parse each file -> ImportFrom / Import nodes
3. resolve 'shared.X' / 'from shared import X' -> module + symbol set
4. build module x section x file matrix  (JSON: _shared_usage.json)
5. extract every top-level def/class with line ranges
6. normalise bodies (strip ws + comments) -> difflib ratio > 0.86
7. keep only cross-section clusters -> clone families
```

**Companion file:** `_shared_usage.json` — machine-readable `{module: {section: [files]}}` + shared-module metadata (LOC, defs, constants). Regenerate with the same AST pass.

**Exclusions:** `.retired/` (deliberately dead), `__pycache__/`, and `tests/` for clone analysis (test helpers collide by name).
