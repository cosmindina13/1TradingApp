# hy4 S1 Proposal v3 (FULL PICTURE) — SKELETON

> **Author:** hy4-flash-free (OrcaRouter)
> **Date:** 2026-12-07
> **Section:** S1 SKELETON — the keystone (correction pass, NOT a re-proposal)
> **Basis:** FULL Gauntlet — S1 (my v2, raccoon, tinsel, seaglass) + P2_S1_FINAL + P3_S1_DATA + S2_REPORT + S3_RULEBOOK + S4_OLDMODEL + S5_TEMPLATES + S6_SKILLS + 10 coordinator-verified facts + my own read-only probes
> **Rule:** Plans only. No file moved. No DB written. `pre_approved_plans/` read-only. Source tree and DBs untouched.
> **Supersedes:** `Proposals_S1/hy4/S1_SKELETON_v2.md` (85 lines). Where v2 and this file disagree, **this file wins**.

---

## 0. What changed since my v2 — the assumption break list (A7)

This is the reason for this run. I went line-by-line through my 85-line v2 against the ten verified facts. v2 was written when only S1 existed; it inherits the raccoon/tinsel/seaglass base tree by reference ("Base tree stands", v2 §1 L35) and adds only manifest/DB/export hardening. **Every inherited base-tree assumption is now load-bearing and wrong.** Each row below names the v2 line and the exact false assumption.

| # | Verified fact (dispatch §3) | v2 line(s) that break | What v2 assumed (verbatim or implied) | Why it is now false | v3 correction |
|---|---|---|---|---|---|
| **B1** | **The CSVs hold 2.4× the old corpus P&L**: 07-27 = **111 fills / $5,852.24** vs md **65 trades / $2,710.55** (S4 M2c) | L6 ("all read; nothing already proposed is re-proposed"), L15 ("CSV 504/15-not-12 ... respected as settled"), L33-38 (base tree stands), L36 (`data/` gains overlay) | CSVs are a *row count to import into a DB* (504 rows), never the **record**. `evidence/findings/` + `data/` are the only evidence nodes. The md report trade table is the record of a session. | S4 measured the CSVs as the **true fill record**; the md files are an incomplete transcription (07-27 PM block: 99 fills / $4,264.16 that the md never recorded). Treating md as authority silently loses **46 fills / $3,141.69**. | New top-level **`fills/`** node (A1) is the canonical record. `D-EVIDENCE-DB` holds a *derived* `fills` table + the raw tick tape; md reports are demoted to `session/archive/` with a `record_authority` flag. |
| **B2** | **Only the pre-session block is auto-fillable** (4/20 fields DB-derivable, 10 author, **6 unrecoverable**) (S5 V1) | L15 ("machine-only backfill ... respected as settled"), L37 (`check_receipt` gains provenance fields) | "Machine-only backfill" was accepted as a blanket solution: DB can backfill the report's machine fields. No distinction between pre-session and per-trade blocks. | S5 proved the per-trade Result block is a **broker transcription**: entry/exit price+seconds, duration_s, P&L, exit reason and the P&L family are **UNRECOVERABLE** from `bars_1min`. Only pre-session `:15-20`/`:32` auto-fill. | New **`broker_export/`** node (A4) + `NOT-RECOVERABLE` markers; `record_authority` field; no plan may promise a fully auto-filled template. |
| **B3** | **`bars_1min` has 26 columns, not 12** (14 order-book extras: `spread`, `book_imbalance_0_5`, `liquidity_score_0_10`, `vwap_dev_bps`, …). **`bars` table does not exist** (S3 M4/M5) | L19 ("append-only replaydata + `bar_corrections` overlay"), L37 (`data/` gains `bar_corrections/`), L66 ("`bar_corrections` overlay row count vs raw bucket count") | There is a `bars` table to overlay/correct; the raw bucket schema is the 12 documented columns. `bar_corrections` is a valid overlay target. | `DESCRIBE bars_1min` => **26 columns**; `SELECT count(*) FROM bars` => **Catalog Error: table does not exist**. My own overlay name targets a phantom table. (S5 said "27"; my probe resolves it to **26** — 12 + 14 extras.) | Rename overlay to **`bars_1min_corrections/`**, append-only; forbid any `FROM bars` in bound SQL; `db_role` pins `bars_1min` 26-col schema. |
| **B4** | **Root `data/` has no usable DB** — 12,288-byte `replaydata.duckdb` stub with **0 user tables**; all 5 DBs live in `TradingTools/data/` (S6, my probe) | L36 (`data/` gains `bar_corrections/` + `db_role.json`), L63 (`root_manifest` completeness), L64 (`junction_registry`) | One undifferentiated `data/` node; "the DB lives in data/" — no source/target distinction, no forbidden root. | Two `data/` roots exist. Root `data/` holds a stub + parquet under `features/`/`raw/`; `TradingTools/data/` holds the 5 real DBs. A v2-style `data/` node would bind to the stub and every later query returns empty. | A3: `SRC_DB = TradingTools/data/` (canonical), `TARGET_DB = TradingTools v2/data/`, `FORBIDDEN_DB = E:/1TradingApp/data/`. `.role` markers on all three. |
| **B5** | **`Trading sessons/` holds 11/20 old files AND 4 live scripts + a classifier** (S4 M5; my listing) | L15 ("classifier quarantine ... respected as settled"), L33-38 (base tree stands; `session/archive/` has no live-code carve-out), L46 (nothing dies about a misspelled folder) | "Classifier quarantine" = put the classifier md + 2 measurers in `UNCLASSIFIED/` and archive the rest of the folder. The folder is a pure archive. | S4 proved `event_phase_classifier_{plan,status}.md`, `measure_*.py`, `event-list.md` and `query-ai-scripts/` are **running code** parked in a misspelled archive folder. Quarantine/archive kills a working scanner. | A2 + A6: extract **before** archive to `tooling/live/`; `UNCLASSIFIED/` is for unexamined *non-executing* content only; absorb and delete the `Sessons` name. |
| **B6** | **`trades` is a raw tick tape** (1,564,697 rows), **not a trade ledger** — no `mae/mfe/exit_type` (S3 M4/M5) | L19 (append-only raw buckets), L66 (overlay proof) | "Raw data" is buckets only; a `trades` table, if present, is the trade ledger and can backfill per-trade fields. | `trades` = tick tape (`instrument, session_date, ts_ns, side, price, size, nanos`). It carries **zero** fill/P&L/exit fields. It is *not* a source for the Result block. | `trades` stays read-only in `data/` and is explicitly labelled **tick tape, not ledger**; ledger authority moves to `fills/` + `broker_export/`. |
| **B7** | **Reference has 3 species**: `CONTENT.LIBRARY` (roast/soft-paw), `POINTER.MAP`, `REFERENCE.LOOKUP` (S6) | L33-38 (base tree has a single `reference/` with only `pattern-log.md`), L43 (`.role` markers only for `rules/`, `data/`, …) | One `reference/` folder holding one pattern-log file. All reference content is stable lookup data. | Three different admission tests exist; mixing them recreates the parallel-store problem. v2 names none of them and gives `reference/` no `.role`. | A5: **one `reference/` node, three typed children** — `lookup/`, `content-library/`, `pointer-map/` — each with its own admission test and `.role`. |
| **B8** | **`.agents/skills` is a junction to `.hermes/skills`** — one store (my probe: reparse point, identical entries) | L36 (`junction_registry.json` every symlink/junction target), L64 ("every junction target exists") | Junction registry is a generic completeness check; no specific junction was named. | The single most important junction in the tree was never registered. A move of "skills" through one path silently moves both. | `reference/pointer-map/junction-registry.json` pins `.agents/skills → .hermes/skills`, one store, never duplicated; S6 rewrite hits one place. |
| **B9** | **5 of 6 in-scope skills break the 60-char description cap; `miniend`'s own query examples crash**; 12 dead pointers (S6 W1) | L15 ("pointer-stub expiry ... respected as settled"), L9 (note: v2 was reconstructed), L41-43 (schema fields) | Skill work is a late S6 trim; S1 only freezes tree paths. No pointer-status field, no description-cap check. | 12 unique BROKEN/WRONG_PATH targets, 5/6 descriptions >60 chars, and `miniend` query examples fail — the pointers S1 freezes are already dead. | `reference/pointer-map/skill-pointer-map.json` carries `pointer_status` + `runnable_command`; S6 gate runs **before** path freeze, not after. |
| **B10** | **The 08-03/08-10 "trio" is ONE file, three names** (md5 `4a827785…`); **5 dead rule IDs / 14 citations**; `PHASE_*` ⊥ `R-SESSION` (S4 M1, S5 V4, dispatch fact 8) | L15 ("08-010 / triple-... respected as settled"), L33-38, L59 (Phase exit tokens) | "Two byte-identical 08-10 pairs (`dc7778c7`, `d659ac7f`)" inherited from P3/raccoon; the triple was mentioned but never given a tree node. | S4: `dc7778c7`/`d659ac7f` are **real distinct files**, not duplicates; the triple is one 148-line file wearing three names. Dead rule IDs must be tombstoned, not minted; phase tokens cannot join rule IDs. | `session/archive/REPORT-UNSTRUCTURED/2026-08-03_NQ_template.md` = ONE survivor; two dead names in manifest. `rules/` carries tombstones; `reference/lookup/pattern-log.md` carries `window_bounds` for a UTC join. |

