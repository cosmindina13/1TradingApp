# Legacy scaffold — SUPERSEDED, do not rebuild from

Moved here 2026-09-28. These files predate the current tool set and are
**unverified**. They were previously described in the section README as
"untouched, treat as unverified".

| File | Superseded by |
|---|---|
| `detectors.py` (T1-T6) | `event_1100_ladder/detect_atoms.py`, `pivot_separation.py` |
| `run_section.py`, `build_*.py`, `compose_*.py` | the per-tool `run_*.py` runners |
| `section_config.py` | frozen dataclass configs inside each tool |
| `tests/` | `event_1100_ladder/tests/` + `shared/tests/` |
| `event_data/`, `report_11am_*` | `reports/*.json` rebuilt per tool |

Two things here are NOT superseded and are still worth reading:
- `event_data/manifest.json` — the old evidence manifest format
- `report_11am_30days_part*.md` — the 30-day reports that established the
  floor-ladder and anchor-sensitivity rules still quoted in `PLAN.md`

**Nothing in this folder is imported by a current tool.** It is kept for
provenance, not for reuse. If a number in `PLAN.md` came from here, the
source is recorded in the plan.
