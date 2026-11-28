# miniend/scripts Inventory

**Baseline date:** 2026-09-25 UTC (09-10am section closed)  
**Root:** `E:/1TradingApp/TradingTools/miniend/scripts`  
**Purpose:** Phase 0 inventory before refactoring. This is a map, not a claim that every module is validated.

## Counts

- Python files: 30 (25 source/tool modules + 5 test files)
- Test files: 5
- Markdown files: 37
- JSON files present locally: 12; generated JSON remains ignored by Git
- Project venv: `E:/1TradingApp/.venv/Scripts/python.exe`

## Section ownership

> **Classification convention.** A combined tag such as `TIMEFRAME_SPECIFIC + FROZEN` reads as *classification + lifecycle/status*. The plan-allowed primary classification is the first token; `FROZEN`, `LEGACY`, `IN_PROGRESS`, and `STAGING` are lifecycle/status, not primary classification. This prevents conflating the two axes.

> **Ownership rule.** Owner defaults to the section folder (`07-09am_open`, `09-10am_open`, `10-11am_open/context`), except `shared/`, which is an approved cross-section owner. Modules marked `LEGACY_COPY` inherit the owner of the folder they were copied into for inventory purposes but are not independently validated sources. **Before writing a new analyzer, check the Reusable-tool registry below and import from `shared/` rather than re-implementing.**

| Area | Main files | Owner | Phase 0 action |
|---|---|---|---|
| 07–09am | `07-09am_open/event_french_market_v4.py`, `event_measurer.py`, `volume_filter_scanner.py` | `07-09am_open` | Preserve and later define 8–9am contract |
| 09–10am | `09-10am_open/*.py` | `09-10am_open` | Inventory first; stabilize orchestrator later |
| 10–11am | `10-11am_open/event_0950_1020_shape_scanner.py`, `context/market_movement_layer.py` | `10-11am_open` | Do not change during Phase 0 |
| 10–11am late-hour | ~~`context/late_hour_core.py`~~, `late_hour_cli.py`, `context/tests/` | `10-11am_open/context` | Include in inventory and future contract review; do not refactor in Phase 0 |
| 10–11am resistance study | `context/resistance_outcome.py`, `context/tests/test_resistance_outcome.py` | `10-11am_open/context` | Include as separate study, not merged into MVP |
| 11–12am | `11-12am_open/*.py` | `11-12am_open` | Initial evidence; thresholds are unvalidated first estimates |
| Shared | `shared/coverage.py`, `measurements.py`, `query_market_features_30m.py`, `volume.py`, `structure.py` | `shared` | **Implemented and approved.** Import from here instead of re-implementing |
| Tools | `tools/build_*.py`, `volume_regime_diagnostics.py` | `tools` | Derived-feature and baseline writers; do not hold event thresholds |
| *(removed)* | ~~`default scripts/`~~ | — | **Deleted 2026-09-25.** Consumed staging area duplicating `10-11am_open/` |

## Current source/test map

### 07–09am

- `event_french_market_v4.py`: active pre-London scanner, 06:45–07:50 UTC.
- `event_measurer.py`: spec-driven event engine with active `pre_london`; the commented `early_london` template is historical. The active 8–9am implementation is `early_london_measurement.py`.
- `volume_filter_scanner.py`: configurable general volume baseline tool.

### 09–10am detailed classification

| Module | Classification | Active scope | Resolution | Data/output | Orchestrator | Maturity/notes |
|---|---|---|---|---|---|---|
| `event_0900_0910_patterns.py` | `TIMEFRAME_SPECIFIC` + `FROZEN` | 09:00–09:10 | 1m | Replay DuckDB; JSON/console; pattern, volume, resistance, flow | Included | Existing calibrated scanner; mixed point/tick legacy fields |
| `event_0915_1000_patterns.py` | `TIMEFRAME_SPECIFIC` + `FROZEN` | 09:00–10:00 input; pattern core 09:15–10:00 | 1m | Replay DuckDB; JSON/console; A/B pattern and chop windows | Included | Existing calibrated scanner; cross-window early-direction context |
| `event_0919_drop_scanner.py` | `EVENT_SPECIFIC` + `FROZEN` | 09:15–09:21 zone, target 09:19 | 1m | Replay DuckDB; JSON/console; drop category, volume, aftermath | Included | Direction-blind magnitude scanner; known point/tick field inconsistency |
| `event_box_pattern_scanner.py` | `EVENT_SPECIFIC` + `FROZEN` | 09:15–10:00; recovery may inspect to 10:10 | 1m | Replay DuckDB; JSON/console; box/flag events | Included | Known box-band bug documented in 09–10am STATUS |
| `event_london_opening.py` | `GENERAL_EVENT` + `TIMEFRAME_SPECIFIC` | 08:45–09:15 | 5s/15s/1m | Replay DuckDB; per-day/aggregate JSON/console; buildup, peak, resistance, sell | Included | Multi-resolution event engine, not just a 09–10am scanner |
| `utility_price_normalizer.py` — **RETIRED 2026-11-17** | `GENERAL_EVENT` + `TIMEFRAME_SPECIFIC` | 08:58–09:15 | 15s | Replay DuckDB; normalized console report | Excluded | Separate normalized methodology. No longer at the section root: `normalize_surge` now lives in `shared/measurements.py` (retired 2026-11-17; file archived in `shared/.retired/20261117_price_normalizer/`) |
| `event_directional_run_counter.py` | `GENERAL_TOOL` + `TIMEFRAME_SPECIFIC` | 09:00–10:00 | 1m | Replay DuckDB; JSON; event duration/start/end | Excluded | Utility, not a standalone pattern scanner |
| `event_leg_segmenter.py` | `GENERAL_EVENT` + `TIMEFRAME_SPECIFIC` | Scan 08:45–10:00; start-time buckets 09:00–09:24, 09:25–09:59, 09:10–09:40 (overlap retained) | 1m | Replay DuckDB; JSON/console; directional legs, phase windows | Included | General leg detector with fixed event-window labels |
| `run_all_open.py` | `RETIRED` | Legacy coordinator with placeholder `cross_window` values, partial unit normalization, and a second parallel output path | **Deleted.** Replaced by `build_event_data.py` + `compose_all_days_report.py` + `compose_secondary_report.py` |