**Additional inherited assumptions from v2 L15 that are now explicitly withdrawn** (they were listed as "settled" and are not, against the full picture): "CSV 504/15-not-12" — 504 is a row count from a different corpus; the fill record is 111/$5,852.24 for 07-27 (B1). "classifier quarantine" (B5). "machine-only backfill" (B2). "`bar_corrections` overlay" (B3). "two replaydata copies" — resolved to stub-vs-real, not two equal candidates (B4).

---

## 1. The tree, as a complete path listing (every node, every destination)

`TARGET_ROOT = E:/1TradingApp/TradingTools v2/` · `SRC_ROOT = E:/1TradingApp/TradingTools/miniend/` · `SRC_DB = E:/1TradingApp/TradingTools/data/` · `FORBIDDEN_DB = E:/1TradingApp/data/`.

```
TradingTools v2/                                   # ROOT — canonical target; .role=target_root
├── rules/                                         # D-RULES — normative only; .role=rules
│   ├── TradingRuleBook.md                         # 32 headings; R-MGMT-09 moved out; 31 normative
│   ├── TradingRuleBook-index.md                   # GENERATED from headings (no hand-stored count)
│   ├── Daily_Events_UTC.md                        # normative UTC event table; ASCII map dies
│   ├── OBV_MFI_RuleBook.md                        # separate TESTING namespace
│   ├── query-catalog.md                           # SRC: TradingTools/miniend/query-catalog.md
│   ├── perf.db.schema.md                          # SRC: TradingTools/data/perf.db.schema.md
│   ├── event-list.md                              # only if content test = DOC index; else dies
│   │                                              #   (live scanner copy lives in tooling/live/)
│   ├── trading-reference.md                       # pointer stub + expiry grep
│   ├── trade-analysis.md                          # reduced field pointer
│   └── _tombstones/                               # 5 dead rule IDs + R-EXIT-01 + R-DIR-01
│       └── dead-rule-ids.json                     # never mint; citations → tombstone, 14 recorded
├── observations/                                  # D-RULES non-penalizable; .role=rules
│   └── R-MGMT-09.md                               # OBSERVATION only; pointer from rules/
├── guidance/                                      # D-GUIDANCE; .role=guidance
│   ├── README.md                                  # admission test founder file
│   ├── OpeningUS.md                               # S4 #9: study doc (timing library, entry rules)
│   ├── Trading_Index_retired.md                   # S4 #10: OLD 83-line index; R-EXIT-01 ghost
│   └── pre-session_prep.md                        # S5 V6: 2 prose headings, 0 fields — NOT a template
├── reference/                                     # D-REFERENCE — ONE node, THREE typed children (A5)
│   ├── lookup/                                    # REFERENCE.LOOKUP; .role=reference_lookup
│   │   └── pattern-log.md                         # PHASE_* vocab + window_bounds (UTC join)
│   ├── content-library/                           # CONTENT.LIBRARY; .role=reference_content
│   │   └── roast-soft-paw-library.md              # S6 sample prose, not normative, not dated
│   └── pointer-map/                               # POINTER.MAP; .role=reference_pointer
│       ├── skill-pointer-map.json                 # 12 broken pointers + pointer_status enum
│       ├── junction-registry.json                 # .agents/skills → .hermes/skills (ONE store)
│       └── artifact-schema.json                   # producer/model_slug/redaction/upstream_logged
├── session/                                       # D-SESSION — exactly ONE session store
│   ├── template/
│   │   ├── session_template.md                    # ONE canonical 8-section template
│   │   └── (NO prep file — moved to guidance/ per S5 V6)
│   ├── 2026-11-24_NQ_EU.md                        # current reports — COUNT BY GLOB, not asserted
│   ├── 2026-11-24_NQ_0900-1000.md
│   ├── 2026-11-25_NQ_EU.md
│   ├── 2026-11-25_NQ_0800-0900.md
│   ├── 2026-11-25_NQ_0900-1000.md
│   └── archive/
│       ├── REPORT-OLD/                            # S4: 6 day files, 07-27 → 08-10
│       │   ├── 2026-07-27_NQ_0704-0803.md         # 13 trades / +$1,728.51 — separate session
│       │   ├── 2026-07-27_NQ_0828-1311.md         # 52 reported / 35 extracted; 17-trade gap record
│       │   ├── 2026-07-28_NQ.md                   # merged from Summary + Session1 + Session2
│       │   ├── 2026-08-03_NQ.md                   # merged EU + MID + US
│       │   ├── 2026-08-07_NQ.md
│       │   └── 2026-08-10_NQ.md
│       ├── REPORT-UNSTRUCTURED/
│       │   ├── 2026-08-03_NQ_template.md          # ONE survivor of md5 4a827785 (3-name triple)
│       │   └── 2026-08-10_NQ_EU_patterns.md       # pattern schema (DB-shaped artifact)
│       └── UNCLASSIFIED/                          # unexamined NON-executing content ONLY
│           └── manifest.json                      # empty if everything classified at G1
├── fills/                                         # A1 — NEW top-level; .role=fills; CANONICAL RECORD
│   ├── 2026-07-27_NQ_fills.csv                    # 111 fills / $5,852.24 (2 source CSVs joined)
│   ├── 2026-07-28_NQ_fills.csv                    # per-day, source name preserved in manifest
│   ├── 2026-08-03_NQ_fills.csv
│   ├── 2026-08-07_NQ_fills.csv
│   ├── 2026-08-10_NQ_fills.csv
│   └── fills_manifest.json                        # export timestamp → session date, md5, fill count, P&L
├── broker_export/                                 # A4 — NEW; .role=broker_export
│   ├── README.md                                  # 6 UNRECOVERABLE fields; never fabricate
│   └── grid_csv/                                  # NinjaTrader Grid CSVs, verbatim + manifest
│       ├── NinjaTrader Grid 2026-08-02 08-04 PM.csv   # 12 fills / $1,588.08
│       ├── US NinjaTrader Grid 2026-08-04 02-41 AM.csv # 99 fills / $4,264.16
│       └── … (per-export; export date ≠ session date)
├── evidence/                                      # D-EVIDENCE-DB (files) — machine output
│   └── findings/                                  # 54 legacy JSONs staged → import → cold-retain 1 cycle
├── data/                                          # D-EVIDENCE-DB (stores) — TARGET copy of SRC_DB
│   ├── replaydata.duckdb                          # RAW, READ-ONLY (410,529,792 B; 18 objects); never written
│   ├── bars_1min_corrections/                     # v2 `bar_corrections` RENAMED — bars table absent
│   │   └── overlay.json                           # append-only; never UPDATE raw buckets
│   ├── global_processed.duckdb                    # PROCESSED (bars/sessions/window_catalog); rebuild+--check
│   ├── perf.db                                    # LEGACY until measured: no copy/import/delete before gate
│   ├── historicaldata.duckdb                      # FENCED — not an S1 target
│   ├── news_sentiment.duckdb                      # FENCED — not an S1 target
│   └── db_role.json                               # token → read-replica vs write-primary
├── tooling/                                       # D-TOOLING; .role=tooling
│   ├── live/                                      # A2 — D-LIVE-TOOLING; .role=live_tooling
│   │   ├── query-ai/
│   │   │   ├── _raccoon_query.py                  # RESOLVES; --help exit 0
│   │   │   ├── session_startup.py                 # RESOLVES; --help exit 0
│   │   │   ├── chunk_writer.py                    # DEAD → removed at S5-G2
│   │   │   ├── benchmark_subagent.py              # DEAD → removed at S5-G2
│   │   │   └── TOOL-ISSUES.md                     # widen to data-logic defects (S5 D5)
│   │   ├── event_phase_classifier_plan.md         # S4 #11 — LIVE, extracted before archive
│   │   ├── event_phase_classifier_status.md       # S4 #11 — LIVE
│   │   ├── measure_0900_event.py                  # S4 #11 — LIVE
│   │   ├── measure_event_bars.py                  # S4 #11 — LIVE
│   │   └── event-list.md                          # S4 #11 — live scanner input; single home HERE
│   ├── shared/                                    # scripts/shared/ (41 files, triaged)
│   ├── shared_features/                           # scripts/shared_features/ (77 files)
│   ├── charttools/                                # scripts/charttools/ (76 files)
│   ├── windows/                                   # 6 section-packages, VERBATIM
│   │   ├── 07-09am_open/  09-10am_open/  10-11am_open/
│   │   └── 11-12am_open/  12-1pm_open/   1-230pm_open/
│   └── UNCLASSIFIED/                              # unmapped scripts subtrees, manifest-flagged
├── index/
│   └── Trading_Index.md                           # NEW rewritten index (different file from retired one)
└── _plan/
    ├── manifests/
    │   ├── root_manifest.json                     # EVERY path + .role marker (v2 retained)
    │   ├── junction_registry.json                 # v2 retained + fact 8 pinned
    │   ├── migration_map.json                     # 20 S4 files + all source groups → destination
    │   ├── check_receipt.json                     # + turn_budget/max_turns/model_slug/producer/
    │   │                                          #   upstream_logged/redaction_applied (v2 retained)
    │   ├── survivor_map.json                      # triple + 2 pairs: dead slot → survivor
    │   └── validation_logs/
    └── 13_STRUCTURE_CONTRACT.md                   # survives; 01..12 tombstoned
```

