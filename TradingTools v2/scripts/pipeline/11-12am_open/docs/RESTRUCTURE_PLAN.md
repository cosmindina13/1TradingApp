# 11-12am_open — restructuring plan (in-progress)

## Where we are (as of 2026-11-09)

**Commits:** `09db4e2` (run_section.py Step 1 metadata) + `5c5d058` (docs: KNOWN_ISSUES, SECTION_HANDOFF, FEATURE_MATRIX fixes, pointer repairs).  
**Tree clean.** `--check` exit 0. `pytest` green. 0 uncommitted `.py` in section.

## Structure (per PHASE1_TOOL_VERDICTS §6)

| Tool | Verdict | Target path | Status |
|------|---------|-------------|--------|
| measure_four_directions.py | MODERNISE | pipelines/measure_four_directions.py | not moved yet |
| run_consumption.py | ABSORB | pipelines/run_consumption.py | not moved yet |
| run_structures.py | MODERNISE | pipelines/run_structures.py | not moved yet |
| run_smc.py | MODERNISE | pipelines/run_smc.py | not moved yet |
| run_pilot.py | MODERNISE | pipelines/run_pilot.py | not moved yet |
| run_ab.py | MODERNISE | pipelines/run_ab.py | not moved yet |
| compose_report.py | MODERNISE | renderers/render_ladder_report.py | not moved yet |
| detect_atoms.py | MODERNISE | tools/detect_atoms.py | not moved yet |
| pivot_separation.py | LIFT (gated C1) | shared/pivot_separation.py | gated |

## Steps already DONE

1. Step 1 metadata (run_section.py:73 declaration → census JSON; REPORTS gains event_1100_ladder.md; run_composers argv-strip; population test accepts `date` key). Committed `09db4e2`.
2. Docs: KNOWN_ISSUES.md, SECTION_HANDOFF.md new; FEATURE_MATRIX.md :64/:110 fixes; 4 pointer repairs to KNOWN_ISSUES.md; README/DETECTORS repointed to retired PLAN.md/what_i_noticed.md. Committed `5c5d058`.
3. PLAN.md + what_i_noticed.md retired to `.retired/20261109_193420_*`.

## Next steps (in order)

**Step 2 — `git mv` 6 stage tools into pipelines/ + STAGES rewrite (one commit):**
- `git mv event_1100_opening/measure_four_directions.py pipelines/measure_four_directions.py`
- `git mv event_1100_consumption/run_consumption.py pipelines/run_consumption.py`
- `git mv event_1100_structures/run_structures.py pipelines/run_structures.py`
- `git mv event_1100_smc/run_smc.py pipelines/run_smc.py`
- `git mv event_1100_ladder/run_pilot.py pipelines/run_pilot.py`
- `git mv event_1100_ladder/run_ab.py pipelines/run_ab.py`
- Rewrite `run_section.py:53-78` paths to `pipelines/` names
- Gate: `--check` exit 0 + `--only <each stage>` reproduces step-0 fingerprint

**Step 3 — libraries + renderer:**
- `git mv detect_atoms.py tools/detect_atoms.py`
- `git mv pivot_separation.py tools/pivot_separation.py` (until gate C1, then LIFT to shared/)
- `git mv compose_report.py renderers/render_ladder_report.py`
- Update imports in run_pilot.py:21, run_ab.py:27-28, run_section.py:89
- Gate: `--check` exit 0; pytest count unchanged; `--only ladder_ab` fingerprint unchanged

**Step 4 — Code verdicts V1–V8 (one commit each):**
- V1: population → shared/population.usable_sessions; expose clock flags
- V2: population → shared/population; argparse flags
- V3: CLI flags (--scans/--sections/--box-pct) + INSUFFICIENT_DATA
- V4: population → shared/population; explicit date arg
- V5: declaration → census JSON (done in Step 1); explicit date
- V6: measured ladder output per depth
- V7: glob all census JSONs; argparse
- V8: kwargs + absence status

**Step 5 — evidence split:** `reports/*.json` → `findings/*.json`; root `*.md` → `reports/`; edit all `OUT`/`REPORTS` constants; edit `find_output` to search `findings/` first.

**Step 6 — V9 LIFT (gated C1):** `shared/pivot_separation.py` + test; gate C1 = `pivot_depth_ladder.json` carries `legs_n`/`sessions_n` for all 8 depths on 17 sessions; both sibling windows `--check` exit 0.

**Step 7 — docs:** rename FEATURE_MATRIX; move HOW_IT_WORKS.md; repair pointers; final README run table.

## D1 — SPIKE REPORT (decision: APPROVED, option A)

**Build:** copy `10-11am_open/pipelines/spike_measurements.py` (306 lines) → `pipelines/spike_measurements.py`; copy `10-11am_open/renderers/render_spike_measurements.py` (478 lines) → `renderers/render_spike_measurements.py`; change 5 clock constants at `spike_measurements.py:85-94` to 11:00/12:00 + 10:00 pre-roll; add `tests/test_spike_measurements.py` pinning n_sessions + per-class counts + episode count; write `reports/11-12am_spike_measurements.md` with 8 blocks. **Standalone** (not a STAGES entry — mirrors siblings). Block 6 = `shared/consumption.detect_event7` on spike leg's origin (Option A), report header states it will not agree with `event_1100_consumption.md`. Keep `event_1100_consumption.md` for comparison.

## Artifacts on disk

- `docs/PHASE0_LOCAL_TOOL_AUDIT.md` (501 lines)
- `docs/PHASE1_TOOL_VERDICTS.md` (768 lines)
- `docs/KNOWN_ISSUES.md` (new)
- `docs/SECTION_HANDOFF.md` (new)
- `.retired/20261109_193420_PLAN.md`, `.retired/20261109_193420_what_i_noticed.md`
- Run dir: `.opencode/team/runs/20261109-1945-1112am-phase1/` (spec/plan/progress/review/verdicts)
