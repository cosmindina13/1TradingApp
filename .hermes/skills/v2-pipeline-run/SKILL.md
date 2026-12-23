---
name: v2-pipeline-run
description: "Run the v2 pipeline: section gates, orchestrator, reports."
whenToUse: Load when the user asks to run the full v2 pipeline, a section chain, or re-render reports (run_section.py / orchestrator).
trigger_keywords:
  - "run pipeline"
  - "run daily"
  - "full pipeline"
  - "orchestrator"
  - "run_section"
  - "run_all"
  - "run_reports"
  - "check pipeline"
  - "reports only"
  - "section chain"
  - "run the app"
  - "process session"
  - "refresh data"
section: v2-pipeline-run
contract: .hermes/skills/v2-pipeline-run/SKILL.md
focus_roots:
  - TradingTools v2/scripts/orchestrator
  - TradingTools v2/scripts/sections
  - TradingTools v2/scripts/shared_features
seed_hints:
  - architecture/docs/v2-sections.md
  - TradingTools v2/scripts/orchestrator/run_all.py
  - TradingTools v2/scripts/orchestrator/run_reports.py
  - TradingTools v2/miniend/docs/operations/pipeline.md
seed_protocol: architecture/contracts/SEED_PROTOCOL.md
provenance_source: "project-store: E:/1TradingApp/.hermes/skills"
provenance_version: "1.0"
provenance_verified_utc: "2026-12-20"
---

# v2-pipeline-run — the v2 run-the-thing ladder

The v1 `run-daily` skill ran 6 scripts (`run_daily.py` over `TradingTools/etl/`
and `TradingTools/data/`). That path is frozen reference. In v2 the run surface
is **section-oriented**: six window packages plus the orchestrator.

v1 original preserved at `.hermes/skills/_v1-reference/run-daily/SKILL.md`.

## Before sections: is the day in the DB?

The section chains read `replaydata.duckdb`. If the day's bars are not in the
DB yet, load them first (one command, market-data pipeline):
`.venv/Scripts/python.exe "TradingTools v2/etl/run_replay_pipeline.py" --date <YYYYMMDD>`
(drop the CSV at `data/raw/<YYYYMMDD>.csv`; see `v2-etl` and
`docs/replay-data-pipeline.md`). That is data→DB, not a section run.

## The escalation ladder (stop at first rung that answers)

1. **One section** → `TradingTools v2/scripts/sections/<window>/run_section.py`
   (`--check` verify-only, exit 2 on drift; `--reports-only` re-render from
   existing evidence; `--only <stage>` one stage; `--date`). Read that package's
   `README.md` beside it.
2. **All sections** → the orchestrator in `TradingTools v2/scripts/orchestrator/`
   (`run_all.py`, `run_reports.py`; `run.py` is the dispatcher).
3. **The shared spine** → `TradingTools v2/scripts/shared/`, `scripts/core/`,
   `scripts/shared_features/` (`run_section.py` there is the shared feature runner).

`run_section.py` is the ONLY root entrypoint per section — nothing else is a
sanctioned entry.

## The six windows

`07-09am_open`, `09-10am_open`, `10-11am_open`, `11-12am_open`, `12-1pm_open`,
`1-230pm_open`. Per-window stages, census, chart status and promotion state:
`architecture/docs/v2-sections.md` (the table). Per-window contract skill:
`.hermes/skills/v2-sections/SKILL.md` (one skill for all six windows).

## Rules that still bind

- The v2 area is **UNADOPTED** in `architecture/config/contracts.toml`
  (`v2-miniend` registered, empty ids, no JSON artifacts). `--section v2-miniend`
  exits 2 by design — do not add a schema gate there.
- v2 work never climbs to the v1 `miniend` skill contract for authority.
- `TradingTools v2/data/` is git-ignored output, never an authority.

## Verification

```bash
python "TradingTools v2/scripts/sections/07-09am_open/run_section.py" --check
```
exits 0 when in sync (2 on drift).
