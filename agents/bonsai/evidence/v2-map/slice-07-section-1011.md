# Slice S07 — census of `TradingTools v2/scripts/sections/10-11am_open/`

- Date: 2026-12-12 UTC
- Status: **COORDINATOR VERIFIED 2026-12-12** (root + all 7 subdir listings exact vs disk; window + stage-count mismatches confirmed; quotes spot-checked)
- Area: `TradingTools v2/scripts/sections/10-11am_open/` (note: directory name contains a space: `TradingTools v2`)
- Depth limit: root files + immediate entries of each subdirectory; no recursion below one level.

## Root files

| path | type | purpose (one line) | evidence (quoted short) |
|---|---|---|---|
| `.role` | file | Role marker declaring the section package kind | `.role`: "VERBATIM section package (IN10)" |
| `README.md` | file | Section overview: 09:45–11:15 UTC NQ window, how to run, which report to open (status AS-BUILT, as-of 2026-11-09) | README.md: "Detects and measures recurring market structure in the **09:45-11:15 UTC** window on NQ. **All times UTC, taken literally.**" |
| `run_section.py` | file | The single entry point for the section: full chain build + context + outcomes + render + check (stages length/phase/shapes/late_hour/start_of_hour) | docstring: "run_section.py — the ONE command for the 10-11am section."; README.md: "run_section.py is the **only** entrypoint" |
| `section.meta.json` | file | Section metadata: window 10:00–11:00 UTC (600–660 min), stages, chart payload-emitter config (emitter lives in charttools; section owns a chart/ dir with the payload), census counts, promotion status | `section.meta.json`: `"clock_utc": "10:00-11:00"`, `"schema": "miniend.section_meta/1"`, `"promoted": true` |
| `volume_filter_09_11.json` | file | Section input/config: volume-spike candidate filter over 09:00–10:00 baseline vs 10:00–11:00 target (contiguous minutes with local-spike recurrence ≥ 3 sessions) | `section.meta.json`: "volume_filter_09_11.json (input/config)"; JSON `interpretation`: "contiguous target minutes with local-spike recurrence >= minimum_recurrence_sessions" |
| `volume_filter_details.json` | file | Same filter as `volume_filter_09_11.json` but with the full per-session/per-minute detail breakdown | JSON `interpretation`: "contiguous target minutes with local-spike recurrence >= minimum_recurrence_sessions" (no distinct .role/README for this file; purpose inferred from sibling + its own keys) |

## Subdirectories

