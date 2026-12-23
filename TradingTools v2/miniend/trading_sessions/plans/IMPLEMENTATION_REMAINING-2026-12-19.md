# IMPLEMENTATION REMAINING — what is left to finish the v1→v2 move

> Written 2026-12-19 UTC. Status: **OPEN**.
> Companion: `PIPELINE_IMPORT_LOOP.md` (the per-section loop spec),
> `HANDOFF-2026-12-19.md` (session state), `../rules/plans/PLAN.md` (rules loop, COMPLETE).

## 0. What is DONE (measured 2026-12-19, do not redo)

**All 6 sections run start to finish and pass their own `--check`:**

| section | `run_section.py` | `--check` | reports |
|---|---|---|---|
| 07-09am_open | EXIT 0 | OK | yes (coverage 3,150/3,150 bars) |
| 09-10am_open | EXIT 0 | OK | `reports/09-10am.md` |
| 10-11am_open | EXIT 0 | OK | `reports/10-11am.md` (204 lines) |
| 11-12am_open | EXIT 0 | OK | yes (ladder, structures, smc) |
| 12-1pm_open | EXIT 0 | OK | yes, 16 tests pass |
| 1-230pm_open | EXIT 0 | OK | `reports/1-230pm.md` + `.html` |

**The shared scan** `07-09am/pipelines/scan_start_of_hour.py --all-anchors` →
`start_of_hour_all.json` (5.90 MB) written to BOTH the section's `findings/`
AND the shared `scripts/sections/findings/` (the 09-10am report reads the shared copy).

**Path bugs fixed during the bring-up (all classes; keep the lessons):**
1. `parents[N]` hop one level short (v2 added `scripts/sections/`): 55 lines via sweep
   + 5 `run_section.py` (`HERE.parent` → `HERE.parent.parent`) + 1 `ROOT.parent` →
   `ROOT.parent.parent` (1-230pm) — 7 distinct expression forms in total.
