---
name: v2-11-12am-open
description: "Use when in 11:00-12:00 UTC. Run the v2 section chain."
trigger_keywords:
  - "11:00-12:00"
  - "11-12am_open"
  - "v2"
  - "opening"
  - "consumption"
  - "structures"
# nav metadata (navigation engagement — keep)
section: 11-12am_open
contract: .hermes/skills/v2-11-12am-open/SKILL.md
focus_roots:
  - TradingTools v2/scripts/sections/11-12am_open
seed_hints:
  - TradingTools v2/scripts/sections/11-12am_open/run_section.py
  - TradingTools v2/scripts/sections/11-12am_open/README.md
  - TradingTools v2/scripts/sections/11-12am_open/docs/EVENT_INVENTORY.md
seed_protocol: architecture/contracts/SEED_PROTOCOL.md
provenance_source: "project-store: E:/1TradingApp/.hermes/skills"
provenance_version: "1.0"
provenance_verified_utc: "2026-12-20"
---

# v2-11-12am-open

**This contract is derived from `architecture/docs/v2-sections.md`; the v2 area is REGISTERED UNADOPTED in `architecture/config/contracts.toml` and emits NO JSON evidence artifacts — do not add a schema gate.**

## Contract

### Purpose

Five event families at the 11:00 event — opening shape, ladder, SMC (did the trend keep going or turn), consumption (is the move given back / does it try again), structures (BOX / V / direction — SMC decides). Window 11:00-12:00 UTC, 60 bars/date.

### Owns

- `TradingTools v2/scripts/sections/11-12am_open/` — its `run_section.py` chain and its 6 stages: `opening`, `consumption`, `structures`, `smc`, `ladder`, `ladder_ab`.
- Its chart folder (census `chart_dir=true`, status `payload_emitter`): source `11-12am_open/chart/build_1110_payload.py` — same 16-key `miniend.chart_payload/1`; measured 2026-11-16: 122.5 KB, 1072 family-tagged markers, 5 bands, 81 in-window spikes over 17 sessions.
- Section census (pipeline/tool/renderer/report/finding/test): 6/1/1/7/22/0 (zero test files — D6). `promotion.promoted = true` (the section pipeline gate, not the adoption gate).

### Does Not Own

- The shared spine (`scripts/shared/`, `scripts/core/`, `scripts/charttools/`, `scripts/_shared/payload_core.py`, `scripts/_bootstrap.py`) or the other five v2 sections.
- `historicaldata.duckdb` — NOT used by this section.
- The v1 `miniend` skill contract; v2 work never climbs to it for authority.
- Artifact-contract adoption: the v2 area is REGISTERED UNADOPTED in `architecture/config/contracts.toml` (no schema gate).

### Data authority

| Need | Authority | Rule |
|---|---|---|
| Market data | `replaydata.duckdb`, `bars_1min` | Named in v2-sections.md; `historicaldata.duckdb` is NOT used. |
| Section evidence | Section `findings/` (22 finding files per census) + rendered MD in `reports/` | Layout detail not recorded in v2-sections.md; rendered reports in `reports/`, evidence honest. |
| Chart payload | `11-12am_open/chart/build_1110_payload.py` | Same 16-key `miniend.chart_payload/1`. |

Evidence is DuckDB rows + rendered MD, no JSON artifacts; no schema gate exists for the v2 area (registered unadopted).

### Entry points

- `run_section.py` — the ONLY root entrypoint. Flags: `--date`, `--only <stage>`, `--reports-only`, `--check` (verify only, exit 2 on drift).
- Stages (6, `STAGES` insertion order): `opening`, `consumption`, `structures`, `smc`, `ladder`, `ladder_ab`.

### Invariants

- UTC-only times, taken literally; never convert to ET.
- Half-open windows `[lo, hi)`.
- Evidence vs projection: section evidence is the authority, `reports/*` are a projection.
- Never edit reports as input — regenerate with `run_section.py`.
- "NOTHING HERE IS CALIBRATED" — every threshold is a first estimate, n < 30.
- Do not add a schema gate: v2 is registered unadopted and emits no JSON evidence artifacts.

### Verification

```
python "TradingTools v2/scripts/sections/11-12am_open/run_section.py" --check
```

`--check` verifies only and exits 2 on drift.
