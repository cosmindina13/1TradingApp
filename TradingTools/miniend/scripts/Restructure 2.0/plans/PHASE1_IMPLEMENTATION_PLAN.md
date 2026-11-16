# Phase 1 — FINAL IMPLEMENTATION PLAN: the global processed layer

**Decision (agreed):** new database `TradingTools/data/global_processed.duckdb`.
`replaydata.duckdb` stays ETL-owned and is never written to by this work. One new DB, one new
layer outside every section, sections read from it.

**Scope of this document:** Phase 1 only — the layer, the shared-tool runners, the per-section
adapter template, and the section-by-section migration. The HTML tool is out of scope.

---

## 0. Your model, checked against the repo — one correction, and it makes the plan cheaper

You described it as:

> new layer outside the sections → run the shared/global scripts → save results in the DB instead
> of JSON → visit each section and redirect its tool-handling scripts to the DB → local scripts
> then run the same, structuring and formatting, and produce reports.

**That is correct in shape, but it misplaces the work — and the repo shows why.** Measured just now:

### The shared tools do NOT write files. They return data.

All 18 modules in `shared/` are **pure functions returning values**:

| | writes to disk | returns |
|---|---|---|
| `spike_recurrence.py` | **0** | `find_recurring_windows()`, `build()`, `episodes()` → dicts |
| `consumption.py` | **0** | `section_wipe()` → records |
| `structure.py`, `trend.py`, `volume.py`, `smc_events.py`, `zigzag.py` … | **0** | records |
| `price_normalizer.py` | 4 (has a `main()` CLI) | the only writer |

**There is no "run the shared scripts → save to DB" step to build.** The tools already return
exactly the data you want to store. What you need is a thin **write boundary** — a function that
takes what a tool returned and puts it in a table. That is ~1 file, not a subsystem.

### And the JSON is nearly a write-only artifact

| section | JSON files on disk | `.json` READs in code | `.json` WRITEs in code |
|---|---|---|---|
| 07-09am | 11 | 6 (all in `docs/Tutorials/`, i.e. one-off studies) | 23 |
| 09-10am | **182** | **0** | **52** |
| 10-11am | 68 | **0** | 24 |
| 11-12am | 22 | **0** | 17 |
| 12-1pm | 2 | **0** | 9 |

**The only real reads of a `findings/*.json` are in `07-09am/docs/Tutorials/` — one-off research
scripts, not the report path.** And the 182 files in `09-10am` are produced by **one** file:
`pipelines/build_event_data.py` (432 lines, writes `normalized/<module>/<date>.json` + a manifest).

**Consequence — this is the good news:** the JSON is **not** a shared handoff between sections.
It is each section's *own* output. So redirecting a section to the DB **does not break any other
section**, and the migration is per-section independent, exactly as you wanted. There is no
cross-section contract to preserve — because there never was one.

### What each section actually imports (so the adapter surface is bounded)

| section | shared modules imported | section-specific `tools/` files |
|---|---|---|
| 07-09am | anchors, smc_events, spike_builder, spike_recurrence, zigzag | 5 |
| 09-10am | consumption, coverage, event_phase, measurements, population, price_normalizer, smc_events, spike_builder, spike_recurrence, structure | 11 |
| 10-11am | anchors, measurements, population, smc_events, spike_builder, spike_recurrence, start_of_hour, structure | 7 |
| 11-12am | consumption, population, smc_events, smc_structure | 2 |
| 12-1pm | population, returns, smc_events | 0 |

The **union** is 16 of 18 shared modules, and `population` + `smc_events` are used by all five.
**That is the adapter's real surface, and it is small.**

---

## 1. The layer

```
TradingTools/data/global_processed.duckdb        (NEW — the only new store)

  ┌─ shared tools (unchanged, pure) ─────────────┐
  │  spike_recurrence / consumption / structure  │
  └───────────────┬──────────────────────────────┘
                  │  returns dicts  (no I/O today)
                  ▼
        core/store.py   ← NEW: the ONLY place that writes
                  │
                  ▼
   global_processed.duckdb   ── read by ──►  each section's pipelines
```

