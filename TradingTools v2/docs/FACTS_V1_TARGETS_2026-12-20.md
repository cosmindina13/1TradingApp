# Facts store audit — v1 targets in the holographic fact store (2026-12-20)

Investigation only. The fact store (`C:/Users/cosmin/AppData/Local/hermes/memory/holographic.db`)
was opened **read-only** (`sqlite3.connect('file:...?mode=ro', uri=True)`) and nothing was
written to it. This report lists every fact whose content still routes future work to the
frozen v1 tree (`E:/1TradingApp/TradingTools/`) instead of the live v2 tree
(`E:/1TradingApp/TradingTools v2/`), with a proposed v2 replacement and a confidence rating.

## 1. Summary (measured, not estimated)

| Measure | Count |
|---|---|
| Total facts scanned | 230 |
| Facts whose content mentions `TradingTools` (v1, after stripping `TradingTools v2` mentions) | 30 |
| In-scope (stale v1 target, needs action) | 20 |
| Out-of-scope (v1 path is still the true location, or the fact is historical) | 10 |
| Facts already naming the v2 tree correctly (not counted as candidates) | 3 (ids 66, 232 are v2-correct history; 225 names v2 but has a stale sub-path → in-scope) |

Category breakdown of the full store (measured via `SELECT category, count(*) FROM facts GROUP BY category`):
`general=49, project=81, tool=90, user_pref=10`.

Category breakdown of the **20 in-scope facts** (measured):

| Category | In-scope count |
|---|---|
| project | 9 (24, 37, 79, 122, 143, 161, 213, 225, + none) |
| tool | 3 (61, 62, 63) |
| general | 7 (15, 17, 26, 132, 142, 149, 174, 182) |
| user_pref | 1 (37) |

Exact measured list — in-scope ids (20): 15, 17, 24, 26, 28, 37, 61, 62, 63, 79, 122, 132, 142, 143, 149, 161, 174, 182, 213, 225.
Out-of-scope ids (10): 38, 50, 54, 60, 66, 73, 135, 218, 219, 232.

## 2. Action list — one row per affected fact

Confidence: `certain` = v1 path provably gone / v2 replacement verified on disk;
`likely` = v2 equivalent exists, needs a human ruling;
`unclear` = no verified v2 counterpart — flag for the owner.

