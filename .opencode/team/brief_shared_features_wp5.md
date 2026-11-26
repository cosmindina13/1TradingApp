# Task: WP-5 — the three renderers for `shared_features/`

**Authority:** `TradingTools/miniend/scripts/shared_features/PLAN.md` §4 WP-5 + §11.
Where this brief and PLAN.md disagree, **PLAN.md wins**.

## Goal (one line)

Three renderers that read the DB (or a stage's rows) and emit Markdown — a section view, a market view,
and a baseline view. **Three files, not one**: the market view is uncited-by-design and must not be
merged into the section view.

## Read first

1. `TradingTools/miniend/scripts/shared_features/PLAN.md` — §4 WP-5, §3 row contract, §11 decisions
2. `TradingTools/miniend/scripts/shared_features/README.md` — the module matrix and grid
3. `TradingTools/miniend/scripts/shared_features/run_section.py` — `REPORT_SOURCES` names the outputs
4. `TradingTools/miniend/scripts/07-09am_open/renderers/render_shared_market_features.py` — the
   renderer being absorbed (read-only source; it dies in WP-6)
5. `TradingTools/miniend/scripts/30min_map_prototype/render_grade_scale_report.py` — market view source
6. `TradingTools/miniend/scripts/30min_map_prototype/render_section_baseline_report.py` — baseline source

## Deliverables (exact paths — these are the names `REPORT_SOURCES` already expects)

```
TradingTools/miniend/scripts/shared_features/renderers/render_section_view.py   -> reports/section_view.md
TradingTools/miniend/scripts/shared_features/renderers/render_market_view.py    -> reports/market_view.md
TradingTools/miniend/scripts/shared_features/renderers/render_baseline_view.py  -> reports/baseline_view.md
TradingTools/miniend/scripts/shared_features/renderers/__init__.py
```

## What each renderer emits

**`render_section_view.py` → `reports/section_view.md`** (absorbs the section report)
- ONE table: the section's own windows — net / range / path / efficiency / volume / direction mix / act mix
- ONE regime-comparison sentence (fold old Table B in as a footer line — it is a re-slice of A)
- **Table C (coverage) must NOT appear here.** Coverage is a gate (`coverage.py`), not prose.
- `--section <name>` selects which section's windows to show; default `07-09am_open`.

**`render_market_view.py` → `reports/market_view.md`** (absorbs `grade_scale.md`)
- Grade spread / saturation check, per-block calibration medians, transition table,
  continuation verdict + the rotate-by-day null.
- **Fix the duplicated sentence** the prototype has at `reports/grade_scale.md:134`:
  `No p-value is published for this table. So no p-value is published for this table..`
  Emit it once. Do not edit the prototype file — it is read-only and dies in WP-7.
- Every rate carries numerator AND denominator. A zero denominator is a blank, never `0`.

**`render_baseline_view.py` → `reports/baseline_view.md`** (absorbs `section_baseline.md`)
- Grade distributions with counts out of 17, points bands (§2b), outliers, sub-score shapes.

## Hard constraints

1. **Never recompute a metric.** Renderers read rows/tables. If a number is not in the input, it does
   not appear — do not derive it from bars.
2. **Never hand-edit a generated `.md`.** Edit the renderer and re-run.
3. **Never write to DuckDB.** Read-only connections only (`read_only=True`).
4. **`shared_features/` only.** No edits to `shared/`, `30min_map_prototype/`, or the six sections.
5. The three report filenames are **fixed** — `run_section.py` already lists them. If you think one
   should be renamed, say so in `UNCERTAIN` rather than renaming it.
6. **`POS` saturation check** — if any axis has ≤2 distinct values over the population, print a
   warning line. `POS +3` fired once in 204 block-days; this is the guard.

## Acceptance (run it, paste real output)

```bash
cd "E:/1TradingApp/TradingTools/miniend/scripts"

# the three renderer modules must import and expose main()
"E:/1TradingApp/.venv/Scripts/python.exe" -c "
import sys; sys.path.insert(0,'E:/1TradingApp/TradingTools/miniend/scripts')
import importlib
for m in ('renderers.render_section_view','renderers.render_market_view','renderers.render_baseline_view'):
    mod = importlib.import_module('shared_features.'+m)
    assert hasattr(mod,'main'), m
print('WP-5 renderer contract OK')"

# each must fail GRACEFULLY while WP-8 has not written tables -- no traceback
for r in render_section_view render_market_view render_baseline_view; do
  "E:/1TradingApp/.venv/Scripts/python.exe" shared_features/renderers/$r.py 2>&1 | tail -2
  echo "  $r exit=$?"
done

# no output .md should claim success while inputs are absent
test -s shared_features/reports/section_view.md && echo "section_view.md exists" || echo "section_view.md absent (expected until WP-8)"

# tests still green
"E:/1TradingApp/.venv/Scripts/python.exe" -m pytest shared_features/tests -q
```

**A traceback is a failure.** Missing input must print a named reason and exit non-zero cleanly.

## Report

REVIEW block. In `UNCERTAIN`, name any output you could not exercise end-to-end because WP-8 has
not written the tables yet.