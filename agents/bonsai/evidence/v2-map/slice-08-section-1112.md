# Slice S08 — census of `TradingTools v2/scripts/sections/11-12am_open/`

- Slice: S08
- Area: `TradingTools v2/scripts/sections/11-12am_open/` (note: directory name contains a space: `TradingTools v2`)
- Date: 2026-12-12 UTC
- Status: **COORDINATOR VERIFIED 2026-12-12** (root + all 10 subdir listings exact vs disk; four event_1100_* dirs confirmed EMPTY; README layout stale confirmed; quotes spot-checked)
- Depth limit: root files + immediate entries of each subdirectory; no recursion below one level.

## Root files

| path | type | purpose (one line) | evidence (quoted short) |
|---|---|---|---|
| `.role` | file | Role marker declaring the section package kind | `.role`: "VERBATIM section package (IN10)" |
| `README.md` | file | Section tool index: 11:00–12:00 UTC NQ window, how to run, the five event_1100_* tools, SMC-as-structure-authority decision; "READ THIS FIRST" navigation doc | README.md: "# 11–12am section — tool index"; "READ THIS FIRST. One file to navigate the whole section." |
| `run_section.py` | file | The single entry point for the section: wires the five stage entry points behind one command (stages opening/consumption/structures/smc/ladder/ladder_ab), with `--check` staleness guard | docstring: "run_section.py — the ONE command for the 11-12am section." |
| `section.meta.json` | file | Section metadata: window 11:00–12:00 UTC (660–720 min), 6 stages, chart payload-emitter config, census counts, promotion status | `section.meta.json`: `"clock_utc": "11:00-12:00"`, `"schema": "miniend.section_meta/1"`, `"promoted": true` |
| `DETECTORS.md` | file | Retired legacy T1–T6 detector index, superseded (code it indexed deleted 2026-09-29) | DETECTORS.md: "11–12am Detector Index (T1–T6) — RETIRED"; "Status: RETIRED 2026-09-29." |
| `Report  summery and notes 11-12am.md` | file | User summary/notes about the section's reports (critique that they are unrefined; quotes the consumption report) | file contents: "Well thse reports sure are unrefined and most of the data should have been left in the .json..." (no .role/README/docstring; purpose from the file's own contents — see Discrepancies) |

## Subdirectories

