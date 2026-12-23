---
name: v2-project-structure
description: "Bootstrap for 1TradingApp v2 paths, sections, data sources."
whenToUse: Load before any filesystem navigation when a 1TradingApp task needs a canonical v2 path, data source, or section route.
trigger_keywords:
  - "architecture"
  - "project structure"
  - "v2 structure"
  - "section contract"
  - "project navigation"
  - "component map"
  - "where is"
  - "which file"
  - "data source"
  - "nav"
section: v2-project-structure
contract: .hermes/skills/v2-project-structure/SKILL.md
focus_roots:
  - architecture/docs
  - TradingTools v2
seed_hints:
  - architecture/ARCHITECTURE.md
  - architecture/docs/v2-navigation.md
  - architecture/docs/v2-map.md
  - architecture/docs/v2-sections.md
  - TradingTools v2/_paths.py
seed_protocol: architecture/contracts/SEED_PROTOCOL.md
provenance_source: "project-store: E:/1TradingApp/.hermes/skills"
provenance_version: "1.0"
provenance_verified_utc: "2026-12-20"
---

# v2-project-structure — the v2 navigation bootstrap

The v1 `project-structure` skill routed by section names that exist only in the
v1 tree (`nav.py --section miniend` etc. — `architecture/config/contracts.toml`
still registers v1 sections). In v2 the map is `architecture/docs/v2-*.md`.

v1 original preserved at `.hermes/skills/_v1-reference/project-structure/SKILL.md`.

## Escalation ladder (stop at the first rung that answers)

1. **`architecture/docs/v2-navigation.md`** — the v2 entry point: decision tree
   (run a section, find a report, what is frozen, what is not built, per-section
   contract, whole-area map, miniend docs, canonical plan).
2. **`architecture/docs/v2-sections.md`** — the six-window table (window, stages,
   census, chart, promotion) — the nearest thing to a per-section contract.
3. **`architecture/docs/v2-map.md`** — the whole-area map (nodes + evidence).
4. **`architecture/ARCHITECTURE.md`** — canonical navigation surface.

## The paths you will actually need

| Need | Path |
|---|---|
| Run one section | `TradingTools v2/scripts/sections/<window>/run_section.py` |
| DB resolver (only absolute-path file) | `TradingTools v2/_paths.py` |
| Canonical DBs | `TradingTools v2/data/duckdb/` |
| Orchestrator | `TradingTools v2/scripts/orchestrator/` |
| Shared spine | `TradingTools v2/scripts/{shared,core,shared_features}/` |
| Section docs | per package `README.md` + `docs/` |
| Miniend docs home | `TradingTools v2/miniend/docs/INDEX.md` |
| Canonical plan | `TradingTools v2/Plans/Approved plan (not started)/Trading PRODUCTION/S1_FINAL.md` |
| Frozen tree check | `TradingTools v2/root_manifest.json` + `tests/test_tree_frozen.py` |

## Rules

- `TradingTools v2/data/` is git-ignored output, never an authority.
- The v2 area is UNADOPTED in `architecture/config/contracts.toml` — no JSON
  schema gate for v2.
- v2 work never climbs to v1 `miniend` skill contract for authority.
- v1 tree (`TradingTools/`) is a frozen read-only archive.

## Verification

```bash
python "E:/1TradingApp/.venv/Scripts/python.exe" "E:/1TradingApp/architecture/tools/validate_artifact.py" --list
```
