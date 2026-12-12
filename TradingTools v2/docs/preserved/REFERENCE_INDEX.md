# REFERENCE INDEX — scribe / reports / CSV→DB side (multi-session map, 2026-12-10)
## Read THIS first every session. Open deep files only on the trigger named.

Why this file exists: this side-project spans many sessions. The S1–S6 FINAL
plans (~1,618 lines / ~155 KB) govern the whole restructure — re-reading them
every session burns tokens for facts that rarely change. This index distils
each one to its load-bearing claim + the trigger that justifies opening it.

Tiers: **A** = read at session start (small, current) · **B** = open only when
your task touches it · **C** = archive/skip unless doing the coverage audit.

---

## TIER A — session-start set (~15 min, replaces re-reading everything)

| # | File (absolute path under `E:\1TradingApp\`) | Lines | Why / what you get |
|---|---|---|---|
| A1 | `TradingTools v2\_loop\loop_state.py` → run `E:/1TradingApp/.venv/Scripts/python.exe "TradingTools v2/_loop/loop_state.py" --list` | 204 (script) | **Live gate state** — never quote gate status from memory. Output today: 11/16 DONE, HOLD P2.3/P3.1 (#13 your format), P3.2 (your hold), P3.4, P4.2 |
| A2 | `TradingTools\miniend\scripts\scribe_v1\Plans to expand\active_EDITING_SCRIPTS_LOOP.md` STATE + BUILD_LOG last entry | 117+220 | **Live build state (supersedes PROPOSAL for status): DONE leaves 27-34, next = presession A. PROPOSAL_RAW_FILES_TO_DB.md archived 2026-12-11 (Archive/)** |
| A3 | `TradingTools\miniend\scripts\Notes.md` §§Update 4–5 only (lines 9–190) | ~180 | Owner's live requirements/thinking. Updates 1–3 are done history — skip |
| A4 | `TradingTools v2\OPEN_ISSUES.md` — relevant issue # only (see §4) | 413 total | The 16 open issues, incl. #13/#14 (484 resolved correct, 504 stale), #15/#16 (delete gate + coverage audit) |
| A5 | `TradingTools v2\Plans\Approved plan (not started)\Trading PRODUCTION\MANIFEST.md` | 99 | Single gate order satisfying all six plans + owner decisions still required. The map of maps |
| A6 | `TradingTools\data\perf.db.schema.md` | 130 | perf.db column truth (6 tables today: sessions/trades/metrics/rule_violations/trade_patterns/daily_sessions). Read before any SQL |

Session-start recipe: A1 command → A2 → A3 (Update 4/5) → A4 issue matching
your task → A5 only if sequencing is in doubt → A6 only if querying perf.db.

## TIER B — this side's core docs (open by task)

### Scribe (live note clerk)
| File (`...\miniend\scripts\scribe_v1\`) | Lines | Open when |
|---|---|---|
| `OPERATING.md` | 197 | Live trading / Bonsai server work: §0 why (turn economics), §1 server cmd + fingerprint `b12178-03ec60072`, §2 background+notify rule, §3 per-mode data contract |
| `README.md` | 89 | Running scribe: the 4 commands, guarantees, verification ladder |
| `LIMITATIONS.md` | 42 | Before touching auto-grid/dedupe/state: #1 date=prose, #2 dedupe key=trade#, #3 dotfiles, #4 no-DB-by-design, #5 3-call budget=prompt-level, #6 manual `--count` |
| `scribe_pro_prompt.md` | 36 | **Origin T1 — edit here only.** observation/prediction/trade/lesson templates, byte-stable |
| `scribe_pro.py` | 324 | Code work: modes `--raw`(:203) `--inbox` brief(:242) `--auto-grid`(:114), fragment staging(:79–97, writes `journal/<date>/<HHMMSS>_<kind>.md`), probe(:46) |
| `scribe_bridge.py` | 156 | Never in anger — legacy v0, retire in expansion Ph.4 |

### Plans in `Plans to expand\` (this folder)
| File | Lines | Open when |
|---|---|---|
| `Archive/EXPANSION_PLAN.md` | 226 | Scribe-restructure decisions: Q1–Q6 answers (scripts-first, JSON split, delegation rule), §7.2 automation inventory + scriptability 1–10 table, §7.3 query-lib dissection |
| `Archive/MASTER_BUILD_PLAN.md` | 257 | The census: §0.1 report generations, §0.3 script keepers, §0.5 rules-last (4 files), Ph0–7 order, §3 sample-first DB ingestion |
| `Archive/PROPOSAL_RAW_FILES_TO_DB.md` | 239 | ARCHIVED 2026-12-11. Early synthesis; live status = LOOP STATE + BUILD_LOG |
| `Archive/APPROACH_PROTOTYPE_FIRST.md` | ~150 | **Current build approach (2026-12-10): Gather(copy+strip) → golden prototype → Harden → Sections → Rules → Delete gate.** Supersedes phase order in PROPOSAL §6 / MASTER §4. Includes canonical homes map, strip list, S-final erratum protocol |
| `S7_SCRIBE_AND_SESSION_PIPELINE.md` + `TEMPLATES.md` + `BUILD_LOG.md` | ~120/~60/~30 | **S7 section (working, born 2026-12-10): 6-step consistency protocol (Locate→Copy→Strip→Test→Erratum→Log), lifecycle tiers RAW→PROCESSED→RENDERED→EVIDENCE→DB, canonical homes, DB zones, gates S7-G0..G6. TEMPLATES = T1/T2/T3 origins + union + sign-off. BUILD_LOG = per-unit entries, write at session end. Read S7 plan first in Tier A from now on** |
| `Archive/SCRIPT_REGISTER.md` | ~110 | **S7-G0 register: 12 KEEP(-STRIP/PARTIAL) scripts with per-script strip lists + homes + delegate, REFERENCE-ONLY ×5, EXCLUDED market-data group, agent matrix (scripts/opencode/Bonsai/Hermes/owner). Draft — approve before any copy/strip** |
| `Archive/SKELETON_PIPELINE_PLAN.md` | ~85 | **PRODUCTION-READY execution checklist Steps 0–12 (register approval → G0 → investigations → dissection → parser → start → golden slice → scribe → end-prep → Step-9 format/DB freeze → backlog → bulk → rules/promotion). Planning CLOSED 2026-12-10 except rules + Step-9 freeze. New production session starts here** |
| `PIPELINE_ORGANISER_SIMPLE.md` | ~75 | **Single whole-pipeline map (2026-12-11): session rhythm, who/how/acceptance per Step 0–12 by pointer (no duplicated detail), Step-0 owner checklist incl. D-SCRIBE-HOME (S7 miniend/scripts/scribe vs S1 Erratum-2 five-folder miniend), measured-today box. Read with SKELETON at session start; BUILD_LOG (20) = Step 0 pending owner** |
| `UPDATE_5_5_PLAN.md` | ~90 | **Update 5.5 small-change plans (2026-12-11, PLAN ONLY): clusters A–H (pre-session keepers, phase schedule, carried rules, predictions, observations, trigger timing, WAH pack, right/improve+lessons) with measured details (sentiment EAV schema, real 15s delta, event_data manifests, WAH 24) + numbered OPEN Qs per cluster for owner. Build order proposed; nothing built from it yet** |
| `active_EDITING_SCRIPTS_LOOP.md` | ~85 | **THE multi-session loop (2026-12-11): intentions, STATE snapshot, 8-step per-script loop (contract->fixture->leaf->local prove->integrate->legacy check->independent verify->log/promote), session rhythm, roles/rails, hard rules, definition-of-done, candidate queue. Read at every session start so owner never re-explains the loop. Legacy-test verdict lands as BUILD_LOG (26)+** |
| `REPORT_RULEBOOK.md` | ~90 | **Report-format law for models/scripts (RPT-1..7, errata process); RPT-4 auto-segment v2 verified (31). Read with LOOP at session start** |

### 11-26 golden prototype (`...\miniend\scripts\testing_trading-11_26\`)
| File | Lines | Open when |
|---|---|---|
| `2026-11-26_NQ_EU.md` | 465 | Need the actual report shape: Pre-Session → Phase Schedule → Predictions (~17 observations) → 📊 Trades (40 rows, +$3,518.56) → Summary → 📦 Lessons |
| `FORMAT_FILTER_2026-08-10_vs_2026-11-26.md` | 113 | Deciding what old formats contribute: the six IMPORTs (Risk plan, Scenario table, Rules checked, PARTIAL, capture rate, Rules-to-drill) + Feedback bloat verdict |
| `WHAT_ACTUALLY_HAPPENED_measurements.md` | 71 | Building the measurement pack: 24 deduped WAH measurements (#1–24), scriptable core ≈15, suggested flat-row script shape at foot |
| `HANDOFF.md` · `template_NQ_EU_patterns.md` (367) · `template_11_25_session.md` (60) | — | Provenance only; templates byte-identical 11-25→11-26 (measured in SCRIBE_AND_1126) |

### ETL chain — "finally some quality" (`TradingTools\etl\trades_report\`; v2 copies in `TradingTools v2\etl\trades_report\`)
| File | Lines | Role / open when |
|---|---|---|
| `csv_to_index_md.py` | 936 | **The ONE parser (P0.2 DONE)** + formatting prototype to extract (format_trade_row, fingerprint merge, manual-edit preservation, `enrich_exit_quality`). Open for Ph.2 extraction only — big file, read in sections |
| `parse_grid_csv.py` | 277 | Grid CSV → enriched dicts. **LEGACY BUG: applies -1h 'BST→UTC' (`:30,48-52`, fields `entry_time_bst`) — REJECT, do not use.** csv_to_index_md (`:103,229` 'already UTC') is the one parser; keep only as reference |
| `migrate_index_md.py` | 445 | MD → reviewed JSON (the Phase-5 step in new chain). **OPEN_ISSUES #2: two real bugs, patched NOT executed — read that issue first** |
| `review_trades.py` | 320 | The review gate (only JSON that survives). Open when building step 5 |
| `commit_trades.py` | 247 | Reviewed JSON → perf.db, `--replace` idempotent. Open for DB-write work |
| `create_trades_schema.py` · `fix_schema.py` | 191 · 44 | Schema creation / CHECK-relax fixes. Open only for schema work |
| `session_aggregator.py` · `session_queries.py` · `session_display.py` | 326 · 480 · 543 | Post-import reporting/query/display. Tier B-late — not pipeline |
| `README.md` (351) · `PLAN.md` (189) | — | Pipeline usage map; rule-detection feasibility matrix. Skim README §Data Flow when unsure which importer |

### Query/measurement sources
| File | Open when |
|---|---|
| `...\TradingWorkflow\Trading sessons\query-ai-scripts\_raccoon_query.py` | Dissection target (EXPANSION §7.3): `query_overnight_hl`, `query_vwap_at`, `query_bars_raw(+extra_cols)`, hourly/VWAP fns. CLI prints tables today; lib = return rows. Run only under `.venv` python |
| `...\query-ai-scripts\session_startup.py` | Pre-Session block source (replace contents, keep name per MASTER §0.3) |
| `TradingTools\data\replaydata.duckdb` / `historicaldata.duckdb` | Bars authority (15s/1min, delta/book cols in replay). Scope rule: trade questions ONLY from `TradingTools\data\` |
| `TradingTools\data\news_sentiment.duckdb` | Stored daily sentiment — read-only lookup (score 1/10 scriptable). v2 copy stale (Dec 8) — re-copy at bulk |
| `TradingTools v2\scripts\sections\*\event_data` | Phase Schedule source (major/custom events ≤14:30 UTC) + section findings |
| `TradingTools\miniend\TradingWorkflow\trade-analysis.md` | **Origin T2 — edit first.** Session Logging Protocol + Analysis Levels 1–3; foundation model old Feedback was generated from |
| `...\testing_trading-11_26\template_NQ_EU_session.md` (+v2 copies) | **Origin T3.** Session report structure |

### Report corpus generations (the "one format" union sources, MASTER §0.1/§1)
| Generation | Where | Contributes |
|---|---|---|
| Feedback era (9 files) | `TradingWorkflow\Feedback\2026-07-27…2026-08-07_*.md` | Per-trade Analysis questions, WAH measurements, Raccoon verdicts |
| Index era (4 + index) | `TradingWorkflow\Trading sessons\2026-08-10_*.md`, `Trading_Index.md` | Trade rows, manual grades/notes preservation, EU/MID/US suffix derivation |
| MID template skeleton | `Trading sessons\2026-08-10_NQ_MID.md` (blank template + 1 example row — caveat!) | Pre-commit discipline: Risk plan, Rules checked, capture rate, measurement tracker |
| 11-26 canonical | testing_trading-11_26 (above) | Pre-Session keepers, Prediction/Observation blocks, Summary |
| Frozen frame | Production P3.3: 8-section template + 32-rule namespace (DONE) | The union lands inside this, not beside it |

## TIER B — Trading PRODUCTION docs (open by question, not by default)
Root: `TradingTools v2\Plans\Approved plan (not started)\Trading PRODUCTION\`
| File | Lines | The one question it answers |
|---|---|---|
| `ANSWERS-Q1-Q2.md` | 123 | What's left / why tree placement |
| `ANSWERS-Q3.md` | 128 | Structure leftovers; template+generator status (both missing — that's Ph.2/7) |
| `BUILD_STRATEGY.md` | 211 | How to build (5-layer model); §6 = 6 blocking plan-drift corrections (P0.3) |
| `CROSS_SECTION_SYNTHESIS.md` | 143 | Cross-section seams X1… — open when two sections seem to conflict |
| `RESTRUCTURE-PLAN-UPDATE.md` | 215 | Whole-restructure order + measurement that decides it |
| `PLAN_RELATIONSHIP.md` · `PROGRESS.md` · `PROGRESS-CHECK-2026-12-08.md` | 121/114/137 | Dated progress snapshots (Dec 8) — superseded by A1 live list; open only for defect history (doubled-path bug, ghost `13_STRUCTURE_CONTRACT.md`, `event-list.md` in archive zone) |
| `Imp DECISIONS-IMPORT-ROOT.md` | 190 | Import-root problem decision record — open only for import/path work |
| `we_forgot_etl\README.md` (40) → then by need: `ETL_CENSUS_…` (116, 27 scripts/6,572 lines census) · `ETL_DISPOSITION_PLAN.md` (172, 9 keepers survive) · `ETL_ADJUSTMENT_PLAN.md` (185, per-script changes for new architecture) · `REVIEW_SECOND_PASS_Final.md` (358, verify claims/corrections) | — | ETL scope decisions. **For this side-project: DISPOSITION + ADJUSTMENT are the two that matter** |
| `we_forgot_etl\SCRIBE_AND_1126_INTEGRATION.md` (213) | — | Scribe↔Production placement: scribe = fragment producer, never day-file/DB writer; 11-26 measured defects (header order, 06:55 mismatch, 4 P&L formats) |
| `we_forgot_etl\SESSION_PLAN_SCRIBE_1126_BUILDORDER.md` (292) | — | `--raw` vs `--inbox` (there is NO `--index`); `auto_grid()` redundant vs ETL parser verdict |
| `we_forgot_etl\SCRIBE_FRAGMENT_PATCH.md` (79) | — | What fragment mode changed (5 edits) + what's deliberately NOT done (renderer) |

## S1–S6 FINAL plans — DISTILLED (do not re-read; open only on trigger)
Root: `…\Trading PRODUCTION\S<n>_FINAL.md` · Total ~1,618 lines. Each §0 one-line finding below IS the summary.

| Plan | Owns (one line) | Load-bearing frozen facts | Open it ONLY when |
|---|---|---|---|
| **S1 SKELETON** (299L) | Tree, containers, DB pin, delete gate | Spine: **broker fill = record, DB derived, md authored**. Tree frozen (P2.4). Fill record 15 CSVs. `13_STRUCTURE_CONTRACT.md` is a ghost (doesn't exist — S1-G10 ruling owed) | Path/tree/pin/delete-gate work; `record_class`/`source_layer` questions |
| **S2 NEW REPORT** (289L) | Day file + fragments + renderer | **One instrument-day file, block = append-only fragment rendered in, loss-first 8 sections, field dictionary (every number re-derivable)**. Scribe writes fragments, renderer (P3.4 HOLD) builds day file | Renderer/fragment-format work (this project's Ph.7) |
| **S3 RULEBOOK** (266L) | 32 rules, evidence→DB | **32 rules derived never stored; 29/32 complete; R-MGMT-07 retired, R-MGMT-09→observations, R-DIR-01 never minted; evidence to DB before archive (O1)** = P3.2 HOLD gate | Rules/lessons schema work (Ph.6 — rules move LAST) |
| **S4 OLD MODEL** (251L) | Corpus migration conflicts | 20-file corpus conflicts (byte-identical triple, split 07-27, truncated log gate, oracle 79→44). P2.3 HOLD = corpus→day containers | Corpus migration / census-gap explanation work (Ph.5) |
| **S5 SCRIPTS+FILLS** (299L) | Live-script extraction, fill census, templates | 2 live scripts sat in archive-bound folders (extract FIRST G0); fills carve-out; one parser P0.2; never auto-fill cells no source supplies | Parser/census/template-builder work (Ph.2–3) — the most relevant FINAL for this side |
| **S6 SKILLS** (214L) | Skill census, sell gates, pointer audit | Pointer audit done before freeze (P2.2); desc-cap gate itself was broken (measures 1 char) | Skill/pointer work only — otherwise skip |

## §4 OPEN_ISSUES quick-map (`TradingTools v2\OPEN_ISSUES.md`, read the # you touch)
#1 replaydata ghost tables · #2 migrate_index_md 2 bugs (patched, not run) ·
#3 perf.db locked by replaydata · #4 trade count 481/484/504 ·
#5 stray data/duckdb artifacts · #6 TRADING_SESSIONS→v1 tree ·
#7 spread cols dead (real defect) · #8 S6 census stale · #9 review flags ×3 trades ·
**#10 records upload ON HOLD (your format)** · #11 dead skill pointers (12) ·
#12 sections/ duplication · **#13 four gates on one input (deferred by you)** ·
**#14 RESOLVED: 484 correct, 504 stale** · #15 P4.2 delete gate blocked ·
#16 ~77 plan gates vs 16 build gates — coverage audit owed (NEXT_SESSION's first task).

## Standing facts (measured, do not re-derive)
- v1 perf.db (live, today): 9 sessions / 82 trades. v2 count **484 RESOLVED correct** (#14); 504/$22,374.36 is the stale plan claim. 481 appears in #4 — open #4 before any census claim.
- 11-26: 3 CSVs exported Dec 7/8 (6+21+14 rows), report = 40 trades, +$3,518.56, 62.5% WR. Entry-date parse is truth; filename is export time.
- Scribe economics (OPERATING §0): ~24–26 turns saved (~78%), ~4 turns/note, auto-grid = 0 user turns. Bulk profile ~59s; thinking for `--raw`.
- Local Bonsai + scribe run DETACHED background+notify — never foreground in live trading; never `delegate_task` for live filing.
- Python: always `E:/1TradingApp/.venv/Scripts/python.exe`. Bare `python3` here = broken WindowsApps alias (exit 126, measured 2026-12-10). UTC literal everywhere; **NO timezone conversion anywhere in the new pipeline** — Grid CSV timestamps are already UTC (11-26 CSV 06:57:18 AM == report 06:57:18 UTC). The 'BST→UTC' -1h shift exists ONLY in legacy parse_grid_csv.py:30,48-52 and is rejected; csv_to_index_md.py:103,229 keeps UTC as-is.
- Dates: session folders isolated — inherit rules/doctrines only, never records.
- Rules files move LAST (~4): `TradingRuleBook.md`, `TradingRuleBook-index.md`, `OBV_MFI_RuleBook.md`, `trade-analysis.md` (T2 moves earlier as *model*, content rules last).

## Skills to load (instead of reading files)
`miniend` (data authority, perf.db scope rule) · `project-structure` (paths) ·
`raccoon-coach` (live `_raccoon_query`/`session_startup` use) ·
`worker-route` (which execution rail) · `free-worker-dispatch` (opencode workers).
Load via skill_view on trigger — do not cat skill files.

---
*Maintained by: append corrections here when a file's role/status changes;
this index is the token-cheap memory of the whole side-project. Trash-panda
rules apply: hoard the map, not every leaflet.* 🦝