**Out of perimeter (declared, never silently moved):** `E:/1TradingApp/AGENTS.md`, `opencode.json`, `.opencode/`, `architecture/`, `.agents/skills` + `.hermes/skills` (junction — rewrite in place, no copy), `E:/1TradingApp/data/` (stub + raw parquet — FORBIDDEN as DB source), `E:/1TradingApp/TradingTools/data/` (read-only source), `E:/1TradingApp/TradingTools v2 (ignore)/`.

### Destination table — every S4 source file (20) answers A6 by routing, not renaming the folder

| # | Source (`Trading sessons/` unless noted) | Destination | Gate |
|---|---|---|---|
| 1 | `Feedback/(-2026-08-03_NQ_template.md` + `2026-08-010_NQ_US.md` + `2026-08-10_NQ_MID.md` (md5 `4a827785d06f…`, ×3) | `session/archive/REPORT-UNSTRUCTURED/2026-08-03_NQ_template.md` (ONE survivor); 2 dead names in `survivor_map.json` | G2 |
| 2 | `2026-07-27_Session_Live.md` | `session/archive/REPORT-OLD/2026-07-27_NQ_0704-0803.md` | G3 |
| 3 | `2026-07-27_Session_Live_0815.md` | `session/archive/REPORT-OLD/2026-07-27_NQ_0828-1311.md` + `trade_count_reported=52`/`trade_count_extracted=35`/17-gap record | G3 |
| 4 | `Feedback/07-28_Session_Summary.md` | MERGE → `session/archive/REPORT-OLD/2026-07-28_NQ.md` | G7 |
| 5 | `Feedback/07-28_NQ_Session1.md`, `Session2.md` | same 07-28 day file | G7 |
| 6 | `Feedback/08-03_NQ_{EU,MID,US}.md` | `session/archive/REPORT-OLD/2026-08-03_NQ.md` | G7 |
| 7 | `Feedback/08-07_NQ_Session1.md` | `session/archive/REPORT-OLD/2026-08-07_NQ.md` | G7 |
| 8 | `2026-08-10_NQ_EU.md`, `2026-08-10_NQ_EU_patterns.md` | day file + `REPORT-UNSTRUCTURED/2026-08-10_NQ_EU_patterns.md` | G7 |
| 9 | `OpeningUS.md` (212 l, study doc) | `guidance/OpeningUS.md` | G1 |
| 10 | `Trading_Index.md` (83 l, 17 rows, wrong durations) | `guidance/Trading_Index_retired.md` (NEW `index/Trading_Index.md` is a rewrite, not this file) | G6 |
| 11 | `event-list.md`, `event_phase_classifier_{plan,status}.md`, `measure_{0900_event,event_bars}.py` | **`tooling/live/`** — extracted BEFORE archive | **G1 (hard)** |
| 12 | 2 template files | `session/template/session_template.md` (one canonical, byte-check) | G6 |
| — | `findings/` (54 JSON) | `evidence/findings/` → DB → cold-retain 1 cycle | G8 |
| — | `query-ai-scripts/` (4 `.py` + `TOOL-ISSUES.md`) | `tooling/live/query-ai/` | G1 |
| — | `Feedback/*.csv` + `Old TradingSessons/*.csv` | `broker_export/grid_csv/` (verbatim) + `fills/*.csv` (per-day fill record) | G3 |

