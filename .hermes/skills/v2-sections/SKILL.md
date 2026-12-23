---
name: v2-sections
description: "Run any v2 section chain (six NQ windows, run_section.py)."
whenToUse: Load when a task targets one of the six TradingTools v2 time-window sections (07-09am_open … 1-230pm_open) — run its chain, read its reports, or check its contract.
trigger_keywords:
  - "section chain"
  - "run_section"
  - "v2 section"
  - "07-09am_open"
  - "09-10am_open"
  - "10-11am_open"
  - "11-12am_open"
  - "12-1pm_open"
  - "1-230pm_open"
  - "nq window"
  - "v2-sections"
section: v2-sections
contract: .hermes/skills/v2-sections/SKILL.md
focus_roots:
  - TradingTools v2/scripts/sections
  - TradingTools v2/scripts/shared
  - TradingTools v2/scripts/core
seed_hints:
  - architecture/docs/v2-sections.md
  - TradingTools v2/scripts/sections/07-09am_open/run_section.py
  - TradingTools v2/scripts/sections/07-09am_open/README.md
  - TradingTools v2/scripts/sections/12-1pm_open/README.md
seed_protocol: architecture/contracts/SEED_PROTOCOL.md
provenance_source: "project-store: E:/1TradingApp/.hermes/skills"
provenance_version: "1.0"
provenance_verified_utc: "2026-12-20"
---

# v2-sections — the six v2 section links

**Source of truth for everything below: `architecture/docs/v2-sections.md`** (window, stages,
census, chart, promotion per section) + each section's own `README.md` and `docs/`
(`REPORT_INDEX.md` / `EVENT_INVENTORY.md` / `INVENTORY.md`). Read those; this skill is the
route, not the record.

**The v2 area is REGISTERED UNADOPTED in `architecture/config/contracts.toml`** (empty
`[sections."v2-miniend"]`, no JSON evidence artifacts). Do NOT add a schema gate for it —
`--section v2-miniend` exits 2 by design.

## The six windows (one row each — details live in v2-sections.md)

| Section | UTC window | bars/date | Stages | `chart_dir` |
|---|---|---|---|---|
| `07-09am_open` | 07:00-09:00 | 150 | 11 — scan, study_tools, soh, opening_shape, pre_london, opening, coverage, spike_recurrence, smc_events, event_phase, legs | true |
| `09-10am_open` | 09:00-10:00 | 90 | 3 — build, volume_context, outcomes | false |
| `10-11am_open` | 10:00-11:00 | 60 | 5 — length, phase, shapes, late_hour, start_of_hour | true |
| `11-12am_open` | 11:00-12:00 | 60 | 6 — opening, consumption, structures, smc, ladder, ladder_ab | true |
| `12-1pm_open` | 12:00-13:00 | 60 | 2 — events, moves | true |
| `1-230pm_open` | 13:00-14:30 | 90 | 1 — build | true |

All six: `promotion.promoted = true`, `time_basis` UTC, `instrument` NQ, `resolution` 1min.
Two DIFFERENT gates — **"promoted" (section pipeline) ≠ "adopted" (artifact contract)**; state
both, never merge. (`12-1pm_open` is the declared REFERENCE IMPLEMENTATION; `10-11am_open`
declares 5 stages but `STAGES` carries 7 keys — `shapes_1min`/`shapes_15sec` reuse `shapes`.)

## Running one section

```bash
python "TradingTools v2/scripts/sections/<window>/run_section.py" --check
# other flags: --date, --only <stage>, --reports-only, --all (where declared), --skip-check
```

`run_section.py` is the **ONLY root entrypoint** in the package. `--check` verifies only and
exits 2 on drift. Read that package's `README.md` beside it for its exact flags (they differ:
e.g. `09-10am_open` has `--all`/`--skip-check`).

Per-section evidence/report homes: `findings/` = evidence, `reports/` = rendered output
(never an input), `chart/` = payload emitter (or `charttools/sections/<win>/build_*_payload.py`
when `chart_dir=false`). Charts all render through `charttools/pages/spike_chart.html`.

## Invariants (all six)

- UTC-only times, taken literally; never convert to ET. Half-open windows `[lo, hi)`.
- Prices in POINTS, thresholds in TICKS.
- Evidence vs projection: `findings/` is the evidence authority, `reports/*` is a projection.
- Never edit reports (or the evidence they render) as input — regenerate with `run_section.py`.
- Do NOT add a schema gate: v2 is registered unadopted and emits no JSON evidence artifacts.

## Does not own

- The shared spine: `scripts/shared/`, `scripts/core/`, `scripts/charttools/`,
  `scripts/_shared/payload_core.py`, `scripts/_bootstrap.py`.
- The v1 `miniend` contract (v2 never climbs to it for authority) — load `v2-miniend` for v2 queries.
- Cross-section pipeline runs → `v2-pipeline-run`; ETL → `v2-etl`; navigation → `v2-project-structure`.

## Verification

```bash
python "TradingTools v2/scripts/sections/<window>/run_section.py" --check   # exit 0 = in sync
```
