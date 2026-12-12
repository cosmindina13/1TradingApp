# Slice S05 — census of `TradingTools v2/scripts/sections/07-09am_open/`

- Date: 2026-12-12 UTC
- Status: candidate — **COORDINATOR VERIFIED 2026-12-12** (root + all 7 subdir listings exact vs disk; quotes spot-checked verbatim; french-market docstring discrepancy confirmed true)
- Area: `TradingTools v2/scripts/sections/07-09am_open/` (note: directory name contains a space: `TradingTools v2`)
- Depth limit: root files + immediate entries of each subdirectory; no recursion below one level.

## Root files

| path | type | purpose (one line) | evidence (quoted short) |
|---|---|---|---|
| `.role` | file | Role marker declaring the section package kind | `.role`: "VERBATIM section package (IN10)" |
| `README.md` | file | Section overview: the 07–09am NQ window, how to run, which report to open (status AS-BUILT, as-of 2026-11-19) | README.md: "The quiet 7–9am NQ period. **All times UTC.**" |
| `run_section.py` | file | The single entry point for the section: build + render + check (stages scan/study_tools/soh/opening_shape/pre_london/opening/coverage/spike_recurrence/smc_events/event_phase/legs) | docstring: "the ONE command for the 07-09am section"; "python run_section.py  # build + render + check" |
| `section.meta.json` | file | Section metadata: window 07:00–09:00 UTC (420–540 min), stages, chart emitter config, doc requirements, census counts, promotion status | `section.meta.json`: `"clock_utc": "07:00-09:00"`, `"schema": "miniend.section_meta/1"`, `"promoted": true` |

## Subdirectories

| name | type | purpose (one line) | immediate top-level entries |
|---|---|---|---|
| `chart/` | dir | Chart payload emitter + section overlay chart builders (payloads must be interchangeable with other sections so `spike_chart.html` draws them without a branch) | `0700_chart_payload.json`, `_probe_0700.py`, `README_HOW_TO_EDIT.md`, `build_0700_payload.py`, `build_section1_marks.py`, `build_section_chart.py`, `report_parser.py` — evidence: `build_0700_payload.py` docstring: "Writer for the 07-09am section chart payload. Part of the `chart/` layer."; `section.meta.json` chart: `"status": "payload_emitter"` |
| `docs/` | dir | The section's single doc: report index (every report + producer, every finding, verified facts §6) | `REPORT_INDEX.md` — evidence: `docs/REPORT_INDEX.md`: "This file is the section's single doc." |
| `pipelines/` | dir | Scan/study/coverage stages that write findings JSON snapshots (evidence), not the reports | `coverage_check.py`, `migrate_soh_findings.py`, `render_pre_london_report.py`, `scan_07_00am_opening.py`, `scan_07_09am.py`, `scan_opening_shape.py`, `scan_range_episodes.py`, `scan_start_of_hour.py`, `scan_volume_episodes.py`, `study_tools.py` — evidence: `scan_07_09am.py` docstring: "07-09am SCAN: write one raw findings snapshot."; `study_tools.py`: "Run the 07-09am section's OWN tools across every valid session and aggregate the results." |
| `render_parts/` | dir | Report-part blocks consumed by the `render_tools_report.py` orchestrator | `report_parts` (dir), `report_parts_main` (dir) — evidence: `renderers/render_tools_report.py` docstring: "ORCHESTRATOR ONLY. The sections live in report_parts/." (no files at this level; both entries are subdirectories, not recursed per depth limit) |
| `renderers/` | dir | Renderers that turn findings JSON into markdown reports (incl. thin shims over `shared/` renderers) | `render_report.py`, `render_shared_event_phase.py`, `render_shared_legs.py`, `render_shared_smc_events.py`, `render_shared_spike_recurrence.py`, `render_shared_window_registry.retired.py`, `render_start_of_hour_report.py`, `render_tools_report.py` — evidence: `render_report.py` docstring: "Render findings/07-09am_scan.json into a readable report." |
| `tests/` | dir | Tests for the section's stage wiring and its own tools | `live_check_start_of_hour.py`, `test_event_french_market_v4.py`, `test_run_section_stage_targets.py` — evidence: `test_run_section_stage_targets.py` docstring: "Tests for run_section.py stage wiring."; `live_check_start_of_hour.py`: "Live check of shared/start_of_hour.py against real DuckDB bars." |
| `tools/` | dir | The section's own measurement tools (french-market event scanner, spike-event measurers, SOH summariser, volume baseline scanner) | `event_french_market_v4.py`, `measure_0716_spike_event.py`, `measure_event_extension.py`, `nt` (dir), `summarise_soh.py`, `volume_filter_scanner.py` — evidence: `study_tools.py`: "the section's OWN tools"; `volume_filter_scanner.py`: "General-purpose 1-minute volume baseline and recurrence scanner." |

## Discrepancies / uncertain

- `tools/event_french_market_v4.py` docstring header names a different file: "pre_london_scanner_v4.py — HYBRID: 1-min trend + 15-sec resistance tag." The docstring and filename disagree; purpose above is sourced from the directory-level evidence (`study_tools.py`, `volume_filter_scanner.py`), not from this file's header.
- `render_parts/` has no files of its own at the immediate level (only the two subdirectories `report_parts/` and `report_parts_main/`); their purposes were not assessed (depth limit).
- No `.role` or README exists inside `chart/`, `pipelines/`, `renderers/`, `tests/`, or `tools/`; purposes for those were sourced from their main entry script docstrings as instructed.