**A6 decision: ABSORB + KILL THE NAME.** `Trading sessons/` is neither renamed in place nor kept. Every entry is routed by the table above before archive; the empty misspelled folder dies at G10. No new path may contain `Sessons`, a space, or a leading `(-`.

---

## 2. Node-by-node: what lives there, what arrives, what leaves

| Node | Lives there (permanent) | Arrives from | Leaves / dies at |
|---|---|---|---|
| `rules/` + `_tombstones/` | 31 normative rules, generated index, 5 dead IDs tombstoned | `TradingWorkflow/TradingRuleBook.md`, `-index.md`, `Daily_Events_UTC.md`, `OBV_MFI_RuleBook.md`, `query-catalog.md`, `TradingTools/data/perf.db.schema.md` | ASCII map, scenario cheat sheet, ET literals, `rules_count` stored value at G6; dead IDs never minted |
| `observations/` | R-MGMT-09 only, OBSERVATION status | `rules/` (moved, tombstone pointer left) | nothing |
| `guidance/` | admission-test README, old study doc, retired index, prose prep | `Trading sessons/OpeningUS.md`, `Trading_Index.md`, `testing_trading-11_24/11-24_trading_prep_9_10am.md` | no session fields imposed on prep doc |
| `reference/lookup/` | PHASE_* pattern schema + `window_bounds` | `template_NQ_EU_patterns.md` (S2: it is data, not a template) | token join to `R-SESSION-*` rejected |
| `reference/content-library/` | roast/soft-paw sample prose | S6 CONTENT blocks | never merged into skills (one store) |
| `reference/pointer-map/` | 12 broken pointers + statuses, junction registry, artifact schema | S6 grep/`os.path.exists` census, `.agents/skills` junction | no skill file copies |
| `session/` + `template/` + `archive/` | 5 current reports by glob, ONE 8-section template, 6 old day files | `testing_trading-11_2*` reports, 20-file S4 corpus | `___` scaffolds, PENDING-on-closed, `(-`/`08-010` corrupt names, 2 triple aliases |
| `fills/` | **canonical fill record** — 111 fills/$5,852.24 for 07-27 | `Old TradingSessons/*.csv`, `Feedback/*.csv` | md trade tables lose authority; DB `fills` table is a derived copy |
| `broker_export/grid_csv/` | 6 UNRECOVERABLE field values | same Grid CSVs, verbatim | no fabricated values; absent exports → `NOT-RECOVERABLE` |
| `evidence/findings/` | 54 legacy JSONs staged, 7 key-sets → 1 schema | `Trading sessons/findings/` | files cold-retire after G8 reconciliation |
| `data/` | 5 DB copies (2 canonical, 2 fenced, 1 legacy) + role token + overlay | `TradingTools/data/*.duckdb`, `perf.db` | root `data/` stub **never** copied; no UPDATE of raw buckets |
| `tooling/live/` | **4 live scripts + classifier + event-list + query-ai** | misspelled archive folder | extracted at G1; never archived, never `UNCLASSIFIED` |
| `tooling/windows/` | 6 verbatim section-packages | `scripts/*_open/` | no flatten, no inner rename (VERBATIM flag) |
| `index/` | NEW rewritten master index | `Trading sessons/Trading_Index.md` content, corrected | dead refs fixed before arrival |
| `_plan/manifests/` | all receipts, survivor maps, validation logs | every gate | 01..12 plan docs tombstoned, 13 survives |