**Rules, non-negotiable:**

1. **One writer.** Only `core/store.py` may open `global_processed.duckdb` for writing. Sections
   get read-only handles.
2. **No table named after a section.** A table named `spike_0910` is a design leak — the grain is
   the tool and the date, not the section.
3. **Every row carries provenance:** `source_tool`, `tool_version`, `config_hash`, `derived_at_utc`.
   Two sections disagreeing about a number must be traceable to the script that produced it.
4. **`global_processed.duckdb` is disposable.** It can be dropped and rebuilt from
   `replaydata.duckdb` by re-running the runners. That is what makes the migration safe: the new DB
   is never the only copy of anything.
5. **No dual-write.** Never write the same fact to both JSON and the DB. One writer, one direction.

### Schema — minimum that serves all five sections

| table | grain | key | written by |
|---|---|---|---|
| `sessions` | 1 × date | `(instrument, session_date)` PK | ingest — includes the `usable` flag; `07-31/08-05/08-11` have only 300 bars → `usable=false`, **excluded, not missing** |
| `window_catalog` | 1 × named window | `window_id` PK | config — the only place a window exists |
| `bars` | 1 min × date | `(instrument, session_date, bucket)` PK | mirrors `bars_1min` (25 cols, do not re-shape) |
| `spike_events` | 1 × spike × date | `(instrument, session_date, spike_id)` PK | `spike_recurrence` |
| `spike_recurrence` | 1 × window × date-set | `(instrument, window_id, episode_id)` PK | `spike_recurrence.find_recurring_windows` |
| `consumption` | 1 × event × date | `(instrument, session_date, event_id)` PK | `consumption.section_wipe` |
| `structure` | 1 × leg/box × date | `(instrument, session_date, leg_id)` PK | `structure`, `smc_structure` |
| `trend` | 1 × hour × date | `(instrument, session_date, hour)` PK | `trend` |
| `volume_baseline` | 1 × baseline × date | `(instrument, baseline_name, session_date)` PK | `volume` (replaces the thin `market_features_30m`) |
| `returns` | 1 × measure × date | `(instrument, session_date, measure)` PK | `returns` |
| `section_findings` | 1 × section's reading | `(section_id, tool, session_date)` PK | **the section's own pipeline** — the only table a section writes |

**Size check (measured):** 17 dates → 19,161 bar rows; **50 dates → ~56,355 rows (~1.4M cells at
25 columns)**. This is nothing for DuckDB. **The layer is not a scaling problem** — which is why
"keep it per-section for safety" has no performance justification. The only reason to keep
something local is *interpretive ownership*, not size.

---

## 2. What stays local vs what goes global — the test

> **"Would two sections ever have to return the same number for this?"**
> Yes → global. No → local.

| global (the layer computes once) | local (the section owns) |
|---|---|
| bars, deltas, tick conversions, window counts, **denominators**, ratios, baselines, recurrence, structure legs | **thresholds, what to look at, prose, report structure, which findings matter** |
| anything two sections must agree on | anything two sections legitimately disagree on |

**Tick conversion is a row, not a constant** (from C, and it is right):
`instrument_spec('NQ', tick_size_pt=0.2500, point_value=20.00, ticks_per_point=4)` — **measured:
0 of 19,161 closes off the 0.25 grid, 9,536 off 0.50.** Putting it in a table means a second
instrument later needs no code change.

---

## 3. The per-section adapter TEMPLATE

**This is the core deliverable you asked for.** Every section is different (five different
skeletons — measured), so the template must not assume a shape. It assumes only one thing: **the
section already imports `shared/` functions and currently writes JSON.** It redirects the *write*,
never the *compute*.

