# DEAD PATH DEFECT — found by subagent, verified by coordinator

**Date:** 2026-12-08 · **Severity:** HIGH · **Status:** OPEN, needs decision before S4/S1-G7

## The defect

4 copied files still build their paths MANUALLY instead of using `_paths.py`:

    TradingTools v2/miniend/etl/trades_report/csv_to_index_md.py:84-86
    TradingTools v2/miniend/etl/trades_report/migrate_index_md.py:29-31
    TradingTools v2/miniend/etl/trades_report/parse_grid_csv.py:29-30
    TradingTools v2/miniend/tooling/live/query-ai/session_startup.py:30

They use:

    TRADING_TOOLS_DIR = os.path.dirname(os.path.dirname(os.path.dirname(SCRIPT_DIR)))

which resolves to `E:/1TradingApp/TradingTools v2`. They then append
`miniend/TradingWorkflow/Trading sessons`, producing:

    E:/1TradingApp/TradingTools v2/miniend/TradingWorkflow/Trading sessons   <- DOES NOT EXIST

## Verified

    $ python -c "..."   (SCRIPT_DIR = .../TradingTools v2/miniend/etl/trades_report)
    TRADING_TOOLS_DIR: E:/1TradingApp/TradingTools v2
    CSV_DIR          : E:/1TradingApp/TradingTools v2\miniend\TradingWorkflow\Trading sessons
    EXISTS           : False

The ONLY `Trading sessons` on disk is the v1 one:

    E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons

## Why the existing guards missed it

- `compileall` passes — it is valid syntax.
- `grep` gates pass — no absolute path literal appears.
- `test_foundation.py` passes — it checks that absolute literals live only in `_paths.py`,
  and these files have none. It never asserts that a constructed path RESOLVES.

**This is the same class as the earlier `miniend/miniend` bug.** The guard proves where
literals live; it does not prove a path exists.

## Why it is not yet a live break

Nothing has run against the v2 tree yet, so no run has failed. It becomes a live break the
moment any of these 4 scripts executes, and it is a blocker for S4 fills/corpus migration
(which reads `CSV_DIR`) and S1-G7 (which empties `Trading sessons/`).

## The decision needed

The plan says (S1_FINAL A6) the name `Trading sessons` is to be **absorbed and killed**, and
G10 deletes it. So pointing these 4 scripts at the v1 folder is wrong long-term — the
correct target is wherever S1-G7 migrates the corpus, i.e. the v2 session/day containers.

So there are two legitimate fixes, and the choice belongs to the plan owner:

1. **Interim (unblocks S4 now):** repoint the 4 files at the canonical v1 corpus
   `TradingTools/miniend/TradingWorkflow/Trading sessons` via `_paths.py`, run migration
   against it read-only, and let S1-G7 repoint them again to the v2 containers.
2. **Final (correct once G7 lands):** point them at the v2 session corpus location
   immediately and do not run S4 until G7 has populated it.

Either way the fix must route through `_paths.py` (the one file allowed to hold paths), and
`test_foundation.py` should gain an assertion that **every path exported by `_paths.py`
resolves on disk** — a resolving test, not a literal-placing test.

## Recommendation

Option 1 now (S4 is the running gate and needs a working CSV_DIR), plus the new resolving
test so this class of defect cannot recur silently.
