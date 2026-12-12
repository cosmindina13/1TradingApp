# Slice S06 — census of `TradingTools v2/scripts/sections/09-10am_open/`

- Date: 2026-12-12 UTC
- Status: candidate — **COORDINATOR VERIFIED 2026-12-12** (root + all 6 subdir listings exact vs disk; tools/nt empty + no chart/ dir confirmed; quotes spot-checked)
- Area: `TradingTools v2/scripts/sections/09-10am_open/` (note: directory name contains a space: `TradingTools v2`)
- Depth limit: root files + immediate entries of each subdirectory; no recursion below one level.

## Root files

| path | type | purpose (one line) | evidence (quoted short) |
|---|---|---|---|
| `.role` | file | Role marker declaring the section package kind | `.role`: "VERBATIM section package (IN10)" |
| `README.md` | file | Section overview: 09:00–10:00 UTC NQ window, how to run, which report to open (status AS-BUILT, as-of 2026-11-27) | README.md: "Detects and measures recurring market structure in the **09:00–10:00 UTC** window on NQ. **All times UTC.**" |
| `run_section.py` | file | The single entry point for the section: full chain build + context + outcomes + render + check (stages build/volume_context/outcomes) | docstring: "THE ONE COMMAND for the 09–10am section"; README.md: "run_section.py is the **only** chain entrypoint" |
| `section.meta.json` | file | Section metadata: window 09:00–10:00 UTC (540–600 min), stages, chart payload-emitter config (emitter lives in charttools; section owns NO chart folder and NO html), census counts, promotion status | `section.meta.json`: `"clock_utc": "09:00-10:00"`, `"schema": "miniend.section_meta/1"`, `"promoted": true` |

## Subdirectories

| name | type | purpose (one line) | immediate top-level entries |
|---|---|---|---|
| `docs/` | dir | The section's single doc: report index (every report + producer, evidence source, regenerate command) | `REPORT_INDEX.md` — evidence: `docs/REPORT_INDEX.md`: "This file is the section's single doc." |
| `pipelines/` | dir | Build/context/outcomes stages that write findings evidence (DuckDB `section_findings` rows + section-wide JSON roll-ups) | `build_context_buffer.py`, `build_event_data.py`, `migrate_0910_findings.py`, `outcomes.py`, `spike_measurements.py`, `volume_context.py` — evidence: `build_event_data.py`: "Normalize 09–10am legacy scanner results into `section_findings`."; `outcomes.py`: "Phase 2 OUTCOMES evidence for the 09-10am section."; `spike_measurements.py`: "09-10am SCAN: write one raw findings snapshot." |
| `render_parts/` | dir | Chapter part blocks consumed by the `compose_report.py` orchestrator (parts = wording, `common.py` = numbers, `ORDER` = order) | `report_parts` (dir) — evidence: `renderers/compose_report.py`: "parts = wording, `common.py` = numbers, `ORDER` = order."; `render_parts/report_parts/__init__.py`: "one module per chapter, `common.py` for the numbers." (no files at this level; the single entry is a subdirectory, not recursed per depth limit) |
| `renderers/` | dir | Renderers that turn findings JSON into markdown reports (incl. thin shims over `shared/` renderers) | `compose_report.py`, `render_shared_event_phase.py`, `render_shared_legs.py`, `render_shared_smc_events.py`, `render_shared_spike_recurrence.py`, `render_shared_window_registry.retired.py`, `render_spike_measurements.py`, `render_start_of_hour_report.py` — evidence: `compose_report.py`: "ONE 09–10am renderer (V2 Phase D)."; `render_spike_measurements.py`: "Render findings/spike_measurements_0910.json into a readable report." |
| `tests/` | dir | Tests for the section's stage wiring and its own tools | `test_all_available_days.py`, `test_analyzer_regressions.py`, `test_build_event_data.py`, `test_outcomes.py`, `test_run_section_cli.py` — evidence: `test_run_section_cli.py`: "Regression tests for the canonical `run_section.py` contract."; `test_outcomes.py`: "Tests for the Phase 2 OUTCOMES stage and its companion renderer." |
| `tools/` | dir | The section's own measurement tools: detectors (09:15–10:00 patterns, 09:19 drop, London opening), additive evidence adapters (consumption, phase decompose), leg owner | `consumption_0910.py`, `event_0915_1000_patterns.py`, `event_0919_drop_scanner.py`, `event_london_opening.py`, `legs.py`, `nt` (dir), `phase_decompose.py` — evidence: README.md "Modules (quick map)": "Detectors: `tools/event_0915_1000_patterns.py`, `tools/event_0919_drop_scanner.py`, `tools/event_london_opening.py`"; "Additive evidence adapters: `tools/consumption_0910.py`, `tools/phase_decompose.py`"; "Structure analyzer: `tools/legs.py` (two caller-owned threshold sets)." |

## Discrepancies / uncertain

- `tools/nt` is an **empty directory** (no files, no `.role`/README): NO SOURCE FOUND for a purpose.
- `render_parts/` has no files of its own at the immediate level (only the subdirectory `report_parts/`); its contents were not assessed (depth limit).
- The README's "Modules (quick map)" still lists `chart/render_report_html.py` (legacy HTML), but there is **no `chart/` directory** in this section; the README itself states the legacy pages "were **deleted 2026-11-27**" and "This section produces NO html" — a stale line inside the quick map.
- The README's "The one command" block uses `cd E:/1TradingApp/TradingTools/miniend/scripts/09-10am_open`, a legacy path that no longer matches the section's actual location (`TradingTools v2/scripts/sections/09-10am_open`).
- `renderers/render_shared_window_registry.retired.py` is retired (`.retired.py`); its purpose is sourced from its own docstring ("Render reports/shared_window_registry.md: the six section windows, declared.").
- No `.role` or README exists inside `docs/`, `pipelines/`, `render_parts/`, `renderers/`, `tests/`, or `tools/`; purposes for those were sourced from their main entry script docstrings/README quick map as instructed.
