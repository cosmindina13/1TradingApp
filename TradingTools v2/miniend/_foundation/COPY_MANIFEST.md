# COPY_MANIFEST — foundation copy (2026-12-08)

Source tree `TradingTools/` was treated as READ-ONLY. Copy-only, no move, no delete, no edit.
Manifest generated from the verification run; every sha256 below was compared source-vs-copy and matched.

**Authorities:** `S5_FINAL.md` §2.1 (query-ai dispositions); `we_forgot_etl/ETL_DISPOSITION_PLAN.md` lines 15-26 (9 ETL KEEP).

## Copied files (12)

| # | Target (rel. to `TradingTools v2/miniend/`) | Source (absolute) | sha256 (first 16) | Lines | Disposition |
|---:|---|---|---|---:|---|
| 1 | `tooling/live/query-ai/_raccoon_query.py` | `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/_raccoon_query.py` | `7f55dd1d8136dbe7` | 404 | KEEP-live-tooling (S5 §2.1: skill-referenced, 0 code callers) |
| 2 | `tooling/live/query-ai/session_startup.py` | `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/session_startup.py` | `573025902e832d9d` | 278 | KEEP-live-tooling (S5 §2.1: skill-referenced; produces pre-session block) |
| 3 | `tooling/live/query-ai/TOOL-ISSUES.md` | `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/TOOL-ISSUES.md` | `21a7840e1877d78e` | 164 | KEEP-live-tooling (S5 §2.1: KEEP, widen; 9 issues, 0 closed) |
| 4 | `etl/config.py` | `E:/1TradingApp/TradingTools/etl/config.py` | `136215223fa5dab6` | 204 | KEEP-etl #9 (shared path/config dependency of the other 8) |
| 5 | `etl/build_obv_mfi.py` | `E:/1TradingApp/TradingTools/etl/build_obv_mfi.py` | `38f6451fec024f2d` | 145 | KEEP-etl #8 (OBV + MFI(14) from bars_1min) |
| 6 | `etl/trades_report/parse_grid_csv.py` | `E:/1TradingApp/TradingTools/etl/trades_report/parse_grid_csv.py` | `de6094080f958700` | 277 | KEEP-etl #1 (Grid CSV -> enriched trades) |
| 7 | `etl/trades_report/csv_to_index_md.py` | `E:/1TradingApp/TradingTools/etl/trades_report/csv_to_index_md.py` | `2bebb92f27517722` | 936 | KEEP-etl #2 (Grid CSV -> Markdown) |
| 8 | `etl/trades_report/migrate_index_md.py` | `E:/1TradingApp/TradingTools/etl/trades_report/migrate_index_md.py` | `cf3726be5908133e` | 445 | KEEP-etl #3 (Markdown -> perf.db) |
| 9 | `etl/trades_report/commit_trades.py` | `E:/1TradingApp/TradingTools/etl/trades_report/commit_trades.py` | `f3ce949daabf9e10` | 247 | KEEP-etl #4 (reviewed JSON -> perf.db) |
| 10 | `etl/trades_report/create_trades_schema.py` | `E:/1TradingApp/TradingTools/etl/trades_report/create_trades_schema.py` | `0b282603cc685c19` | 190 | KEEP-etl #5 (perf.db schema) |
| 11 | `etl/trades_report/session_aggregator.py` | `E:/1TradingApp/TradingTools/etl/trades_report/session_aggregator.py` | `6e2b0d76a5262c46` | 326 | KEEP-etl #6 (session metrics) |
| 12 | `etl/trades_report/session_queries.py` | `E:/1TradingApp/TradingTools/etl/trades_report/session_queries.py` | `e653d7e7ab63a75b` | 479 | KEEP-etl #7 (perf.db query functions) |

Line counts are `wc -l` of the copy (= source, byte-identical). Total copied Python: 3,929 lines across 11 scripts (+164 md).

## DELIBERATELY NOT COPIED

- `chunk_writer.py` — **REMOVE** per S5 §2.1: 0 callers, 0 skill refs, self-declared ~8KB workaround (obsolete).
- `benchmark_subagent.py` — **REMOVE** per S5 §2.1: one-off Sep-2026 benchmark, 0 callers, 0 skill refs.
- `scripts/` NOT copied — stays in `TradingTools/miniend/scripts` until its own section. No DB moved. Source tree unmodified.

---

## INDEPENDENT VERIFICATION (coordinator, 2026-12-08 19:4x UTC)

Verified by Hermes directly, not taken from the worker's self-report.

| Check | Command | Result |
|---|---|---|
| File count | `find "TradingTools v2/miniend" -type f \| wc -l` | **13** = 12 copies + this manifest |
| Byte identity | `sha256sum` source vs copy, all 12 pairs | **12 MATCH / 0 MISMATCH** |
| Compile gate | `python -m compileall -q "TradingTools v2/miniend"` | **exit 0** |
| Artifact leak | `find` for `*.duckdb`/`*.parquet`/`_paths.py` + dirs `rules/session/evidence/index` | **empty — no leak** |
| Source untouched | `find TradingTools/etl TradingTools/miniend/TradingWorkflow -newermt "2026-12-08 19:00"` | **empty — nothing written this run** |

### Accepted-lying note on STEP 6

The worker reported STEP 6 as FAILURE because `git status` printed 6 lines. **Those 6 lines are pre-existing
repo dirt, not caused by this run**, and the worker proved it (`-newermt` empty, no staged changes) — good
behaviour, it refused to hand over a green tick it could not back.

The 6 are: `M csv_to_parquet.py`, `M run_replay_pipeline.py`, `M support_tools/audit_ninjatrader_replay.py`,
`?? build_obv_mfi.py`, `?? build_trades.py`, `?? TradingWorkflow/OBV_MFI_RuleBook.md` — see the owner
note at the bottom of this file. STEP 6's literal wording ("must print nothing") is unsatisfiable until the
owner rules on them; the intent of the gate (**this run did not touch the source**) IS satisfied and proven.

### Owner note — `build_obv_mfi.py` is untracked

Of the 9 ETL keepers, **`build_obv_mfi.py` and `build_trades.py` are untracked in git**. `build_obv_mfi.py` is
KEEP #8, now copied into v2. Its only version history is the on-disk file. **Commit it before the source tree
is touched by any later gate**, or the v2 copy becomes the sole record of KEEP #8 modulo this sha256 line
(`38f6451fec024f2d`, 145 lines).

