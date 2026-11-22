# NEXT SESSION — finish the 30-minute measurement merge

**Written:** 2026-11-22 22:15 UTC · **Status:** handoff. Everything below was measured, not assumed.

---

## 0 · Read this first

The merge is **~90% done and green**. One renderer section renders 0 rows because of a bug I
located but could not fix before the session ended. Everything else is verified working.

**Do not re-audit what is already proven.** §1 is the proof; §2 is the one bug; §3 is the leftover
cleanup; §4 is the commit. Work in that order and stop after §4.

---

## 1 · PROVEN WORKING (verified by real commands, 2026-11-22)

### Gates — all green

```
cd E:/1TradingApp/TradingTools/miniend/scripts

pytest tests shared_features/tests -q            → 75 passed
shared_features/run_section.py --check           → exit 0
orchestrator/run_all.py --check                  → All 7 sections passed
tools/migrate_shared_features.py --verify        → exit 0
scripts/verify_section_compiles.py shared_features --clean  → compiled 11 ok, 0 failed
```

### The one measurer

`shared_features/features.py` — **15 windows, `07:00_07:30` → `14:00_14:30`**, `market_features/2`.
`shared/measurements.segment_metrics` stays the only atom; nothing restates its arithmetic.

`build_features(conn, instrument, windows, interval, feature_version, *, start_min, end_min)`
— the `start_min`/`end_min` params let a caller request a sub-grid without a second measurer.

### The six tables (all idempotent — two consecutive runs give identical counts)

| table | rows | note |
|---|---|---|
| `market_features` | 646 | 255 (`/2`) + 255 (`/1`) + 136 (`1h`) |
| `market_features_30m` | 255 | **view pinned to `market_features_30m/1`** |
| `market_grades` | 255 | has `window_start_utc` + `feature_version` |
| `market_nulls` | 1 | `lag=1` row, full 10-column shape |
| `market_transitions` | 93 | per-session × category |
| `market_features_sub` | 765 | 255 blocks × 3 sub-scores |
| `section_findings` | 414 | 255 with `section_id='shared_features'` |

### The renderers (2 of 3 correct)

| file | size | state |
|---|---|---|
| `shared_features/reports/baseline_view.md` | 17,128 B | ✅ correct |
| `shared_features/reports/market_view.md` | 12,021 B | ⚠️ §7 renders 0 rows — **the one bug** |
| `shared_features/reports/section_view.md` | 1,669 B | ✅ renders, but **scheduled for deletion** |

### Deleted already (git-staged, recoverable)

- `shared/market_features.py`
- `tools/build_market_features.py` (was a shim)
- `30min_map_prototype/` (15 tracked files, incl. iteration 1 + its JSONs)

---

## 2 · THE ONE BUG — `market_view.md` §7 renders 0 rows

### What §7 is

Your call: fold the per-section means table into `market_view.md` and delete `section_view`.
§7 "All sections — the same ruler, side by side" is written into
`renderers/render_market_view.py` and renders cleanly — but prints **0 sections**.

### What is proven working (I tested each in isolation)

```
SECTIONS                        → 6 sections ✓
section_windows('07-09am_open') → 4 windows ✓   (all 6 sections return correct lists)
feature_rows                    → 255 ✓
distinct block names in DB      → 15, EXACTLY matching registry format ✓
filter test: 07-09am names ∩ DB names → 4 matched, 68 rows ✓
```

**The data path is sound.** The failure is inside `_render`'s loop body — between the row filter
and `section_summary.append()`. Something raises and is swallowed, or the `if not rows: continue`
fires on a condition I did not reach.

### How to find it (10 minutes)

Add a print inside the loop in `renderers/render_market_view.py`, in the
`for section in SECTIONS:` block of §7:

```python
for section in SECTIONS:
    try:
        s_windows = section_windows(section)
        names = {str(w["name"]) for w in s_windows}
        rows = [r for r in feature_rows
                if _feature_block_name(r, feature_columns) in names]
        print(f"DBG {section}: windows={len(names)} rows={len(rows)}")   # <-- ADD
        if not rows:
            continue
        ...
```

Run it, read the DBG line, fix the condition that makes `rows` empty (or the exception).

### What I already fixed — do not redo

- `_clock` → `_clock_of` inside the ported helper block (renamed during the port)
- `Refuse` → `_Refuse` (6 call sites; this module defines its own `_Refuse`)
- `from collections.abc import Mapping, Sequence` added
- **`SECTIONS` was `()`** — `REGISTRY` was defined at line 1001 but used at line 317, so the
  `except Exception` swallowed the `NameError`. Both constants (`STEP_MINUTES`, `REGISTRY`) moved
  to just after `SCRIPTS` (line ~38). `SECTIONS` now returns 6. **This fix is in the file.**