---

## 3. The three routerules (where a new artifact goes)

- **RR-1 — RECORD RULE (authority).** A fill, P&L, price-with-seconds, duration, or exit reason goes to `fills/` + `broker_export/grid_csv/` first. `data/` may hold a *derived* table only, stamped with `source_path`/`source_line` back to the CSV. An md report value is **never** authority; if it disagrees with the CSV, the CSV wins and the md is flagged. (`trades` is a tick tape, not a ledger — RR-1 never reads fills from it.)
- **RR-2 — EXECUTABLE-BEFORE-ARCHIVE RULE.** If a file executes or is consumed by executing code (classifier, `measure_*.py`, `event-list.md`, query-ai scripts), it goes to `tooling/live/` **before** any folder-level archive. `UNCLASSIFIED/` is reserved for unexamined *non-executing* content. A misspelled folder name confers no archive status.
- **RR-3 — REFERENCE-SPECIES RULE.** One `reference/` node only. Lookup data with no date/session slot → `lookup/`; sample prose to imitate (roast/soft-paw) → `content-library/`; a path/ID map → `pointer-map/`. Each child has its own admission test and `.role` marker; nothing is filed at `reference/` root.

---

## 4. Migration order with gates

Copy never move until G10. `git status` at G0; untracked targets get `cp "$f" "$f.orig"` in the same command. v2's root guard (wrong CWD = hard error), `check_receipt` fields, typed-callable import gate and served-preview-only chart rule are retained and are preconditions of G0.

| Gate | Step | Pass condition |
|---|---|---|
| **G0 (precondition)** | Pin `SRC_ROOT`/`TARGET_ROOT`/`SRC_DB`/`FORBIDDEN_DB`; root guard; build `root_manifest.json` + `.role` markers + junction registry + `git status` | Every path has a `.role` or is a hard error; `.agents/skills→.hermes/skills` registered; root DB stub fenced; no folder created before this passes |
| **G1 (hard, NEW)** | **Extract live code from `Trading sessons/`** → `tooling/live/` (4 scripts + classifier + event-list + query-ai); route `OpeningUS.md`→`guidance/`; S6 pointer audit + description-cap fix | `_raccoon_query.py --help` and `session_startup.py --help` exit 0 at new path; classifier still runs; 0 BROKEN load pointers; 5/6 descriptions ≤60 chars before path freeze |
| **G2** | Resolve the 3-name triple + 2 real pairs | md5 `4a827785…` ×3 asserted; ONE survivor; 2 dead names in `survivor_map.json`; `dc7778c7`/`d659ac7f` recorded as distinct, not duplicates |
| **G3 (NEW)** | Import fills from CSVs to `fills/` + derived DB table; `_0815` gap record | 111 fills / $5,852.24 for 07-27; md 65/$2,710.55 flagged non-authoritative; `trade_count_reported=52` vs `extracted=35` hard gate |
| **G4 (NEW)** | Broker fields + `NOT-RECOVERABLE` markers | All 6 UNRECOVERABLE fields in `broker_export/` or explicitly marked; 0 fabricated values; `etd_s` kept distinct from `duration_s` |
| **G5 (NEW)** | Reference split into 3 typed children | Each child passes its admission test; `window_bounds` present; `PHASE_*` never joined by token to `R-SESSION-*` |
| **G6** | S3 labels → S2 template freeze → S5 schema; rules into `rules/`, 5 dead IDs tombstoned | 32/31 census resolves; zero unresolved R-IDs; 8 sections; no `___`; `bars_1min_corrections` targets a real 26-col table |
| **G7** | Migrate old reports into `session/archive/` by the 20-file table | 6 day files; both 07-27 windows preserved; `Trading sessons/` now empty of content |
| **G8** | Findings → DB; tooling transplant (windows VERBATIM); `global_processed.duckdb` rebuild + `--check` | 7 key-sets → 1 schema with null counts; entrypoints intact; `--check` green; raw `replaydata` byte-identical to G0 |
| **G9** | Full validation + copy-never-move audit + rollback rehearsal | all §8-style checks green; documented non-zero counts only |
| **G10 (delete gate)** | Delete old folders, 21 plan docs (keep 13), and the empty `Trading sessons/` name | manifest sign-off; rollback still possible from G0 snapshot until this gate |

---

## 5. Field dictionary — YOUR DELTAS ONLY

Deltas relative to **my v2** only. v2's `producer`, `model_slug`, `upstream_logged`, `redaction_applied`, `turn_budget`, `max_turns`, `db_role.token`, `.role` marker and junction fields are retained, not re-proposed.

