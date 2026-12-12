# `core/` — the global processed layer

One new DuckDB, one writer. `TradingTools/data/global_processed.duckdb` sits outside every
section; `replaydata.duckdb` stays ETL-owned and is **never** written here.

- `core/store.py` — the **only** module that opens the DB for writing. Sections get
  read-only handles through `store.readonly()`.
- `core/parity.py` — read-only gate: the DB must reproduce the legacy JSON **before any JSON
  is deleted**.

## The five rules (plan §1)

1. **One writer.** Only `store.py` writes. No other module, no section, no script.
2. **No table named after a section.** Grain is the tool and the date. `section_id` is a
   column, never a table.
3. **Every row carries provenance:** `source_tool`, `tool_version`, `config_hash`,
   `derived_at_utc`.
4. **The DB is disposable.** Rebuild it from `replaydata.duckdb` by re-running the runners.
5. **No dual-write.** One direction only — never the same fact in JSON *and* the DB.
   Parity is the gate that must pass **before** the legacy JSON is removed.

## Tables (11) — grain · PK

| table | grain | PK |
|---|---|---|
| `sessions` | 1 × date (`usable` flag) | `(instrument, session_date)` |
| `window_catalog` | 1 × named window | `(window_id)` |
| `bars` | 1 min × date | `(instrument, session_date, bucket)` |
| `spike_events` | 1 × spike × date | `(instrument, session_date, spike_id)` |
| `spike_recurrence` | 1 × window × episode | `(instrument, window_id, episode_id)` |
| `consumption` | 1 × event × date | `(instrument, session_date, event_id)` |
| `structure` | 1 × leg/box × date | `(instrument, session_date, leg_id)` |
| `trend` | 1 × hour × date | `(instrument, session_date, hour)` |
| `volume_baseline` | 1 × baseline × date | `(instrument, baseline_name, session_date)` |
| `returns` | 1 × measure × date | `(instrument, session_date, measure)` |
| `section_findings` | 1 × section's reading of a tool | `(section_id, tool, session_date)` |

Every payload table is PK scalars + one `payload` JSON `VARCHAR`, plus the four provenance
columns. `section_findings` is **the only table a section writes**.

## Commands (cwd = `TradingTools/miniend/scripts`)

```bash
python -m core.store --selftest          # temp-DB round trip, never touches the real file
python -m core.store --init              # create the real DB schema (idempotent)
python -m core.parity --all              # "PARITY OK n/n" — DB reproduces the JSON
python -m core.parity --check-idempotent # "0 new rows" — re-write every row, counts unchanged
```

`--all` also lists `PENDING` evidence JSON with no DB row (expected until a section is
migrated) and counts `UNVERIFIABLE` rows separately. Neither affects the exit code.

### Parity resolution rules (first hit wins)

| # | where | how |
|---|---|---|
| 1 | `<section>_open/findings/` | file whose stem names the tool |
| 2 | `<section>_open/reports/*<date>*.json` | date in the filename (per-date file) |
| 3 | `<section>_open/event_data/normalized/<tool>/<date>.json` | one file per tool per date |
| 4 | `<section>_open/reports/*<tool>*.json` | tool-named **date-keyed bundle**: the candidate that contains the row's date is chosen and its sub-document extracted |

Rule 4 exists because a section's legacy evidence can be one bundle rather than one file per
date — `12-1pm_open/reports/event_1200_events.json` and `..._major_moves.json` are single JSONs
keyed by session date plus a `population` key, so rule 2 finds no date in their filenames.

## Rollback

`global_processed.duckdb` is **disposable**. Delete the file, re-run `python -m core.store
--init`, then re-run the section runners: every row is rebuilt from `replaydata.duckdb`. It is
never the only copy of anything — which is what makes the migration safe.

Full design: `TradingTools/miniend/scripts/Restructure 2.0/plans/PHASE1_IMPLEMENTATION_PLAN.md`.
