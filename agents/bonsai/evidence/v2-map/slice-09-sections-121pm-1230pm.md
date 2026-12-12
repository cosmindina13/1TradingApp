# Slice S09 — census of `TradingTools v2/scripts/sections/12-1pm_open/` + `1-230pm_open/`

- Slice: S09
- Area: `TradingTools v2/scripts/sections/12-1pm_open/` AND `TradingTools v2/scripts/sections/1-230pm_open/` (note: directory name contains a space: `TradingTools v2`) — censored separately, one table per section
- Date: 2026-12-12 UTC
- Status: **COORDINATOR VERIFIED 2026-12-12** (both sections' root + subdir listings exact vs disk; archive/ empty + .gitkeep-only schemas/tools confirmed; promoted:true nested-key quotes confirmed)
- Depth limit: root files + immediate entries of each subdirectory; no recursion below one level.

## Section 1: `12-1pm_open/`

### Root files

| path | type | purpose (one line) | evidence (quoted short) |
|---|---|---|---|
| `.role` | file | Role marker declaring the section package kind | `.role`: "VERBATIM section package (IN10)" |
| `README.md` | file | Section tool index: 12:00–13:00 UTC NQ window, two built tools (major moves, named events), run instructions, layout, inherited rules; "READ THIS FIRST" navigation doc | README.md: "# 12–1pm section — tool index"; "READ THIS FIRST. One file to navigate the whole section." |
| `run_section.py` | file | The single entry point for the section: wires the two stage entry points (events, major moves) behind one command with the shared flags (`--check` / `--date` / `--only` / `--reports-only`), calls each stage's `main()` | docstring: "run_section.py — the ONE command for the 12-1pm section." |
| `section.meta.json` | file | Section metadata: window 12:00–13:00 UTC (720–780 min), 60 bars/date, 2 stages, chart payload-emitter config, census counts, promotion status | `section.meta.json`: `"clock_utc": "12:00-13:00"`, `"stages": ["events", "moves"]`, `"promoted": true` |
| `12-1pm_moves.md` | file | Tool 1 report: large 12:00–13:00 moves, size/length ladders, 40% conclusion rule | README.md: "12-1pm_moves.md ← tool 1 report (incl. the 40% rule, §6)"; file header: "# 12–1pm — major market moves" |
| `12-1pm_events.md` | file | Tool 2 report: the named events (opening V, the section reversal, the 12:45 close) | README.md: "12-1pm_events.md ← tool 2 report"; file header: "# 12–1pm — the named events" |
| `Events_i_see.md` | file | The user's own observations of the 12–1pm section — the authoritative spec of what to measure (opening V, large V reversal, end-of-hour event) | README.md: "Events_i_see.md ← the user's observations — AUTHORITATIVE" |
| `FUTURE_UPDATES.md` | file | Open-items register: everything knowingly left unfinished at the 2026-09-29 checkpoint, each entry stating why it is open and what would settle it | README.md: "FUTURE_UPDATES.md ← **open items, the checkpoint register**"; file: "everything we are *aware* is unfinished, in one place" |
| `STATUS.md` | file | Historical section status (restructure in progress), audited 2026-11-22; explicitly stale — live state per `section.meta.json` / `run_section.py --check` | file header: "# SECTION STATUS — `12-1pm_open` (restructure in progress)"; "HISTORICAL — audited 2026-11-22. This file predates the current build." |
| `AUDIT_MISMATCHES.md` | file | Report-only audit of the section's docs vs its own code (85 claims checked, 31 mismatches; verified 2026-11-12) | file header: "# AUDIT — documentation vs code, `12-1pm_open`"; "Mode: report-only. Nothing was fixed. Verified 2026-11-12." |
| `AUDIT_PROGRESS.md` | file | Audit progress note: audit complete, 85 claims checked, 31 mismatches, top-3 list; reviewer reads AUDIT_MISMATCHES.md | file: "RESULT: checked 85 claims, 31 mismatches." |
| `PROGRESS.md` | file | Progress note for Step 4.1: "AT A GLANCE" blocks inserted into the two renderers, acceptance run, formatting fixes | file header: "# PROGRESS — Step 4.1 AT A GLANCE blocks" |
| `Report  summery and notes 12-1pm.md` | file | User's review/summary notes on the two section reports (no .role/README/docstring) | file contents: "Reviewing the 2 reports in 12-1pm section" (no .role/README/docstring; purpose from the file's own contents — see Discrepancies) |

### Subdirectories

