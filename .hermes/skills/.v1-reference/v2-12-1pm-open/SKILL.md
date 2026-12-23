---
name: v2-12-1pm-open
description: "Use when in 12:00-13:00 UTC. Run the v2 section chain."
trigger_keywords:
  - "12:00-13:00"
  - "12-1pm_open"
  - "v2"
  - "events"
  - "moves"
# nav metadata (navigation engagement — keep)
section: 12-1pm_open
contract: .hermes/skills/v2-12-1pm-open/SKILL.md
focus_roots:
  - TradingTools v2/scripts/sections/12-1pm_open
seed_hints:
  - TradingTools v2/scripts/sections/12-1pm_open/run_section.py
  - TradingTools v2/scripts/sections/12-1pm_open/README.md
  - TradingTools v2/scripts/sections/12-1pm_open/docs/EVENT_INVENTORY.md
seed_protocol: architecture/contracts/SEED_PROTOCOL.md
provenance_source: "project-store: E:/1TradingApp/.hermes/skills"
provenance_version: "1.0"
provenance_verified_utc: "2026-12-20"
---

# v2-12-1pm-open

**This contract is derived from `architecture/docs/v2-sections.md`; the v2 area is REGISTERED UNADOPTED in `architecture/config/contracts.toml` and emits NO JSON evidence artifacts — do not add a schema gate.**

## Contract

### Purpose

Two tools: `event_1200_major_moves` (LARGE 12:00-13:00 moves, which way, and when one is concluded — the 40% rule) and `event_1200_events` (opening V, the section reversal, the 12:45 close, direction-free census, containment). Window 12:00-13:00 UTC, 60 bars/date.

### Owns

- `TradingTools v2/scripts/sections/12-1pm_open/` — its `run_section.py` chain and its 2 stages: `events`, `moves`. README declares the section `SECTION COMPLETE`, checkpointed 2026-09-29.
- Its chart folder (census `chart_dir=true`, status `payload_emitter`): source `12-1pm_open/chart/build_1200_payload.py` — its meta note calls it `REFERENCE IMPLEMENTATION`, "the pattern the other four sections copy".
- Section census (pipeline/tool/renderer/report/finding/test): 3/0/2/2/0/2 (`findings_files = 0`, `tool_modules = 0` — the census counts files in the named directories, D5). `promotion.promoted = true` (the section pipeline gate, not the adoption gate).

### Does Not Own

- The shared spine (`scripts/shared/`, `scripts/core/`, `scripts/charttools/`, `scripts/_shared/payload_core.py`, `scripts/_bootstrap.py`) or the other five v2 sections.
- The v1 `miniend` skill contract; v2 work never climbs to it for authority.
- Artifact-contract adoption: the v2 area is REGISTERED UNADOPTED in `architecture/config/contracts.toml` (no schema gate).

### Data authority

| Need | Authority | Rule |
|---|---|---|
| Section evidence | Section `findings/` (0 files per census) + rendered MD in `reports/` | DB/table not named in v2-sections.md; rendered reports in `reports/`, evidence honest. |
| Chart payload | `12-1pm_open/chart/build_1200_payload.py` | `payload_emitter`, `chart_dir=true`; `REFERENCE IMPLEMENTATION`. |

Evidence is DuckDB rows + rendered MD, no JSON artifacts; no schema gate exists for the v2 area (registered unadopted).

### Entry points

- `run_section.py` — the ONLY root entrypoint. Flags: `--date`, `--only <stage>`, `--reports-only`, `--check` (verify only, exit 2 on drift).
- Stages (2, `STAGES` insertion order): `events`, `moves`.

### Invariants

- UTC-only times, taken literally; never convert to ET.
- Half-open windows `[lo, hi)`.
- Evidence vs projection: section evidence is the authority, `reports/*` are a projection.
- Never edit reports as input — regenerate with `run_section.py`.
- A zero is a result: census zeros (D5) do not mean the section is incomplete.
- Do not add a schema gate: v2 is registered unadopted and emits no JSON evidence artifacts.

### Verification

```
python "TradingTools v2/scripts/sections/12-1pm_open/run_section.py" --check
```

`--check` verifies only and exits 2 on drift.
