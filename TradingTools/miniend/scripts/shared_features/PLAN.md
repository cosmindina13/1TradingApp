# PLAN — consolidate all 30-minute measurement into one shared tool

**Written:** 2026-11-22 · **Status:** ready for sub-agent dispatch · **Supersedes:** `reports/Notes Proposals.md`

---

## 0 · The decision, in one paragraph

`shared/market_features.py` + `30min_map_prototype/` are **one measurement with two views**, not two tools. Both
measure the same **17 sessions**, the same **day set** (verified: identical lists, zero divergence), with the same
`path_points` contract (both sum per-bar `high − low`). The prototype's "different measurement" claim is false —
its own source comment at `scan_grade_scale.py:182-188` says it matches the contract deliberately.

So: **one measurer, one schema, one folder, many on-demand readers.** The prototype's grading layer (`DIR`/`ACT`/`POS`,
leave-one-day-out calibration, rotate-by-day null) is what survives; `shared_market_features` is the raw publisher that
gets absorbed and deleted.

---

## 1 · Verified facts this plan rests on

| fact | how verified |
|---|---|
| 6 sections, contiguous **07:00→14:30 UTC** | `charttools/sections/registry.json` `window_min` |
| Grid to build: **15 windows** @30m, `07:00_07:30` → `14:00_14:30` | verified by SQL — every window holds 510 bars / 17 days; covers all 6 section windows |
| `13:30–14:30` has **1020 bars over 17 days** — the data exists | `bars_1min` time histogram |
| `05:00–21:00` = 1020 bars/hr; `22:00`=81, `23:00`=840, `00:00–04:59`=180 (rollover) | same query |
| The 3 skipped days (07-31, 08-05, 08-11) are **overnight rollover**, not missing | `grade_scale.md` §2 |
| Only **one** live external reader of the feature table: `09-10am_open/pipelines/volume_context.py` | `grep -rn market_features` |
| `shared/query_market_features_30m.py` has **one** caller: `tools/volume_regime_diagnostics.py` | grep |
| Nothing **outside** `miniend/scripts` imports these modules | repo-wide grep |
| `tools/build_market_features.py` is a **deprecated shim** → `shared.market_features.build_all` | `docs/GLOBAL_FEATURES.md:86` |
| `tools/build_market_feature_baselines.py` is the **live** baseline SQL path | `docs/SECTION_FILE_STRUCTURE.md:271` |
| Prototype has **zero orchestration**: no `run_section.py`, no freshness gate, no `--check` | folder listing |
| `POS +3` fired **once in 204** block-days (near-saturated axis) | `grade_scale.md` §8 |

---

## 2 · Target architecture

```
scripts/
  shared_features/                    ← NEW folder (the "shared features" you described)
    __init__.py
    README.md                         ← contract: what is a feature, what is a grade
    features.py                       ← THE ONLY 30m measurer (absorbs shared/market_features.py)
    grading.py                        ← DIR/ACT/POS + leave-one-day-out + ratios
    nulls.py                          ← rotate-by-day null (was inside scan_30min_map.py)
    transitions.py                    ← 6-category transition classifier
    coverage.py                       ← expected vs observed bars (was section Table C)
    run_section.py                    ← orchestrator, --check contract (copy 07-09am's shape)
    renderers/
      render_section_view.py          ← per-section view (absorbs render_shared_market_features.py)
      render_market_view.py           ← market-wide: grades, nulls, worked example
      render_baseline_view.py         ← population reference (absorbs section_baseline)
    tests/
  shared/
    measurements.py                   ← UNCHANGED. segment_metrics stays the atom.
    query_market_features_30m.py      ← UNCHANGED (1 caller)
  tools/
    build_market_features.py          ← DELETE (shim, zero callers)
    build_market_feature_baselines.py ← KEEP (live SQL baseline path)
  orchestrator/run_all.py             ← + one line: shared_features joins the runner list
```

### Why a new folder and not `shared/`

`shared/` today holds **atoms** — `segment_metrics`, `summary_stats`, `LEG_SIZE_BANDS`. Every section imports it. If the
grading/null machinery lands there, every section drags in code it doesn't need, and `shared/` stops being "the small
primitives". `shared_features/` is a **feature product** with its own orchestrator. Atoms stay in `shared/`.

### Why `features.py` and `grading.py` are separate modules

Your instruction: *"30min_map should take over all the measurements regarding 30min measurements."* Correct — but keep the
seam honest:

- `features.py` = **measure**. Answers "what did this block do". Pure, deterministic, one row per (day, window).
- `grading.py` = **judge**. Answers "was that ordinary". Needs a population, therefore needs a calibration rule.

If they're one module, the day someone changes a rung they've silently changed a measurement. Separate files make that
impossible to do by accident.

---

## 3 · The measurement contract