- The `acts` list comprehension rewritten to use `grade["_block"]` directly instead of
   rebuilding a synthetic dict (which raised `_Refuse` on a missing `window_name`)

### Acceptance

```bash
"E:/1TradingApp/.venv/Scripts/python.exe" shared_features/renderers/render_market_view.py
sed -n '/## 7. All sections/,/## 8/p' shared_features/reports/market_view.md
# MUST show 6 rows, one per section, with real numbers
```

Expect: 07-09am (4 windows/68 rows), 09-10am (2/34), 10-11am (2/34), 11-12am (2/34), 12-1pm (2/34),
1-230pm (3/51).

---

## 3 · LEFTOVER CLEANUP (after §2 passes)

### 3a · Delete `section_view` and its generator

```bash
cd E:/1TradingApp/TradingTools/miniend/scripts

# the renderer and its output
git rm shared_features/renderers/render_section_view.py
git rm shared_features/reports/section_view.md

# unregister from the runner: remove the "render_section_view" entries from
# shared_features/run_section.py  (STAGES + RENDERERS dicts)
```

Then confirm nothing imports it:
```bash
grep -rn "render_section_view" --include="*.py" . | grep -v __pycache__   # want: nothing
```

### 3b · The 07-09am adapter — decide

`07-09am_open/renderers/render_shared_market_features.py` is a 28-line adapter that delegates to
`render_section_view`. Once §3a deletes that renderer, the adapter breaks.

Two options — pick one:
- **Delete it** and remove its `STAGES`/`RENDERERS` entries in `07-09am_open/run_section.py`,
  plus its `reports/shared_market_features.md`. The section then has no 30m report of its own
  and reads `shared_features/reports/market_view.md` §7 instead.
- **Re-point it** at `render_market_view.py --section 07-09am_open` if you want the section to
   keep a local file.

**Recommendation: delete it.** One report, one reader. That is the point of the merge.

### 3c · Full rebuild — the gate that catches what `--check` misses

```bash
"E:/1TradingApp/.venv/Scripts/python.exe" orchestrator/run_all.py            # no flag = rebuild
# want: All 7 sections passed (or 6 if you removed shared_features from SECTIONS)
```

**Why this matters:** `--check` only compares mtimes. A stage whose module path is wrong prints
`[refuse] ... exposes no main()` and a full rebuild FAILS, while `--check` still passes. That is
exactly how the `nulls.py` / `grading.py` stage bug hid.

### 3d · `clean-section`

Say **`clean-section`** — the 8-layer session-close audit from the `session-continuity` skill
(`E:/1TradingApp/.hermes/skills/session-continuity/SKILL.md`). Report as `layer | state | evidence`.

Layers: gates · docs · metadata · script connections · DB-vs-report parity · uncommitted ·
tests · loose ends.

---

## 4 · COMMIT

**Nothing is committed.** `git status --porcelain -- TradingTools/miniend/scripts` showed
**30 M / 23 D / 11 ??** at session end. The whole merge is uncommitted working-tree state.

```bash
cd E:/1TradingApp
git status --porcelain -- TradingTools/miniend/scripts    # review the split first
git add -A TradingTools/miniend/scripts
git commit -m "feat(shared_features): consolidate all 30m measurement into one tool

- one measurer: shared_features/features.py, 15 windows 07:00-14:30, market_features/2
- 6 tables: market_features, market_grades, market_nulls, market_transitions,
  market_features_sub, section_findings
- 2 renderers: market_view (grades + all-sections table), baseline_view (population)
- deleted: shared/market_features.py, tools/build_market_features.py, 30min_map_prototype/
- migration: tools/migrate_shared_features.py (idempotent, --verify)
- gates: shared_features/run_section.py --check exit 0; run_all.py 7/7"
```

Verify: `git show --name-only HEAD` for junk, `git status --short` for a clean tree.

---

## 5 · KNOWN ISSUES — do NOT chase these

### 5a · `09-10am_open` is broken and it is NOT from this work

```
09-10am_open/render_parts/report_parts_v2/common.py:41
  from shared.measurements import ...
  → ModuleNotFoundError: No module named 'shared'
```

**Proof it is pre-existing:**
- `09-10am_open/run_section.py` — untouched by me, `git status` empty
- it has **zero** `sys.path` lines; `07-09am_open/run_section.py:48` has `sys.path.insert(0, str(HERE.parent))`
- `common.py` identical at HEAD