**Current count: 14 Python modules** in `09-10am_open/` — 7 detectors/analyzers,
`utility_price_normalizer.py`, the build/compose/runner chain
(`build_event_data.py`, `compose_all_days_report.py`, `compose_secondary_report.py`,
`compose_event_report.py`, `analyze_context_diagnostics.py`, `run_section.py`).

**Single entry point:** `run_section.py` rebuilds every day, writes both reports
to the section root, and fails loudly on drift. Do not run the individual stages.
See `09-10am_open/README.md`.

### 10–11am detailed classification

| Module | Classification | Active scope | Resolution | Data/output | Status |
|---|---|---|---|---|---|
| `event_0950_1020_shape_scanner.py` | `TIMEFRAME_SPECIFIC` + `FROZEN` | Core 09:50–10:20; context 09:45–10:25 | 1m and 15s | Replay DuckDB; per-date/aggregate JSON and Markdown | Frozen verified baseline |
| `context/market_movement_layer.py` | `GENERAL_EVENT` + `TIMEFRAME_SPECIFIC` | Fixed 09:50–10:30 segments | 1m | Replay DuckDB; movement/comparison JSON | Frozen verified measurement layer |
| ~~`context/late_hour_core.py`~~ | `GENERAL_EVENT` + `TIMEFRAME_SPECIFIC` | Late-hour MVP windows defined in module | 1m only | Replay DuckDB; movement result payload | User-confirmed complete; tests pass |
| `context/late_hour_cli.py` | `GENERAL_TOOL` + `TIMEFRAME_SPECIFIC` | CLI for late-hour core | Delegates to core | JSON/console; late-hour result files | User-confirmed complete; tests pass |
| `context/resistance_outcome.py` | `EVENT_SPECIFIC` + `FROZEN` | Post-contest outcome study; source is late-hour result | Delegates to core; 1m | JSON/Markdown outcome report | Separate follow-up study; tests pass |
| `event_london_open_v1.py` | `GENERAL_EVENT` + **`LEGACY_COPY` / SUPERSEDED 2026-09-30** | 08:45–09:15 | 5s/15s/1m | Replay DuckDB; stale copy of the 09–10am module, missing `find_peak_after()` and the `NO_PEAK` status | ❌ **retired 2026-09-30.** Replaced by `shared/start_of_hour.py` + `shared/anchors.py`. Snapshotted to `10-11am_open/.retired/20260930_150523_event_london_open_v1.py`; warns on stderr at run time; **not deleted** |
| `event_phase_classifier.py` | `GENERAL_EVENT` + `LEGACY_COPY` | Scan 08:45–10:00 | 1m | Replay DuckDB; copied 09–10am-era module | Not native 10–11am; keep separate |
| `event_length_measurer.py` | `GENERAL_TOOL` + `LEGACY_COPY` | 09:00–10:00 | 1m | Replay DuckDB; copied 09–10am-era module | Not native 10–11am; keep separate |
| `_explore_shape.py` | `RESEARCH_EXPLORER` | 09:45–10:25 | 1m | Replay DuckDB; exploratory calculations | Not an orchestrator input; retain as research evidence/tool |

### 07–09am detailed classification