| name | type | purpose (one line) | immediate top-level entries |
|---|---|---|---|
| `archive/` | dir | Pre-split copies (moved, not deleted) per README layout — but EMPTY on disk | (empty) — evidence: README.md layout: "archive/.retired/  the pre-split copies (moved, not deleted)" (no in-dir source; dir is empty — see Discrepancies) |
| `chart/` | dir | Chart payload layer: the emitter writes the section's `1200_chart_payload.json`, the reference-implementation pattern mirrored from 1-230pm key-for-key | `1200_chart_payload.json`, `build_1200_payload.py` — evidence: `build_1200_payload.py`: "Writer for the 12-1pm section chart payload. Part of the `chart/` layer."; `section.meta.json`: `"source": "12-1pm_open/chart/build_1200_payload.py"` |
| `docs/` | dir | The section's docs: event inventory (identifiers/windows/definitions), feature matrix, known issues, handoff, phase audits and tool verdicts | `EVENT_INVENTORY.md`, `FEATURE_MATRIX.md`, `KNOWN_ISSUES.md`, `PHASE0_LOCAL_TOOL_AUDIT.md`, `PHASE1_TOOL_VERDICTS.md`, `SECTION_HANDOFF.md` — evidence: README.md: "docs/EVENT_INVENTORY.md ← every identifier, window, definition"; "docs/FEATURE_MATRIX.md ← what exists, what to borrow"; "docs/SECTION_HANDOFF.md ← what a new maintainer must not break" |
| `pipelines/` | dir | The section's stage pipeline scripts: named events (opening V / reversal / 12:45 close), major moves, and the DB store adapter | `run_events.py`, `run_major_moves.py`, `store_adapter.py` — evidence: `run_events.py`: "The 12–1pm named events: opening V, the section reversal, and the 12:45 close."; `run_major_moves.py`: "Major 12–1pm market moves — the fundamentals of the 12:00–13:00 section."; `store_adapter.py`: "Section adapter: the ONLY place this section talks to global_processed.duckdb." |
| `renderers/` | dir | Markdown half of each tool: renders the report text from the pipelines' evidence (byte-identical move, not a rewrite) | `render_events.py`, `render_major_moves.py` — evidence: `render_events.py`: "Markdown for the 12-1pm named events — the text half of `pipelines/run_events.py`."; `render_major_moves.py`: "Markdown for the 12-1pm major moves — the text half of `pipelines/run_major_moves.py`." |
| `tests/` | dir | The section's own tests: named-events runner judgement and the schema-contract gate | `test_events.py`, `test_contract_gate_1200.py` — evidence: `test_events.py`: "Tests for the 12-1pm named-events runner."; `test_contract_gate_1200.py`: "The 12-1pm schema gate must catch shape drift without touching real evidence." |

## Section 2: `1-230pm_open/`

### Root files

| path | type | purpose (one line) | evidence (quoted short) |
|---|---|---|---|
| `.role` | file | Role marker declaring the section package kind | `.role`: "VERBATIM section package (IN10)" |
| `README.md` | file | Section entrypoint doc: 13:00–14:30 UTC window (90 bars), layout, how to run, chart payload notes, known gaps | README.md: "Section entrypoint: `run_section.py` — the ONLY root entrypoint for this section." |
| `run_section.py` | file | THE ONE COMMAND for the 1-230pm section: runs the whole build → render → check chain (`--all` / `--only` / `--reports-only` / `--check` / `--date` / `--skip-check`); `--date` is a read, not a rebuild | docstring: "run_section.py — THE ONE COMMAND for the 1-230pm section." |
| `section.meta.json` | file | Section metadata: window 13:00–14:30 UTC (780–870 min), 90 bars/date, 1 stage, chart payload-emitter config, census counts, promotion status | `section.meta.json`: `"clock_utc": "13:00-14:30"`, `"stages": ["build"]`, `"promoted": true` |

### Subdirectories

