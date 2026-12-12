# Task: fully flatten the 09-10am_open section

Execute Phases 2, 3, 5 and the EMITTER half of Phase 4 exactly as written in
`TradingTools/miniend/scripts/09-10am_open/PLAN_restructure_0910am.md`.
Do not re-plan. Run the playbook.

## Read first, in this order

1. `TradingTools/miniend/scripts/09-10am_open/PLAN_restructure_0910am.md` — decisions
   D-A, D-B/C, D-D are RESOLVED. Obey them; do not re-open them.
2. `TradingTools/miniend/scripts/docs/SECTION_RESTRUCTURE_PLAYBOOK.md`
3. `TradingTools/miniend/scripts/core/store.py` — the single writer. Use
   `write_finding` / `read_rows` / `row_hash`. `section_findings` ALREADY EXISTS with
   PK `(section_id, tool, session_date, window_name)`. Do not create a table and do not
   write a second accessor module.
4. `TradingTools/miniend/scripts/07-09am_open/pipelines/migrate_soh_findings.py` — the
   migration template. Copy its shape.
5. `TradingTools/miniend/scripts/07-09am_open/pipelines/coverage_check.py` — one row per
   session, then GATE on it.
6. `TradingTools/miniend/scripts/10-11am_open/chart/build_1010_payload.py` — the payload
   emitter template. Copy it, change only window / buffer / section.

## Environment

- venv python is `E:/1TradingApp/.venv/Scripts/python.exe`.
- From `TradingTools/miniend/scripts` that is `../../../.venv/Scripts/python.exe`.
- Shell is git-bash on Windows. Redirect long runs to a file and then `echo $?`.
  Never pipe a long-running command through `tail` — a pipe throws away the exit code.

## Phase 0 — ALREADY MEASURED, do not re-run, just record it in the plan

- `run_section.py --check` = EXIT 0
- `pytest 09-10am_open/tests/ -q` = EXIT 1 with exactly ONE pre-existing failure:
  `tests/test_build_event_data.py::test_normalize_result_separates_measurements_and_labels`,
  `KeyError: '0900_0910'` raised at `pipelines/build_event_data.py:148`.

This red is PRE-EXISTING. Acceptance is **no NEW failures and a collected count not lower
than baseline** — not exit 0. Never repair that test as part of this restructure.

## Phase 2 — evidence into DuckDB (the big phase)

2a. No code yet. Read `core/store.py`: confirm `write_finding` signature, the
    `section_findings` PK grain, and `read_rows` filter semantics. Do a read-only
    round-trip that returns 07-09am rows.

2b. New file `09-10am_open/pipelines/migrate_0910_findings.py`, modelled on
    `migrate_soh_findings.py`. Source: `09-10am_open/event_data/normalized/<family>/<date>.json`
    — 157 files, 8 families (`0900_0910`, `0915_1000`, `0919_drop`, `box_flag`,
    `event_length`, `london_open`, `outcomes` (17 files), `phase`).
    Write ONE `section_findings` row per `(section_id='09-10am_open', tool=<family>,
    session_date=<date>)`, full payload nested, `source_tool` and `tool_version` set
    explicitly. Support `--dry-run`.
    GATE: rows written per family == source file count for that family, and the 07-09am
    row count is unchanged.

2c. KEEP LOCAL WHERE 07-09am KEEPS LOCAL. Concrete ruling — use this, do not deviate:
    `event_data/context_diagnostics.json` and `event_data/context_buffer.json` are
    section-wide, not per-date, and are read by `render_parts/report_parts_v2/c1_scope.py`,
    `c11_rules.py`, `common.py` and by `pipelines/volume_context.py`. Move both to
    `09-10am_open/findings/context_diagnostics.json` and `findings/context_buffer.json`
    unchanged in content, and repoint every reader. `findings/` is where the reference
    section keeps its local files. Do NOT try to force a section-wide file into a
    per-session PK. Delete `event_data/manifest.json` (generated metadata).

2d. Repoint ALL readers in one pass: `pipelines/build_event_data.py`, `outcomes.py`,
    `spike_measurements.py`, `volume_context.py`, `build_context_buffer.py`,
    `render_parts/report_parts_v2/*`, `renderers/compose_report.py`, `run_section.py`.
    Per-date family data now comes from
    `store.read_rows("section_findings", section_id=..., tool=..., session_date=...)`.
    Section-wide context comes from `findings/`.
    THE SILENT-EMPTY TRAP IS THE REAL RISK: a reader left on `event_data/` will not raise,
    it will `continue` and write a plausible empty report. After repointing, assert
    NON-ZERO session counts in every rebuilt report and print the counts you measured.

2e. Only after 2d proves clean: delete `event_data/` entirely. `event_data/reports/09-10am.md`
    moves to `09-10am_open/reports/` if it is not already superseded, else delete it.
    GATE: `find 09-10am_open -type d -name event_data` returns nothing.

## Phase 3 — docs 14 -> 2, per the table in section 5 of the plan

- MOVE (never delete) to `scripts/docs/archive/09-10am/`: the 9 historical docs listed in
  the plan table.
