# Task: WP-8 — write the `shared_features` tables into DuckDB

**Authority:** `TradingTools/miniend/scripts/shared_features/PLAN.md` §4 WP-8 + §11.
Where this brief and PLAN.md disagree, **PLAN.md wins**.

## Goal (one line)

Populate `global_processed.duckdb` with the `market_features/2` rows and the grade/null/coverage
tables, so `shared_features/run_section.py --check` stops reporting them missing.

## Read first

1. `TradingTools/miniend/scripts/shared_features/PLAN.md` — §4 WP-8, §3 row contract, §11 decisions
2. `TradingTools/miniend/scripts/shared_features/run_section.py` — **`STAGE_TABLES`** is the exact
   contract your writer must satisfy (table names, version column, filters, `section_id`)
3. `TradingTools/miniend/scripts/shared_features/features.py` — `build_features`, `build_all`
4. `TradingTools/miniend/scripts/core/store.py` — `init_db`, `write_row`, `connect`
5. `TradingTools/miniend/scripts/tools/build_market_feature_baselines.py` — **pins `market_features_30m/1`**

## Deliverables (exact paths)

```
TradingTools/miniend/scripts/tools/migrate_shared_features.py
```

One script, with `--verify` and `--dry-run` modes. Nothing else.

## Tables to write (names are fixed — `run_section.py` already probes them)

| table | grain | key columns | owner note |
|---|---|---|---|
| `market_features` (version `market_features/2`) | one row per (session, window) | `feature_version`, `session_date`, `window_start_utc`, `interval='30m'` | 15 × 17 = **255** rows |
| `market_grades` | one row per (session, window) | `dir_grade`, `act_grade`, `pos_grade`, `net_ratio`, `range_ratio`, `pos_ratio`, `ruler_days`, `session_date` | from `grading.grade_rows` |
| `market_nulls` | one row per (lag, summary) | `session_date` must be populated (the probe filters on it) | from `nulls.rotate_by_day_null` |
| `section_findings` | one row per (session, window) | `tool='coverage'` **AND `section_id='shared_features'`** | the `section_id` is load-bearing |

**Critical:** `run_section.py` probes `section_findings` with
`tool = 'coverage' AND section_id = 'shared_features'`. The six sections already write
`tool='coverage'` rows with their own `section_id`. **If you omit `section_id`, the probe inherits
their rows and reports a false green.** Set it explicitly.

## Hard constraints

1. **`/1` is frozen — never drop, never overwrite.** `market_features_30m/1` stays as the pinned
   source of `tools/build_market_feature_baselines.py`. Insert `/2` rows alongside.
2. **Do not delete `market_features_30m` (the legacy view) or any `/1` row.**
3. **Idempotent.** Re-running must not duplicate rows — delete-then-insert per version, or use a
   version filter in the delete, exactly as `features.build_all()` already does.
4. **`--dry-run` must write nothing** and print the row counts it *would* write.
5. **`--verify` must exit non-zero if any table has zero rows.** An empty table is a silent success
   otherwise — the exact failure mode `tools/migrate_derived.py:NO_ADAPTER` documents.
6. Back up before the first write: `cp global_processed.duckdb global_processed.duckdb.bak`
   in the same command as the write, or immediately before it.
7. `section_id = 'shared_features'` on every `section_findings` row you write.

## Acceptance (run it, paste real output)

```bash
cd "E:/1TradingApp/TradingTools/miniend/scripts"

# dry run first: no writes, just counts
"E:/1TradingApp/.venv/Scripts/python.exe" tools/migrate_shared_features.py --dry-run

# real write (with backup)
"E:/1TradingApp/.venv/Scripts/python.exe" tools/migrate_shared_features.py

# verify: every table non-zero, exit 0
"E:/1TradingApp/.venv/Scripts/python.exe" tools/migrate_shared_features.py --verify; echo "verify exit=$?"

# THE PROOF: the runner's reasons must drop
"E:/1TradingApp/.venv/Scripts/python.exe" shared_features/run_section.py --check 2>&1 | tail -12
```

**Success looks like:** `--verify` exits 0, and `run_section.py --check` no longer lists
`market_features` / `market_grades` / `market_nulls` / `section_findings` among its reasons
(the three `reports/*.md` and `renderers/*` reasons stay until WP-5 lands).

## Report

REVIEW block with the actual row counts per table and the `--verify` exit code.
In `UNCERTAIN`, name any table you could not populate and why.
## Coordinator addendum (2026-11-22, re-dispatch)

The previous run wrote `tools/migrate_shared_features.py` (29,890 B, compiles) but **never wrote a row**:
`--verify` reported `0/4 probes non-empty`, exit 1. The DB is untouched. Your job is to make `--verify`
exit 0.

**DO NOT restructure the script for its own sake.** First run `--dry-run`, then `--verify`, and read which
probe fails. If the logic is right and only the write is missing, fix the write. If the logic is wrong,
say so in `UNCERTAIN` with the exact line.

**You must personally run the acceptance block and paste its real output before emitting REVIEW.**
A subagent reporting "done" is NOT verification. If you delegate, you still re-run the commands yourself.

Order:
1. `"E:/1TradingApp/.venv/Scripts/python.exe" tools/migrate_shared_features.py --dry-run`
2. `"E:/1TradingApp/.venv/Scripts/python.exe" tools/migrate_shared_features.py`   (writes + backs up)
3. `"E:/1TradingApp/.venv/Scripts/python.exe" tools/migrate_shared_features.py --verify`  → must exit 0
4. `"E:/1TradingApp/.venv/Scripts/python.exe" shared_features/run_section.py --check | tail -12`
   → the four `owner WP-8` reasons must be GONE

If a table cannot be populated, leave the script failing honestly and name the table + line in
`UNCERTAIN`. **A half-written DB is worse than none** — never write a table you cannot fill completely.