| name | type | purpose (one line) | immediate top-level entries |
|---|---|---|---|
| `chart/` | dir | Holds the section's chart payload; the emitter writes the same 16-key `miniend.chart_payload/1` as 10-11am and 12-1pm (window [11:00, 12:00), 60 bars, pre_roll 10:30) | `1110_chart_payload.json`, `build_1110_payload.py` — evidence: `build_1110_payload.py`: "Writer for the 11-12am section chart payload. Part of the `chart/` layer."; `section.meta.json`: `"source": "11-12am_open/chart/build_1110_payload.py"` |
| `docs/` | dir | The section's docs: event inventory (live-session crib sheet), feature matrix, known issues, handoff, retired reports, phase audits | `11-12AM_FEATURE_MATRIX.md`, `EVENT_INVENTORY.md`, `FEATURE_MATRIX.md`, `KNOWN_ISSUES.md`, `PHASE0_LOCAL_TOOL_AUDIT.md`, `PHASE1_TOOL_VERDICTS.md`, `RESTRUCTURE_PLAN.md`, `RETIRED_REPORTS.md`, `SECTION_HANDOFF.md`, `SPIKE_COMPETITION_CHECK.md` — evidence: README.md: "docs/EVENT_INVENTORY.md ← LIVE-SESSION crib sheet: every event tracked"; "docs/11-12AM_FEATURE_MATRIX.md ← what's shared vs local, every threshold"; "docs/KNOWN_ISSUES.md ← symptom → root cause → fix → prevention" |
| `event_1100_consumption/` | dir | Tool 4 (consumption) code dir per README — but EMPTY on disk; the actual code lives in `pipelines/run_consumption.py` | (empty) — evidence: README.md: "event_1100_consumption/    tool 4 code" (no in-dir source; dir is empty — see Discrepancies) |
| `event_1100_ladder/` | dir | Tool 2 (atom census) dir: technical explanation (HOW_IT_WORKS.md) + tests; code now lives in `pipelines/` + `tools/` | `HOW_IT_WORKS.md`, `tests` (dir) — evidence: README.md: "event_1100_ladder/         tool 2 code (+ tests/, HOW_IT_WORKS.md)"; `HOW_IT_WORKS.md`: "How the 11–12am measurement stack works" |
| `event_1100_opening/` | dir | Tool 1 (11:00 four-phase opening) code dir per README — but EMPTY on disk; the actual code lives in `pipelines/measure_four_directions.py` | (empty) — evidence: README.md: "event_1100_opening/        tool 1 code (+ archive/)" (no in-dir source; dir is empty — see Discrepancies) |
| `event_1100_smc/` | dir | Tool 3 (SMC structure breaks) code dir per README — but EMPTY on disk; the actual code lives in `pipelines/run_smc.py` | (empty) — evidence: README.md: "event_1100_smc/            tool 3 code" (no in-dir source; dir is empty — see Discrepancies) |
| `event_1100_structures/` | dir | Tool 5 (SMC-defined structures) code dir per README — the STRUCTURE AUTHORITY — but EMPTY on disk; the actual code lives in `pipelines/run_structures.py` | (empty) — evidence: README.md: "event_1100_structures/     tool 5 code — the STRUCTURE AUTHORITY" (no in-dir source; dir is empty — see Discrepancies) |
| `pipelines/` | dir | The section's stage pipeline scripts: four-phase opening measurement, ladder pilot + A/B, consumption, SMC breaks, SMC-defined structures | `measure_four_directions.py`, `run_ab.py`, `run_consumption.py`, `run_pilot.py`, `run_smc.py`, `run_structures.py` — evidence: `measure_four_directions.py`: "Four phases, measured against the WHOLE event range (bounded 0-100%)"; `run_pilot.py`: "Pilot run: classify one session qualitatively, then print it as a timeline."; `run_consumption.py`: "E7 consumption across every available session, on the LOCKED spec."; `run_smc.py`: "Standalone SMC structure-break report. INDEPENDENT of the census."; `run_structures.py`: "SMC-defined structures across sessions: legs, boxes, ladders, direction."; `run_ab.py`: "A/B: the atom census vs minimum-separation pivot legs." |
| `renderers/` | dir | Renderer that turns the ladder census JSONs into the `event_1100_ladder.md` report | `render_ladder_report.py` — evidence: `render_ladder_report.py`: "Compose a human-readable .md report from census JSONs." |
| `tools/` | dir | The section's own measurement tool: the atom-census detector (labels every bar, discards nothing) | `detect_atoms.py` — evidence: `detect_atoms.py`: "Qualitative structure census for the 11:00-12:00 window." |

## Discrepancies / uncertain

- **README layout is stale vs disk.** The README "Layout" block lists `event_1100_opening/` (tool 1 code + archive/), `event_1100_consumption/` (tool 4 code), `event_1100_smc/` (tool 3 code), `event_1100_structures/` (tool 5 code), `.retired/`, `legacy_scaffold/`, `reports/`, and root `event_1100_*.md` report files. On disk the four `event_1100_*` dirs are **empty** (code relocated to `pipelines/` + `tools/`), and `.retired/`, `legacy_scaffold/`, `reports/`, `findings/` do not exist at this level. The purposes of the four empty dirs are therefore sourced from the root README's layout block, not from any in-dir source.
- The four empty `event_1100_*` dirs have **no** `.role`/README/docstring of their own (verified by find for hidden files — only the root `.role` exists).
- `Report  summery and notes 11-12am.md` (filename contains two spaces) has no `.role`/README/docstring and is not mentioned in the README; its purpose is taken from its own contents (user notes about the section's reports).
- `event_1100_ladder/tests/` contains `test_atoms.py` (not assessed, depth limit).
- `section.meta.json` census says `test_files: 0` and `pipeline_modules: 6`, `tool_modules: 1`, `renderer_modules: 1` — consistent with disk except the 1 test file in `event_1100_ladder/tests/`.