| Module | Classification | Active scope | Resolution | Data/output | Status |
|---|---|---|---|---|---|
| `event_french_market_v4.py` | `TIMEFRAME_SPECIFIC` + `FROZEN` | 06:45–07:50; resistance 07:16–07:19 | 1m and 15s | Replay DuckDB; per-day/aggregate JSON/console | Calibrated pre-London reference |
| `event_measurer.py` | `GENERAL_EVENT` + `TIMEFRAME_SPECIFIC` | Active `pre_london` 06:45–07:50; historical `early_london` template | 1m and 15s | Replay DuckDB; event result JSON/console | General engine candidate; active 8–9am module is separate |
| `volume_filter_scanner.py` | `GENERAL_TOOL` | Configurable target/baseline windows | 1m | Replay DuckDB; versioned JSON/console | Reusable volume tool; not an 8–9am detector |

### Reusable-tool registry (import before re-implementing)

`shared/` is implemented. Anything below is already written, tested, and owned
cross-section — **use it instead of writing another copy**.

| Module | Public API | Replaces |
|---|---|---|
| `shared/coverage.py` | `expected_timestamps(day, start, end)`, `coverage(rows, day, start, end, expected_bars)` | hand-rolled bar-coverage math |
| `shared/measurements.py` | `segment_metrics(rows)`, `ticks_to_points(v)`, `points_to_ticks(v)` | ad-hoc net/range and tick↔point conversion |
| `shared/query_market_features_30m.py` | `query_feature_rows(conn, *, start_day, end_day, start_utc=None, end_utc=None, feature_version=None, instrument="NQ")`, `query_prior_session_rows(conn, *, session_date, start_day, end_day, **filters)` | read-only `market_features_30m` queries — single-table reader, not a bar loader |
| ~~`shared/volume.py`~~ | `session_regime_metrics(...)`, `build_prior_session_baselines(...)`, `score_session_against_prior_baseline(...)` | ad-hoc volume baselines |
| `shared/structure.py` | `detect_legs`, `detect_runs`, `detect_boxes`, `bucket_by_start`, `filter_by_report_floor` + `LegConfig`/`RunConfig`/`BoxConfig` | re-implementing the 09–10am detectors in each section |

`shared/structure.py` holds the clock-free cores of the 09–10am analyzers. A
section supplies the window, buckets, and thresholds; the shared module owns the
algorithm. **Do not copy these algorithms into a section folder** — that is what
`default scripts/` was, and it was deleted for drifting duplicate copies.

Buckets are split into **exclusive zones** (first match wins) and
**overlapping windows** (counted independently). Passing an overlap among the
exclusive buckets makes it unreachable — see `11-12am_open/KNOWN_ISSUES.md` #1.

`tools/` holds derived-feature and baseline writers
(~~`build_market_features.py`~~ DELETED 2026-11-22, `build_market_feature_baselines.py`,
`build_manifest.py`, `volume_regime_diagnostics.py`). These write materialized
tables; they hold no event thresholds.

**Rule for new sections:** read `docs/FEATURE_MATRIX.md` first to see whether the
measurement you need is already classified, then import it. Copy a module out of
a section folder only when the feature matrix says the feature is genuinely
`EVENT_SPECIFIC` or `TIMEFRAME_SPECIFIC`; otherwise import from `shared/` or call
an existing analyzer.

### Tests classification

The five test files are:

- `test_late_hour_core.py`
- `test_late_hour_cli.py`
- `test_market_movement_layer.py`
- `test_resistance_outcome.py`
- `tests/test_result_contract.py`

There are currently no dedicated tests for the 07–09am baseline or 09–10am orchestrator; that is a known coverage gap for later steps.


## Data and navigation

- Replay bars: `E:/1TradingApp/TradingTools/data/replaydata.duckdb`
- Historical bars: `E:/1TradingApp/TradingTools/data/historicaldata.duckdb`
- Query entry point: `E:/1TradingApp/TradingTools/miniend/_run_query.py`
- Project resolver: `E:/1TradingApp/architecture/tools/nav.py`

## Reuse before re-implementation (standing rule)

1. Check `docs/FEATURE_MATRIX.md` — is the measurement already classified?
2. Check the Reusable-tool registry above — does `shared/` already provide it?
3. Only then write something new, and classify it in this inventory.

`default scripts/` was deleted on 2026-09-25 precisely because duplicate copies of
code are not a tool registry. Capability is registered here; implementation lives
in exactly one place.

## Phase 0 conclusion

The project is sufficiently mapped to begin documentation and contract work. Physical relocation, shared-code extraction, and output normalization are not yet approved. **Update: `shared/` now exists and is approved (see registry); `09-10am_open` is closed and self-verifying via `run_section.py`.**

---

## Related

| Doc | What it is |
|---|---|
| `SECTION_FILE_STRUCTURE.md` | what every folder owns and how it runs |
| `../REPLAY_PREDICTION_PROTOCOL.md` | locked-clock rules for testing a known day |

<!-- doc-ref-status: live -->
## Dead reference status

Generated by `tools/apply_doc_ref_status.py`. These referenced files no longer exist.

| reference | status |
|---|---|
| `context/late_hour_core.py` | retired in `68df931` (2026-11-09) |
| `shared/volume.py` | retired in `c77d549` (2026-11-19) |