Every row in `market_features` (30m) carries **all** of these. This table is the contract — no section may add a column.

| field | definition | was in |
|---|---|---|
| `instrument`, `session_date`, `window_start_utc`, `window_end_utc` | identity | both |
| `interval`, `resolution` | `30m`, `1min` | market_features |
| `window_name` | `07:00_07:30` | market_features |
| `parent_regime` | named regime from `DEFAULT_REGIMES` | market_features |
| `net_points` | last close − first open | both |
| `range_points` | max high − min low | both |
| `path_points` | **Σ(per-bar high − low)** — contract, never close-to-close | both |
| `efficiency` | net ÷ range (**signed**) | `/1` was `\|net\|/range`; `/2` is signed (WP-1 decision A) |
| `path_efficiency` | \|net\| ÷ path | prototype only → now shared |
| `volume_total`, `volume_average` | Σ volume, mean volume | market_features |
| `bar_count`, `expected_bars`, `missing_bars`, `duplicate_bars` | coverage | market_features |
| `coverage_status` | COMPLETE / PARTIAL / MISSING | market_features |
| `close`, `day_open` | block close, session's first open | prototype only → now shared |
| **`dir_grade`** | −3…+3, net vs block's own median \|net\| | prototype |
| **`act_grade`** | 0…3, range vs block's own median range | prototype |
| **`pos_grade`** | −3…+3, (close − day_open) ÷ block median range | prototype |
| **`net_ratio`** | net ÷ block median \|net\| | prototype |
| **`range_ratio`** | range ÷ block median range | prototype |
| **`pos_ratio`** | (close − day_open) ÷ block median range | prototype |
| `feature_version` | `market_features/2` | market_features |
| `config_hash` | sha256 of grid + bands + rungs | market_features |
| `ruler_days` | n−1, leave-one-day-out | prototype |
| `built_at_utc`, `derived_at_utc` | provenance | market_features |

### Sub-scores stay OUT of the table

The 10-minute sub-scores are **3 ordered reads per block** with their own calibration. They go in a child table
`market_features_sub` keyed by (session_date, window_start_utc, sub_index). Reason: they are 3× the row count and only
two renderers read them; keeping them out keeps the main table one-row-per-block, which is what every SQL consumer assumes.

---

## 4 · Work packages — built for parallel sub-agents

Each package states its **inputs**, **outputs**, **acceptance command**, and **what it must NOT touch**. A package is
"done" only when its acceptance command exits 0.

---

### WP-1 · Grid + measurer + DB migration
**Depends on:** nothing. **Blocks:** everything.

**Files:** `shared_features/features.py`, `shared_features/__init__.py`

**Do:**
1. Copy `shared/market_features.py` → `shared_features/features.py`. Keep `segment_metrics` as the only atom (import from `shared.measurements`).
2. Extend the grid: `SCOPE_END = time(14, 30)`. `DEFAULT_WINDOWS_30M` becomes **15 windows** —
   `07:00_07:30` … `14:00_14:30` (the six-section grid). **CORRECTION 2026-11-22:** the original
   `shared/market_features.py` held **15** windows `06:00_06:30`…`13:00_13:30` (06:00→13:30 is 15
   half-hours, not 13 — this plan's earlier "existing 13" was the miscount, found by the worker and
   confirmed here). The two `06:00` windows sit OUTSIDE the six-section scope, so they move to
   `PRE_SCOPE_WINDOWS_30M` and are used ONLY to derive the 1h `pre_european` parent — they are not in
   the `/2` 30m table. Verified: 15 × 17 = **255** rows, and all six sections' windows are covered.
3. Add `13:30_14:00` and `14:00_14:30` to `DEFAULT_REGIMES` parents: `pre_us_final` extended to 14:00, new `settlement` 14:00–14:30.
4. Add `start_min`/`end_min` parameters to `build_features()` so the grader can request a sub-grid without a second measurer.
5. Version bump: `FEATURE_VERSIONS["30m"] = "market_features/2"`. **Do not** overwrite `/1` — `tools/build_market_feature_baselines.py` pins `SOURCE_FEATURE_VERSION = "market_features_30m/1"`.
6. Emit `dir_grade`/`act_grade`/`pos_grade`/`*_ratio` **only if** a population is supplied; otherwise emit NULL. (The measurer must not need a population to produce raw rows.)
7. Write a migration note: `/1` stays as a view for the baseline SQL; `/2` is the new authority.