2. `scripts/core/store.py` DB anchor: `TOOLS_ROOT/"data"`(forbidden `E:\1TradingApp\data\`)
   → `TOOLS_ROOT/"TradingTools"/"data"` = `TradingTools v2/data/duckdb/global_processed.duckdb`.
3. `scripts/shared/window_registry.py`: registry fallback to
   `scripts/pipeline/charttools/sections/registry.json` (`scripts/charttools/` is
   an empty `.role` placeholder).
4. `render_start_of_hour_report.py` (07-09 + 09-10): added the `render()/write()`
   shim `run_section.render_one()` expects (they were `main()`-only).
5. `10-11am_open/run_section.py`: added stages `shapes_1min` + `shapes_15sec`
   (the 2 shape reports the check wants had NO stage).
6. Hardcoded v1 `findings/` output paths in `10-11am/tools/shape_0950_1020.py`,
   `10-11am/tools/market_movement_layer.py`, `09-10am/tools/{event_0915_1000_patterns,
   event_0919_drop_scanner,legs}.py` → `Path(__file__).parents[1]/"findings"`.

## 1. THE TREES — what is where (measured, this is the map)

`scripts/` (the v2 LIVE tree) currently has:

| dir | content |
|---|---|
| `sections/` | the 6 sections — the ONLY place that runs |
| `core/` | 19 files — the live writer/reader (`store.py` etc.) |
| `shared/` | 43 files — live (`population`, `smc_events`, `window_registry`, …) |
| `shared_features/` | 80 files — live |
| `live/` | `event-classifier`, `query-ai`, `scribe` (4 files) |
| `charttools/` | **EMPTY placeholder** (`.role` only, "76 files from scripts/charttools/ (P9 inventory)") |
| `pipeline/` | **the v1 MIRROR** — a byte copy of `TradingTools/miniend/scripts/` (charttools 76, orchestrator 4, tools 16, docs 30, findings 7, shared 41, shared_features 79, scribe_v1 10, tests 6, `testing_trading-11_24/25/26`, `Organising reports`, and all 6 section copies) |

**Every peripheral is already copied** (diff vs v1 = 0 missing files, except 5
`shared_features/news_sentiment/` data files — daily jsonl + a .bat + a HISTORICAL md).

`scripts/shared` vs `scripts/pipeline/shared`: **30 same, 8 differ, 1 only in scripts/shared**
(`row_count_oracle.py`). So the mirror is a SNAPSHOT, not kept in sync — it must not
be imported by live code.

## 2. WHAT IS LEFT — the work list

### P1. The charttools import (the next pipeline) — **the one the owner named**

Today: `scripts/charttools/` is an empty `.role` placeholder; the real package sits
at `scripts/pipeline/charttools/` (76 files: `serve.py`, `open_chart.py`, `shell.py`,
`pages/spike_chart.html`, `sections/registry.json`, `contract/`, `dev/`).

Work:
1. Move (not copy) `scripts/pipeline/charttools/` → `scripts/charttools/` — it is the
   v2 canonical location (the `.role` says "76 files from scripts/charttools/").
2. Fix imports: every `from charttools…`/path hop in it (`registry.json` reference,
   `sections/*.json` payload paths); the window_registry fallback added today can then
   be deleted (or kept as a safety net).
3. Point the payload emitters at the live chart: each section has
   `chart/<name>_chart_payload.json` (0700, 1010, 1110, 1200, 1230) — `serve.py` must
   serve them; check `pages/spike_chart.html?section=<id>` fetches
   `/<section>/chart/<payload>.json` (memory: it falls back to inline 1230 payload
   when the server is down — a "wrong section" is usually serve.py dead).
4. Acceptance: `python scripts/charttools/serve.py` answers 200; `open_chart.py`
   opens; each section payload reachable; `--check` of the 6 sections still OK.

### P2. Delete the v1 mirror (`scripts/pipeline/`) — **after P1, and only what is provably dead**

The mirror is 90 % of the confusion; it also still contains the OLD section copies
(fixed copies are in `sections/`). Work, in order:
1. Confirm nothing live imports `scripts.pipeline` : grep `pipeline.` / `from pipeline`
   in `scripts/sections`, `scripts/core`, `scripts/shared`, `scripts/live`.
2. Diff each mirror file vs its live counterpart (sections: `pipeline/<sec>` vs
   `sections/<sec>`): record which of the 6 compared trees still have the old 12-1pm-…
   fixed files only in `sections/`.
3. `tools/`, `orchestrator/`, `findings/`, `Organising reports/`, `scribe_v1/`,
   `docs/`, `testing_trading-11_24/25/26/`, `shared/`, `shared_features/`,
   `_shared/`, `tests/` → MOVE those still live (orchestrator is the app-wide runner —
   it MUST end up at a real location (maybe `scripts/orchestrator/`), not deleted).
4. Delete the mirror only after the 6 sections + charttools run from the new home.

### P3. The orchestrator / app-wide run (`scripts/pipeline/orchestrator/`, 4 files)

- It is still in the mirror. Move to `scripts/orchestrator/`, fix its paths, and
  run `run_all.py` (all 6 sections) + `run_reports.py` — the APP-WIDE acceptance
  the owner asked for ("all scripts run, all data, docs, reports, db updated").
- Gate: one command, 6/6 sections OK, exit 0.

### P4. DB — "all the data inside the db" (measured gap)

`TradingTools v2/data/duckdb/global_processed.duckdb` — 17 tables, `section_findings` 709 rows.
Per `section_id`:

| section_id | rows | derived_at_utc | state |
|---|---:|---|---|
| `07-09am` | 21 | fresh 09:03 | ✅ |
| `09-10am_open` | 181 | fresh 09:01 | ✅ |
| `12-1pm` | 76 | fresh 08:49 | ✅ |
| `10-11am_open` | 51 | 2026-11-29 (migrate script) | ✅ (has writer) |
| `11-12am` | 51 | **NULL** | ❌ **no writer in v2 OR v1** |
| `1-230pm` | 17 | **NULL** | ❌ **no writer** |
| `10-11am` (old id) | 57 | NULL | legacy id |
| `shared_features` | 255 | 2026-11-22 | legacy |

Work: add `migrate_*_findings.py` stages for `11-12am_open` and `1-230pm_open`
(copy the pattern of `10-11am_open/pipelines/migrate_1011_findings.py`) so their
`findings/*.json` land in `section_findings` under the v2 section id; then their
`--check` can assert rows like 10-11am does. Gate: all 6 sections have fresh
`derived_at_utc`, and re-running a section does NOT double-append.

### P5. Idempotency + reruns (not yet proven)

Run each `run_section.py` TWICE and compare `section_findings` counts + report sha256.
Gate: second run leaves counts unchanged (upsert, not append).

## 3. What NOT to do

- Do NOT delete v1 `TradingTools/miniend/` — it is the archive (owner rule).
- Do NOT keep `scripts/pipeline/` as an import path once `scripts/charttools/` and
  `scripts/orchestrator/` exist.
- Do NOT re-open the 4 deferred gates (S2-2, S2-6, S5-G4 — deferred; see the ledger),
  nor rebuild the 60 SCOPE-CUT ones.
- Do NOT hand-edit generated artifacts (`session_template.md`, `docs/MANIFEST.json`).

## 4. Order of work (one loop at a time)

1. **P1 charttools** — move + rewire; prove serve.py + payloads.
2. **P2/P3 orchestrator** — move orchestrator out of the mirror, run `run_all.py`.
3. **P4 DB writers** for 11-12am / 1-230pm.
4. **P5 idempotency** twice-run check.
5. **P2 tail** — delete the mirror once nothing imports it.
6. Final: `python scripts/orchestrator/run_all.py` → 6/6 OK, DB fresh, reports regenerated.