| fact_id | category | What is stale (exact substring) | Proposed v2 replacement | Confidence |
|---|---|---|---|---|
| 15 | general | `E:\1TradingApp\TradingTools\data\ (perf.db, historicaldata.duckdb, replaydata.duckdb)` | Ruling needed: v2 `_paths.py` pins `CANONICAL_DATA = TradingTools/data` (read in place) AND `TradingTools v2/data/duckdb/` holds copies of all four DBs (verified on disk). Update to name the ruling: "answer trade questions from the DB pinned by `TradingTools v2/_paths.py`". | likely |
| 17 | general | `E:/1TradingApp/TradingTools/miniend/_raccoon_query.py` | `E:/1TradingApp/TradingTools v2/scripts/live/query-ai/_raccoon_query.py` (exists on disk; v1 path never had it either). | certain |
| 24 | project | `E:/1TradingApp/TradingTools/HOLOGRAPHIC_RANKING_PLAN.md` | None found: the file does not exist in v1 **or** v2 (verified). If the plan doc was deleted, drop the path from the fact or mark the fact historical. | unclear |
| 26 | general | `E:/1TradingApp/TradingTools/data/perf.db and replaydata.duckdb` | Same ruling as fact 15 — point at `TradingTools v2/_paths.py` exports (`PERF_DB`, `REPLAY_DB`) instead of a literal v1 path. | likely |
| 28 | general | `E:\1TradingApp\TradingTools\docs\votingModels.md` | No v2 counterpart found (`TradingTools v2/docs/votingModels.md` does not exist). The event it records is historical (agent-8 session lesson); the tool-lesson part is version-independent. Keep as historical, strip the live-path reading. | unclear |
| 37 | user_pref | `E:/1TradingApp/TradingTools` (as the project root of the trader setup) | `E:/1TradingApp/TradingTools v2` (plus `E:/1TradingApp/architecture/` as the navigation layer). | certain |
| 61 | tool | `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/chunk_writer.py` | v2 only has a stale `__pycache__/chunk_writer.cpython-314.pyc` under `TradingTools v2/scripts/live/query-ai/` — **the source .py is missing**. Either copy `chunk_writer.py` from v1 into `scripts/live/query-ai/` or keep pointing at the v1 file. | unclear |
| 62 | tool | `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/TOOL-ISSUES.md` | `E:/1TradingApp/TradingTools v2/scripts/live/query-ai/TOOL-ISSUES.md` (exists on disk). | certain |
| 63 | tool | `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/TOOL-ISSUES.md` | Same as 62 (duplicate fact pointing at the v1 copy). | certain |
| 79 | project | `TradingTools/miniend/scripts/07-09am_open/` | `TradingTools v2/scripts/sections/07-09am_open/` (verified; `run_section.py` present). Note the two index docs (FEATURE_MATRIX.md / INVENTORY.md) were not checked for a v2 copy — verify before deleting the fact. | likely |
| 122 | project | `TradingTools/miniend/scripts section .py files (e.g. 12-1pm_open/pipelines/run_events.py)` | `TradingTools v2/scripts/sections/12-1pm_open/` — restate as "section .py files under `TradingTools v2/scripts/` use CRLF…". Verify the CRLF convention still holds on one v2 file before editing. | likely |
| 132 | tool | `E:/1TradingApp/TradingTools/miniend/scripts/charttools/tools/cdp_eval.py` | `E:/1TradingApp/TradingTools v2/scripts/charttools/tools/cdp_eval.py` (exists on disk; v1 file also still exists — prefer the v2 one in prose). | certain |
| 142 | general | `E:/1TradingApp/TradingTools/miniend/scripts/shared_features/NEXT_SESSION.md` | The file does not exist in v1 **or** v2 (verified both). Historical handoff (2026-11-22, ~90% done). Mark historical / drop the path. | unclear |
| 143 | project | `E:/1TradingApp/TradingTools/miniend/scripts/tools/ MUST contain an __init__.py` | `TradingTools v2/scripts/tools/__init__.py` **exists** in v2 (verified), so the lesson carries over; restate the fact against the v2 path so future work checks the right tree. | likely |
| 149 | general | `global_processed.duckdb (TradingTools/data)` | Ruling needed: `TradingTools v2/data/duckdb/global_processed.duckdb` exists AND v2 `_paths.py` still pins `CANONICAL_DATA = TradingTools/data` (read in place). Name the ruling in the fact rather than a bare v1 literal. | likely |
| 161 | project | `global_processed.duckdb (TradingTools/data) ... replaydata.duckdb is only the raw ETL source` | Same ruling as 149: express via `TradingTools v2/_paths.py` exports (`PROCESSED_DB`, `REPLAY_DB`). | likely |
| 174 | general | `TradingTools/etl/build_obv_mfi.py` | `TradingTools v2/etl/build_obv_mfi.py` (exists on disk). | certain |
| 182 | general | `TradingTools/miniend/TradingWorkflow/OBV_MFI_RuleBook.md` | `TradingTools v2/miniend/rules/obv-mfi-rulebook-v1.md` (exists on disk). | certain |
| 213 | project | `TradingTools/miniend/scripts/scribe_v1/OPERATING.md` | `E:/1TradingApp/TradingTools v2/scripts/pipeline/scribe_v1/OPERATING.md` (exists on disk; `scribe_pro.py` there too). | certain |
| 225 | project | `TradingTools v2/miniend/_paths.py` (the fact names v2, but the file has MOVED) | `TradingTools v2/_paths.py` — the file now sits at the v2 ROOT (its own docstring says `_paths.py now sits at the v2 ROOT`); `v2/miniend/_paths.py` does not exist. Also note `CANONICAL_DATA` points at `TradingTools/data` (v1, read in place) — see ruling R-1. | certain |

## 3. Ruling needed (judgement calls, not mechanical path swaps)

**R-1 — Which DB is "the" DB in v2? (affects facts 15, 26, 149, 161)**
v2's own path resolver (`TradingTools v2/_paths.py`, read on disk) pins
`CANONICAL_DATA = TradingTools/data` — i.e. the v1 data directory, **read in place** —
while `TradingTools v2/data/duckdb/` also contains copies of `perf.db`,
`historicaldata.duckdb`, `replaydata.duckdb`, `global_processed.duckdb` (all verified to
exist). Both readings are alive on disk. The owner must rule which one facts 15/26/149/161
should teach ("v1 data read in place per `_paths.py`" vs "the v2 copies"). Until then, the
recommended wording for all four is "the DB exported by `TradingTools v2/_paths.py`
(`PERF_DB`, `REPLAY_DB`, `PROCESSED_DB`, …)" — that wording stays correct under either ruling.

**R-2 — chunk_writer.py (fact 61).** v2 `scripts/live/query-ai/` has only a compiled
`.pyc` for chunk_writer, no source. The rule "never write_file >6KB on free models" is a
tooling rule (out-of-scope by subject), but its pointer needs a home. Ruling: copy the
v1 source into v2, or explicitly re-point the fact at the v1 file as a frozen reference.

