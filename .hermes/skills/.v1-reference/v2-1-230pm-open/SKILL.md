---
name: v2-1-230pm-open
description: "Use when in 13:00-14:30 UTC. Run the v2 section chain."
trigger_keywords:
  - "13:00-14:30"
  - "1-230pm_open"
  - "v2"
  - "build"
# nav metadata (navigation engagement — keep)
section: 1-230pm_open
contract: .hermes/skills/v2-1-230pm-open/SKILL.md
focus_roots:
  - TradingTools v2/scripts/sections/1-230pm_open
seed_hints:
  - TradingTools v2/scripts/sections/1-230pm_open/run_section.py
  - TradingTools v2/scripts/sections/1-230pm_open/README.md
  - TradingTools v2/scripts/sections/1-230pm_open/docs/INVENTORY.md
seed_protocol: architecture/contracts/SEED_PROTOCOL.md
provenance_source: "project-store: E:/1TradingApp/.hermes/skills"
provenance_version: "1.0"
provenance_verified_utc: "2026-12-20"
---

# v2-1-230pm-open

**This contract is derived from `architecture/docs/v2-sections.md`; the v2 area is REGISTERED UNADOPTED in `architecture/config/contracts.toml` and emits NO JSON evidence artifacts — do not add a schema gate.**

## Contract

### Purpose

Window 13:00-14:30 UTC, 90 bars, half-open `[13:00, 14:30)`; "a session that returns 89 is short, not one minute of noise". One stage (`build`) producing normalized per-session evidence + `event_data/manifest.json`.

### Owns

- `TradingTools v2/scripts/sections/1-230pm_open/` — its `run_section.py` chain and its 1 stage: `build` (README's "6 keys" is stale — meta wins, D1), which maps to `pipelines/build_event_data.py` and outputs `event_data/normalized`, `event_data/manifest.json`.
- Its chart folder (census `chart_dir=true`, status `payload_emitter`): sources `chart/build_1230_chart.py` (208 lines), `build_section_chart.py`, `render_report_html.py` — emits the 10-key miniend.chart payload (25,084 B) AND still builds the legacy plotly page.
- Section census (pipeline/tool/renderer/report/finding/test): 1/0/1/4/17/2. `promotion.promoted = true` (the section pipeline gate, not the adoption gate).

### Does Not Own

- The shared spine (`scripts/shared/`, `scripts/core/`, `scripts/charttools/`, `scripts/_shared/payload_core.py`, `scripts/_bootstrap.py`) or the other five v2 sections.
- The v1 `miniend` skill contract; v2 work never climbs to it for authority.
- Artifact-contract adoption: the v2 area is REGISTERED UNADOPTED in `architecture/config/contracts.toml` (no schema gate).

### Data authority

| Need | Authority | Rule |
|---|---|---|
| Section evidence | `event_data/normalized`, `event_data/manifest.json` (and `findings/`, 17 files per census) | DB/table not named in v2-sections.md. |
| Section reports | `reports/` | Rendered reports; never an input, never hand-edited. |
| Chart payload | `chart/build_1230_chart.py`, `build_section_chart.py`, `render_report_html.py` | Emits the 10-key miniend.chart payload (25,084 B) and still builds the legacy plotly page. |

Evidence is DuckDB rows + rendered MD, no JSON artifacts; no schema gate exists for the v2 area (registered unadopted).

### Entry points

- `run_section.py` — the ONLY root entrypoint. Flags: `--all`, `--date`, `--reports-only`, `--check` (verify only, writes nothing), `--only <stage>`, `--skip-check` (`--all` and `--date` are a mutually-exclusive group).
- Stages (1): `build`.

### Invariants

- UTC-only times, taken literally; never convert to ET.
- Half-open windows `[13:00, 14:30)`; a session that returns 89 bars is short, not one minute of noise.
- Evidence vs projection: `event_data/` evidence is the authority, `reports/*` are a projection.
- Never edit reports as input — regenerate with `run_section.py`.
- Do not add a schema gate: v2 is registered unadopted and emits no JSON evidence artifacts.

### Verification

```
python "TradingTools v2/scripts/sections/1-230pm_open/run_section.py" --check
```

`--check` verifies only, writes nothing, exits 2 on drift.
