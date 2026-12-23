---
name: v2-07-09am-open
description: "Use when in 07:00-09:00 UTC. Run the v2 section chain."
trigger_keywords:
  - "07:00-09:00"
  - "07-09am_open"
  - "v2"
  - "opening"
  - "soh"
  - "legs"
# nav metadata (navigation engagement — keep)
section: 07-09am_open
contract: .hermes/skills/v2-07-09am-open/SKILL.md
focus_roots:
  - TradingTools v2/scripts/sections/07-09am_open
seed_hints:
  - TradingTools v2/scripts/sections/07-09am_open/run_section.py
  - TradingTools v2/scripts/sections/07-09am_open/README.md
  - TradingTools v2/scripts/sections/07-09am_open/docs/REPORT_INDEX.md
seed_protocol: architecture/contracts/SEED_PROTOCOL.md
provenance_source: "project-store: E:/1TradingApp/.hermes/skills"
provenance_version: "1.0"
provenance_verified_utc: "2026-12-20"
---

# v2-07-09am-open

**This contract is derived from `architecture/docs/v2-sections.md`; the v2 area is REGISTERED UNADOPTED in `architecture/config/contracts.toml` and emits NO JSON evidence artifacts — do not add a schema gate.**

## Contract

### Purpose

The quiet 7-9am NQ section: nominal 07:00-09:00 UTC, measured 06:45-09:15 UTC with a 15-minute buffer on each side (150 bars/date).

### Owns

- `TradingTools v2/scripts/sections/07-09am_open/` — its `run_section.py` chain and its 11 stages: `scan`, `study_tools`, `soh`, `opening_shape`, `pre_london`, `opening`, `coverage`, `spike_recurrence`, `smc_events`, `event_phase`, `legs`.
- Its chart folder (census `chart_dir=true`, status `payload_emitter`): source `07-09am_open/chart/build_0700_payload.py` — window widened to 06:45-09:15 UTC (150 bars) with buffer dots, rendered by `charttools/pages/spike_chart.html`.
- Section census (pipeline/tool/renderer/report/finding/test): 10/5/8/9/11/2. `promotion.promoted = true` (the section pipeline gate, not the adoption gate).

### Does Not Own

- The shared spine (`scripts/shared/`, `scripts/core/`, `scripts/charttools/`, `scripts/_shared/payload_core.py`, `scripts/_bootstrap.py`) or the other five v2 sections.
- The v1 `miniend` skill contract; v2 work never climbs to it for authority.
- Artifact-contract adoption: the v2 area is REGISTERED UNADOPTED in `architecture/config/contracts.toml` (no schema gate).

### Data authority

| Need | Authority | Rule |
|---|---|---|
| Section evidence | `findings/07-09am_scan.json` | Evidence authority; every `reports/*` is a projection. |
| Section reports | `reports/` | Rendered reports; never an input, never hand-edited. |
| Chart payload | `07-09am_open/chart/build_0700_payload.py` → `charttools/pages/spike_chart.html` | Payload and feature list only, never a page. |

Evidence is DuckDB rows + rendered MD, no JSON artifacts; no schema gate exists for the v2 area (registered unadopted).

### Entry points

- `run_section.py` — the ONLY root entrypoint. Flags: `--check` (verify only, exit 2 on drift), `--reports-only`, `--only <stage>`, `--date`.
- Stages (11, `STAGES` insertion order): `scan`, `study_tools`, `soh`, `opening_shape`, `pre_london`, `opening`, `coverage`, `spike_recurrence`, `smc_events`, `event_phase`, `legs`.

### Invariants

- UTC-only times, taken literally; never convert to ET.
- Half-open windows `[lo, hi)`; prices in POINTS, thresholds in TICKS.
- Evidence vs projection: `findings/07-09am_scan.json` is the evidence authority, every `reports/*` is a projection.
- Never edit reports (or the evidence they render) as input — regenerate with `run_section.py`.
- Do not add a schema gate: v2 is registered unadopted and emits no JSON evidence artifacts.

### Verification

```
python "TradingTools v2/scripts/sections/07-09am_open/run_section.py" --check
```

`--check` verifies only and exits 2 on drift.
