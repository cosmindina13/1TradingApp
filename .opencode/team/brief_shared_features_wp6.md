# Task: WP-6 — migrate 07-09am onto the `shared_features` runner

**Authority:** `TradingTools/miniend/scripts/shared_features/PLAN.md` §4 WP-6 + §11.
Where this brief and PLAN.md disagree, **PLAN.md wins**.

## Goal (one line)

Point `07-09am_open` at the new `shared_features` runner for its market-features report, and delete the
local renderer + report that WP-5 superseded — without breaking the section's own `--check`.

## Read first

1. `TradingTools/miniend/scripts/shared_features/PLAN.md` — §4 WP-6, §11
2. `TradingTools/miniend/scripts/07-09am_open/run_section.py` — the file you will edit
3. `TradingTools/miniend/scripts/shared_features/run_section.py` — the runner you will call
4. `TradingTools/miniend/scripts/07-09am_open/renderers/render_shared_market_features.py` — the renderer being deleted

## Context you must understand before editing

`07-09am_open/run_section.py` has a **`STAGES`** dict and a **`RENDERERS`** dict. Two entries are
in play:

```python
"market_features": ("renderers/render_shared_market_features.py",
                    "the 4 owned 30m windows + regime comparison",
                    ["reports/shared_market_features.md"]),
```
and in `RENDERERS`:
```python
"render_shared_market_features": (
    "renderers/render_shared_market_features.py", []),
```

Both are **renderer-only** — there is no evidence JSON for them, which is why they appear with `[]` as
the third tuple element and are deliberately **absent from `REPORT_SOURCES`**. Preserve that property:
the new shared report has no evidence JSON either, so it must **not** be added to `REPORT_SOURCES`.

## Do

1. **Create a thin local adapter** `07-09am_open/renderers/render_shared_market_features.py` that
   delegates to the shared renderer. **Do not delete this file** — the section runner resolves stage
   paths as `HERE / rel` (`07-09am_open/run_section.py:207`), so it **cannot** reach
   `shared_features/renderers/…`. A one-line path swap would print `[skip] … no main()` and silently
   no-op. The adapter is how a section's `HERE`-anchored runner consumes a shared tool.

   ```python
   """Adapter: the section's market-features report is now rendered by shared_features.

   WP-6 of shared_features/PLAN.md. The shared renderer owns the measurement; this
   file exists only because run_section.py resolves stages as HERE / rel and cannot
   reach ../../shared_features/. Keep it a pure delegation -- no logic here.
   """
   import sys
   from pathlib import Path

   HERE = Path(__file__).resolve().parent
   SCRIPTS = HERE.parent.parent                      # .../miniend/scripts
   for p in (str(SCRIPTS), str(SCRIPTS / "shared_features")):
       if p not in sys.path:
           sys.path.insert(0, p)

   SHARED_OUT = SCRIPTS / "shared_features" / "reports" / "section_view.md"
   LOCAL_OUT = HERE.parent / "reports" / "shared_market_features.md"


   def main() -> int:
       from renderers import render_section_view          # shared_features/renderers/
       argv = ["--section", "07-09am_open", "--out", str(LOCAL_OUT)]
       rc = render_section_view.main(argv)
       print(f"[shared] {SHARED_OUT.name} -> {LOCAL_OUT}")
       return rc if isinstance(rc, int) else 0


   if __name__ == "__main__":
       raise SystemExit(main())
   ```
   **Verify the import path actually resolves** — `render_section_view.py` lives in
   `shared_features/renderers/`, so `sys.path` must include `shared_features/` for
   `from renderers import render_section_view` to work. If it does not, fix the adapter, not
   the shared renderer. Confirm by running it.

2. **Keep the STAGES + RENDERERS entries pointing at the adapter path** — the filenames do not
   change, only what is behind them:
   ```python
   "market_features": ("renderers/render_shared_market_features.py",
                       "the 4 owned 30m windows + regime comparison (via shared_features)",
                       ["reports/shared_market_features.md"]),
   ```
   Leave the `RENDERERS` entry as-is too. Both stay renderer-only with `[]` as the third element and
   both stay **out of `REPORT_SOURCES`** — the shared renderer writes no evidence JSON.

3. Leave every other stage and renderer **untouched**. This is a two-entry edit plus one adapter file,
   not a rewrite. Do not "tidy" the file.

4. If `tests/test_run_section_stage_targets.py` asserts on the stage's target path, confirm it still
   passes — the path is unchanged, so it should.

## Hard constraints

1. **Do not touch the other five sections.** `09-10am`, `10-11am`, `11-12am`, `12-1pm`, `1-230pm` are
   out of scope. If one of them imports the renderer you delete, **STOP** and report it in `UNCERTAIN`
   — do not fix it.
2. **Do not delete `shared/market_features.py`** — that is WP-7/WP-8.
3. **Do not touch `30min_map_prototype/`.**
4. **Do not write to any DuckDB.**
5. Preserve the docstring block at the top of `run_section.py` that explains why shared-tool stages are
   renderer-only. It is load-bearing documentation.

## Acceptance (run it, paste real output)

```bash
cd "E:/1TradingApp/TradingTools/miniend/scripts/07-09am_open"

# 1. the adapter delegates correctly and writes the report
"E:/1TradingApp/.venv/Scripts/python.exe" renderers/render_shared_market_features.py; echo "adapter exit=$?"
test -s reports/shared_market_features.md && echo "OK: report written" || echo "FAIL: no report"

# 2. the section still passes its own check
"E:/1TradingApp/.venv/Scripts/python.exe" run_section.py --check; echo "check exit=$?"

# 3. the adapter is a PURE delegation -- no measurement logic
grep -c "segment_metrics\|bars_1min\|duckdb" renderers/render_shared_market_features.py
# want 0 -- if it is >0 the adapter is re-implementing the measurement

# 4. the section test suite
"E:/1TradingApp/.venv/Scripts/python.exe" -m pytest tests -q

# 5. the other five sections are untouched
cd "E:/1TradingApp/TradingTools/miniend/scripts" && git status --porcelain -- 09-10am_open 10-11am_open 11-12am_open 12-1pm_open 1-230pm_open
# want EMPTY
```

**Success = `check exit=0`, report written, adapter has 0 measurement calls, and no sibling section modified.**
A non-zero check is a failure — do not "fix" it by adding the deleted renderer back to `REPORT_SOURCES`.

## Report

REVIEW block. In `UNCERTAIN`, name the exact report path you wired and whether it matched WP-5's
output, plus anything you found in a sibling section that references the deleted module.