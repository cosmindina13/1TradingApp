---
name: project-structure
description: "Bootstrap for 1TradingApp paths and section routes."
whenToUse: Load before any filesystem navigation when a 1TradingApp task needs a canonical path, data source, or section route.
trigger_keywords:
  - architecture
  - project structure
  - section contract
  - project navigation
  - component map
  - where is
  - focus map
  - nav
  - which file
  - data source
provenance_source: "project-store: E:/1TradingApp/.hermes/skills"
provenance_version: "2.0"
provenance_verified_utc: "2026-12-09"
---

# Project Architecture Router (Navigation Bootstrap)

This is the single bootstrap for 1TradingApp navigation. Reach for it **first** —
before `find`, `grep`, or a directory scan. For a 1TradingApp task the answer is
almost always a *known section's* canonical path and data source, and `nav.py`
returns that in one call from the loaded contract. Searching when the contract
already names the path is wasted turns.

## Escalation Ladder (stop at the first rung that answers)

1. **This skill + `nav.py`.** Run the one command below. It resolves canonical
   paths/data for a section, and can add a bounded focus map. Covers ~all routing.
2. **`architecture/ARCHITECTURE.md` + the section's `## Contract`.** Read these only
   when the command's result is ambiguous or the section is unclear. The contract
   is the section authority: ownership, data authority, entry points, invariants.
3. **Last resort — craft a custom solution.** A bounded `--seed` focus map, then
   a targeted read of the exact source. Never broaden an empty result into a
   full-project scan; if the path is genuinely unknown, say so.

## The One Command

```bash
"E:/1TradingApp/.venv/Scripts/python.exe" \
  "E:/1TradingApp/architecture/tools/nav.py" --section miniend
```

Sections: `daily-events`, `db-data-pipeline`, `miniend`, `raccoon-coach`.

Flags (all compose — one call, never 20 variants):

| Flag | Effect |
|---|---|
| `--section <name>` | Resolve canonical paths/data for one section |
| `--all-sections` | Resolve all four sections |
| `--map` | Also generate a bounded focus map |
| `--seed <path>` | Seed path/symbol for the focus map (repeatable) |
| `--max-files <n>` | Focus-map file cap (default 12) |
| `--format <markdown\|json>` | Focus-map output format (default markdown) |
| `--output <path>` | Override focus-map output path |
| `--refresh` | Force-refresh the resolver cache |
| `--strict` | Strict resolver fingerprinting |

Common combos:

```bash
# resolve one section
nav.py --section miniend

# resolve + map, JSON, wider cap
nav.py --section db-data-pipeline --map --format json --max-files 16 --seed TradingTools/etl/run_replay_pipeline.py

# everything at once
nav.py --all-sections --map --format json
```

Pre-render rule: the resolver is cache-hit when paths are unchanged, and the
focus map is reused until its inputs (section, seeds, max-files, format, source
mtimes) change. "Run once, reuse until edits" is automatic.

## Navigation Tools

- `architecture/tools/nav.py` — **preferred**, composes the two below in one call.
- `architecture/tools/focus_map.py` — bounded seed-scoped fallback (use via `--map`).
- `architecture/tools/path_data_resolver.py` — path/data plumbing (use via `--section`).
- `architecture/tools/validate_event_specs.py` — standalone validator; pass an explicit spec directory.

## Pointers

- Stable map: `architecture/ARCHITECTURE.md`
- Tool operations (full flags, failure classes): `architecture/docs/navigation-operations.md`
- Shared resolver contract: `architecture/contracts/PATH_RESOLVER.md`
- Shared seed protocol: `architecture/contracts/SEED_PROTOCOL.md`
- System map / coding rules: `architecture/ARCHITECTURE.md`, `architecture/DEVELOPMENT.md`

`.clinerules/project-structure.md` is a legacy pointer only and is not a second
source of architectural truth.