| name | type | purpose (one line) | immediate top-level entries |
|---|---|---|---|
| `chart/` | dir | Holds the section's chart payload; the emitter lives in the chart tool (charttools) and writes the payload here | `1010_chart_payload.json` — evidence: `section.meta.json`: "the emitter lives with the chart tool (charttools/sections/10-11am_open/) and writes 1010_chart_payload.json there, beside itself" |
| `context/` | dir | Context evidence store for late hour, market movement, and resistance outcome (subdirs `findings/` + `tests/`; no files at this level) | `findings` (dir), `tests` (dir) — evidence: README.md: "context/findings/ (late hour, market movement, resistance outcome)" |
| `docs/` | dir | The section's single doc: report index (every report + producer, evidence source, regenerate command) | `10-11am_event_evidence.md`, `archive` (dir), `description.md`, `EVENT_INVENTORY.md`, `FEATURE_MATRIX.md`, `KNOWN_ISSUES.md`, `PHASE0_LOCAL_TOOL_AUDIT.md`, `PHASE1_TOOL_VERDICTS.md`, `REPORT_INDEX.md`, `SECTION_HANDOFF.md`, `SHAPE_SCANNER_OVERVIEW.md`, `STATUS.md` — evidence: `docs/REPORT_INDEX.md`: "This file is the section's single doc." |
| `pipelines/` | dir | Build/context stage + standalone migration and spike scripts that write findings evidence (late-hour stage, findings migration, resistance outcome, spike snapshot) | `late_hour_cli.py`, `migrate_1011_findings.py`, `resistance_outcome.py`, `spike_measurements.py` — evidence: `late_hour_cli.py`: "CLI and compact reports for the 10:20-11:15 UTC late-hour study."; `migrate_1011_findings.py`: "Migrate 10-11am per-family, per-session evidence into `section_findings`."; `spike_measurements.py`: "10-11am SCAN: write one raw spike-measurements snapshot." |
| `renderers/` | dir | Renderers that turn findings JSON into markdown reports (incl. thin shims over `shared/` renderers) | `compose_report.py`, `render_shared_event_phase.py`, `render_shared_legs.py`, `render_shared_smc_events.py`, `render_shared_spike_recurrence.py`, `render_spike_measurements.py` — evidence: `compose_report.py`: "render reports/10-11am.md from the section's JSON evidence."; `render_spike_measurements.py`: "Render findings/spike_measurements_1011.json into a readable report." |
| `tests/` | dir | Tests for the section's stage wiring and its own tools | `test_late_hour_cli.py`, `test_late_hour_core.py`, `test_market_movement_layer.py`, `test_resistance_outcome.py`, `test_spike_measurements.py` — evidence: NO SOURCE FOUND (no module docstrings, no `.role`/README in this subdir) |
| `tools/` | dir | The section's own measurement tools: detectors (shape, length, phase, start-of-hour), plus the late-hour windows core and the market-movement layer | `event_length_measurer.py`, `event_phase_classifier.py`, `late_hour_windows.py`, `market_movement_layer.py`, `shape_0950_1020.py`, `start_of_hour_cli.py` — evidence: README.md "Section-specific tools"; `event_length_measurer.py`: "Measure event durations and save JSON results."; `shape_0950_1020.py`: "Direction-neutral movement-shape scanner for NQ 09:50-10:20 UTC."; `late_hour_windows.py`: "Small 1-minute measurement core for the 10:20-11:15 UTC study."; `market_movement_layer.py`: "Layer 2 market-movement context for the frozen NQ shape scanner."; `event_phase_classifier.py`: "Detect events per fixed time window, direction-blind magnitude."; `start_of_hour_cli.py`: "Start-of-hour measurement at the 10:00 anchor." |

## Discrepancies / uncertain

- `tests/` has **no module docstrings** in any of its 5 files (verified via AST) and no `.role`/README — purpose is `NO SOURCE FOUND`; the file names only imply the tested modules.
- `chart/` has no `.role`/README/docstring of its own; its purpose is sourced from the **root** `section.meta.json` chart block, not from within the subdir.
- `context/` has **no files** at the immediate level — only the two subdirectories `findings/` and `tests/` (the latter is empty); its contents were not assessed (depth limit).
- **Window mismatch:** the README title says "09:45-11:15 UTC window" but `section.meta.json` `clock_utc` is `"10:00-11:00"` (`window_min`: [600, 660]). The 09:45–11:15 figure is the *buffered* analysis window (context ring), while 10:00–11:00 is the section's core clock — but no single source explicitly reconciles the two.
- **Stage count mismatch:** the README's stage table lists four stages (length/phase/shapes/late_hour), but `section.meta.json` and `REPORT_INDEX.md` list five (adding `start_of_hour`). `REPORT_INDEX.md` explicitly notes: "README.md's stage table lists four; start_of_hour is the fifth and is documented here from STAGES because that is the authority."
- `volume_filter_details.json` has no distinct `.role`/README/docstring; its purpose was inferred from its sibling file's `input/config` role and its own JSON keys.
- The README's "How to run" block uses the legacy path `cd E:/1TradingApp/TradingTools/miniend/scripts/10-11am_open`, a stale path that no longer matches the section's actual location (`TradingTools v2/scripts/sections/10-11am_open`) — same stale-path pattern seen in the 09-10am section.