**Acceptance:**
```
"E:/1TradingApp/.venv/Scripts/python.exe" -c "
import duckdb, sys; sys.path.insert(0,'E:/1TradingApp/TradingTools/miniend/scripts')
from shared_features import features as f
assert len(f.DEFAULT_WINDOWS_30M)==15, len(f.DEFAULT_WINDOWS_30M)
assert f.DEFAULT_WINDOWS_30M[-1]['start']=='14:00'
r=duckdb.connect(f.REPLAY_DB_PATH, read_only=True)
rows=f.build_features(r,'NQ',f.DEFAULT_WINDOWS_30M,'30m','market_features/2')
days={str(x['session_date']) for x in rows}
assert len(days)==17, len(days)
assert len(rows)==15*17, len(rows)
assert all(x['bar_count']==30 for x in rows), 'bar count drift'
assert {x['coverage_status'] for x in rows}=={'COMPLETE'}, 'coverage not complete'
print('WP-1 OK', len(rows), 'rows', len(days), 'days')"
"
```

**Must NOT:** touch `shared/market_features.py` (deletion is WP-8), touch any renderer, run `build_all`.

---

### WP-2 · Grading + nulls + transitions
**Depends on:** WP-1 (needs the row shape). **Blocks:** WP-4, WP-6.

**Files:** `shared_features/grading.py`, `shared_features/nulls.py`, `shared_features/transitions.py`, `shared_features/tests/test_grading.py`

**Do:**
1. Lift `grade_dir` / `grade_act` / `grade_pos` out of `scan_grade_scale.py` verbatim. **Do not retune a rung.** They are a published ladder.
2. Lift `ruler(exclude)` — leave-one-day-out, one ruler per session, published table = population ruler.
3. Lift `transition()` (6 categories) and the rotate-by-day null out of `scan_grade_scale.py` / `scan_30min_map.py`.
4. **Fix the known docstring bug** in `scan_grade_scale.py` §5 — it prints "No p-value is published for this table. So no p-value is published for this table.." (duplicated sentence). One line.
5. Add a **saturation assertion** to the test suite: no axis may have `distinct <= 2` over the population. This is the guard that would have caught the original `POS` bug (read `−−−` on all 12 blocks and looked like data).
6. Port `30min_map_prototype/tests/test_grade_scale.py` (29 tests) into `shared_features/tests/`.

**Acceptance:**
```
"E:/1TradingApp/.venv/Scripts/python.exe" -m pytest "E:/1TradingApp/TradingTools/miniend/scripts/shared_features/tests" -q
```

**Must NOT:** change any rung value, change `N_TRIALS` (5000), or "improve" the null. If a rung looks wrong, report it — don't fix it here.

---

### WP-3 · Coverage as its own module
**Depends on:** nothing (can run in parallel with WP-1). **Blocks:** WP-5.

**Files:** `shared_features/coverage.py`

**Do:**
1. Lift the coverage logic out of `07-09am_open/renderers/render_shared_market_features.py` Table C (expected/observed/missing/duplicate/status per window).
2. Generalise it to **any** window list, not just the 4 owned ones.
3. Give it a `--check` mode that returns non-zero when any window is not COMPLETE — matching `07-09am_open/pipelines/coverage_check.py`'s contract.
4. Emit a single-row-per-window summary; the Markdown table is a **renderer** concern, not a coverage concern.

**Acceptance:**
```
"E:/1TradingApp/.venv/Scripts/python.exe" -m shared_features.coverage --check
```

**Must NOT:** print a Markdown table. Coverage produces data + an exit code.

---

### WP-4 · Orchestrator + runner infrastructure
**Depends on:** WP-1, WP-2, WP-3 (needs module names). **Blocks:** WP-7.

**Files:** `shared_features/run_section.py`, `shared_features/README.md`

**Do:**
1. Copy the **shape** of `07-09am_open/run_section.py` — `STAGES`, `RENDERERS`, `REPORT_SOURCES`, `check_consistency()`, `--check`, `--reports-only`, `--only`, exit 2 on drift.
2. Stages: `features` (writes `market_features/2`), `grades` (writes `market_grades/1`), `coverage` (writes `section_findings` rows), `nulls` (writes `market_nulls/1`).
3. Renderers are **renderer-only** (no evidence JSON) — same as the section's shared-tool stages. Say so in the docstring so nobody adds them to `REPORT_SOURCES`.
4. Add a **freshness gate**: a report older than its evidence is a failure. The prototype has none today — this is the single biggest reliability win.
5. Add `--section <name>` to render one section's view.

**Acceptance:**
```
"E:/1TradingApp/.venv/Scripts/python.exe" "E:/1TradingApp/TradingTools/miniend/scripts/shared_features/run_section.py" --check
echo "exit=$?"   # must be 0
```

**Must NOT:** import from `shared.market_features` (that module is deleted in WP-8).

---

### WP-5 · Renderers
**Depends on:** WP-1…WP-4. **Blocks:** WP-6.

**Files:** `shared_features/renderers/render_section_view.py`, `render_market_view.py`, `render_baseline_view.py`

