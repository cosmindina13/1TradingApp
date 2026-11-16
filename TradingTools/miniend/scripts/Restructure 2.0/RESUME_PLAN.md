# Restructure 2.0 — Resume Plan (Medium-Sized Chunks)

**Task ID:** `20261116-1300-restructure2-resume`
**Date:** 2026-11-16
**Resume point:** Steps 1-2 are DONE. Step 3 (12-1pm pilot) is IN PROGRESS.
**Strategy:** Break remaining work into medium-sized tasks (2-3 hours each) so each worker can finish before free-tier cutoff.

---

## What's Already Done (Do Not Redo)

| Step | Worker | Status | Evidence |
|---|---|---|---|
| 1 | `dex` | ✅ DONE | `fingerprints/09-10am_families.md` + `09-10am_roundtrip.py` — 8/8 `ROUNDTRIP OK` |
| 2 | `traderwork` | ✅ DONE | `core/store.py`, `core/parity.py`, `core/README.md`, `global_processed.duckdb` (536 KB, 11 tables) |

---

## Resume: Medium-Sized Chunks

### Chunk A: Finish 12-1pm Pilot (Step 3) — `deepseek`

**Goal:** Migrate 12-1pm_open to write to `section_findings` instead of JSON.

**Why medium-sized:** Only 2 pipelines to wire, 6 py files total, 2 JSON files. A single worker can do this in ~30 tool calls.

**Tasks:**
1. Read `12-1pm_open/` structure (2 pipelines, 2 JSON files)
2. Write `12-1pm_open/pipelines/store_adapter.py` per template in `PHASE1_IMPLEMENTATION_PLAN.md` §3
3. Modify `run_events.py` and `run_major_moves.py` to call `store_adapter.persist()` instead of writing JSON
4. Keep old JSON paths as fallback (rollback = one line: `USE_DB = False`)
5. Run `run_section.py --date 2026-09-15 --check` → exit 0
6. Verify `section_findings` has rows > 0

**Gate:**
```bash
python TradingTools/miniend/scripts/12-1pm_open/run_section.py --date 2026-09-15 --check   # exit 0
# section_findings rows > 0
# git diff shows only adapter + callers
```

---

### Chunk B: 1-230pm Skeleton + Prefix (Steps 4-5) — `dex`

**Goal:** Create the section directory structure and replace all prefix literals.

**Why medium-sized:** Pure file creation and string replacement. No logic. A single `dex` worker can do this in ~15 tool calls.

**Tasks:**
1. Create directories: `1-230pm_open/{tools,pipelines,renderers,render_parts/report_parts_v2,chart,findings,event_data,reports,docs,tests}`
2. Copy `run_section.py` from `09-10am_open/`
3. Copy `renderers/compose_report.py` from `09-10am_open/`
4. In `run_section.py`: replace `09-10am` → `1-230pm`, `495, 615` → `780, 870`
5. In `chart/*`: replace `495, 615` → `780, 870`
6. Verify: `grep -rn "09-10am" 1-230pm_open/` → 0 hits
7. Verify: `grep -rn "495\|615" 1-230pm_open/` → 0 hits
8. Verify: `grep -rn "780\|870" 1-230pm_open/` → exactly one pair

**Gate:**
```bash
grep -rn "09-10am" TradingTools/miniend/scripts/1-230pm_open/   # 0 hits
grep -rn "495\|615" TradingTools/miniend/scripts/1-230pm_open/   # 0 hits
grep -rn "780\|870" TradingTools/miniend/scripts/1-230pm_open/   # 1 pair
```

---

### Chunk C: 1-230pm Evidence Stage (Step 6) — `traderwork`

**Goal:** Write the first pipeline that produces evidence.

**Why medium-sized:** This is the meatiest task. It requires understanding the measurement logic (cross-day hour-slot baseline, phase decomposition, consumption, continuation Q1). But it's a single file.

**Tasks:**
1. Write `pipelines/build_event_data.py`:
   - Read bars from `replaydata.duckdb` for `[780, 870)` window
   - Compute spike events using cross-day hour-slot baseline (leave-one-out)
   - Compute phase decomposition using `shared/event_phase.decompose` with `windows=PhaseWindows(flow_lo=720, flow_hi=780, event_min=780, post_lo=781, post_hi=827, priming_lo=775)`
   - Compute consumption grades using `shared/consumption.py`
   - Compute continuation measurement (Q1: 12:00→13:00 vs 12:00→14:29)
   - Exclude 14:25–14:29 from event rates
