# PROGRESS — Trading PRODUCTION build

> Updated: 2026-12-08 (wave 2 in flight) · coordinator: Hermes
> Build strategy: `BUILD_STRATEGY.md`. Gate order authority: `MANIFEST.md`.

---

## Where we are

**Phase 1 (Material) is complete. Phase 2 (Structure) is in flight.**

`TradingTools v2/miniend/` now contains a working, non-destructive copy of the live trading
tooling and the ETL keepers, with a single path resolver. The original tree is untouched —
`scripts/`, the DBs and the `TradingWorkflow` corpus all stay in place until their own section.

---

## Done and verified

| Gate | Status | Evidence |
|---|---|---|
| **P0.1 datasource pin** | ✅ done | `_foundation/06_datasource.json` — replay `ff377058a5675aee…`, 410,529,792 B, 18 objects; forbidden root 12,288 B / 0 objects. All 4 plan assertions pass. |
| **P1.1 foundation copy** | ✅ done | 12 files, sha256 12/12 MATCH, `compileall` exit 0, no binaries. `_foundation/COPY_MANIFEST.md`. |
| **P1.2 path resolver** | ✅ done | `_paths.py` + 11 scripts rewired. Absolute literals confined to `_paths.py`. Both `--help` gates exit 0. |
| **Bonsai ctx fix** | ✅ done | `dispatch_bonsai.py` honoured `-c 76800` hardcoded; `BONSAI_CTX` was silently ignored. Now env-driven. |

### What was copied (and what deliberately was not)

```
tooling/live/query-ai/   _raccoon_query.py 404 · session_startup.py 278 · TOOL-ISSUES.md 164
etl/                     config.py 204 · build_obv_mfi.py 145
etl/trades_report/       parse_grid_csv 277 · csv_to_index_md 936 · migrate_index_md 445
                         commit_trades 247 · create_trades_schema 191 · session_aggregator 326
                         session_queries 480
```

Not copied, by decision: `chunk_writer.py` (obsolete >8KB workaround, 0 callers) and
`benchmark_subagent.py` (one-off benchmark, 0 callers). `scripts/` (263 .py) stays put until its
own section — it does not block the build.

---

## Defects found and fixed

1. **Doubled path segment.** The path sweep made `TRADING_TOOLS_DIR` one `parents[]` short, so
   `CSV_DIR`/`INDEX_MD` resolved to `miniend/miniend/TradingWorkflow`. Every CSV path in v2 was
   dead. Fixed. **Worth noting: `compileall` and the grep gate both passed while this bug was
   live** — compiling proves nothing about paths. That gap is why the foundation self-test is
   being written.
2. **`BONSAI_CTX` ignored.** `server_cmd()` hardcoded `-c 76800`; the env var only ever reached
   the shell launcher. Fixed.
3. **`build_obv_mfi.py` / `build_trades.py` were untracked** — KEEP #8 existed only on disk with
   no git history. Now tracked.

---

## Measured baselines (independent of any worker)

**Skill description cap (S6-G0h):** 7 of 9 project skills over 60 chars —
`free-worker-dispatch` 237, `daily-events` 227, `raccoon-coach` 221, `session-continuity` 186,
`project-structure` 148, `run-daily` 146, `miniend` 142; `db-data-pipeline` 56 passes;
`modern-web-guidance` malformed at 1.

**Dead pointer targets: 4 genuinely missing** — `event_london_open_v1.py`,
`event_measurer.py`, `TradingRuleBook-checklist.md`, `market-feedback.md`.
`chunk_writer.py` also missing but that is the planned retirement, not a broken pointer.
`event-list.md` is **not** dead — it lives in `TradingWorkflow/Trading sessons/`.

---

## Open issues that will bite later

| # | Issue | When it bites |
|---|---|---|
| **A** | **`13_STRUCTURE_CONTRACT.md` is a ghost** — S1 §2 lists it under `_plan/` and S1-G10 says "keep 13", but `find` returns nothing anywhere on disk. | S1-G10 delete gate — you cannot "keep" a file that does not exist. Needs a ruling: source it from the archive, or drop the claim. |
| **B** | **`event-list.md` sits inside the folder S4 archives.** It is the live scanner input the `daily-events` skill points at, and S1's frozen tree promises it at `tooling/live/event-list.md`. | S5-G0 extraction — miss it and the skill points at an archived file. This is risk R2 exactly. |
| **C** | **`06_datasource.tsv` vs my `.json`.** G0's pass condition names a **TSV** with exactly 1 ACTIVE + 1 FORBIDDEN row; I produced a JSON with 7 datasources. | S1-G0 sign-off. Conversion is in flight; the JSON stays as the measurement record. |
| **D** | **`charttools-old/` (~10k lines) and `TradingTools v2 (ignore)/` are deleted from disk but still tracked in git.** Not this build's doing. | Any future commit — it would silently land a 10k-line deletion. |
| **E** | **`run_daily.py` is uninventoried** though it orchestrates the whole DB build (4th perf.db writer). | S5-G0 "archive 19" would break it. |

---

## In flight (wave 2)

| Agent | Model | Task | VRAM |
|---|---|---|---|
| Bonsai 27B | local, 76,800 ctx | S6-G0a pointer audit → `_foundation/pointer-audit.md` | ~9.5 GB (GPU saturated) |
| opencode `dex` | `mimo-v2.6-flash-free` | `06_datasource.tsv` + `root_manifest.json` | 0 (cloud) |
| opencode `supervisor` | `deepseek-v4.1-flash-free` | P2.1 sky build — 37 dirs + `.role` markers | 0 (cloud) |
| opencode `dex` | `mimo-v2.6-flash-free` | Foundation self-test — 6 path assertions | 0 (cloud) |

opencode agents are cloud API calls and cost no local GPU; only Bonsai uses VRAM.

---

## Next after wave 2

- **P2.2 pointer audit close** — apply the desc-cap fixes and the 4 dead-pointer repairs
  *before* the path freeze (S6-G0a). Bonsai T3 two-phase, not opencode: this one bakes into
  frozen paths if wrong.
- **P2.3 corpus migration** — requires S3-G9 evidence→DB to run first (O1). This is where
  `TradingWorkflow/` finally gets copied, so `CSV_DIR` starts resolving.
- **P3.1 fills census** — 504 / $22,374.36 via `parse_grid_csv`, never a new parser.

---

## Standing rules

UTC literal · `record_class` + `source_layer` on every row · never fabricate
(`NOT-RECOVERABLE` / `DB_UNRESOLVED`) · broker fill is the record, DB derived, md authored ·
evidence to DB before archive · idempotent re-runs · **a green gate is not evidence — read the
artifact's values**.

Non-destructive: sources and DBs stay in place until their own section.
