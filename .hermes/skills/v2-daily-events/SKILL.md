---
name: v2-daily-events
description: "v2 NQ event detection: resistance, buildup, sell-off windows."
whenToUse: Load when a task asks to detect or explain daily NQ events (pre-London resistance, buildup, sell-off, liquidity trap) in TradingTools v2 sections.
trigger_keywords:
  - "pre-london"
  - "liquidity trap"
  - "resistance tag"
  - "coordinated sell"
  - "pre-london pattern"
  - "NQ pre-london"
  - "buildup"
  - "sell-off"
  - "event detection"
  - "french market"
  - "london opening"
section: v2-daily-events
contract: .hermes/skills/v2-daily-events/SKILL.md
focus_roots:
  - TradingTools v2/scripts/sections
  - TradingTools v2/scripts/pipeline/_shared
  - TradingTools v2/scripts/shared_features
seed_hints:
  - architecture/docs/v2-sections.md
  - TradingTools v2/scripts/pipeline/_shared/event_specs.py
  - TradingTools v2/scripts/sections/09-10am_open/README.md
  - TradingTools v2/scripts/sections/07-09am_open/README.md
seed_protocol: architecture/contracts/SEED_PROTOCOL.md
provenance_source: "project-store: E:/1TradingApp/.hermes/skills"
provenance_version: "1.0"
provenance_verified_utc: "2026-12-20"
---

# v2-daily-events — v2 event detection

The v1 `daily-events` skill named concrete scripts under
`TradingTools/miniend/scripts/09-10am_open/tools/` etc. In v2 the same event
detectors live in the **section packages** under
`TradingTools v2/scripts/sections/<window>/pipelines/`.

v1 original preserved at `.hermes/skills/_v1-reference/daily-events/SKILL.md`
(its `references/operational.md` and `quick-checklist.md` still describe the v1
script names).

## Where the detectors are now

| Event / concept | v2 home |
|---|---|
| Shared event specs / thresholds | `TradingTools v2/scripts/pipeline/_shared/event_specs.py` |
| Pre-London / French market (07-09) | `TradingTools v2/scripts/sections/07-09am_open/` (`tools/`, `pipelines/`) |
| London opening (09-10) | `TradingTools v2/scripts/sections/09-10am_open/` (`tools/event_london_opening.py`) |
| Buildup / phase / transitions | `TradingTools v2/scripts/shared_features/` (`features.py`, `grading.py`, `transitions.py`, `nulls.py`) |

## The sell-gate constant (do NOT flatten it — S6 D16)

Two events, two values, both correct:
- **Pre-London** `event_french_market_v4.py` → `SELL_BAR_VOL_RATIO_MIN = 1.5`
  (over 06:45–07:50, vs whole-buildup average)
- **London Open** `event_london_opening.py` → `2.0` (over 08:45–09:15, sell to 09:35,
  vs trailing 10 bars)

Never copy one value into the other window.

## Rules of the road

- Windows are half-open `[lo, hi)`, UTC. Prices in POINTS, thresholds in TICKS.
- A zero is a result, never an invented window.
- Per-section contract: load `v2-sections` (one skill for all six windows).

## Verification

```bash
python "TradingTools v2/scripts/sections/07-09am_open/run_section.py" --check
```
and the corresponding section for any event you touch.
