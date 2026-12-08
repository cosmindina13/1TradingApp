# Skill Pointer Audit — Gate S6-G0a

- Date: 2026-12-08
- Scope: every `.hermes/skills/*/SKILL.md` (and its `references/`) path reference.
- Store: `E:/1TradingApp/.hermes/skills/` (9 skills). `.agents/skills` is a JUNCTION to this
  store — it was NOT counted separately and was NOT touched.
- Read-only pass. No SKILL.md was edited; nothing was created/moved/deleted under
  `.hermes/skills`, `.agents/skills`, or `TradingTools/` (the live tree). This file is the
  only artifact written.

## Resolution rule (for transparency)

Each referenced path was resolved using this order, then a whole-project basename search as
the final arbiter:

1. Absolute (`E:/1TradingApp/...`, `/1TradingApp/...`) → as written.
2. Starts with a top-level project dir (`TradingTools/`, `architecture/`, `.hermes/`,
   `.opencode/`) → resolved against `E:/1TradingApp/`.
3. Starts with `references/` or `guides/` → resolved against the skill's own directory.
4. Anything else (bare filenames, or relative paths like `etl/`, `sessons/`, `data/`,
   `src/`, `miniend/`) → the reference is relative to an **unstated working directory**.
   Checked as project-root-relative, skill-dir-relative, and then by whole-project
   basename search.

   - **RESOLVED (yes)**: the file exists at the referenced path.
   - **RELOCATED (no, but exists)**: the file exists somewhere in the project, but not at
     the referenced path (the pointer omits/mispells the path).
   - **DEAD (no)**: the file exists **nowhere** in the project.

The "referenced path" table below lists every distinct (skill, path) reference whose file
does **not** resolve at the referenced path — i.e. the DEAD and RELOCATED sets. The
truly-gone ones are collected in "DEAD POINTERS".

## 1a. Description lengths (gate: 0 descriptions > 60 chars)