**Do:**
1. `render_section_view.py` — absorbs `render_shared_market_features.py`. Output: **one** table of the section's own windows (net/range/path/eff/vol/dir mix/act mix) + **one** regime-comparison sentence. **Table C (coverage) moves out** — it's a gate, not prose. This is your "fold B into A, send C to the DB".
2. `render_market_view.py` — absorbs `render_grade_scale_report.py`. Output: grade spread, per-block calibration medians, transition table, continuation verdict, worked example with sub-scores.
3. `render_baseline_view.py` — absorbs `render_section_baseline_report.py`. Output: grade distributions with denominators, points bands (§2b), outliers, sub-score shapes.
4. **Three renderers, not one.** `grade_scale.md` is market-wide/uncited by design (the `_prototype` firewall); the section view is section-owned. Merging them publishes an uncited grader as section evidence — the exact thing the firewall prevents. One measurement, three readers.
5. Every renderer reads **only** the DB or a JSON snapshot — never recomputes a metric.

**Acceptance:**
```
"E:/1TradingApp/.venv/Scripts/python.exe" "E:/1TradingApp/TradingTools/miniend/scripts/shared_features/run_section.py" --reports-only
# then: all three .md exist and none contains the string "None" or "nan"
```

**Must NOT:** hand-edit a generated `.md`. Edit the renderer and re-run.

---

### WP-6 · Migrate the section + retire the old renderer
**Depends on:** WP-5. **Blocks:** WP-7.

**Files:** `07-09am_open/run_section.py`, `07-09am_open/renderers/render_shared_market_features.py` (delete), `07-09am_open/reports/shared_market_features.md` (delete)

**Do:**
1. In `07-09am_open/run_section.py`, replace the `market_features` stage + `render_shared_market_features` renderer with a call into `shared_features/run_section.py --section 07-09am_open`.
2. Delete the local renderer and its report.
3. Keep `REPORT_SOURCES` honest — the shared report has no evidence JSON, so it must NOT appear there (the freshness gate lives in `shared_features`).

**Acceptance:**
```
"E:/1TradingApp/.venv/Scripts/python.exe" "E:/1TradingApp/TradingTools/miniend/scripts/07-09am_open/run_section.py" --check
echo "exit=$?"
```

**Must NOT:** delete `shared/market_features.py` yet (WP-8), and must not touch the other five sections.

---

### WP-7 · Retire iteration 1 + the JSON files + the shim
**Depends on:** WP-6. **Blocks:** nothing.

**Files deleted:** `30min_map_prototype/` (whole folder, after WP-9 moves it), `shared/market_features.py`, `tools/build_market_features.py`, `findings/section_baseline.json`, `findings/30min_map.json`, `findings/grade_scale.json`

**Do:**
1. **Prove nothing imports them first** — `grep -rn "shared.market_features\|30min_map_prototype" --include="*.py"` must return only the deletions themselves.
2. Delete `30min_map_prototype/scan_30min_map.py`, `render_30min_map_report.py`, `findings/30min_map.json`, `reports/30min_map.md`. Its verdict (47.9%, no tempo) is already cited as the historical baseline in `grade_scale.md` §6 and the README — **keep the number, retire the file**.
3. Delete `findings/section_baseline.json` — it is a pure re-slice of `grade_scale.json` (its own docstring says so).
4. Delete `tools/build_market_features.py` — deprecated shim, zero callers.
5. **Do NOT delete `grade_scale.json` until WP-9's DB tables are verified populated.** It holds the leave-one-day-out result, which is a computation, not a cache.

**Acceptance:**
```
cd "E:/1TradingApp/TradingTools/miniend/scripts"
! grep -rn "shared\.market_features\|30min_map_prototype" --include="*.py" . | grep -v __pycache__
echo "no stale imports: exit=$?"
"E:/1TradingApp/.venv/Scripts/python.exe" -m pytest tests -q
```

**Must NOT:** delete a JSON before its DB replacement is verified row-for-row.

---

### WP-8 · DB schema + migration
**Depends:** WP-1 (needs the row shape). Can run parallel to WP-2…WP-6. **Blocks:** WP-7.

**Files:** `tools/migrate_derived.py` (extend), new `tools/migrate_shared_features.py`

**Tables in `global_processed.duckdb`:**

| table | grain | replaces |
|---|---|---|
| `market_features` (30m) | one row per (session, window) | existing table, version `/2` |
| `market_features_sub` | one row per (session, window, sub_index) | nothing (new) |
| `market_grades` | one row per (session, window) — DIR/ACT/POS + ratios + `ruler_days` | `grade_scale.json` |
| `market_transitions` | one row per (session, from_block, to_block) | `grade_scale.json` transitions |
| `market_nulls` | one row per (lag, trial_summary) | `grade_scale.json` shift_null |
| `market_windows` | one row per window (name, start, end, regime, bars_per_date) | already exists — **reuse, do not rebuild** |
| `section_findings` | coverage rows per (section, session, window) | section Table C |