| name | type | purpose (one line) | immediate top-level entries |
|---|---|---|---|
| `chart/` | dir | Chart layer: payload emitter (10-key `miniend.chart_payload/1`), legacy plotly builder, entry-page HTML renderer, and the report parser (the chart's ONLY reader of the published report) | `.gitkeep`, `_prev` (dir), `1230_chart_payload.json`, `build_1230_chart.py`, `build_1230_payload.py`, `build_section_chart.py`, `render_report_html.py`, `report_parser.py` — evidence: `build_1230_chart.py`: "Writer for the 1-230pm section chart. Part of the `chart/` layer."; README.md: "`chart/` — `build_1230_chart.py` — the payload emitter" |
| `docs/` | dir | The section's docs: event inventory (every identifier/window/definition/threshold/owner) and feature matrix (shared-vs-local verdicts) | `.gitkeep`, `FEATURE_MATRIX.md`, `INVENTORY.md` — evidence: `INVENTORY.md`: "# 1-230pm Section — EVENT_INVENTORY"; `FEATURE_MATRIX.md`: "# 1-230pm Section — FEATURE_MATRIX"; `section.meta.json`: `"section_index": "docs/INVENTORY.md"` |
| `event_data/` | dir | The section's JSON evidence authority: per-session normalized data by module window, 15s aggregates, and the report mirror written by `run_section.py` | `manifest.json`, `normalized` (dir), `normalized_15s` (dir), `reports` (dir) — evidence: `run_section.py` docstring: "build_event_data.py --all-dates writes the JSON authority… plus a copy of it in `event_data/reports/`"; `build_1230_payload.py`: "BANDS <- 1-230pm_open/event_data/normalized/<module>/<date>.json" |
| `pipelines/` | dir | The section's single stage: the evidence builder for the 13:00–14:30 window (90 bars, 14:25–14:29 settlement ramp excluded from denominators) | `build_event_data.py` — evidence: `build_event_data.py`: "Evidence stage — 1-2:30pm section (`1-230pm_open`)." |
| `render_parts/` | dir | The chapter package: `report_parts_v2/c1..c8` — parts hold the wording, loaded by the renderer | `report_parts_v2` (dir) — evidence: `compose_report.py`: "`render_parts/` holds the chapter package; load it as a package, not by file path."; `docs/FEATURE_MATRIX.md`: "Prose / chapter — `<section>/render_parts/`" |
| `renderers/` | dir | The one V2 renderer: composes the chapters into the single report `reports/1-230pm.md` (+ mirror, legacy aliases) | `compose_report.py` — evidence: `compose_report.py`: "compose_report.py — ONE 1-230pm renderer (V2 Phase D)." |
| `schemas/` | dir | Placeholder directory (only `.gitkeep` on disk; not mentioned in README) | `.gitkeep` — evidence: none in dir; purpose NO SOURCE FOUND — see Discrepancies |
| `tests/` | dir | Section tests: artifact-contract gate (read-only `findings/`, tmp-path mutations) and CLI flag/exit-code contract | `.gitkeep`, `test_contract_gate.py`, `test_run_section_cli.py` — evidence: `test_contract_gate.py`: "Tests for the artifact-contract gate wired into `check_consistency()`."; `test_run_section_cli.py`: "Tests for 1-230pm_open — CLI contract and basic evidence checks." |
| `tools/` | dir | Placeholder directory (only `.gitkeep` on disk; not mentioned in README) | `.gitkeep` — evidence: none in dir; purpose NO SOURCE FOUND — see Discrepancies |

## Discrepancies / uncertain

- **`12-1pm_open/archive/` is EMPTY on disk**, but the README "Layout" block says `archive/.retired/` holds `run_events.py` and `tests/test_events.py` ("pre-split copies (moved, not deleted)"), and `AUDIT_PROGRESS.md` flags "empty `archive/.retired` (README:164-167, STATUS:19/56-58)" as a known mismatch. The purpose is therefore sourced from the README layout block, not from any in-dir source.
- **README layout is stale vs disk (12-1pm_open)**: the README layout lists a root-level `reports/` dir and `renderers/run_major_moves.py` (which actually lives in `pipelines/`); on disk there is no `reports/` dir at this level and `renderers/` contains `render_events.py` + `render_major_moves.py`. `section.meta.json` census (`report_files: 2`, `pipeline_modules: 3`, `renderer_modules: 2`, `test_files: 2`) is consistent with disk, not with the README layout.
- **`1-230pm_open/schemas/` and `tools/` contain only `.gitkeep`** and are not mentioned in the README layout; no `.role`/docstring/README states a purpose — written NO SOURCE FOUND rather than inventing one.
- **`1-230pm_open/chart/_prev/`** holds `1-230pm_chart.html` — the pre-overwrite copy of the standalone figure per `build_1230_chart.py` ("pre-overwrite copy in chart/_prev/"); not recursed into per depth limit.
- **`1-230pm_open/event_data/`** immediate entries include three subdirs (`normalized`, `normalized_15s`, `reports`) — not recursed into per depth limit; `normalized` contains per-module dirs (`1300_open`, `1330_mid`, `1400_hour`, `1425_close`), which is why `build_1230_payload.py` references `normalized/<module>/<date>.json`.
- `1-230pm_open/section.meta.json` says `"promoted": true`, but the README "Known gaps" table says `tools/section_meta.py --check` reports the section as **not promoted** until `docs/FEATURE_MATRIX.md` exists — yet `FEATURE_MATRIX.md` IS on disk. Unresolved inconsistency between meta and README; left unsourced rather than resolved.
- Both sections' `.role` files are byte-identical ("VERBATIM section package (IN10)"); the `.role` of 12-1pm_open does not appear in the README layout.