2. Write `findings/<date>_event_data.json` per date
3. Write `event_data/normalized/<module>/<date>.json` per module
4. Write `event_data/manifest.json` with 4 keys: `schema`, `sessions`, `generated_at_utc`, `modules`

**Gate:**
```bash
python TradingTools/miniend/scripts/1-230pm_open/run_section.py --all   # exit 0
# 17 day files per module
# manifest.json has 4 keys
```

---

### Chunk D: 1-230pm Chapters + Chart + Docs (Steps 7-8) — `deepseek` / `dex`

**Goal:** Write the 8 chapters, the chart, and the docs.

**Why medium-sized:** The chapters are structured writing (read evidence, format prose). The chart is mechanical. The docs are copy-and-fill. Split between two workers if needed.

**Tasks (split into two if needed):**
1. **Chapters** (`deepseek`):
   - `render_parts/report_parts_v2/c1_scope.py` — Scope & Coverage
   - `c2_opening.py` — 13:00 Opening
   - `c3_legs_phase.py` — Legs & Phase
   - `c4_drop.py` — (placeholder, no drop in this window)
   - `c5_volume_spikes.py` — Volume & Spikes
   - `c6_cross_event.py` — Cross-event
   - `c7_parked.py` — Parked / Low-confidence (mandatory even if empty)
   - `c8_rules.py` — Reading Rules & Limits (mandatory, last)

2. **Chart** (`dex`):
   - `chart/build_1230_chart.py` — one pair of constants, payload budget < 250 KB

3. **Docs** (`dex`):
   - `docs/INVENTORY.md` — what exists, thresholds, fixed defects
   - `docs/FEATURE_MATRIX.md` — feature → owner → shared-vs-local

**Gate:**
```bash
grep -c '^## ' TradingTools/miniend/scripts/1-230pm_open/reports/1-230pm.md   # 8
# payload < 250 KB
# docs/INVENTORY.md and docs/FEATURE_MATRIX.md exist
```

---

### Chunk E: Prove Green (Step 9) — `traderwork`

**Goal:** Run the final acceptance gates.

**Why medium-sized:** Single worker, single command, ~5 tool calls.

**Tasks:**
1. Run `run_section.py --check` → exit 0
2. Run `pytest tests/ -q` → all pass
3. Report results

**Gate:**
```bash
python TradingTools/miniend/scripts/1-230pm_open/run_section.py --check    # exit 0
python -m pytest TradingTools/miniend/scripts/1-230pm_open/tests/ -q       # all pass
```

---

## Dispatch Order (Safest for Free-Tier Cutoff)

| Order | Chunk | Worker | Why This Order |
|---|---|---|---|
| 1 | **Chunk A** | `deepseek` | Finish 12-1pm pilot — smallest remaining task, proves the pattern |
| 2 | **Chunk B** | `dex` | Skeleton + prefix — pure mechanical, no logic |
| 3 | **Chunk C** | `traderwork` | Evidence stage — the meatiest task, do it early |
| 4 | **Chunk D1** | `deepseek` | 8 chapters — structured writing |
| 5 | **Chunk D2** | `dex` | Chart + docs — mechanical |
| 6 | **Chunk E** | `traderwork` | Final gates — verification |

If the free tier is consumed mid-task:
- Chunks A-B will be done (cheapest, most mechanical)
- Chunk C may be partially done (check `progress.md`)
- Chunks D-E will be incomplete

**Resume point:** Check `progress.md` in the run directory.

---

## Files Already Created (by Hermes coordinator)

| File | Purpose |
|---|---|
| `shared/event_phase.py` | Parameterized — `decompose()` requires `windows=` |
| `shared/tests/test_event_phase.py` | Updated to match new signature |
| `shared/tests/test_population.py` | Fixed stale test references |
| `Restructure 2.0/plans/FINAL_PLAN_1-230pm_SECTION.md` | Updated with all decisions |
| `Restructure 2.0/schemas/1-230pm_findings.schema.json` | JSON Schema for AI-friendly validation |
| `Restructure 2.0/fingerprints/09-10am_families.md` | W1 deliverable |
| `Restructure 2.0/fingerprints/09-10am_roundtrip.py` | W1 deliverable |
| `core/store.py` | W2 deliverable |
| `core/parity.py` | W2 deliverable |
| `core/README.md` | W2 deliverable |
| `TradingTools/data/global_processed.duckdb` | W2 deliverable |