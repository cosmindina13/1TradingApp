# Task: WP-4 — orchestrator + runner infrastructure for `shared_features/`

**Authority:** `TradingTools/miniend/scripts/shared_features/PLAN.md` §4 WP-4 + §11 decision record.
Where this brief and PLAN.md disagree, **PLAN.md wins**.

## Goal (one line)

Give `shared_features/` the same `run_section.py` contract the six sections already have — `STAGES`,
`RENDERERS`, `REPORT_SOURCES`, `check_consistency()`, `--check`, `--reports-only`, `--only`, exit 2 on
drift — plus a module matrix in `README.md` so a reader can find a tool by scanning one file.

## Read first

1. `TradingTools/miniend/scripts/shared_features/PLAN.md` — §4 WP-4, §3 (row contract), §11 (decisions)
2. `TradingTools/miniend/scripts/07-09am_open/run_section.py` — **the shape to copy**, all 435 lines
3. `TradingTools/miniend/scripts/shared_features/features.py` — the measurer (WP-1, done)
4. `TradingTools/miniend/scripts/shared_features/grading.py` — grades (WP-2, done)
5. `TradingTools/miniend/scripts/shared_features/coverage.py` — coverage gate (WP-3, done)

## Deliverables (exact paths)

```
TradingTools/miniend/scripts/shared_features/run_section.py
TradingTools/miniend/scripts/shared_features/README.md
```

## What `run_section.py` must have

1. **STAGES** — `features` (builds rows), `grades` (writes `market_grades/1`), `coverage` (writes
   `section_findings` rows), `nulls` (writes `market_nulls/1`). Third tuple element = the evidence
   file each stage owns.
2. **RENDERERS** — renderer-only, NO evidence JSON. Document why in the docstring: the Markdown IS
   the output, so they must NOT appear in `REPORT_SOURCES` (the freshness gate would fail on a path
   that does not exist). Copy the reasoning from `07-09am_open/run_section.py` lines 74-88.
3. **REPORT_SOURCES** — report → evidence it was generated from, driving the freshness check.
4. **check_consistency()** — evidence exists, evidence parses, evidence can state WHICH sessions it
   measured (`population` key or `n_sessions`/`sessions`/`n`), reports exist, reports newer than
   evidence. **2-second grace window** on mtime, exactly as the section runner does.
5. **Flags** — `--check` (verify only, exit 2 on drift), `--reports-only`, `--only <stage>`, `--section <name>`.
6. **`load()` / `call()` helpers** — copy the `spec_from_file_location` + `sys.argv` sanitising pair
   from the section runner. A stage that reads `sys.argv` must not see the runner's own flags.
7. **Exit codes** — 0 clean, 2 drift. Never swallow a non-zero from a stage.

## What `README.md` must contain — the module matrix

A table so a reader finds a tool WITHOUT grepping 30 files. One row per module:

| module | answers | key functions | inputs | outputs |
|---|---|---|---|---|
| `features.py` | what did this 30m block do | `build_features`, `build_all` | `bars_1min` | rows → `market_features/2` |
| `grading.py` | was that ordinary | `grade_rows`, `grade_dir/act/pos` | rows + population | `dir/act/pos`, `*_ratio` |
| `nulls.py` | does it beat chance | `rotate_by_day_null` | direction sequences | `null_median_pct`, `null_p95_pct` |
| `transitions.py` | what happened between blocks | `transition` | grade pairs | 6-category counts |
| `coverage.py` | are the bars complete | `coverage`, `--check` | window list | rows + exit code |
| `run_section.py` | run/check all of it | `main` | — | exit 0 / 2 |

Plus: the grid (15 windows, 07:00→14:30), the version (`market_features/2`), the atom rule
(`shared/measurements.py` is the only measurement primitive, never restated here), and the
link rule (`nothing here is citable by a section until a claim beats the null`).

## Acceptance (run it, paste real output)

```bash
cd "E:/1TradingApp/TradingTools/miniend/scripts"

# the runner must at least import and expose its contract
"E:/1TradingApp/.venv/Scripts/python.exe" -c "
import sys; sys.path.insert(0,'E:/1TradingApp/TradingTools/miniend/scripts')
from shared_features import run_section as rs
assert hasattr(rs,'STAGES') and hasattr(rs,'RENDERERS') and hasattr(rs,'check_consistency')
assert hasattr(rs,'REPORT_SOURCES')
print('WP-4 contract OK:', sorted(rs.STAGES), '| renderers:', sorted(rs.RENDERERS))"

# --check must exit 0 (or 2 with honest reasons — but state which)
"E:/1TradingApp/.venv/Scripts/python.exe" shared_features/run_section.py --check; echo "check exit=$?"

# README must exist and be non-trivial
test -s shared_features/README.md && echo "README OK $(wc -l < shared_features/README.md) lines"
```

## Hard constraints

1. **Do not write to any DuckDB.** `features`/`grades` stages may be declared, but running
   `build_all()` or writing `market_features/2` is WP-8, not this. If `--check` needs tables that do
   not exist yet, it must report that as a **reason**, not crash.
2. **Do not create evidence JSON files that nothing writes.** A STAGES entry whose output is never
   produced makes `--check` permanently red. Declare only what exists.
3. **Do not delete anything.** No edits to `shared/`, `30min_map_prototype/`, or the six sections.
4. **`shared_features/` only** — these two files, nothing else.
5. Copy the section runner's **structure**, not its content — it has section-specific stages that do
   not apply here.

## Report

REVIEW block: DONE:/PARTIAL:/BLOCKED: + WORK/FILES/VERIFIED/UNCERTAIN/NEXT.
In `UNCERTAIN`, name anything you declared but could not verify by running.