- DELETE (superseded): `FEATURE_MATRIX.md`, `LIST_OF_TOOLS.md`, `WIP_CHART_REDESIGN.md`.
- ABSORB `DATA_CONTRACT.md`: shared schema goes to `scripts/docs/SHARED_DATA_SCHEMA.md`
  (create it), section families go to the section `README.md`.
- WRITE `09-10am_open/docs/REPORT_INDEX.md` replacing `INVENTORY.md`: one row per generated
  report — what it answers, its evidence source, its regenerate command.
- Then sweep the remaining docs. Only two classes are bugs: a row asserting a moved or
  deleted file EXISTS, and a run instruction naming a deleted script. Historical mentions
  are correct history — leave them.
- Update `section.meta.json`: `docs.required.section_index = "docs/REPORT_INDEX.md"`, drop
  `section_index_layout`. FIRST check `architecture/contracts/schemas/` for
  `miniend.section_meta/1` and BUMP the schema rather than nulling a slot the schema
  requires.

## Phase 5 — tools boundary test, per section 7 of the plan

- KEEP `tools/event_london_opening.py` — the one engine behind both section 2c and section
  2d, 15-sec default, kept local. Do NOT retire it and do NOT try to optimise it out of the
  run chain in this pass.
- MOVE `tools/.retired_event_0900_0910_patterns.py` into `09-10am_open/.retired/` with a
  RETIRED header (it is already named retired, it is just in the wrong folder).
- LIFT `tools/check_doc_claims.py` to `scripts/tools/check_doc_claims.py` and fix its path
  assumptions.
- For `consumption_0910.py`, `event_0915_1000_patterns.py`, `event_0919_drop_scanner.py`,
  `legs.py`: apply the boundary test IN WRITING — read the LO/HI constants, is every anchor
  inside `window_min` 540..600, and is it an EXTENSION of a shared tool (imports it, runs it
  on this section's anchors -> KEEP) or a COMPARISON about a shared tool (foreign anchor ->
  DELETE). Report a verdict per file. Retire only with a SUPERSEDED/RETIRED header, never
  delete.

## Phase 4 — EMITTER ONLY. This is a hard stop.

- Create `09-10am_open/chart/build_0910_payload.py` by copying
  `10-11am_open/chart/build_1010_payload.py` and changing only the window, buffer and
  section name. Payload window 08:45-10:15 UTC (X0 525, X1 615, 90 bars), `buffer_min: 15`,
  `section: 09-10am_open`, `layers: [bands, markers, legEvents, hover, recurrence]`,
  `phase_anchor: "09:00"`.
- `charttools/sections/registry.json`: `chart.status` -> `payload_emitter`, `chart.source`
  -> the emitter, `window_min` STAYS `[540, 600]`, `bars_per_date` -> 90, `buffer_min` -> 15.
- One line in `SECTION_PAYLOADS` in `charttools/pages/spike_chart.html`.
- Emit the payload JSON next to the emitter.
- DO NOT DELETE ANY LEGACY CHART FILE OR ANY `.html`. `render_report_html.py`,
  `build_0910_chart.py`, `build_section_chart.py`, `chart/_prev/09-10am.html`,
  `reports/09-10am.html`, `reports/09-10am_chart.html` all stay. They are deleted only
  after charttools step B1 lands and `?section=09-10am_open` renders. Deleting them now is
  a failure, not progress.

## ACCEPTANCE — run each and quote the exact command plus its output in your VERIFIED block

1. `../../../.venv/Scripts/python.exe 09-10am_open/run_section.py --check ; echo EXIT=$?`
2. `../../../.venv/Scripts/python.exe 09-10am_open/run_section.py > "$TMPDIR/rebuild0910.log" 2>&1 ; echo EXIT=$?`
   then grep the rebuilt reports for their session counts and print them — every one must
   be non-zero.
3. `../../../.venv/Scripts/python.exe -m pytest 09-10am_open/tests/ -q ; echo EXIT=$?` —
   report pass/fail/passed counts against the 1-failure baseline and NAME any new failure.
4. From `scripts/`:
   `../../../.venv/Scripts/python.exe -c "from core import store; print(store.row_counts())"`
   plus a per-tool row count for `section_id='09-10am_open'`.
5. `../../../.venv/Scripts/python.exe tools/verify_section_compiles.py 09-10am_open --clean`
   (if that file exists), and siblings still green: `07-09am_open/run_section.py --check`
   and `10-11am_open/run_section.py --check`.
6. Idempotency: render twice, `sha256sum` the reports, compare.
7. `find 09-10am_open -type d -name event_data` (must be absent);
   `ls 09-10am_open/docs` (must be `REPORT_INDEX.md` only).

## Scope

You MAY edit anything under `TradingTools/miniend/scripts/09-10am_open/`; create
`TradingTools/miniend/scripts/docs/archive/09-10am/` and `scripts/docs/SHARED_DATA_SCHEMA.md`;
add `scripts/tools/check_doc_claims.py`; edit `charttools/sections/registry.json` and the
`SECTION_PAYLOADS` map in `charttools/pages/spike_chart.html`. You may write to
`global_processed.duckdb` ONLY through `core/store.py`.

You MUST NOT touch `07-09am_open` source, re-plan, repair the pre-existing test failure,
or delete the legacy chart. One section, one commit at the end, with the file census
before/after in the message; stage deliberately and confirm no `.duckdb` and no
`__pycache__` is swept in.