One-line fix (`sys.path.insert(0, str(HERE.parents[1]))` in that runner), but it is a different
section — **out of scope unless the user asks.**

### 5b · Free-tier model routing

- `delegation.model` = `deepseek/deepseek-v4.1-flash-1017` (paid, ~$0.002/call, 659 ms) — **keep it there**
- `orcarouter.default_model` also `1017`
- The 6 OrcaRouter **free** slugs share one daily bucket and are 429 until **00:00 UTC**; `hy4-preview-free`
  sits outside that bucket and is the only free one that answers (but ~3 s/req and needs `max_tokens` ≥ 2048)
- Hermes `delegate_task` has **no per-task model param** — `delegation.model` is the only lever
- Free Orca slugs log/train upstream: no real positions or proprietary logic through them

### 5c · Docs updated but uncommitted

`docs/GLOBAL_FEATURES.md`, `docs/SECTION_FILE_STRUCTURE.md`, `docs/MANIFEST.json` (shim marked
`RETIRED` + `superseded_by`), `docs/INVENTORY.md`, `07-09am_open/README.md`,
`07-09am_open/docs/REPORT_INDEX.md`, `Organising reports/_shared_tool_usadge.md`.

All updated this session. They go in the §4 commit.

---

## 6 · THE FIVE THINGS THAT BIT ME — read before you start

1. **`--check` is not a rebuild.** It compares mtimes. A stage pointing at a library with no
   `main()` prints `[refuse]` and exits 2 only on a *full rebuild*. Always run
   `orchestrator/run_all.py` with no flag before declaring done.

2. **`store.write_row` raises on unknown columns — it never silently drops.** The static
   `TABLES["market_features"]` schema in `core/store.py` must list every column the measurer
   emits, or every write raises. This is why `build_all` could never write `/2`.

3. **DuckDB cannot ALTER a primary key.** `ALTER TABLE ... DROP CONSTRAINT` →
   `NotImplementedException`. Changing a PK means `CREATE TABLE AS SELECT` → `DROP` → `RENAME`
   → `ADD PRIMARY KEY`. `tools/fix_market_features_pk.py` does exactly this (kept, re-runnable,
   no-op when correct).

4. **A module-level constant used before its definition silently becomes `()` inside a
   `try/except`.** That is how `SECTIONS` became empty for a whole render pass. Define constants
   above first use, and never wrap a lookup in a bare `except Exception` that hides a `NameError`.

5. **Python 3.11 forbids a backslash inside an f-string expression part.** `'{:+.2f}\u00d7'`
   inside `f"..."{...}` is a SyntaxError. Hoist the literal to a module constant (`TIMES = "\u00d7"`).

---

## 7 · DEFINITION OF DONE

```
[ ] market_view.md §7 shows 6 section rows with real numbers
[ ] render_section_view.py + section_view.md deleted, no references remain
[ ] 07-09am adapter resolved (deleted, per recommendation)
[ ] orchestrator/run_all.py            → all sections pass
[ ] shared_features/run_section.py --check → exit 0
[ ] pytest tests shared_features/tests → all pass
[ ] clean-section run and reported as layer | state | evidence
[ ] committed as one changeset; git status clean
```

---

## 8 · FILE MAP

```
E:/1TradingApp/TradingTools/miniend/scripts/
  shared_features/
    PLAN.md                   ← the original 10-WP plan + §11 decision record (READ IT)
    README.md                 ← module matrix
    features.py               ← the ONE 30m measurer
    grading.py                ← DIR/ACT/POS (library, no main())
    nulls.py                  ← rotate_by_day_null (library, no main())
    transitions.py            ← 6 categories (library, no main())
    coverage.py               ← gate with --check
    migrate.py                ← stage dispatcher for the table writers
    run_section.py            ← orchestrator, --check, STAGES/RENDERERS
    renderers/
      render_market_view.py   ← §7 all-sections table IS HERE (the bug)
      render_baseline_view.py ← population reference
      render_section_view.py  ← DELETE (WP §3a)
    reports/
      market_view.md          ← 12,021 B, §7 needs fixing
      baseline_view.md        ← 17,128 B, correct
      section_view.md         ← DELETE (§3a)
  tools/migrate_shared_features.py  ← all table writers + _backup_db + --verify
  tools/fix_market_features_pk.py   ← one-off PK rebuild (no-op when correct)
  core/store.py                     ← PK + /2 columns + section_findings grain
  verify_section_compiles.py        ← stop-clean's compile half
```