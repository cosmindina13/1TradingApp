# Section path-fix runbook (v2) — how 10-11am_open was repaired

**Status: measured 2026-12-21 on `10-11am_open` (exit 0) · apply per section, one at a time.**
Sections done: `10-11am_open`, `09-10am_open`, `07-09am_open`, `12-1pm_open`.
Pending: `11-12am_open`, `1-230pm_open` (same shape).

## Goal

Make a section run **DB → stages → JSON evidence → reports → --check** with exit 0,
on **v2 paths only** (the v1 `TradingTools/` tree is gone).

```bash
cd "E:/1TradingApp/TradingTools v2/scripts/sections/<section>"
E:/1TradingApp/.venv/Scripts/python.exe run_section.py --check    # must exit 0
E:/1TradingApp/.venv/Scripts/python.exe run_section.py            # full chain, must exit 0
```

## Step 0 — diagnose

```bash
cd "E:/1TradingApp/TradingTools v2/scripts/sections/<section>"
E:/1TradingApp/.venv/Scripts/python.exe run_section.py --check
```

Typical failure messages and what they mean:

| message | cause | fix |
|---|---|---|
| `FileNotFoundError ... TradingTools/data/global_processed.duckdb` | `core/store.py` path anchor (shared) | already fixed — do NOT re-fix per section |
| `section_findings has no <section>_open rows; the migration did not run` | migration stage never ran | run `pipelines/migrate_<xxxx>_findings.py` |
| `<n> distinct session_date ... expected <m>` | migration partial / population mismatch | re-run migrate; check expected count |
| `.../reports/<x>.md missing` | renderer not wired in `run_section.py` | wire it (below) |
| `... older than <evidence> ... (stale)` | report not regenerated after evidence | re-run `run_section.py --reports-only` |

## Step 1 — dead v1 path sweep (section-local)

```bash
cd "E:/1TradingApp/TradingTools v2/scripts/sections/<section>"
grep -rn "TradingTools/data/" --include=*.py .
```

Replace any hit:
`E:/1TradingApp/TradingTools/data/{replaydata,global_processed}.duckdb`
→ `E:/1TradingApp/TradingTools v2/data/duckdb/{...}.duckdb`

**Watch for escaped literals** — `Path(r"E:\\1TradingApp\\TradingTools\\data\\...")`
(a raw string with doubled backslashes) is missed by a naive `TradingTools/data/`
grep. grep for that too:

```bash
grep -rn "TradingTools.*data" --include=*.py .
```

## Step 2 — migration (the DB rows)

If `--check` says "no <section>_open rows":

```bash
cd "E:/1TradingApp/TradingTools v2/scripts/sections/<section>"
E:/1TradingApp/.venv/Scripts/python.exe pipelines/migrate_<xxxx>_findings.py --dry-run   # inspect first
E:/1TradingApp/.venv/Scripts/python.exe pipelines/migrate_<xxxx>_findings.py            # write (idempotent)
```

- Known names: `migrate_1011_findings.py`, `migrate_1112_findings.py`,
  `migrate_1230_findings.py`, `migrate_0910_findings.py`, `migrate_soh_findings.py`.
- The script skips **protected** sections and prints before/after counts — verify they match.
- Expected session count is in the section's `README.md` / `run_section.py` check;
  if it says e.g. "21 distinct session_date", that is the target.

## Step 3 — wire renderers into `run_section.py`

A section that has renderers in `renderers/` but no `RENDERERS` dict in
`run_section.py` renders only the composed report and leaves the shared/spike
reports missing.

Mirror `10-11am_open/run_section.py`:

```python
RENDERERS: dict[str, tuple[str, str, str]] = {
    "report": ("renderers/compose_report.py", "reports/<x>.md", "<evidence>"),
    "shared_legs": ("renderers/render_shared_legs.py", "reports/shared_legs.md", ...),
    ...
}
```

and in `render()` loop over it, calling `call(rel, [])` for each.

Also add the report(s) to `REPORT_SOURCES` so `--check` freshness-gates them.

## Step 4 — re-run and verify

```bash
E:/1TradingApp/.venv/Scripts/python.exe run_section.py --reports-only   # re-render only
E:/1TradingApp/.venv/Scripts/python.exe run_section.py                  # full chain
```

Success = both exit 0 and `[check] OK`.

Verify the DB rows moved:

```bash
cd "E:/1TradingApp/TradingTools v2/scripts"
E:/1TradingApp/.venv/Scripts/python.exe -c "
import sys; sys.path.insert(0,'.')
from core import store
rows = store.read_rows('section_findings', section_id='<section>_open')
print(len(rows), 'rows,', len({r['session_date'] for r in rows}), 'dates')
"
```

## Shared fixes already done (do NOT repeat)

- `scripts/core/store.py` — `DB_PATH` anchored at `parents[2]` → `data/duckdb/`;
  `_assert_db_path()` requires `.../data/duckdb/<file>.duckdb`.
- `_paths.py` — single resolver; retired constants `SRC_ROOT`, `TRADING_SESSIONS`,
  `TRADING_SESSONS`, `V2_TRADING_WORKFLOW_ROOT`, `V2_TRADING_SESSIONS`,
  `V2_INDEX_MD`, `GRID_CSV_DIR` (replaced by `SESSION_CONTAINERS`).
- `scripts/shared/render_event_phase.py`, `render_smc_events.py` — `DB_DEFAULT`
  re-pointed to v2.
- `tests/test_paths_resolve.py` (59 passed, 0 failed), `test_foundation.py`.

## Section order / status

| section | check | note |
|---|---|---|
| `07-09am_open` | OK | canonical, most renderers |
| `09-10am_open` | OK | |
| `10-11am_open` | OK | the reference fix |
| `11-12am_open` | OK | migrated 2026-12-21: 21 rows / 21 dates (`event_1100_ladder`) |
| `12-1pm_open` | OK | passes without `section_findings` rows (own design) |
| `1-230pm_open` | OK | migrated 2026-12-21: 21 rows / 21 dates (`event_data`) |

**All 6 sections: `run_section.py --check` exit 0 (2026-12-21).**

## Open item (resolved 2026-12-21)

`1-230pm_open`'s build writes `event_data/normalized*/` files — those are **temp
extraction output** (rebuilt from the event CSVs), NOT tracked. They were
`git rm --cached`'d and `TradingTools v2/.gitignore` now ignores
`scripts/sections/1-230pm_open/event_data/normalized*/` and `normalized_15s/`.
`--check` passes (21 findings dates).

## Known loose end (RESOLVED 2026-12-21)

The 17 legacy `tool='length'` rows for `10-11am_open` (written 2026-11-29 by an older
`event_length_measurer.py` that wrote to the DB) were deleted. `section_findings` now
holds exactly the 3 current families × 21 dates = 63 rows for `10-11am_open`
(`event_data`, `phase`, `start_of_hour`). `--check` still OK.

Cleanup goes through `core.store.delete_rows(table, **filters)` (added 2026-12-21) —
same equality-filter semantics as `read_rows`, returns the number deleted, and
refuses a filterless call. Example:

```python
from core import store
n = store.delete_rows("section_findings", section_id="10-11am_open", tool="length")
```