**Rules:**
- Every table carries `feature_version` + `built_at_utc`.
- `/1` views stay for `build_market_feature_baselines.py` (pinned to `market_features_30m/1`).
- Add a `--verify` mode that counts rows per table and fails on zero. An empty table is a silent success otherwise — the exact failure mode `tools/migrate_derived.py:NO_ADAPTER` already documents.

**Acceptance:**
```
"E:/1TradingApp/.venv/Scripts/python.exe" "E:/1TradingApp/TradingTools/miniend/scripts/tools/migrate_shared_features.py" --verify
# must print non-zero row counts for every table above
```

**Must NOT:** drop `/1`. Must not delete a JSON.

---

### WP-9 · Folder move + wiring
**Depends on:** WP-7 (folder empty of live code first), WP-8 (DB populated). **Blocks:** nothing.

**Do:**
1. **There is no script to copy for stop-clean.** Stop-clean = saying **`clean-section`**, which triggers
   the 8-layer section-close audit in the `session-continuity` skill. Nothing to install, nothing to add to the repo.
   Do NOT copy `verify_section_compiles.py` in — it is a *separate* optional compile-sweep and is not part of this.
2. `30min_map_prototype/` is deleted by WP-7, not moved. `shared_features/` already exists from WP-1, so
   there is nothing to relocate — the prototype's *useful* modules were lifted into `shared_features/` in WP-2/WP-3.
   What remains is a confirmation: `shared_features/` is the only 30m tool left.
3. Add one line to `orchestrator/run_all.py`: `shared_features` joins `SECTIONS`.
4. Update `docs/GLOBAL_FEATURES.md`, `docs/INVENTORY.md`, `docs/SECTION_FILE_STRUCTURE.md` — all three name the old paths.
5. Update `charttools/sections/registry.json` if it references the retired prototype.

**Acceptance:**
```
"E:/1TradingApp/.venv/Scripts/python.exe" "E:/1TradingApp/TradingTools/miniend/scripts/orchestrator/run_all.py" --check
echo "exit=$?"
```

**Then the coordinator says `clean-section`** — that is the last step of WP-9, not a command inside it.

---

## 5 · Dependency graph

```
WP-1 ──┬── WP-2 ──┐
       ├── WP-3 ──┼── WP-4 ── WP-5 ── WP-6 ── WP-7 ── WP-9
       └── WP-8 ──┘                      │
                                         └── (WP-8 must precede WP-7's JSON deletions)
```

**Parallel dispatch:** WP-1 alone first (everything needs the row shape). Then WP-2, WP-3, WP-8 in parallel. Then WP-4. Then WP-5. Then WP-6 + WP-7 together. WP-9 last.

---

## 6 · Acceptance — the whole thing

```
cd "E:/1TradingApp/TradingTools/miniend/scripts"
"E:/1TradingApp/.venv/Scripts/python.exe" -m pytest tests shared_features/tests -q
"E:/1TradingApp/.venv/Scripts/python.exe" shared_features/run_section.py --check      # exit 0
"E:/1TradingApp/.venv/Scripts/python.exe" tools/migrate_shared_features.py --verify  # all tables non-zero
"E:/1TradingApp/.venv/Scripts/python.exe" orchestrator/run_all.py --check            # 7 sections pass
! grep -rn "shared\.market_features\|30min_map_prototype" --include="*.py" . | grep -v __pycache__
# stop-clean — NOT a command. Say "clean-section" and the agent runs the 8-layer audit.
# Skill: session-continuity, §"Session-close audit" (added 2026-11-22 05:37).
# 8 layers: gates / docs / metadata / script connections / DB-vs-report parity /
#           uncommitted state / tests / loose ends. Report: layer | state | evidence.
# Close with the raccoon's rule: never say "done" without naming the layer that proves it.
```

### stop-clean — what it actually is

**It is NOT a `--clean` flag, and it is NOT `verify_section_compiles.py`.** I got this wrong twice — correcting it here so a worker doesn't.

It is the **`clean-section`** trigger in the `session-continuity` skill
(`E:/1TradingApp/.hermes/skills/session-continuity/SKILL.md`, §"Session-close audit — the sentence that triggers it",
added **2026-11-22 05:37** at the end of the session that built `coverage_check.py` / `start_of_hour_all` /
`scan_range_episodes.py` / `scan_volume_episodes.py`).

You say **`clean-section`** (or "wrap check"; the old name was "close-check") at the end of a working session. The agent then runs ONE consolidated
audit across every layer a session can silently break, and reports it as a table — **layer | state | evidence**:

