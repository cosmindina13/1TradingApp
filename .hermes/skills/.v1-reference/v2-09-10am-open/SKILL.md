---
name: v2-09-10am-open
description: "Use when in 09:00-10:00 UTC. Run the v2 section chain."
trigger_keywords:
  - "09:00-10:00"
  - "09-10am_open"
  - "v2"
  - "build"
  - "volume_context"
  - "outcomes"
# nav metadata (navigation engagement — keep)
section: 09-10am_open
contract: .hermes/skills/v2-09-10am-open/SKILL.md
focus_roots:
  - TradingTools v2/scripts/sections/09-10am_open
seed_hints:
  - TradingTools v2/scripts/sections/09-10am_open/run_section.py
  - TradingTools v2/scripts/sections/09-10am_open/README.md
  - TradingTools v2/scripts/sections/09-10am_open/docs/REPORT_INDEX.md
seed_protocol: architecture/contracts/SEED_PROTOCOL.md
provenance_source: "project-store: E:/1TradingApp/.hermes/skills"
provenance_version: "1.0"
provenance_verified_utc: "2026-12-20"
---

# v2-09-10am-open

**This contract is derived from `architecture/docs/v2-sections.md`; the v2 area is REGISTERED UNADOPTED in `architecture/config/contracts.toml` and emits NO JSON evidence artifacts — do not add a schema gate.**

## Contract

### Purpose

Detects and measures recurring market structure in the 09:00-10:00 UTC window on NQ (90 bars/date). Population: 20 candidate dates, 17 usable sessions (2026-07-31 / 08-05 / 08-11 are overnight-rollover days with no intraday session — excluded, never called missing).

### Owns

- `TradingTools v2/scripts/sections/09-10am_open/` — its `run_section.py` chain and its 3 stages: `build`, `volume_context`, `outcomes`.
- Section census (pipeline/tool/renderer/report/finding/test): 6/6/8/8/5/5. `promotion.promoted = true` (the section pipeline gate, not the adoption gate).
- Chart status `payload_emitter` with `chart_dir=false` — the section owns NO chart folder and NO html; the emitter lives at `charttools/sections/09-10am_open/build_0910_payload.py` (window 08:45-10:15, 90 bars = 60 section minutes + 2x15 buffer, bands read from DuckDB `section_findings`).

### Does Not Own

- Any chart folder or html (`chart_dir=false`); the global chart page is `charttools/pages/spike_chart.html`.
- The shared spine (`scripts/shared/`, `scripts/core/`, `scripts/charttools/`, `scripts/_shared/payload_core.py`, `scripts/_bootstrap.py`) or the other five v2 sections.
- The v1 `miniend` skill contract; v2 work never climbs to it for authority.
- Artifact-contract adoption: the v2 area is REGISTERED UNADOPTED in `architecture/config/contracts.toml` (no schema gate; D3: promotion != adoption).

### Data authority

| Need | Authority | Rule |
|---|---|---|
| Section evidence | `global_processed.duckdb` → `section_findings` (`section_id='09-10am_open'`) | Per-date family payloads in DuckDB; no JSON artifacts. |
| Section reports | `reports/` | Rendered reports; never an input, never hand-edited. |
| Chart payload | `charttools/sections/09-10am_open/build_0910_payload.py` | Payload emitter only; bands read from DuckDB `section_findings`. |

Evidence is DuckDB rows + rendered MD, no JSON artifacts; no schema gate exists for the v2 area (registered unadopted).

### Entry points

- `run_section.py` — the ONLY root entrypoint. Flags: `--all`, `--date`, `--reports-only`, `--check` (verify only, writes nothing), `--only <stage>`, `--skip-check` (`--all` and `--date` are a mutually-exclusive group).
- Stages (3, `STAGES` insertion order): `build`, `volume_context`, `outcomes`.

### Invariants

- UTC-only times, taken literally; never convert to ET.
- Half-open windows `[lo, hi)`.
- Evidence vs projection: DuckDB `section_findings` rows are the evidence authority, `reports/*` are a projection.
- Never edit reports as input — regenerate with `run_section.py`.
- 17 usable of 20 candidate dates; rollover days excluded, never called missing.
- Promotion and adoption are two different gates (D3); state both, never merge them.
- Do not add a schema gate: v2 is registered unadopted and emits no JSON evidence artifacts.

### Verification

```
python "TradingTools v2/scripts/sections/09-10am_open/run_section.py" --check
```

`--check` verifies only, writes nothing, exits 2 on drift.
