# Restructure 2.0 — Supervisor Dispatch Plan

**Date:** 2026-11-16
**Status:** Ready to dispatch
**Pre-flight complete:** `event_phase.py` parameterized, shared tests 118/118 pass

---

## Task ID: `20261116-1200-restructure2-phase1`

## Objective

Build the global data layer (Phase 1) and the 1-230pm section (Phase 2) per the ROADMAP, in order. Each phase ends with a mechanical acceptance gate.

---

## Execution Order (cheapest first, so a cutoff is clean)

| # | Task | Worker Agent | Why This Agent | Gate |
|---|---|---|---|---|
| 1 | **Flatten fingerprint** — 09-10am's 177 JSON files | `dex` | Mechanical: read files, compute hashes, write report | `ROUNDTRIP OK 20/20` for 09-10am families |
| 2 | **DB + store** — `core/store.py`, `core/parity.py`, `global_processed.duckdb` | `traderwork` | Reasoning: schema design, DuckDB, parity logic | `store --selftest` exit 0, `parity --all` → `PARITY OK 294/294` |
| 3 | **12-1pm pilot** — write adapter, redirect to DB | `deepseek` | Small, clean migration (6 py files, 2 JSON) | `run_section.py --check` exit 0, `section_findings` rows > 0 |
| 4 | **1-230pm skeleton** — create dirs, copy `run_section.py` + `renderers/compose_report.py` | `dex` | Mechanical file creation + copy | `run_section.py --check` → exit 2 (expected: no evidence) |
| 5 | **1-230pm prefix + window** — replace literals, set `X0_MIN=780, X1_MIN=870` | `dex` | Mechanical string replacement | `grep -rn "09-10am"` → 0 hits; `grep -rn "780\|870"` → 1 pair |
| 6 | **1-230pm evidence stage** — `pipelines/build_event_data.py`, cross-day hour-slot baseline | `traderwork` | Reasoning: measurement logic, baseline computation | `--all` exit 0, 17 day files, manifest 4 keys |
| 7 | **1-230pm 8 chapters** — `render_parts/report_parts_v2/c1..c8` | `deepseek` | Structured writing, reads evidence | `grep -c '^## '` → 8 |
| 8 | **1-230pm chart + docs + schema** — `chart/*`, `docs/INVENTORY.md`, `docs/FEATURE_MATRIX.md` | `dex` | Mechanical: copy, configure, write docs | payload < 250 KB, docs exist |
| 9 | **Prove green** — run `--check` + `pytest` | `traderwork` | Verification | exit 0 + all tests pass |

---

## What Each Worker Gets

### Worker 1: `dex` — Flatten fingerprint

**Task:** Fingerprint the 09-10am JSON families to prove the flattening approach.

**Steps:**
1. Read `TradingTools/miniend/scripts/09-10am_open/event_data/normalized/` — list all `.json` files
2. For each family (`0900_0910`, `0915_1000`, `0919_drop`, etc.), compute `sha256` of parsed JSON (strip `generated_at_utc`)
3. Write `TradingTools/miniend/scripts/Restructure 2.0/fingerprints/09-10am_families.md` with:
   - Table: family | files | distinct payloads | verdict (duplicate|unique)
4. Write `TradingTools/miniend/scripts/Restructure 2.0/fingerprints/09-10am_roundtrip.py` — a script that loads each file, flattens to a row, unflattens, and asserts byte-equality (ignoring `generated_at_utc`)
5. Run the script and capture output

**Deliverable:** `fingerprints/09-10am_families.md` + `fingerprints/09-10am_roundtrip.py`
**Gate:** Script prints `ROUNDTRIP OK <n>/<n>` for each family

---

### Worker 2: `traderwork` — DB + store

**Task:** Build the global processed layer.

**Steps:**
1. Create `TradingTools/miniend/scripts/core/` directory
2. Write `core/store.py` — the ONLY writer. Functions: `init_db()`, `write_row()`, `read_rows()`, `selftest()`
3. Write `core/parity.py` — compares DB rows to JSON files, reports matches
4. Create `TradingTools/data/global_processed.duckdb` with the schema from `PHASE1_IMPLEMENTATION_PLAN.md`:
   - `sessions`, `window_catalog`, `bars`, `spike_events`, `spike_recurrence`, `consumption`, `structure`, `trend`, `volume_baseline`, `returns`, `section_findings`
5. Write `core/__init__.py` (empty)
6. Write `TradingTools/miniend/scripts/core/README.md` — how to use

**Deliverable:** `core/store.py`, `core/parity.py`, `core/__init__.py`, `core/README.md`, `TradingTools/data/global_processed.duckdb`
**Gate:**
```bash
python -m core.store --selftest        # exit 0
python -m core.parity --all            # PARITY OK 294/294
```

---

### Worker 3: `deepseek` — 12-1pm pilot

**Task:** Migrate 12-1pm_open to read from the DB.