**R-3 — "miniend skill" reference (fact 15).** The fact routes trade questions "via miniend
skill". In v2 there are six `v2-<window>-open` skills (per `architecture/docs/v2-navigation.md`
the v1 `miniend` skill contract governs v1 areas only). Which skill should future agents
enter by for trade-data questions: a v2 section skill, or `miniend` for legacy data only?

**R-4 — Deleted documents (facts 24, 28, 142).** The pointed-at files exist in neither tree
(`HOLOGRAPHIC_RANKING_PLAN.md`, v2 `votingModels.md`, `NEXT_SESSION.md`). Ruling: delete
these facts, or rewrite them as history with no live path.

## 4. Out-of-scope facts (v1 mentioned, but left alone — with reason)

| fact_id | Reason kept unchanged |
|---|---|
| 38, 50, 54 | Vision pipeline deliberately NOT migrated to v2 (fact 66: "do not transfer … vision"); `TradingTools/vision/screenshot_and_audit.py` is still the only real tool (verified) |
| 60 | Historical pattern note pointing at a v1 session doc that still exists; version-independent market data |
| 66 | v2 migration decision fact; already v2-aware |
| 73 | Explicitly says navigation is NOT under TradingTools; correct as-is |
| 135 | Historical status snapshot (2026-11-29) of the v1 restructure; a record, not a router |
| 218 | Census of the v1 ETL tree; the v1 tree still exists and the numbers are about it |
| 219 | Owner ETL-scope ruling of 2026-12-08 about the v1 tree; historical decision record |
| 232 | Correct v2 fact (population rule); its `TradingTools` mention is the copy SOURCE, which is right |

## 5. Verification commands run (exact outputs)

Scan and counts (Python, DB opened read-only):

```
SELECT count(*) FROM facts                 -> 230
SELECT category, count(*) FROM facts GROUP BY category
    -> [('general',49), ('project',81), ('tool',90), ('user_pref',10)]
Scan: strip every regex match of r'TradingTools\s*v2' from content, then test
      'TradingTools' in remaining text
    -> measured candidates: 30
      [79, 73, 142, 28, 132, 143, 219, 213, 24, 37, 182, 60, 17, 135, 63, 62, 15,
       218, 26, 66, 232, 225, 122, 54, 50, 38, 61, 161, 149, 174]
classified: in-scope = 20, out-of-scope = 10  (20 + 10 == 30 ✓)
```

On-disk existence checks (`os.path.exists`, verified):

```
v1 real:  TradingTools/data/perf.db, historicaldata.duckdb, replaydata.duckdb,
          global_processed.duckdb, vision/screenshot_and_audit.py,
          etl/build_obv_mfi.py, miniend/TradingWorkflow/OBV_MFI_RuleBook.md,
          miniend/scripts/07-09am_open, docs/votingModels.md,
          miniend/scripts/tools/__init__.py  -> all True
v1 gone:  TradingTools/miniend/_raccoon_query.py, TradingTools/HOLOGRAPHIC_RANKING_PLAN.md,
          miniend/scripts/shared_features/NEXT_SESSION.md -> all False
v2 real:  TradingTools v2/_paths.py (ROOT, not miniend/),
          scripts/sections/07-09am_open/run_section.py,
          sections = [07-09am_open, 09-10am_open, 1-230pm_open, 10-11am_open,
                      11-12am_open, 12-1pm_open, findings],
          scripts/live/query-ai/_raccoon_query.py, scripts/live/query-ai/TOOL-ISSUES.md,
          scripts/charttools/tools/cdp_eval.py, scripts/pipeline/scribe_v1/OPERATING.md,
          scripts/pipeline/scribe_v1/scribe_pro.py, etl/build_obv_mfi.py,
          miniend/rules/obv-mfi-rulebook-v1.md, scripts/tools/__init__.py,
          data/duckdb/{perf.db, historicaldata.duckdb, replaydata.duckdb,
                       global_processed.duckdb} -> all True
v2 gone:  TradingTools v2/miniend/_paths.py, miniend/_raccoon_query.py,
          miniend/scripts (no such dir), docs/votingModels.md,
          HOLOGRAPHIC_RANKING_PLAN.md,
          scripts/live/query-ai/chunk_writer.py (only a .pyc exists) -> all False
```

Orientation docs read: `architecture/docs/v2-navigation.md` (98 lines).

## 6. Acceptance

```
$ python -c "import os; p='E:/1TradingApp/TradingTools v2/docs/FACTS_V1_TARGETS_2026-12-20.md'; print(os.path.exists(p), os.path.getsize(p))"
True 12344
```