```python
# <section>/pipelines/store_adapter.py  — COPY THIS, change only SECTION_ID + the tool list
"""
Section adapter: the ONLY place this section talks to global_processed.duckdb.
Reads come from core.store (read-only handle). Writes go to section_findings only.

Non-destructive by construction:
  - never imports another section's code
  - never writes to replaydata.duckdb
  - never deletes a JSON file (the old path is left in place until PARITY passes)
  - every write is idempotent: same inputs -> same rows, re-run is a no-op
"""
from __future__ import annotations
import hashlib, json
from datetime import datetime, timezone
from pathlib import Path

SECTION_ID = "09-10am"          # <-- the only per-section constant
TOOLS = ["spike_recurrence", "consumption", "structure"]   # <-- what THIS section uses

# ---------------------------------------------------------------- read side
def read_inputs(session_date: str, tool: str) -> dict:
    """Read what this section needs from the global layer. Never touches disk JSON."""
    from core.store import readonly
    with readonly() as con:
        return con.execute(
            "SELECT * FROM ?? WHERE instrument='NQ' AND session_date=?",  # tool -> table
            ...
        ).fetchall()

# --------------------------------------------------------------- write side
def persist(section_date: str, tool: str, payload: dict) -> str:
    """
    Write THIS section's reading of a tool's output. Idempotent.
    Returns the row hash so the caller can assert byte-identical re-runs.
    """
    from core.store import write_finding
    cfg_hash = hashlib.sha256(
        json.dumps(payload.get("config", {}), sort_keys=True).encode()
    ).hexdigest()[:16]
    return write_finding(
        section_id=SECTION_ID,
        tool=tool,
        session_date=section_date,
        payload=payload,
        config_hash=cfg_hash,
        source_tool=tool,
        tool_version=payload.get("tool_version", "unknown"),
        derived_at_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
    )

# ------------------------------------------------------- legacy compatibility
def json_fallback_path(session_date: str, tool: str) -> Path:
    """
    The OLD path, kept ONLY so a rollback is a one-line change.
    Never written to by this adapter.
    """
    return Path(__file__).resolve().parents[1] / "event_data" / "normalized" / tool / f"{session_date}.json"
```

**Adapter rules (put these in the file header — they are what makes it non-destructive):**

| rule | why |
|---|---|
| Never import another section's module | keeps sections independent; no cross-section coupling to break |
| Never write to `replaydata.duckdb` | raw stays ETL-owned |
| Never delete a JSON file | rollback must be a config change, not a restore |
| Every write idempotent, keyed on the natural grain | re-running a section must be a no-op |
| Keep the legacy JSON path in the adapter, unused | the rollback switch lives in one place |
| Section reads global; section writes only `section_findings` | the boundary, in code |

**Rollback = one line.** `USE_DB = True` → `False` at the top of the adapter. Nothing else changes.

---

## 4. Migration — one section at a time, in this order

Order is **by risk, not by size**. Each step ends with a checkable gate.

| step | section | why this order | gate (must pass before the next) |
|---|---|---|---|
| **0** | — (layer only) | build the DB + `core/store.py`, no section touched | `store --selftest`: create, write, read back, drop → exit 0 |
| **1** | **12-1pm** | **smallest and cleanest: 6 py files, 2 JSON, 0 tool scripts, imports only `population`/`returns`/`smc_events`. Cheapest possible proof the pattern works.** | `run_section.py --date <d> --check` exit 0 **and** `section_findings` row count > 0 **and** `git diff` shows only the adapter + its callers |
| **2** | **11-12am** | 12 py files, 22 JSON, imports `consumption`/`population`/`smc_events`/`smc_structure` | same gate |
| **3** | **10-11am** | 20 py files, 68 JSON, adds `start_of_hour` (the hard one: `event_phase.py` hardcodes 11:00) | same gate + `start_of_hour` windows parameterized |
| **4** | **07-09am** | 42 py files, 11 JSON but 6 real reads live in `docs/Tutorials/` — the only section with readers | same gate + the 3 tutorial scripts still run |
| **5** | **09-10am** | **hardest: 44 py files, 182 JSON, one 432-line writer (`build_event_data.py`)** | same gate + `PARITY 182/182` |
| **6** | delete | after all five pass, delete the JSON in one commit | `git status` shows only deletions; every section still runs |