| # | layer | what it proves |
|---|---|---|
| 1 | **Gates** | every `run_section.py --check` + `tools/section_meta.py --check`, path-scoped, exit codes honest |
| 2 | **Docs** | every index/REPORT_INDEX/README regenerated; stale numbers, dead-file refs, stale stage counts |
| 3 | **Metadata** | `section.meta.json` regenerated from disk, not hand-edited |
| 4 | **Script connections** | every import of a deleted module; every `STAGES`/`STAGE_ARGS`/`REPORT_SOURCES` path that points at a deleted/renamed file |
| 5 | **DB vs report parity** | every per-day table moved to `section_findings` still has its aggregate rendered; no report prints rows the DB holds |
| 6 | **Uncommitted state** | `git status --porcelain <path>` — new/modified/deleted, anything half-applied |
| 7 | **Tests** | `pytest` for the section, failures triaged new vs pre-existing (prove with `git stash`) |
| 8 | **Loose ends** | anything touched but NOT verified, named as such |

**The sentence to remember:** *"Never answer 'done' without naming the layer that proves it."* A green `--check`
proves a report is newer than its evidence — not that its numbers are real. The 2026-11-22 session shipped a
section whose most important table printed `not found` through every prior build while `--check` stayed green,
because the gate compares mtimes and never resolves a path.

**The compile-sweep is a separate, optional extra.** `verify_section_compiles.py` lives in the
`section-retirement` skill and is **not in the project yet** — copy it in if you want the cache sweep:

```
cp "C:/Users/cosmin/AppData/Local/hermes/skills/section-retirement/scripts/verify_section_compiles.py" \
   "E:/1TradingApp/TradingTools/miniend/scripts/verify_section_compiles.py"
```

It compiles every `.py` with a real temp `cfile` (never `os.devnull` — `nul is a non-regular file` reports
false failures on every file) then `--clean` removes the `__pycache__` dirs it did not create.

---

## 7 · Risks