**Steps:**
1. Read `TradingTools/miniend/scripts/12-1pm_open/` — understand current structure (6 py files, 2 JSON)
2. Write `TradingTools/miniend/scripts/12-1pm_open/pipelines/store_adapter.py` per the template in `PHASE1_IMPLEMENTATION_PLAN.md` §3
3. Modify the two pipelines (`run_events.py`, `run_major_moves.py`) to write to `section_findings` instead of JSON
4. Keep the old JSON paths as fallback (rollback = one line)

**Deliverable:** `pipelines/store_adapter.py` + modified `run_events.py` + `run_major_moves.py`
**Gate:**
```bash
python TradingTools/miniend/scripts/12-1pm_open/run_section.py --date 2026-09-15 --check   # exit 0
# section_findings has rows > 0
# git diff shows only the adapter + callers
```

---

### Workers 4-8: `dex` / `traderwork` / `deepseek` — 1-230pm section

**Task:** Build the 1-230pm section per `FINAL_PLAN_1-230pm_SECTION.md`.

**Step 4 (dex):** Create skeleton
- `mkdir -p 1-230pm_open/{tools,pipelines,renderers,render_parts/report_parts_v2,chart,findings,event_data,reports,docs,tests}`
- Copy `run_section.py` from 09-10am
- Copy `renderers/compose_report.py` from 09-10am

**Step 5 (dex):** Prefix + window
- In `run_section.py`: `REPORT = "1-230pm.md"`, `OUTCOMES_REPORT = "1-230pm_outcomes.md"`, `ALL_REPORTS = (REPORT, OUTCOMES_REPORT)`
- In `chart/*`: replace `495, 615` with `780, 870`
- In `event_data/normalized/<module>/`: rename dirs
- Chapter titles in `render_parts/report_parts_v2/c1..c8`

**Step 6 (traderwork):** Evidence stage
- Write `pipelines/build_event_data.py` — reads bars from `replaydata.duckdb`, computes:
  - Spike events (cross-day hour-slot baseline)
  - Phase decomposition (using `shared/event_phase.decompose` with `windows=PhaseWindows(flow_lo=720, flow_hi=780, event_min=780, post_lo=781, post_hi=827, priming_lo=775)`)
  - Consumption grades
  - Continuation measurement (Q1: 12:00→13:00 vs 12:00→14:29)
- Writes `findings/<date>_event_data.json` + `event_data/normalized/<module>/<date>.json` + `event_data/manifest.json`
- Excludes 14:25–14:29 from event rates

**Step 7 (deepseek):** 8 chapters
- `render_parts/report_parts_v2/c1_scope.py` — Scope & Coverage
- `c2_opening.py` — 13:00 Opening
- `c3_legs_phase.py` — Legs & Phase
- `c4_drop.py` — (placeholder, no drop in this window)
- `c5_volume_spikes.py` — Volume & Spikes
- `c6_cross_event.py` — Cross-event
- `c7_parked.py` — Parked / Low-confidence (mandatory even if empty)
- `c8_rules.py` — Reading Rules & Limits (mandatory, last)

**Step 8 (dex):** Chart + docs + schema
- `chart/build_1230_chart.py` — one pair of constants, payload budget
- `docs/INVENTORY.md` — what exists, thresholds, fixed defects
- `docs/FEATURE_MATRIX.md` — feature → owner → shared-vs-local
- Copy `schemas/1-230pm_findings.schema.json` to `schemas/` (already written)

**Step 9 (traderwork):** Prove green
```bash
python TradingTools/miniend/scripts/1-230pm_open/run_section.py --check    # exit 0
python -m pytest TradingTools/miniend/scripts/1-230pm_open/tests/ -q       # all pass
```

---

## Supervisor Rules

1. **PRE-FLIGHT:** Restate the task in one line. If ambiguous, reply `BLOCKED: <question>` and STOP.
2. **DELEGATE:** Spawn workers in order. Each worker gets a self-contained brief with a deliverable path.
3. **VERIFY:** After each worker, run the gate yourself. If it fails, re-delegate with the specific error.
4. **FRESH WORKER:** If a worker hits its step cap and cannot finish, spawn a fresh one with the current `progress.md`.
5. **REVIEW:** Final message must be `DONE:` / `PARTIAL:` / `BLOCKED:` + WORK/FILES/VERIFIED/UNCERTAIN/NEXT.

---

## Cutoff Strategy

If the free tier is consumed mid-task:
- Workers 1-3 will have completed (they're first and cheapest)
- Workers 4-5 may be partially done (skeleton + prefix)
- Workers 6-9 will be incomplete

**Resume point:** Check `progress.md` in the run directory. The next dispatch starts from whatever step was last completed.

---

## Files Already Created (by Hermes coordinator)

| File | Purpose |
|---|---|
| `shared/event_phase.py` | Parameterized — `decompose()` requires `windows=` |
| `shared/tests/test_event_phase.py` | Updated to match new signature |
| `shared/tests/test_population.py` | Fixed stale test references |
| `Restructure 2.0/plans/FINAL_PLAN_1-230pm_SECTION.md` | Updated with all decisions |
| `Restructure 2.0/schemas/1-230pm_findings.schema.json` | JSON Schema for AI-friendly validation |