**Why 12-1pm first, not 09-10am:** 09-10am is where the 182 files live, so it looks like the place
to start. It is the *worst* place to start — it is the largest and the only one with a monolithic
writer. Proving the template on a 6-file section costs almost nothing and de-risks the other four.

---

## 5. Acceptance for the whole phase

```bash
# 1. layer is real and self-tested
python -m core.store --selftest                        # exit 0

# 2. every section still runs and now reads the DB
for s in 12-1pm 11-12am 10-11am 07-09am 09-10am; do
  python TradingTools/miniend/scripts/${s}_open/run_section.py --date 2026-09-15 --check || exit 1
done

# 3. idempotent: a second run writes no new rows
python -m core.parity --check-idempotent               # "0 new rows"

# 4. parity: the DB reproduces what the JSON said, before deletion
python -m core.parity --all                          # "PARITY OK <n>/<n>"

# 5. nothing outside scope was touched
git status --porcelain -- TradingTools/miniend/scripts/*/pipelines TradingTools/miniend/scripts/*/tools \
  | grep -v store_adapter || echo "scope clean"
```

---

## 6. Risks and kill tests

1. ~~**`12-1pm` may have nothing to store.**~~ **KILL TEST ALREADY RUN — it is a good first step.**
   Measured: 6 py files, 2 pipelines that write, **2 output JSON files in `reports/`
   (`event_1200_events.json` 398,686 B, `event_1200_major_moves.json` 313,022 B)**, 0 tool scripts,
   `run_section.py` itself writes nothing. It has real tool output worth two tables and no
   `event_data/` tree to untangle. **Keep step 1 = 12-1pm.** It is the cleanest possible proof:
   two writers, two tables, no legacy JSON scatter.
2. **`start_of_hour` / `event_phase` hardcode 11:00** (`FLOW_LO/HI=640,660`, `EVENT_MIN=660`).
   Importing them into another section silently measures 10:40–11:27. **Must be parameterized with
   the current values as defaults** before step 3. This is a known landmine, not a guess.
3. **`price_normalizer.py` is the one shared module that writes** (4 write calls, has a `main()`).
   Decide explicitly: does its output go in the DB, or does it stay a CLI? Do not leave it half-migrated.
4. **Idempotency is the whole safety net.** If a re-run changes row counts, the migration is not
   safe to continue. Gate on it every step.
5. **Don't build 11 tables for 5 sections.** Each table needs ≥1 real consumer *now*, or it is
   speculative schema. Add tables when a section needs them, not before.
6. **`market_features_30m` is replaced, not extended** — 255 rows, 5 columns, no OHLC, no per-minute.
   A chart off it is "five aggregates cosplaying as a price chart". Note the real table is
   `market_regime_baselines_30m`; there is no bare `baselines` table.

---

## 7. What this plan deliberately does NOT do

| deferred | why |
|---|---|
| HTML analysis tool (Variant 1/2) | separate decision; its mechanism was only settled by measurement, and it reads this layer — it is a *consumer* of Phase 1 |
| Migrating `findings/*.json` in `07-09am/docs/Tutorials/` | one-off research scripts, not the report path |
| Deleting `section_overlay_…avgvol.html` (4.9 MB) | deletion is a measured step, never a suspicion |
| Touching `replaydata.duckdb` schema | it is ETL-owned; this plan never writes to it |

---

## 8. The one thing to verify before writing code

**`12-1pm` may have nothing to store.** It has 6 py files, no `tools/`, and imports only
`population`/`returns`/`smc_events`. If it produces no tool output worth a table, it is a bad first
step and `11-12am` should go first.

**Cost to check: run it once and count the writes.** That single run decides the migration order,
and it is cheaper than any amount of planning.