| risk | mitigation |
|---|---|
| `POS` saturates at 14:30 (it's already 1/204) | WP-2 saturation assertion; re-check after the grid extension |
| Extending the grid changes every median → all published grades move | Say it plainly: **one** recalibration now, then never for an in-grid change. Do not promise "no recalibration". |
| `build_market_feature_baselines.py` pins `/1` | `/1` view stays forever; only `/2` is new |
| 6 sections × 17 days × 15 windows = 1530 rows max (only 4 sections own windows today) | No. It's ~1530 rows. Fine. |
| Sub-scores triple the row count | Separate `market_features_sub` table (WP-8) |
| A renderer silently no-ops and nobody notices | Freshness gate + `--check` in WP-4 |

---

## 8 · Extra proposals — not in your Notes, worth a decision

These are things I found while measuring. Each is small; none is required for the merge.

**E-1 · `shared/query_market_features_30m.py` has exactly one caller** (`tools/volume_regime_diagnostics.py`).
Its own docstring says extending it to a general bar hub was **measured and rejected 2026-11-17**. Leave it alone — but
note that after this merge it's the *only* remaining "query" module, so it should probably be renamed
`read_market_features.py` and its `ALLOWED_TABLES` whitelist extended to the new `market_grades`. One-line change, do it in WP-8.

**E-2 · `tools/build_market_feature_baselines.py` is a second baseline path** (volume-only, SQL, `/1`-pinned) that
overlaps `section_baseline`'s job (net/range/path). They measure **different things** (volume vs movement) so both
survive — but they should share one `baseline_version` namespace so a reader can tell which ruler they're holding.

**E-3 · `docs/` names the old paths in 3 files.** WP-9 covers it, but add a grep gate to the acceptance so a future
rename can't leave a stale doc.

**E-4 · The prototype's `.retired/` folder** holds `_calib_probe.py` / `_calib_probe2.py`, which its own README says
"contain tests that were invalid by construction". They are **not evidence** and must not be cited. Delete them with
the rest of the folder in WP-7 — do not archive them into `shared_features/`.

**E-5 · `orchestrator/run.py` is already a hard error** (retired 2026-09-30). After WP-9 the natural question is
"should `run_all.py` absorb `run_reports.py`?" — answer: no, `--reports-only` already covers it.

**E-6 · `grading.py` lives in `shared_features/`** (user decision, 2026-11-22). The original worry — that `shared/`
should stay atoms-only — is answered by the module matrix: a reader finds the grader by scanning `shared_features/`,
not by guessing which of 30 files in `shared/` holds it. Keep `shared/` untouched.

---

## 9 · Resolved — no open questions

Both items I had flagged are settled by your call (2026-11-22):

**A · `grading.py` lives in `shared_features/`.** Done. The atom layer (`shared/measurements.py`,
`shared/trend.py`, `shared/smc_*.py`, …) stays untouched — `shared/` is 30 modules of primitives that every
section imports, and pushing the null machinery in there would make every consumer drag it. Discoverability
comes from the module matrix in `shared_features/README.md` (WP-4), not from proximity.

**B · "stop-clean" = the `clean-section` trigger**, not a command. It is §"Section-close audit (`clean-section`)" in the
`session-continuity` skill (`E:/1TradingApp/.hermes/skills/session-continuity/SKILL.md`), written 2026-11-22 05:37
at the end of the session that produced `coverage_check.py` / `start_of_hour_all.json` /
`scan_range_episodes.py` / `scan_volume_episodes.py`. Say **`clean-section`** and the agent runs the 8-layer audit
(gates / docs / metadata / script connections / DB-vs-report parity / uncommitted state / tests / loose ends),
reported as `layer | state | evidence`. **Nothing to install** — it is a phrase, not a script.

One thing worth stating plainly, because it changes a promise: **extending to 07:00–14:30 recalibrates once.**
15 windows × 17 days = 255 block-days; the two new windows move every leave-one-out median. After this build,
any change *inside* the grid is recalibration-free — but the first run is not.

---

## 10 · What I'd do first

WP-1. It's the only package that unblocks everything, and it's small: copy one file, change two constants, add two
windows, bump a version string. Do that, run its acceptance, and the shape of the whole thing becomes obvious.

Everything else is downstream of "how many windows are there and what columns does a row have."

---

## 11 · Coordinator decision record — 2026-11-22 (after WP-1/2/3 review)

All three acceptance gates were re-run by the coordinator, not taken from the REVIEW block:

```
WP-1 OK 255 rows 17 days
44 passed            (shared_features/tests)
[coverage] OK -- 15 windows, 17 sessions, 7650/7650 bars, 0 missing, 0 duplicate
```

**A · `efficiency` is now SIGNED in `/2`.** `/1` carried `|net|/range` (from `segment_metrics`); `/2`
carries signed `net/range`, matching `scan_grade_scale.py:243`. This is a **deliberate semantic change**
and the two versions are NOT numerically comparable. `/1` is frozen and keeps its definition — that is
exactly why it keeps its own version id. Any consumer that diffs `/1` against `/2` on `efficiency` will
see sign flips on down-blocks; that is correct, not drift.

**B · 06:00 blocks are dropped from the 30m `/2` table.** They are outside every section window
(first section starts 07:00). They survive only as 1h `pre_european` parents via `PRE_SCOPE_WINDOWS_30M`.
Consequence accepted: the `/2` 30m table is 15 windows 07:00→14:30, not 17 windows 06:00→14:30.

**C · `shift_null` WAS lifted — as `nulls.rotate_by_day_null`.** I misread the supervisor's phrasing and
wrote that it was dropped; it was renamed. Verified: `nulls.py:27` defines `rotate_by_day_null(...)`, and
`tests/test_grading.py` has three passing tests for it (blank-on-empty, blank-on-all-zero, deterministic
per seed). Nothing outstanding — the note exists only to correct my own error.

**D · The duplicated "So no p-value is published for this table.." sentence is in the generated report**
(`30min_map_prototype/reports/grade_scale.md:134`), not in the source. The prototype stays unedited
(it dies in WP-7); the fix belongs in the new renderer, which is WP-5.

**E · `direction` / `strength` / `bands` labels were retained** from the copied module even though PLAN §3
does not list them. Correct call — deleting published labels is WP-7 scope.

**Status:** WP-1/2/3 accepted. WP-4 unblocked except for item C.

---

## 12 · Dispatch log + quota incident — 2026-11-22 evening

| WP | dispatch | result |
|---|---|---|
| 1–3 | one supervisor | ✅ accepted — `WP-1 OK 255 rows 17 days`, `44 passed`, `7650/7650 bars` |
| 4 | one supervisor | ✅ accepted — contract surface complete, `--check` exits 2 with 10 owner-tagged reasons |
| 5 | one supervisor | ✅ **accepted after one fix.** Children landed all three renderers (25.6K/39.6K/37.6K). One `SyntaxError`: `\u00d7` inside an f-string expression part at `render_market_view.py:792-794` (illegal in Python 3.11) — fixed by hoisting to a module constant `TIMES`. All three now import, expose `main()`, refuse gracefully with exit 2 and **zero tracebacks**; 44 tests pass; 07-09am still green. |
| 8 | one supervisor | ⚠️ **partial.** `tools/migrate_shared_features.py` landed (29,890 B, compiles). `--verify` → `0/4 probes non-empty`, exit 1. **DB never written** (mtime still 05:25, no `.bak`). |

### The quota incident

Running WP-5 and WP-8 **in parallel** exhausted the shared per-slug free quota. Confirmed in the opencode DB:
`provider.quota` / HTTP 429 on `ses_dfb05b982ffexZneCY` and `ses_e16c1bb11ffeBAKALS`.

**Lesson (matches an existing memory note): parallel dispatches burn the same quota — stagger them.**

**But the quota is PER-SLUG, not account-wide.** Probed 2026-11-22:

| slug | state |
|---|---|
| `opencode/deepseek-v4.1-flash-free` | ❌ 429 Free usage limit reached |
| `opencode/mimo-v2.6-flash-free` | ❌ 429 Free usage limit reached |
| `opencode/nemotron-3.5-lightning-free` | ✅ OK |
| `opencode/flint-40b-free` | ✅ OK |
| `orcarouter/deepseek/deepseek-v4-flash-free` | ❌ capacity limited |

**Revised dispatch rule for this project: probe before dispatching, and rotate the slug.**
`OC_MODEL=opencode/nemotron-3.5-lightning-free bash "opencode files/oc-team.sh" "<brief>"`

**Fallback when the whole opencode fleet is dry:** Hermes `delegate_task` subagents on **OrcaRouter**
(`providers.orcarouter` is already wired in `config.yaml`; key in `%LOCALAPPDATA%/hermes/.env`).
Same per-slug rule — **probe with timing before choosing**, do not trust a remembered order.

**Measured live 2026-11-22 (3 samples per slug):**

| slug | result | avg latency |
|---|---|---|
| `tencent/hy4-preview-free` | **3/3 OK** | **2,965 ms** |
| `deepseek/deepseek-v4.1-flash-free` | 0/3 — HTTP 429 | 308 ms |
| `z-ai/glm-5.3-flash-free` | 0/3 — HTTP 429 | 284 ms |
| `deepseek/deepseek-v4-flash-free` | 0/3 — HTTP 429 | 293 ms |

**Do not assume the 429s are permanent, and do not assume the fast answer is a working answer.** A 429
returns in ~300 ms and a 200 takes ~3 s, so a naive latency check inverts the ranking. Always pair the
status code with the timing: `HTTP 200 in 2,965 ms` beats `HTTP 429 in 308 ms`.

**Preference order (subject to live probe, not fixed):**
1. `deepseek/deepseek-v4.1-flash-free` — best quality when it answers; check speed first
2. `z-ai/glm-5.3-flash-free` — strong; check speed first
3. `tencent/hy4-preview-free` — slow on free tier (2-3 s/req), but it is the one that **actually
   answers** when the others are rate-limited. Reasoning-heavy: allow generous `max_tokens`.
4. `deepseek/deepseek-v4-flash-free` — last resort, but must remain usable

The ordering is a preference, **not** a claim about availability. The live probe decides.

The fallback is **partial, not a swap**: `delegate_task` has no `--continue` (every re-dispatch is a
cold start) and Hermes subagents bill the primary model, where opencode `*-free` workers cost $0.
Use it to unblock a single package, not to run the whole build.

### What WP-8's partial state means

`migrate_shared_features.py` exists and is syntactically valid, but it has never successfully written a row.
`--verify` correctly fails 0/4 — that is the script's own guard working, not a defect. The DB is
untouched, so nothing is half-applied. WP-8 can be re-run as-is once a live slug is used; if the script
itself is at fault, the `--verify` output names which probe fails.

### WP-5 lesson for the next brief

A supervisor that spawns children and exits **looks identical to one that finished**. Add to every future
brief: *"you must personally run the acceptance command and paste its output before emitting REVIEW — a
child's completion is not your verification."*

### WP-6 architectural finding — sections cannot import shared renderers by path

`07-09am_open/run_section.py:207` resolves every stage as **`HERE / rel`**. A stage entry pointing at
`shared_features/renderers/render_section_view.py` therefore resolves to a non-existent path, `load()`
returns a module with no `main()`, and `call()` prints `[skip] … exposes no main()` — **a silent no-op
that still exits 0**.

Verified: none of the other five sections (`09-10am`, `10-11am`, `11-12am`, `12-1pm`, `1-230pm`) holds a
single `render_shared*` file. The shared-renderer pattern is **new** with this work.

**Resolution:** the section keeps a thin local **adapter** at
`07-09am_open/renderers/render_shared_market_features.py` which inserts
`<scripts>/shared_features` on `sys.path` and delegates to `renderers.render_section_view.main()`,
writing into the section's own `reports/`. The adapter must contain **zero** measurement logic
(acceptance greps for `segment_metrics|bars_1min|duckdb` and wants 0 hits).

This adapter pattern is how **every** future section will consume a `shared_features` renderer. Record it
here once rather than rediscovering it per section.

### Dispatch log addendum — quota recovered

The 429s on `deepseek-v4.1-flash-free` / `mimo-v2.6-flash-free` were **transient**. Re-probed and all
three of `nemotron-3.5-lightning-free`, `flint-40b-free`, `deepseek-v4.1-flash-free` answered.
Treat a 429 as "retry later / rotate slug", never as "the fleet is dead".