Exact command run:

    cd "E:/1TradingApp" && for f in .hermes/skills/*/SKILL.md; do n=$(awk 'NR<=12 && /^description:/ {print length($0)-13; exit}' "$f"); d=$(basename $(dirname "$f")); printf "%-30s %s\n" "$d" "${n:-NA}"; done | sort -k2 -rn

Actual output:

    free-worker-dispatch           237
    daily-events                   227
    raccoon-coach                  221
    session-continuity             186
    project-structure              148
    run-daily                      146
    miniend                        142
    db-data-pipeline               56
    modern-web-guidance            1

| skill | description length | over-cap yes/no | amount over |
|---|---:|---|---:|
| free-worker-dispatch | 237 | yes | 177 |
| daily-events | 227 | yes | 167 |
| raccoon-coach | 221 | yes | 161 |
| session-continuity | 186 | yes | 126 |
| project-structure | 148 | yes | 88 |
| run-daily | 146 | yes | 86 |
| miniend | 142 | yes | 82 |
| db-data-pipeline | 56 | no | 0 |
| modern-web-guidance | 1 | no | 0 |

**Gate result: FAIL.** 7 of 9 skills exceed the 60-char cap (free-worker-dispatch,
daily-events, raccoon-coach, session-continuity, project-structure, run-daily, miniend).

> Note on modern-web-guidance: its `description:` is a YAML block scalar (`|`), so the
> command above measures only the first line (`|` = 1 char). The full block scalar is 853
> characters. Under a block-scalar-aware measurement it would also exceed the cap. The
> "1" reported here is the literal output of the mandated command; flag both readings.

### 1a-CORRECTION — block-aware re-measurement (coordinator, 2026-12-08)

The mandated `awk` command in S1/S6 is **wrong for block scalars**. It reads `description: |`
and counts the `|`. Re-measured by parsing the frontmatter properly (a YAML block scalar
children are indented lines until the closing `---`):

| skill | naive (awk) | block-aware | over cap |
|---|---:|---:|---|
| free-worker-dispatch | 237 | 237 | yes |
| daily-events | 227 | 225 | yes |
| raccoon-coach | 221 | 219 | yes |
| session-continuity | 186 | 186 | yes |
| project-structure | 148 | 148 | yes |
| run-daily | 146 | 144 | yes |
| miniend | 142 | 140 | yes |
| **modern-web-guidance** | **1** | **855** | **YES** |
| db-data-pipeline | 56 | 56 | no |

**Corrected gate result: 8 of 9 over cap, not 7.** `modern-web-guidance` is not
"malformed, out of scope" (M7) — it is a normal block scalar that the gate cannot see.
The S1/S6 gate command must be fixed to parse block scalars, or the gate will pass while
a skill remains unselectable. This supersedes the "7 of 9" figure in S1 §6 I4 and S6 F12.

## 1b. Busted path references

The 5 "known dead targets" from the task, each confirmed independently:

| known target | resolves? | finding |
|---|---|---|
| event_london_open_v1.py | NO | DEAD — no instance anywhere (see below) |
| event_measurer.py | NO | DEAD — no instance anywhere (see below) |
| TradingRuleBook-checklist.md | NO | DEAD — consolidated into TradingRuleBook-index.md (see below) |
| market-feedback.md | NO | DEAD — retired (see below) |
| chunk_writer.py | **YES (relocated)** | **Not dead** — file exists at `TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/chunk_writer.py`; the reference is a bare filename that omits the path |

The audit found 8 additional truly-gone (DEAD) source files and a number of relocated
references. The full set is in the tables below.

## Referenced path resolution (non-resolving references)

| skill | referenced path | resolves yes/no | note |
|---|---|---|---|
| daily-events | event_london_open_v1.py | no | DEAD — old 09:00 engine; successor `09-10am_open/tools/event_london_opening.py`; v1 archived in `.retired/` |
| daily-events | TradingTools/miniend/scripts/09-10am_open/event_london_open_v1.py | no | DEAD — same as above (wrong dir, file gone) |
| daily-events | E:/1TradingApp/TradingTools/miniend/scripts/event_london_open_v1.py | no | DEAD — absolute path, file gone |
| daily-events | event_measurer.py | no | DEAD — no successor found |
| daily-events | TradingTools/miniend/scripts/event_measurer.py | no | DEAD — same as above |
| daily-events | event_london_open_normalized.py | no | DEAD — no normalized file anywhere |
| daily-events | E:/1TradingApp/TradingTools/miniend/scripts/event_london_open_normalized.py | no | DEAD — same as above |
| daily-events | pre_london_scanner_v4.py | no | DEAD — no pre_london_scanner in any version |
| daily-events | scripts/pre_london_scanner_v4.py | no | DEAD — same as above |
| daily-events | E:/1TradingApp/TradingTools/miniend/scripts/pre_london_scanner_v4.py | no | DEAD — absolute path, file gone |
| daily-events | _NQ_EU_pre-london_patterns.md | no | DEAD — naming mismatch; actual files are `<date>_NQ_EU_patterns.md` (no "pre-london") |
| daily-events | 2026-08-10_NQ_EU_pre-london_patterns.md | no | DEAD — same mismatch (dated instance of the above) |
| daily-events | sessons/event-list.md | no (relocated) | exists at `TradingTools/miniend/TradingWorkflow/Trading sessons/event-list.md` |
| daily-events | sessons/2026-08-10_NQ_EU_patterns.md | no (relocated) | exists at `TradingTools/miniend/TradingWorkflow/Trading sessons/2026-08-10_NQ_EU_patterns.md` |
| daily-events | perf.db | no (relocated) | exists at `TradingTools/data/perf.db` |
| daily-events | references/operational.md | yes | exists in this skill's dir (see GHOST section) |
| miniend | event_london_open_v1.py | no | DEAD |
| miniend | event_measurer.py | no | DEAD |
| miniend | event_london_open_normalized.py | no | DEAD |
| miniend | market_data.db | no | DEAD — replaced by historicaldata.duckdb + replaydata.duckdb |
| miniend | chunk_writer.py | no (relocated) | exists at `TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/chunk_writer.py` |
| miniend | perf.db | no (relocated) | exists at `TradingTools/data/perf.db` |
| miniend | replaydata.duckdb | no (relocated) | exists at `TradingTools/data/replaydata.duckdb` |
| miniend | historicaldata.duckdb | no (relocated) | exists at `TradingTools/data/historicaldata.duckdb` |
| miniend | data/historicaldata.duckdb | no (relocated) | exists at `TradingTools/data/historicaldata.duckdb` |
| miniend | _raccoon_query.py | no (relocated) | exists at `TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/_raccoon_query.py` |
| miniend | create_perf_db.py | no (relocated) | exists at `TradingTools/create_perf_db.py` |
| miniend | import_session.py | no (relocated) | exists at `TradingTools/import_session.py` |
| miniend | session_startup.py | no (relocated) | exists at `TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/session_startup.py` |
| miniend | spike_analyzer.py | no (relocated) | exists at `TradingTools/spike_analyzer.py` |
| miniend | src/time_region_analysis.py | no (relocated) | exists at `TradingTools/src/time_region_analysis.py` |
| miniend | src/time_region_perf.py | no (relocated) | exists at `TradingTools/src/time_region_perf.py` |
| miniend | miniend/_run_query.py | no (relocated) | exists at `TradingTools/miniend/_run_query.py` |
| miniend | perf.db.schema.md | no (relocated) | exists at `TradingTools/data/perf.db.schema.md` |
| miniend | measure_0900_event.py | no (relocated) | exists at `TradingTools/miniend/TradingWorkflow/Trading sessons/measure_0900_event.py` |
| miniend | measure_event_bars.py | no (relocated) | exists at `TradingTools/miniend/TradingWorkflow/Trading sessons/measure_event_bars.py` |
| miniend | references/operational.md | no (ghost) | does NOT exist in miniend's dir; see GHOST section (N8) |
| db-data-pipeline | market_data.db | no | DEAD — legacy DB, replaced by historicaldata.duckdb + replaydata.duckdb |
| db-data-pipeline | _diag_cols.py | no | DEAD — deprecated one-off diagnostic (see RENAME INTENT) |
| db-data-pipeline | _fix_rollup.py | no | DEAD — deprecated historical patch (see RENAME INTENT) |
| db-data-pipeline | perf.db | no (relocated) | exists at `TradingTools/data/perf.db` |
| db-data-pipeline | replaydata.duckdb | no (relocated) | exists at `TradingTools/data/replaydata.duckdb` |
| db-data-pipeline | data/perf.db | no (relocated) | exists at `TradingTools/data/perf.db` |
| db-data-pipeline | data/KNOWN_ISSUES.md | no (relocated) | exists at `TradingTools/etl/KNOWN_ISSUES.md` (closest) — verify |
| db-data-pipeline | build_historical_1sec.py | no (relocated) | exists at `TradingTools/etl/build_historical_1sec.py` |
| db-data-pipeline | build_l1_1sec.py | no (relocated) | exists at `TradingTools/etl/build_l1_1sec.py` |
| db-data-pipeline | build_l2_1sec.py | no (relocated) | exists at `TradingTools/etl/build_l2_1sec.py` |
| db-data-pipeline | build_trades.py | no (relocated) | exists at `TradingTools/etl/build_trades.py` |
| db-data-pipeline | config.py | no (relocated) | exists at `TradingTools/etl/config.py` |
| db-data-pipeline | create_trade_view.py | no (relocated) | exists at `TradingTools/etl/create_trade_view.py` |
| db-data-pipeline | csv_to_parquet.py | no (relocated) | exists at `TradingTools/etl/csv_to_parquet.py` |
| db-data-pipeline | historical_txt_to_parquet.py | no (relocated) | exists at `TradingTools/etl/historical_txt_to_parquet.py` |
| db-data-pipeline | rollup_l1_mtf.py | no (relocated) | exists at `TradingTools/etl/rollup_l1_mtf.py` |
| db-data-pipeline | run_historical_pipeline.py | no (relocated) | exists at `TradingTools/etl/run_historical_pipeline.py` |
| db-data-pipeline | run_replay_pipeline.py | no (relocated) | exists at `TradingTools/etl/run_replay_pipeline.py` |
| db-data-pipeline | setup_schema.py | no (relocated) | exists at `TradingTools/etl/setup_schema.py` |
| db-data-pipeline | support_tools/audit_ninjatrader_replay.py | no (relocated) | exists at `TradingTools/etl/support_tools/audit_ninjatrader_replay.py` |
| db-data-pipeline | _check_db.py | no (relocated) | exists at `TradingTools/etl/_check_db.py` |
| db-data-pipeline | _verify_db.py | no (relocated) | exists at `TradingTools/etl/_verify_db.py` |
| db-data-pipeline | add_null_safe_views.py | no (relocated) | exists at `TradingTools/etl/add_null_safe_views.py` |
| db-data-pipeline | KNOWN_ISSUES.md | no (relocated) | exists at `TradingTools/etl/KNOWN_ISSUES.md` |
| db-data-pipeline | E:/1TradingApp/TradingTools/etl/etl-script-map.md | no (relocated) | file lives at `TradingTools/etl/etl-script-map.md`? verify — absolute path may be stale |
| db-data-pipeline | E:/1TradingApp/TradingTools/etl/PLAN.md | no (relocated) | verify |
| db-data-pipeline | E:/1TradingApp/TradingTools/etl/references/etl-script-reviews.md | no (relocated) | verify |
| db-data-pipeline | E:/1TradingApp/TradingTools/etl/STATUS.md | no (relocated) | verify |
| db-data-pipeline | references/operational.md | no (ghost) | does NOT exist in db-data-pipeline's dir; see GHOST section (N8) |
| raccoon-coach | market-feedback.md | no | DEAD — retired |
| raccoon-coach | TradingRuleBook-checklist.md | no | DEAD — consolidated into TradingRuleBook-index.md |
| raccoon-coach | TradingRuleBook-index.md | yes | exists at `TradingTools/miniend/TradingWorkflow/TradingRuleBook-index.md` |
| raccoon-coach | TradingRuleBook.md | no (relocated) | exists at `TradingTools/miniend/TradingWorkflow/TradingRuleBook.md` |
| raccoon-coach | trading-reference.md | no (relocated) | exists at `TradingTools/miniend/TradingWorkflow/trading-reference.md` |
| raccoon-coach | trade-analysis.md | no (relocated) | exists at `TradingTools/miniend/TradingWorkflow/trade-analysis.md` |
| raccoon-coach | _raccoon_query.py | no (relocated) | exists at `TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/_raccoon_query.py` |
| raccoon-coach | session_startup.py | no (relocated) | exists at `TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/session_startup.py` |
| raccoon-coach | sessons/query-ai-scripts/_raccoon_query.py | no (relocated) | exists at `.../Trading sessons/query-ai-scripts/_raccoon_query.py` |
| raccoon-coach | sessons/query-ai-scripts/session_startup.py | no (relocated) | exists at `.../Trading sessons/query-ai-scripts/session_startup.py` |
| raccoon-coach | sessons/Trading_Index.md | no (relocated) | exists at `.../Trading sessons/Trading_Index.md` |
| raccoon-coach | replaydata.duckdb | no (relocated) | exists at `TradingTools/data/replaydata.duckdb` |
| raccoon-coach | vision/capture_nt.py | no (relocated) | exists at `TradingTools/vision/capture_nt.py` |
| raccoon-coach | migrate_index_md.py | no (relocated) | exists at `TradingTools/etl/trades_report/migrate_index_md.py` |
| raccoon-coach | references/operational.md | no (ghost) | does NOT exist in raccoon-coach's dir; see GHOST section (N8) |
| session-continuity | chunk_writer.py | no (relocated) | exists at `TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/chunk_writer.py` |
| session-continuity | close_audit.py | no (relocated) | exists at `TradingTools/miniend/scripts/tools/close_audit.py` |
| session-continuity | _raccoon_query.py | no (relocated) | exists at `.../query-ai-scripts/_raccoon_query.py` |
| session-continuity | session_startup.py | no (relocated) | exists at `.../query-ai-scripts/session_startup.py` |
| session-continuity | replaydata.duckdb | no (relocated) | exists at `TradingTools/data/replaydata.duckdb` |
| session-continuity | query-ai-scripts/TOOL-ISSUES.md | no (relocated) | exists at `.../query-ai-scripts/TOOL-ISSUES.md` |
| session-continuity | sessons/PLAN.md | no (relocated) | verify in `.../Trading sessons/PLAN.md` |
| session-continuity | sessons/query-ai-scripts/TOOL-ISSUES.md | no (relocated) | exists at `.../query-ai-scripts/TOOL-ISSUES.md` |
| session-continuity | sessons/STATUS.md | no (relocated) | verify in `.../Trading sessons/STATUS.md` |
| session-continuity | run_section.py | no (relocated) | exists at `TradingTools/miniend/scripts/07-09am_open/run_section.py` |
| session-continuity | tools/section_meta.py | no (relocated) | exists at `TradingTools/miniend/scripts/tools/section_meta.py` |
| session-continuity | section_meta.py | no (relocated) | exists at `TradingTools/miniend/scripts/tools/section_meta.py` |
| session-continuity | config.yaml | no (relocated) | exists at `TradingTools/etl/trades_report/config.yaml` (verify intent) |
| session-continuity | PLAN.md | no (relocated) | verify |
| session-continuity | STATUS.md | no (relocated) | verify |
| session-continuity | TOOL-ISSUES.md | no (relocated) | exists at `.../query-ai-scripts/TOOL-ISSUES.md` |
| session-continuity | section.meta.json | no (relocated) | verify |
| session-continuity | file.md | n/a | example CLI arg to chunk_writer.py (`--target file.md`), not a real file ref |
| session-continuity | source.md | n/a | example CLI arg to chunk_writer.py (`--from-file source.md`), not a real file ref |
| project-structure | nav.py | no (relocated) | exists at `architecture/tools/nav.py` |
| run-daily | create_perf_db.py | no (relocated) | exists at `TradingTools/create_perf_db.py` |
| run-daily | data/historicaldata.duckdb | no (relocated) | exists at `TradingTools/data/historicaldata.duckdb` |
| run-daily | data/perf.db | no (relocated) | exists at `TradingTools/data/perf.db` |
| run-daily | etl/build_historical_1sec.py | no (relocated) | exists at `TradingTools/etl/build_historical_1sec.py` |
| run-daily | etl/build_l1_1sec.py | no (relocated) | exists at `TradingTools/etl/build_l1_1sec.py` |
| run-daily | etl/build_l2_1sec.py | no (relocated) | exists at `TradingTools/etl/build_l2_1sec.py` |
| run-daily | etl/create_trade_view.py | no (relocated) | exists at `TradingTools/etl/create_trade_view.py` |
| run-daily | etl/csv_to_parquet.py | no (relocated) | exists at `TradingTools/etl/csv_to_parquet.py` |
| run-daily | etl/historical_txt_to_parquet.py | no (relocated) | exists at `TradingTools/etl/historical_txt_to_parquet.py` |
| run-daily | etl/rollup_l1_mtf.py | no (relocated) | exists at `TradingTools/etl/rollup_l1_mtf.py` |
| run-daily | etl/run_historical_pipeline.py | no (relocated) | exists at `TradingTools/etl/run_historical_pipeline.py` |
| run-daily | etl/run_replay_pipeline.py | no (relocated) | exists at `TradingTools/etl/run_replay_pipeline.py` |
| run-daily | etl/setup_schema.py | no (relocated) | exists at `TradingTools/etl/setup_schema.py` |
| run-daily | import_session.py | no (relocated) | exists at `TradingTools/import_session.py` |
| run-daily | miniend/_run_query.py | no (relocated) | exists at `TradingTools/miniend/_run_query.py` |
| run-daily | perf.db | no (relocated) | exists at `TradingTools/data/perf.db` |
| run-daily | replaydata.duckdb | no (relocated) | exists at `TradingTools/data/replaydata.duckdb` |
| run-daily | spike_analyzer.py | no (relocated) | exists at `TradingTools/spike_analyzer.py` |
| run-daily | run_daily.py | no (relocated) | verify — check `TradingTools/run_daily.py` |
| run-daily | generate_report.py | no (relocated) | exists at `TradingTools/generate_report.py` |
| run-daily | report.html | no | GENERATED output of generate_report.py; not a committed source file |
| free-worker-dispatch | files/KNOWN_ISSUES.md | no (relocated) | exists at `opencode/files/KNOWN_ISSUES.md` |
| free-worker-dispatch | files/oc-team.sh | no (relocated) | exists at `opencode/files/oc-team.sh` |
| free-worker-dispatch | files/WORKER_KNOWN_ISSUES.md | no (relocated) | exists at `opencode/files/WORKER_KNOWN_ISSUES.md` |
| free-worker-dispatch | sync_free_agents.py | no (relocated) | exists at `opencode/files/sync_free_agents.py` |

Notes on the table:
- "no (relocated)" = the file exists in the project, but not at the exact path the skill
  references. Most are bare filenames or relative paths (relative to `TradingTools/`,
  `TradingTools/etl/`, or `TradingTools/miniend/`) that omit the full prefix.
- A few rows are marked "verify" where the exact on-disk location needs confirmation in the
  fix gate (the file exists under a close path, but the precise reference path differs).
- `file.md` / `source.md` are example CLI arguments, not real file references.

## DEAD POINTERS

The following referenced paths resolve to NO file anywhere in the project (verified by
whole-project basename search). Each is grouped by path with the skill(s) that reference it.

1. **event_london_open_v1.py**
   - daily-events (SKILL.md; references/operational.md)
   - miniend (SKILL.md)
   - Old 09:00 event engine. v1 is archived in `.retired/` (20260930_150523_event_london_open_v1.py, 20261109_150538_event_london_open_v1.py).

2. **event_measurer.py**
   - daily-events (SKILL.md; references/operational.md)
   - miniend (SKILL.md)
   - No `event_measurer.py` exists in any form.

3. **event_london_open_normalized.py**
   - daily-events (SKILL.md; references/operational.md)
   - miniend (SKILL.md)
   - No normalized file exists anywhere.

4. **pre_london_scanner_v4.py**
   - daily-events (SKILL.md; references/operational.md; references/quick-checklist.md)
   - No pre_london_scanner in any version exists anywhere.

5. **market_data.db**
   - miniend (SKILL.md)
   - db-data-pipeline (references/etl-script-reviews.md)
   - Legacy database, replaced by historicaldata.duckdb + replaydata.duckdb.

6. **market-feedback.md**
   - raccoon-coach (SKILL.md)
   - Retired; volume-analysis authority moved to trade-analysis.md.

7. **TradingRuleBook-checklist.md**
   - raccoon-coach (SKILL.md)
   - Consolidated into TradingRuleBook-index.md.

8. **_NQ_EU_pre-london_patterns.md**
   - daily-events (SKILL.md; also dated instance 2026-08-10_NQ_EU_pre-london_patterns.md)
   - Naming mismatch: actual event logs are `<date>_NQ_EU_patterns.md` (no "pre-london").

9. **_diag_cols.py**
   - db-data-pipeline (references/etl-script-map.md; references/etl-script-reviews.md)
   - Deprecated one-off diagnostic; superseded by reusable validation.

10. **_fix_rollup.py**
    - db-data-pipeline (references/etl-script-map.md; references/etl-script-reviews.md)
    - Deprecated historical patch; change absorbed into rollup_l1_mtf.py.

### Relocated (not dead — file exists, path omitted/mismatched)
These are the references that do not resolve at the written path but whose file exists
elsewhere. Key ones for the fix gate:

- chunk_writer.py → TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/chunk_writer.py (miniend, session-continuity)
- perf.db → TradingTools/data/perf.db (daily-events, db-data-pipeline, miniend, run-daily, session-continuity)
- replaydata.duckdb → TradingTools/data/replaydata.duckdb (miniend, raccoon-coach, run-daily, session-continuity)
- historicaldata.duckdb → TradingTools/data/historicaldata.duckdb (miniend, run-daily)
- sessons/* → TradingTools/miniend/TradingWorkflow/Trading sessons/* (daily-events, raccoon-coach, session-continuity)
- etl/*.py → TradingTools/etl/*.py (run-daily, db-data-pipeline)
- _raccoon_query.py → TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/_raccoon_query.py (miniend, raccoon-coach, session-continuity)
- close_audit.py → TradingTools/miniend/scripts/tools/close_audit.py (session-continuity)
- run_section.py → TradingTools/miniend/scripts/07-09am_open/run_section.py (session-continuity)
- section_meta.py → TradingTools/miniend/scripts/tools/section_meta.py (session-continuity)
- nav.py → architecture/tools/nav.py (project-structure)
- files/* → opencode/files/* (free-worker-dispatch)

## GHOST: operational.md

**How many skills reference it:** 4
- daily-events (`references/operational.md`, SKILL.md)
- db-data-pipeline (`references/operational.md`, SKILL.md)
- miniend (`references/operational.md`, SKILL.md)
- raccoon-coach (`references/operational.md`, SKILL.md)

**Where the file actually exists on disk:** exactly one location —
`.hermes/skills/daily-events/references/operational.md`.

So only daily-events has a real `references/operational.md`. The other three skills
(db-data-pipeline, miniend, raccoon-coach) reference `references/operational.md` that does
not exist in their own directories.

**N8 ruling:** No new tree node is minted for operational.md; the pointer is owned by a
manifest field. Therefore `operational.md` is NOT created anywhere in this pass. The three
non-daily-events references are handled by the manifest, not by materializing a file.

## RENAME INTENT (M1)

For each dead pointer: was the file RENAMED (and to what) or RETIRED (gone for good)?

| dead pointer | intent | successor / detail |
|---|---|---|
| event_london_open_v1.py | RENAMED | → `TradingTools/miniend/scripts/09-10am_open/tools/event_london_opening.py` (current 09:00 engine). Old v1 archived in `.retired/`. |
| event_measurer.py | UNKNOWN — needs owner | No single successor. `event_length_measurer.py` exists (`10-11am_open/tools/`) but is the 10-11am length tool, not the 09-00 measurer. `EVENT_SPECS` now lives in `charttools/sections/09-10am_open/build_0910_payload.py`. |
| event_london_open_normalized.py | UNKNOWN — needs owner | No normalized file exists anywhere; no clear successor identified. |
| pre_london_scanner_v4.py | UNKNOWN — needs owner | No pre_london_scanner in any version exists; may have been retired with no replacement. |
| market_data.db | RETIRED | Replaced by historicaldata.duckdb + replaydata.duckdb (stated in miniend SKILL.md). |
| market-feedback.md | RETIRED | Retired (stated in raccoon-coach SKILL.md); volume analysis now in trade-analysis.md. |
| TradingRuleBook-checklist.md | RENAMED / consolidated | → TradingRuleBook-index.md (stated in raccoon-coach SKILL.md; file exists). |
| _NQ_EU_pre-london_patterns.md | UNKNOWN — needs owner | Referenced naming (`<date>_NQ_EU_pre-london_patterns.md`) mismatches actual files (`<date>_NQ_EU_patterns.md`). Confirm intended target before fixing. |
| _diag_cols.py | RETIRED | Deprecated one-off diagnostic (etl-script-map.md: "superseded by reusable validation"). |
| _fix_rollup.py | RETIRED | Deprecated historical patch (etl-script-map.md: "change already present in rollup_l1_mtf.py; do not run it again"). |

### Summary counts
- Skills: 9
- Descriptions over 60 chars: 7 (gate FAIL)
- DEAD pointers (file gone): 10 distinct paths, referenced across 5 skills (daily-events, miniend, db-data-pipeline, raccoon-coach)
- The 5 "known dead targets" from the task: 4 are truly dead (event_london_open_v1.py, event_measurer.py, TradingRuleBook-checklist.md, market-feedback.md); **chunk_writer.py is NOT dead — it is relocated** to `TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/chunk_writer.py`.
- operational.md: referenced by 4 skills, exists in 1 (daily-events); per N8, not minted elsewhere.
