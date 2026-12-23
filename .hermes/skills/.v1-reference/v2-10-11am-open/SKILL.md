---
name: v2-10-11am-open
description: "Use when in 10:00-11:00 UTC. Run the v2 section chain."
trigger_keywords:
  - "10:00-11:00"
  - "10-11am_open"
  - "v2"
  - "length"
  - "phase"
  - "shapes"
# nav metadata (navigation engagement — keep)
section: 10-11am_open
contract: .hermes/skills/v2-10-11am-open/SKILL.md
focus_roots:
  - TradingTools v2/scripts/sections/10-11am_open
seed_hints:
  - TradingTools v2/scripts/sections/10-11am_open/run_section.py
  - TradingTools v2/scripts/sections/10-11am_open/README.md
  - TradingTools v2/scripts/sections/10-11am_open/docs/REPORT_INDEX.md
seed_protocol: architecture/contracts/SEED_PROTOCOL.md
provenance_source: "project-store: E:/1TradingApp/.hermes/skills"
provenance_version: "1.0"
provenance_verified_utc: "2026-12-20"
---

# v2-10-11am-open

**This contract is derived from `architecture/docs/v2-sections.md`; the v2 area is REGISTERED UNADOPTED in `architecture/config/contracts.toml` and emits NO JSON evidence artifacts — do not add a schema gate.**

## Contract

### Purpose

Detects and measures recurring market structure on NQ in the 10:00-11:00 UTC window (60 bars/date; meta wins over the README's stale 09:45-11:15 claim — D2). 17 usable sessions of 20 candidates.

### Owns

- `TradingTools v2/scripts/sections/10-11am_open/` — its `run_section.py` chain and its 5 declared stages: `length`, `phase`, `shapes`, `late_hour`, `start_of_hour` (the runner's `STAGES` carries 7 keys — `shapes_1min` and `shapes_15sec` are two extra invocations of the same `shapes` tool, D9).
- Its chart folder (census `chart_dir=true`, status `payload_emitter`): source `charttools/sections/10-11am_open/build_1010_payload.py` — window 10:00-11:00 UTC (60 bars, no buffer), bands read from the section's own findings at runtime; measured 2026-11-29: 20.7 KB payload, 6 bands, 17 series.
- Section census (pipeline/tool/renderer/report/finding/test): 3/6/2/3/60/5. `promotion.promoted = true` (the section pipeline gate, not the adoption gate).

### Does Not Own

- The shared spine (`scripts/shared/`, `scripts/core/`, `scripts/charttools/`, `scripts/_shared/payload_core.py`, `scripts/_bootstrap.py`) or the other five v2 sections.
- The v1 `miniend` skill contract; v2 work never climbs to it for authority.
- Artifact-contract adoption: the v2 area is REGISTERED UNADOPTED in `architecture/config/contracts.toml` (no schema gate).

### Data authority

| Need | Authority | Rule |
|---|---|---|
| Section evidence (shapes, length, phase) | JSON under `findings/` | Evidence; never hand-edited. |
| Section evidence (late hour, market movement, resistance outcome) | JSON under `context/findings/` | Evidence; never hand-edited. |
| Section reports | `reports/` | Rendered reports; never an input, never hand-edited. |
| Chart payload | `charttools/sections/10-11am_open/build_1010_payload.py` | Bands read from the section's own findings at runtime; measured 2026-11-29: 20.7 KB payload, 6 bands, 17 series. |

Evidence is DuckDB rows + rendered MD, no JSON artifacts; no schema gate exists for the v2 area (registered unadopted).

### Entry points

- `run_section.py` — the ONLY root entrypoint. Flags: `--date`, `--only <stage>`, `--reports-only`, `--all`, `--check` (verify only, exit 2 on drift).
- Stages (5 declared): `length`, `phase`, `shapes`, `late_hour`, `start_of_hour`; runner `STAGES` additionally runs `shapes_1min`, `shapes_15sec` (D9).

### Invariants

- UTC-only times, taken literally; never convert to ET.
- Half-open windows `[lo, hi)`; the window is 10:00-11:00 UTC (meta wins, D2).
- Evidence vs projection: `findings/` + `context/findings/` JSON is the evidence, `reports/*` are a projection.
- Never edit reports (or the JSON they are rendered from) as input — regenerate with `run_section.py`.
- Do not add a schema gate: v2 is registered unadopted and emits no JSON evidence artifacts.

### Verification

```
python "TradingTools v2/scripts/sections/10-11am_open/run_section.py" --check
```

`--check` verifies only and exits 2 on drift.