| Field | Type / rule | Why (v3-only) |
|---|---|---|
| `record_authority` | enum `csv_fill` \| `broker_export` \| `db_derived` \| `md_report` \| `author`. `md_report` is **never** authority; a disagreement is resolved by RR-1 | B1: the md's 65/$2,710.55 cannot override the CSV's 111/$5,852.24 |
| `path_role` | `.role` marker extended with `fills`, `broker_export`, `live_tooling`, `reference_lookup`, `reference_content`, `reference_pointer` | B4/B5/B7: an unlisted path must be a hard error, so every NEW node needs a marker |
| `overlay_target` | literal `bars_1min_corrections` (v2's `bar_corrections` withdrawn) | B3: `bars` does not exist; the overlay must name a real table |
| `db_source_pin` | `{canonical: TradingTools/data/, forbidden: E:/1TradingApp/data/}` on every DB row | B4: the root stub has 0 user tables; binding to it yields empty results |
| `fill_count` / `fill_pnl_usd` | int / decimal, per session date, **from CSV** | B1: the 07-27 record is 111 fills/$5,852.24, not 65 trades/$2,710.55 |
| `unrecoverable_fields` | list, fixed 6: entry price+time, exit price+time, duration_s, P&L, exit reason, scorecard/summary P&L family. Value = `NOT-RECOVERABLE` unless present in `broker_export/` | B2: bars cannot reconstruct them at template precision |
| `reference_species` | enum `lookup` \| `content_library` \| `pointer_map` (one `reference/` node) | B7: three admission tests, one store |
| `pointer_status` / `runnable_command` | S6-owned fields; v3 names their home `reference/pointer-map/skill-pointer-map.json` and makes them a G1 gate | B8/B9: 12 dead pointers + 5/6 cap breaches freeze before paths are rewritten |
| `survivor_slot` / `dead_name[]` | on the triple record: one survivor + 2 dead names + md5 | B10: one file, three names; `dc7778c7`/`d659ac7f` are NOT part of it |

Adopted from other sections, **not re-proposed**: `source_path`+`source_line` (S4), `db_derivable`/`units` (S5 ban A8), `trade_source` (S5 V1), `window_bounds` (S5 V4), `Status`/`Precedence` (S3), `pointer_status` (S6).

---

## 6. Measurements — each with the exact command

All commands run from `E:/1TradingApp`. DB access `read_only=True`. Commands marked **[my probe]** were run in this session; others are the originating section's published command/result, inherited and cited.

**M1 — `bars_1min` has 26 columns (resolves 26 vs S5's "27") [my probe]**
`"C:/Users/cosmin/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe" -c "import duckdb; con=duckdb.connect('TradingTools/data/replaydata.duckdb', read_only=True); cols=con.execute('DESCRIBE bars_1min').fetchall(); print(len(cols)); print([c[0] for c in cols])"`
Result: **26** — 12 documented + `trade_count, large_trade_count, large_trade_volume, max_trade_size, bid_price_0, ask_price_0, spread, spread_bps, weighted_mid, bid_depth_0_5, ask_depth_0_5, book_imbalance_0_5, liquidity_score_0_10, vwap_dev_bps` (14 extras). S5's "27" is a miscount of its own 12+14 list.

**M2 — `bars` missing; `trades` is a tick tape [my probe]**
same connection: `for t in ['bars','bars_1min','trades','bars_15sec']: con.execute(f'SELECT count(*) FROM {t}')`
Result: `bars MISSING (Catalog Error: Table with name bars does not exist!)` · `bars_1min 22984` · `trades 1564697` · `bars_15sec 91634`. Table list: 18 objects, no `bars`. S3 M5: `trades` columns `instrument, session_date, ts_ns, side, price, size, nanos` — no `mae/mfe/etd/profit/exit_type`.

**M3 — 07-27 CSVs = 111 fills / $5,852.24 [my probe]**
`python csv.DictReader` over `Old TradingSessons/NinjaTrader Grid 2026-08-02 08-04 PM.csv` + `Old TradingSessons/US NinjaTrader Grid 2026-08-04 02-41 AM.csv`; strip `$`/`,`, map `(x)`→`-x`, sum `Profit`.
Result: **12 fills / $1,588.08** + **99 fills / $4,264.16** = **111 / $5,852.24**. S4 M2c: md total = 65 / $2,710.55 → delta **+46 fills / +$3,141.69**.

**M4 — root `data/` has 0 usable DBs; 5 DBs in `TradingTools/data/` [my probe]**
`python -c "import duckdb,os; con=duckdb.connect('data/replaydata.duckdb',read_only=True); print([r[0] for r in con.execute('SELECT table_name FROM information_schema.tables')]); con.close(); print(sorted(os.listdir('TradingTools/data')))"`
Result: root stub tables = `[]`, file size **12,288 B**; root `data/` also holds `features/replay.duckdb` and `raw/**/*.parquet` (raw L0, out of perimeter). `TradingTools/data/` = `global_processed.duckdb, historicaldata.duckdb, news_sentiment.duckdb, perf.db, perf.db.schema.md, replaydata.duckdb` (**5 DBs**, 410,529,792 B raw).
*Nuance:* dispatch fact 6 says "ZERO files"; literally the root `data/` holds a stub + parquet. The verified intent is **zero S1-target DB tables** — v3 keeps the intent and records the literal contents so no agent binds to the stub.

**M5 — the triple is one file [my probe]**
`md5sum "TradingTools/miniend/TradingWorkflow/Feedback/(-2026-08-03_NQ_template.md" "TradingTools/miniend/TradingWorkflow/Trading sessons/2026-08-010_NQ_US.md" "TradingTools/miniend/TradingWorkflow/Trading sessons/2026-08-10_NQ_MID.md"`
Result: `4a827785d06f1b24ba39135ebb5efc65` ×3. `dc7778c7` (`2026-08-10_NQ_EU.md`) and `d659ac7f` (`..._patterns.md`) are distinct files, not duplicates (S4 M1).

**M6 — `.agents/skills` is a junction [my probe]**
`python -c "import os; st=os.lstat('.agents/skills'); print(st.st_file_attributes & 0x400, sorted(os.listdir('.agents/skills'))==sorted(os.listdir('.hermes/skills')))"`
Result: `1024 True` — reparse point, identical entry sets: **one store**.

**M7 — description cap 5/6 [my probe]**
`python` regex `description:\s*(.*)` over `.hermes/skills/*/SKILL.md`, lengths.
Result (6 P2-scope skills): `daily-events 227`, `raccoon-coach 221`, `session-continuity 186`, `miniend 142`, `project-structure 148`, **`db-data-pipeline 56`** → **5 of 6 > 60 chars**. (`free-worker-dispatch 237`, `modern-web-guidance 1`, `run-daily 146` are out of that 6.)

**M8 — `Trading sessons/` contents [my probe]**
`python -c "import os; print(sorted(os.listdir('TradingTools/miniend/TradingWorkflow/Trading sessons')))"`
Result: 13 entries — 8 dated md + `OpeningUS.md` + `Trading_Index.md` + `event-list.md` + `event_phase_classifier_{plan,status}.md` + `measure_{0900_event,event_bars}.py` + `findings/` + `query-ai-scripts/`. S4 M5: 11 of 20 S4 files; 5 live-code entries.

**M9 — field/source matrix (S5 V1, inherited)** — `grep -n` of `temp-2026-08-02` Result block lines `:54-105` + `DESCRIBE bars_1min`; result **20 fields = DB 4 / AUTHOR 10 / UNRECOVERABLE 6**; only `:15-20`,`:32` (pre-session) auto-fill.

**M10 — script runnability (S6 M-W1-3, inherited)** — `"E:/1TradingApp/.venv/Scripts/python.exe" "TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/_raccoon_query.py" --help` (same for `session_startup.py`); both exit 0. 12 unique BROKEN/WRONG_PATH targets (S6 M-W1-6).

**M11 — dead rule IDs / citations** — dispatch §3 fact 8 (S4-hy4): **5 dead rule IDs, 14 citations**; `PHASE_*` (20 tokens) vs `R-SESSION-01/02/03` cross-grep `0,0,0` (S5 V4-C). *Not re-run: S4-hy4 is outside the 12-file reading set.* Inherited, not invented.

**M12 — v2 measurements retained (root manifest `.role` completeness, junction resolution, `check_receipt` 6 fields, append-only proof, served-preview check, REVIEW token parse)** — commands in `S1_SKELETON_v2.md §6`, re-run at G9.

---

## 7. Open decisions + recommendation (+ rejected alternative)

| # | Decision | Recommendation | Rejected alternative |
|---|---|---|---|
| **A1** | Where `fills` lives; does `D-EVIDENCE-DB` hold fills, trades, or both? | **`fills/`** top-level canonical record. `D-EVIDENCE-DB/data/` holds **both** a derived `fills` table and the raw `trades` tick tape — but `trades` is explicitly NOT a ledger and NOT the fill record. md tables are non-authoritative. | One undifferentiated `evidence/` with md as record (loses 46 fills/$3,141.69); or "DB only" with no CSV node (no provenance) |
| **A2** | Where `D-LIVE-TOOLING` goes | `tooling/live/`, created at **G1 before any archive**; 4 scripts + classifier + event-list + query-ai | `session/archive/UNCLASSIFIED/` (v2's "quarantine" — kills a working scanner) |
| **A3** | Which `data/` node | `TARGET=TradingTools v2/data/`; `SRC=TradingTools/data/`; **`E:/1TradingApp/data/` forbidden** (stub 0 tables) | Single `data/` inheriting P2/raccoon shorthand (binds to the 12 KB stub) |
| **A4** | Where the 6 unrecoverable fields live | `broker_export/grid_csv/` holds the values; absence → `NOT-RECOVERABLE` marker in the report/DB; never fabricated | "Machine-only backfill from `bars_1min`" (v2 L15) — 1-min bars have no seconds, P&L or order label |
| **A5** | `reference/` split | **One** `reference/` node with three typed children (`lookup/`, `content-library/`, `pointer-map/`) | Three top-level folders (three D-REFERENCE stores) or one undifferentiated folder (species collision) |
| **A6** | Misspelled folder | **Absorb + kill the name**: route by §1 table at G1/G7, delete empty folder at G10 | Rename `Trading sessons/`→`session/` in place (preserves a broken archive alongside live code); keep as-is (globs miss 55% of corpus) |
| **A7** | `bars_1min_corrections` overlay | Append-only overlay on the **real** 26-col table; no `FROM bars` anywhere | v2's `bar_corrections` on a nonexistent `bars` table |
| **A7b** | `event-list.md` single home | `tooling/live/event-list.md` — it is consumed by running code (S4 M5). `rules/Daily_Events_UTC.md` stays normative; pointer from rules to live list | raccoon: `rules/` (content test only, ignores runnability); tinsel D1: `index/` (if doc-index — measurement says it is a scanner input) |
| **A7c** | Two `Trading_Index.md` files | NEW `index/Trading_Index.md` = rewritten master index; OLD 83-line one = `guidance/Trading_Index_retired.md` | One file name for two records (merges a live index with a retired corpus and its ghost R-ID) |

---

## 8. Risks

- **R1 (load-bearing): CSV-vs-md authority.** If G3 treats the md trade table as the record, 46 fills/$3,141.69 vanish with every check green. Mitigation: RR-1 + `record_authority` + 111/$5,852.24 as a **hard** gate.
- **R2 (load-bearing): archive sweep kills live code.** A folder-level archive of `Trading sessons/` takes the classifier, 2 measurers, event-list and query-ai. Mitigation: G1 hard gate with `--help` exit 0 at the new path.
- **R3: wrong `data/` root.** Binding to the 12 KB stub makes every downstream query empty. Mitigation: `db_source_pin`, `.role`, forbidden-root hard error at G0.
- **R4: fabricated per-trade fields.** Backfilling the 6 UNRECOVERABLE fields emits plausible-looking wrong values. Mitigation: `broker_export/` + literal `NOT-RECOVERABLE`, never a blank.
- **R5: phantom overlay target.** `bar_corrections` on absent `bars` silently no-ops. Mitigation: `overlay_target=bars_1min_corrections`, bound SQL validated against 26-col schema at G6.
- **R6: reference-species collision.** One `reference/` with mixed lookup/prose/pointers recreates the parallel-store problem. Mitigation: RR-3 admission tests + 3 `.role` markers.
- **R7: triple provenance loss.** Deleting two of three names without a survivor map makes the survivor readable as a real 08-10 session. Mitigation: `survivor_map.json` permanent, unfilled-template content labelled.
- **R8: dead pointers frozen.** S6's 12 broken pointers are rewritten against paths that are themselves moving. Mitigation: pointer audit at G1 **before** path freeze; junction registered once.
- **R9: v2 inheritance drift.** Any future worker reading v2 may reintroduce its withdrawn claims. Mitigation: this file's header declares supersession; v2 §15-style "settled" list is explicitly withdrawn in §0.

---

## 9. What this version does differently vs my v2, P2_S1, P3_S1, raccoon, tinsel AND seaglass — numbered

1. **vs my v2 — A7 break list (§0):** 10 numbered fact→line→assumption→correction rows; v2's "settled" list (CSV 504, classifier quarantine, machine-only backfill, `bar_corrections`) is formally withdrawn.
2. **vs my v2 — `fills/` + `broker_export/`:** two new top-level nodes answering A1/A4; v2 had neither and treated md as record.
3. **vs my v2 — `bars_1min_corrections`:** overlay retargeted from phantom `bars` to the real 26-col table (v2 §1/§6).
4. **vs my v2 — DB pin:** `SRC_DB`/`TARGET_DB`/`FORBIDDEN_DB` replace v2's single `data/`; root stub fenced (v2 would bind to it).
5. **vs my v2 — `tooling/live/` at G1:** upgrades v2's "classifier quarantine" (which inherited the base-tree mistake) to pre-archive extraction with a runnability gate.
6. **vs P2_S1_FINAL:** P2's `data/` names `replaydata.duckdb` + `perf.db` with no role split; v3 pins 5 DBs, raw-read-only vs processed, and forbids root `data/`.
7. **vs P2_S1_FINAL:** P2's "pre-session prep as template" is reversed per S5 V6 — it is prose in `guidance/`, `session/template/` holds only the 8-section template.
8. **vs P3_S1_DATA:** P3's "CSV 389+31+84=504" and "12 CSVs" are demoted to a row-count claim; the record is 111 fills/$5,852.24 (07-27), and S2 measured 9 CSVs/115 rows for the current corpus.
9. **vs raccoon S1:** raccoon added `tooling/` but parked it after validation (step 10) — v3 creates `tooling/live/` at G1, before archive, and gives it a runnability gate.
10. **vs raccoon S1:** raccoon's `event-list.md→rules/` and "one survivor per 08-10 pair" are corrected: event-list is live tooling; the trio is ONE file, the pairs are distinct.
11. **vs tinsel S1:** tinsel's "windows verbatim" is kept, but its 12 CSV/504 import step is split into `fills/` (authority) + derived DB table; its `UNCLASSIFIED/` is narrowed to non-executing content only.
12. **vs tinsel S1:** tinsel's D1 content test for `event-list.md` loses to S4's runnability evidence; v3 gives it a single home in `tooling/live/`.
13. **vs seaglass S1:** seaglass pinned source/target roots and two DB copies; v3 resolves the copy question (stub vs real), names the junction, and adds the three reference species it did not have.
14. **vs seaglass S1:** seaglass's "24-col trailing-comma header / `$` money / session-date-from-content" are kept as import rules but now feed `fills_manifest.json`, not just a DB schema.
15. **vs all four S1 drafts:** none had a `reference/` split, a `fills/` node, a `broker_export/` node, or a 6-field UNRECOVERABLE marker set — v3 adds all four without re-proposing any S2–S6 deliverable.

---

## REVIEW

DONE: Full-picture S1 correction — 10 sections + REVIEW. A7 assumption-break list (10 fact→line→correction rows), complete path listing (every node/destination), A1–A6 answered directly, 3 routerules, 10 gates, field deltas, 12 command-backed measurements.

WORK: Wrote `S1_SKELETON_v3_FULL.md` early, then enriched with 12-file reading + 6 read-only probes. Supersedes my 85-line v2; no file moved, no DB written.

DEFERRED: (1) Fills-per-day routing for 07-28/08-03/08-07/08-10 CSVs is specified by RR-1 + `fills_manifest.json` but the per-file counts are not enumerated here — they are S4's census and must be re-run at G3. (2) M11 (5 dead IDs/14 citations) inherited from dispatch fact 8; S4-hy4 is outside the 12-file set, so no independent command was re-run. (3) Exact per-field MAE/MFE proxy error vs broker values not measured — S5 V1 proved the schema-level limit only. (4) The 5–6 report glob count not asserted: §1 lists the 5 names S2 measured, but G6 uses the glob as authority (tinsel D6).

FILES: `TradingTools v2/pre_approved_plans/model_proposals/Proposals_S1/hy4/S1_SKELETON_v3_FULL.md`

VERIFIED:
- `DESCRIBE bars_1min` (read_only, `TradingTools/data/replaydata.duckdb`) → **26 columns**, NQ 22,984 rows; `SELECT count(*) FROM bars` → Catalog Error (table absent); `trades` → 1,564,697; `bars_15sec` → 91,634. [my probe, §6 M1/M2]
- `csv.DictReader` + `$`/`,` strip + `(x)`→`-x` over the two 07-27 Grid CSVs → **12/$1,588.08 + 99/$4,264.16 = 111/$5,852.24**. [my probe, §6 M3]
- root `data/replaydata.duckdb` = 12,288 B, `information_schema.tables` = `[]`; `TradingTools/data/` = 5 DBs. [my probe, §6 M4]
- `md5sum` of the three named files → `4a827785d06f1b24ba39135ebb5efc65` ×3. [my probe, §6 M5]
- `os.lstat('.agents/skills').st_file_attributes & 0x400` → 1024 (reparse point), entries identical to `.hermes/skills`. [my probe, §6 M6]
- `grep description:` lengths → 5/6 P2-scope skills exceed 60 chars. [my probe, §6 M7]
- `os.listdir('Trading sessons/')` → 13 entries incl. classifier, 2 measurers, event-list, query-ai-scripts. [my probe, §6 M8]
- Inherited with commands: S5 V1 (20 fields = 4 DB / 10 AUTHOR / 6 UNRECOVERABLE), S6 M-W1-3 (both scripts `--help` exit 0), S5 V4-C (`PHASE_*` ×20 vs `R-SESSION-01/02/03`, cross-grep 0/0/0).

UNCERTAIN: Dispatch fact 6 literally says root `data/` is empty, but my probe found a stub + raw parquet — I kept the *intent* (0 S1-target DB tables) and recorded the literal contents (§6 M4). S5's "27 columns" conflicts with the measured 26; I followed the brief and my probe. Whether 07-27's two windows are one trading day or two stays a human-call as S4 R0 flagged; v3 keeps both windows in one day file pending confirmation.

NEXT: Coordinator accepts A1–A6 + the supersession header; then re-run the S4 fills census at G3 and the S6 pointer audit at G1 before any path freeze.

FRICTION: S5's own §6 C1 says "27 columns" while listing 12+14=26 — resolved by re-running `DESCRIBE bars_1min` myself. Dispatch's "root data/ ZERO files" is literally false; resolved by stating the verified intent plus the literal listing.
