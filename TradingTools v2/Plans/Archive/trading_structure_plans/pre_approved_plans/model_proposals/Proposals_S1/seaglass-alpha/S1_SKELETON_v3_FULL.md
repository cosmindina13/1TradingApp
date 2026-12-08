# Seaglass Alpha S1 Proposal v3 (FULL PICTURE) — SKELETON

> **Author:** seaglass-alpha (opencode worker) · **Date:** 2026-12-07
> **Section:** S1 — the file/folder skeleton (keystone)
> **Basis:** FULL Gauntlet S1–S6. Read: `PROPOSAL_FORMAT.md`, `P2_S1_FINAL.md`, `P3_S1_DATA.md`, `Proposals_S1/{raccoon,tinsel-alpha,hy4,seaglass-alpha}/S1_SKELETON_v2.md`, `Proposals_S2/seaglass-alpha/S2_REPORT_v2.md`, `Proposals_S3/tinsel-alpha/S3_RULEBOOK_v2.md`, `Proposals_S4/raccoon/S4_OLDMODEL_v2.md`, `Proposals_S5/hy4/S5_TEMPLATES_v2.md`, `Proposals_S6/tinsel-alpha/S6_SKILLS_v2.md` — plus my own re-measurement on disk and read-only DuckDB.
> **Rule:** plans only. No file moved, no DB written, no CSV read in full, `pre_approved_plans/*.md` untouched.
> **What this is:** not a re-proposal. My v2 was correct about roots, DB copies, window non-uniformity and Windows integrity, and **wrong about the record of truth**. This pass rebuilds the tree around the fill, not around the report.

---

## 0. What changed since my v2 — the assumption break list (B7)

My v2 reasoned inside a world where **the md report is the record and the CSV is an import artifact**. S4 measured that world out of existence: on 2026-07-27 the two md files claim **65 trades / $2,710.55** and their tables contain only **48 rows**, while the two CSV exports for that same session hold **111 fills / $5,852.24**. Every assumption below was safe when only S1 existed and is false now.

**B7.1 — Facts that break v2 claims**

| # | My v2 claim (where) | Broken by | If built as v2 says | Repair in v3 |
|---|---|---|---|---|
| 1 | §1 tree: `evidence/` = "D-EVIDENCE-DB files; DB canonical", containing only `findings/` | S4 M2c (111 fills vs 65 trades) | No node can hold the 07-27 record; the only 46-fill trail in existence has no home and is deleted with the source tree | `evidence/fills/` (raw + normalized) is a first-class node; the DB is **derived**, not canonical (§1.2) |
| 2 | §2: "CSV grid files … die with DB import" | S4 M2c; measured 504 fill rows | The 46 fills with no md row die at import; the loss is silent and looks like success | CSVs never die: `evidence/fills/raw/` keeps all 15 byte-verbatim, `normalized/` is the union |
| 3 | §1.2: "`data/replaydata.duckdb` source candidates are **TWO copies**… MN-DB1 picks canonical by md5 + `max(bucket)`" | measured: root copy = **12,288 B, 0 tables, 0 views** | A 12 KB stub survives a "canonicalisation ceremony" and one of two "equal" copies is picked at random | §1.2: one store (`TradingTools/data/`, 410,529,792 B), one **FORBIDDEN** stub (`E:/1TradingApp/data/`); `max(bucket)` is not needed to see which has bars |
| 4 | §9 item 3 and §1.2: the stub is a "duplicate … non-canonical after MN-DB1" | same measurement | Wastes a gate on a file that never held data; leaves "two copies" folklore in the plan | Stub is recorded `status=STUB`, never read, never md5'd against the real DB |
| 5 | §1.3: `Trading sessons/` inner `event_phase_classifier_*` / `measure_*.py` = "already-covered **quarantine**" | S4 M5 + measured: 4 live scripts in `query-ai-scripts/`, classifier `plan`/`status` + 2 measurers in the folder | Quarantine/archive deletes a working scanner and the 4 scripts `raccoon-coach` actually calls | `tooling/live/` (B2), gated by a runnability test, not by a label |
| 6 | §5 N11: `query-ai-scripts` → "`TOOL-ISSUES.md` dispositioned" as one bucket with the quarantine | S6 D-A/D-B: skills call `_raccoon_query.py` + `session_startup.py` **today** | A live toolchain is filed with dead code; the next skill run points into an archive | `tooling/live/query-ai/` with a `README.md` runnability contract |
| 7 | §1 tree: `session/` = "exactly ONE session store: `template/` + `archive/`" | my own S2 (§1: 5 prototype files → **2 day files**, `session/reports/YYYY-MM-DD_NQ.md`) | The report count S2 answered has **no node** — see B8 | `session/{reports,journal,template,archive}` — four grains, one store |
| 8 | §2 naming: `YYYY-MM-DD_NQ_<window>.md` is **the** session file name | S2 §1: the report unit is the instrument-**day** | A day report would have to be named with a window it does not have | two names: day report `YYYY-MM-DD_NQ.md`; block fragment `YYYY-MM-DD_NQ_<window>.md` (journal only) |
| 9 | §6 MN-CSV2: "recount `504` with a CSV parser (naive `wc -l` = 503)" treated as doubtful | measured with the parser: **504 = 389 + 31 + 84** | The number was right; my v2 almost re-litigated it | §6 M6: 504 **confirmed**, source of each third named; the `503` folklore is dropped |
| 10 | §2: "session attribution from `Entry time`/`Exit time`" (content, not filename) | S4 M2c: md clock is ~4 h behind the CSV export clock on 07-27 | 99 PM fills get attributed to the wrong session and reconcile to nothing | new `clock_basis` field + `_plan/manifests/02_clock-offsets.tsv`; attribution = CSV clock, anchor-proved on the 07:00–08:00 block |
| 11 | §1.3 window census lean on `section.meta.json` `bars_per_date` / `time_basis` as a DB-only truth | measured: `bars_1min` has **26 columns**, 14 undocumented (order-book) | A "12-column" mental model (P3/S5) under-promises what bars can fill but over-promises provenance | §6 M1: 26 named columns; 4 (MAE/MFE/ETD/group-time) are minute **proxies**, the other 6 are broker-only |
| 12 | §1.3 source census: the 6 `*_open` packages + `TradingWorkflow/` only | measured: the 5 live reports, 9 of the 15 CSVs and the templates live in `scripts/testing_trading-11_24/` (14 files) and `testing_trading-11_25/` (12 files) — nodes my v2 never names | The reports S1 is supposed to migrate have **no source node**, so the 5→2 step has no input path and either folder survives by accident | §1.2 names both folders as sources in `00_source-inventory.tsv`; both die after G3 |
| 13 | §1 tree: `index/` is a bare node | B6: `Trading_Index.md` (83 l, cites the phantom `R-EXIT-01`) is the only index file | A node with one file and no rule for what else lands there | `index/` gets `Trading_Index.md` + generated `sessions.tsv`; admission rule in §2 |
| 14 | §1: `reference/` holds "stable lookup", no pointer map, no statement about skill content | S6: `.agents/skills` **is a junction** to `.hermes/skills`; `CONTENT.LIBRARY` (roast/soft-paw) is skill content | Copying skill references into `reference/` would fork one store into two | B5: one `reference/` + generated `pointer-map.md`; skill content stays in the junction, linked only |
| 15 | §1/§2: reference docs are "files that exist and can be relocated" | S6 D-A/D-B + measured: `raccoon-coach` and `miniend` have **no `references/` directory at all**; **every** live `operational.md` belongs to `daily-events` (8,100 B, 159 l), with 2 more under `.hermes/_archive/skills-consolidation-2026-12-04/` | S1 would mint `reference/operational.md`, institutionalising a cross-skill copy-paste that never existed where two skills say to load it | §2: no `reference/operational.md` is created; the pointer is S6's to fix or drop; S1 records `operational.md` as **daily-events single-owner** and the archive copies as provenance |
| 16 | §5 N3: "only `replaydata` / `global_processed` / `perf.db` are S1 targets" | B1/B4: fills and day rollups need a home | Fills live nowhere but a CSV folder; `day_rollup` (S2) has no store | §5 delta: `fills`, `reconciliation`, `day_rollup` are declared target objects in `global_processed.duckdb` |
| 17 | §4 N0b fence: root `data/` listed as a DB source to fence | measured: it is a 12 KB stub **plus** `features/replay.duckdb` (536,576 B) plus `raw/` | "Fence it" hides that `raw/` has never been inventoried | §1.2: `raw/` and `features/` stay fenced **and** get an inventory row; the stub is `FORBIDDEN` |
| 18 | §8 check 5: CSV gate = "count=measured, 504 recount, per-row disposition" | S4: per-row disposition is exactly what produced 48-of-65 | A green gate can pass while 46 fills are unaccounted | §4 G1 replaces it with **md↔fill reconciliation** (a number, not a disposition table) |
| 19 | §6 MN-REPORT1 + "machine-only backfill" adopted wholesale | S5 §5 V1: **4 of 20 fields DB-derivable, 10 author, 6 broker-only**; only the pre-session block is auto-fillable | A generator built to v2's assumption fills 4 fields and blanks or invents 16; the invented six are the trade record itself | §2 template node admission test: every required field carries `trade_source`; the Result block is **CSV-sourced**, never bar-sourced |
| 20 | §1 tree: `rules/` + `index/` hold rule state; nothing holds *retired* IDs | S3: 5 dead rule IDs / 14 citations; `PHASE_*` and `R-SESSION` are disjoint vocabularies | A dead ID (`R-EXIT-01`) disappears into a dangling citation and reappears as "namespace drift" in the next audit | `rules/R-RETIRED.md` tombstone node; `index/Trading_Index.md` cites it; `pointer-map.md` records the disjointness instead of pretending a token join |
| 21 | §1/§2: `reference/pointer-map.md` would index skill commands as if they resolve | S6: 5 of 6 skills exceed the 60-char description cap; `miniend`'s own query examples crash; 12 dead pointers | A pointer map that records *names* and not *status* institutionalises 12 broken pointers as documentation | `pointer-map.md` carries `path_status` (`RESOLVES\|BROKEN\|WRONG-PATH\|ORPHAN`); a BROKEN row is allowed to exist, a resolved-looking one is not |
| 22 | §3b: old-model survivors listed by md5 group only | fact 10: the 08-03/08-10 "trio" is **one file, three names** (`4a827785`), and `08-06` has **147 fills with no report at all** | An archive keyed by md5 group has no place for a session that never had a report — 147 fills exist in a date the tree does not name | `session/archive/old-model/` names 11 files by true session date; `evidence/fills/normalized/2026-08-06_fills.csv` is the only record of that date (and says so in `reconciliation/`) |

**Fact coverage index (the ten facts → the items they break):** 1 → 11 · 2 → 2, 19 · 3 → 1, 2, 18, 19 · 4 → 5, 6 · 5 → 19 (and §2 template test) · 6 → 3, 17 (and fact 6 itself is **wrong**: the folder is not empty) · 7 → 21 · 8 → 13, 20 · 9 → 14, 15 · 10 → 22.

**Two v2 claims that survived re-measurement** (kept, not "repaired"): the CSV header is **24 fields = 23 named + one trailing empty** (M7; S5's "23-column broker export" is the undercount, not my v2), and the source-root pin (`SRC=TradingTools/miniend/`, `TGT=TradingTools v2/`) holds — nothing inside `TradingTools v2/` is a source.

**B7.2 — The three breaks that change the tree's shape (not just its contents)**

1. **The record moved.** v2's spine: `session/` holds reports, `evidence/` holds machine output, `data/` holds DBs. Correct spine: **`evidence/fills/` holds the record, `session/` holds authored interpretation, `data/` (external) holds derivations.** A report is now a *rendering of* fills, not the source of them. Every downstream count (S2's 87 trades, S4's 65) is a **report-grain** count and must be reconciled to 504 fills.
2. **A code folder was hiding in a data folder.** v2 inherited S4's "quarantine" label for `Trading sessons/` inner files. Three sections (S4, S5, S6) independently found live code there. S1's own rule — "a file that runs is never filed by how it is spelled" — was not applied to itself.
3. **A skill instruction was treated as a file.** `references/operational.md` is the clearest case: two skills instruct an agent to load it and neither has a `references/` directory. My v2 would have given that ghost a permanent address.

**B8 — does my v2 tree implement my own S2 report answer? NO. This is the conflict.**

| | My S2 (Proposals_S2/seaglass-alpha/S2_REPORT_v2.md) | My S1 v2 tree | Agree? |
|---|---|---|---|
| Report unit | instrument-**day** file, `session/reports/YYYY-MM-DD_NQ.md` | no `reports/` node anywhere | ❌ |
| File count | **5 prototype files → 2 day files** (§6-M1: 5 files / 2 days) | tree keeps "5 current reports" as loose files in `session/` (the P2 layout it inherited) | ❌ |
| Block grain | append-only fragments in `journal/<date>/<block_id>.md`, rendered into the day file (E2) | no `journal/` node | ❌ |
| Day total | `day_rollup`, one writable number, header+footer render from it | no day grain; `evidence/` "DB canonical" only | ❌ |
| Naming | day file drops the window | v2's only session name carries a window | ❌ |

**Verdict: DISAGREE on all five.** The cause is ordering, not reasoning: S1 v2 was written before S2 existed, and it inherited P2's "5 current reports" line (`P2_S1_FINAL.md:12`) without re-deriving it. What I said in S2 and did not implement in S1 is the *only* structural gap in my own pair of proposals. v3 closes it: `session/reports/` + `session/journal/` exist, the 5 prototypes become 2 day files + 5 fragments, and the naming rule splits in two (§2). **If the coordinator accepts S2's container, it must accept this tree — otherwise S2 has no destination and the reports stay block-per-file.** One residual conflict I own: S2's example path is `2026-11-25_NQ.md` (no `_<window>`), which contradicts P2's `YYYY-MM-DD_NQ_<window>.md`; v3 keeps **both** names at **different grains** rather than picking one and breaking the other.

---

## 1. The tree, as a complete path listing (every node, every destination)

### 1.1 The six questions answered first (B1–B6)

| Q | Answer | Node |
|---|---|---|
| **B1** Where does `fills` live? | `evidence/fills/` — `raw/` (15 verbatim exports) + `normalized/YYYY-MM-DD_fills.csv` (504 rows). In the DB, `global_processed.duckdb` gains a **`fills`** table (grain: one broker fill) beside a **`trades`** table (grain: one md-reported trade). `D-EVIDENCE-DB` holds **both**, never merged; `reconciliation` is the join, and it is allowed to disagree. The 07-27 record is `evidence/fills/normalized/2026-07-27_fills.csv` = **111 rows / $5,852.24**. | `evidence/fills/**` |
| **B2** Where does `D-LIVE-TOOLING` go? | `tooling/live/` — real path, with `query-ai/` (4 scripts), `event-classifier/` (plan+status+2 measurers) and `TOOL-ISSUES.md`. Gate: each script must start from there (`--help` / import), not just be copied there. | `tooling/live/**` |
| **B3** Which `data/` node is canonical? | `TradingTools/data/` (410,529,792 B `replaydata.duckdb` + 4 more). **`E:/1TradingApp/data/` is FORBIDDEN** — 12,288 B, 0 tables, 0 views. **v3 creates no `TradingTools v2/data/` directory**: a 410 MB binary is *referenced* by absolute path + hash in `_plan/manifests/06_datasource.tsv`, never copied into the tree. Copying it is how you get a second truth. | external, pinned |
| **B4** Where do the 6 unrecoverable per-trade fields live? | **No `broker_export/` node.** They are the columns of the broker export, so they live in `evidence/fills/` and ride inside `D-EVIDENCE-DB` as `fills` rows — S5's 6 classes land as 7 columns once entry/exit split price from time: `entry_price`, `entry_ts`, `exit_price`, `exit_ts`, `duration_s`, `net_usd`, `exit_reason` — each marked `trade_source=grid_csv`. Where even the CSV cannot supply a value (a md trade with no matching fill), a `NOT-RECOVERABLE` row is written in `evidence/reconciliation/`, not invented in the report. | `evidence/fills/` + `evidence/reconciliation/` |
| **B5** One `reference/` or three? | **One `reference/`.** It holds `REFERENCE.LOOKUP` (schema, reduced stubs) + a **generated** `pointer-map.md` (`POINTER.MAP`). `CONTENT.LIBRARY` (roast/soft-paw) gets **no folder here** — it is skill content in `.hermes/skills/`, reachable through the `.agents/skills` junction; copying it would fork one store. Three *namespaces*, one folder, zero copies. | `reference/` |
| **B6** `Trading sessons/` — rename, absorb, or keep? | **Absorb, then retire the spelling.** Split by content into 4 destinations (§2.5), delete the folder, and add a naming validator row that rejects `Sessons`/`sessons` in any NEW path. Keeping it "because paths point at it" is how 9 corpus files and 6 live scripts stayed invisible to every glob. | dies |

### 1.2 The complete path listing

`SRC = TradingTools/miniend/` · `TGT = TradingTools v2/` · `DB = TradingTools/data/` (external, canonical) · `†` = new node · `‡` = changed from my v2 · **bold source** = every file and where it goes.

```
TradingTools v2/
├── _plan/                                                   (exists — briefs/ kept untouched)
│   ├── briefs/                                              (existing; not S1 content)
│   └── manifests/                     †‡                    (S1's only writable home)
│       ├── 00_source-inventory.tsv    †   path | bytes | md5 | node | disposition | gate
│       ├── 01_fill-sources.tsv        †   15 CSVs: fills | pnl_usd | session_date_txt | clock
│       ├── 02_clock-offsets.tsv       †   md clock vs CSV export clock, per session (S4 M2c)
│       ├── 03_reconciliation/2026-07-27.md  †  md 65/48 rows vs 111 fills; +46; +$3,141.69
│       ├── 04_verbatim-packages.tsv   †   6 window dirs: inner file census + junk list
│       ├── 05_retired-names.txt       †   08-010 · (-2026-08-03 · 2 byte-identical 08-10 names
│       ├── 06_datasource.tsv          †   canonical DB abs path | sha256 | objects | status
│       └── 07_path-ledger.tsv         †   every NEW path: node_kind | path_origin | created_by
├── rules/                                                  (D-RULES — normative only)
│   ├── TradingRuleBook.md             ‡   ← SRC/TradingWorkflow/TradingRuleBook.md (69,486 B)
│   ├── rule_index.md                  †   generated; replaces TradingRuleBook-index.md
│   ├── R-RETIRED.md                   †   tombstones: R-MGMT-07 · R-DIR-01 · R-EXIT-01
│   ├── Daily_Events_UTC.md                ← SRC/TradingWorkflow/Daily_Events_UTC.md
│   ├── OBV_MFI_RuleBook.md                ← SRC/TradingWorkflow/OBV_MFI_RuleBook.md
│   ├── event-list.md                  ‡   ← SRC/TradingWorkflow/Trading sessons/event-list.md
│   └── query-catalog.md                   ← SRC/query-catalog.md
├── guidance/                                               (D-GUIDANCE — how, cites R-IDs)
│   ├── README.md                          admission test (created first)
│   ├── prep/2026-11-24_prep_0900-1000.md  ← testing_trading-11_24/11-24_trading_prep_9_10am.md
│   └── old-model/openings.md          †   ← Trading sessons/OpeningUS.md (study doc, not a report)
├── reference/                                             (D-REFERENCE — lookup + pointers)
│   ├── README.md                          admission test (lookup only; zero normative claims)
│   ├── pointer-map.md                 †   generated POINTER.MAP: rule IDs · skills · DB tables
│   ├── perf_db_schema.md              ‡   ← DB/perf.db.schema.md (no dot in name; §2)
│   ├── trading-reference.md           ‡   pointer stub + expiry (rule content → rules/)
│   └── trade-analysis.md              ‡   reduced to field pointers (unique ~35% → guidance/)
├── session/                                               (D-SESSION — 4 grains, 1 store)
│   #  sources: scripts/testing_trading-11_24/ (14 files) · testing_trading-11_25/ (12 files)
│   ├── reports/                       †   ← B8 fix; S2 day grain, 5 files → 2
│   │   ├── 2026-11-24_NQ.md           †   rendered from 2 journal fragments (EU + 0900)
│   │   └── 2026-11-25_NQ.md           †   rendered from 3 journal fragments (EU+0800+0900)
│   ├── journal/                       †   append-only block fragments, never edited
│   │   ├── 2026-11-24/2026-11-24_NQ_EU.md
│   │   ├── 2026-11-24/2026-11-24_NQ_0900-1000.md
│   │   ├── 2026-11-25/2026-11-25_NQ_EU.md
│   │   ├── 2026-11-25/2026-11-25_NQ_0800-0900.md
│   │   └── 2026-11-25/2026-11-25_NQ_0900-1000.md
│   ├── template/
│   │   └── template_NQ_session.md         ONE 8-section template (S2 frozen shape)
│   └── archive/old-model/                 11 reports, renamed to true session dates
│       ├── 2026-07-27_NQ_0704-0803.md     ← Feedback/2026-07-27_Session_Live.md (13 trades)
│       ├── 2026-07-27_NQ_0828-1311.md     ← Feedback/2026-07-27_Session_Live_0815.md (52 claimed)
│       ├── 2026-07-28_NQ_S1.md            ← Feedback/2026-07-28_NQ_Session1.md
│       ├── 2026-07-28_NQ_S2.md            ← Feedback/2026-07-28_NQ_Session2.md
│       ├── 2026-07-28_NQ_summary.md       ← Feedback/2026-07-28_Session_Summary.md
│       ├── 2026-08-03_NQ_EU.md            ← Feedback/2026-08-03_NQ_EU.md
│       ├── 2026-08-03_NQ_MID.md           ← Feedback/2026-08-03_NQ_MID.md
│       ├── 2026-08-03_NQ_US.md            ← THREE names, ONE survivor (md5 4a827785)
│       ├── 2026-08-07_NQ_S1.md            ← Feedback/2026-08-07_NQ_Session1.md
│       ├── 2026-08-10_NQ_EU.md            ← Trading sessons/2026-08-10_NQ_EU.md
│       └── 2026-08-10_NQ_EU_patterns.md   ← Trading sessons/2026-08-10_NQ_EU_patterns.md
├── evidence/                                              (D-EVIDENCE-DB — files + pointers)
│   ├── README.md                      †   record classes + canonical DB path (no copy)
│   ├── fills/                         †   ← B1. THE RECORD.
│   │   ├── manifest.tsv               †   raw file | md5 | fills | pnl | session_date | clock
│   │   ├── raw/                       †   15 exports, names/spaces KEPT (provenance)
│   │   │   ├── NinjaTrader Grid 2026-08-02 08-04 PM.csv        (12 / $1,588.08)
│   │   │   ├── US NinjaTrader Grid 2026-08-04 02-41 AM.csv     (99 / $4,264.16)
│   │   │   ├── NinjaTrader Grid 2026-08-06 04-29 PM.csv        (10 / −$876.60)
│   │   │   ├── US NinjaTrader Grid 2026-08-06 07-15 PM.csv     (137 / −$416.92)
│   │   │   ├── NinjaTrader Grid 2026-08-07 03-09 AM.csv        (110 / $2,912.40)
│   │   │   ├── US NinjaTrader Grid 2026-08-07 03-09 AM.csv     (21 / $2,661.64)
│   │   │   └── testing_trading-11_24|11_25/*.csv               (31 + 84 fills; 9 exports)
│   │   └── normalized/                †   one file per session_date, union of exports
│   │       ├── 2026-07-27_fills.csv   †   111 / $5,852.24
│   │       ├── 2026-08-06_fills.csv   †   147 / −$1,293.52
│   │       ├── 2026-08-07_fills.csv   †   131 / $5,574.04
│   │       ├── 2026-11-24_fills.csv   †   31
│   │       └── 2026-11-25_fills.csv   †   84   (Σ = 504 = P3_S1's 389+31+84)
│   ├── findings/                         54 global JSON (Trading sessons/findings, measured)
│   ├── reconciliation/                †   ← B4. Where the record disagrees with itself.
│   │   ├── 2026-07-27.md              †   md claims 65 / $2,710.55 · tables hold 48 · fills 111
│   │   └── 2026-08-06.md              †   147 fills / −$1,293.52 with NO md report anywhere
│   └── (no broker_export/ — see B4; no per-window findings copy — kept verbatim in tooling/)
├── tooling/                                               (D-TOOLING — code)
│   ├── live/                          †‡  ← B2. D-LIVE-TOOLING, real path.
│   │   ├── README.md                  †   runnability contract: venv path, `--help` proof, owner
│   │   ├── query-ai/                  †   ← Trading sessons/query-ai-scripts/
│   │   │   ├── _raccoon_query.py      †   14,974 B (called by raccoon-coach today)
│   │   │   ├── session_startup.py     †   11,422 B (called by raccoon-coach today)
│   │   │   ├── chunk_writer.py        †    8,468 B (S5-G2 delete candidate; live until then)
│   │   │   └── benchmark_subagent.py  †    5,042 B
│   │   ├── event-classifier/          †   ← Trading sessons/{event_phase_classifier_*, measure_*}
│   │   │   ├── event_phase_classifier_plan.md     2,150 B
│   │   │   ├── event_phase_classifier_status.md   2,011 B
│   │   │   ├── measure_0900_event.py              4,046 B
│   │   │   └── measure_event_bars.py              6,625 B
│   │   └── TOOL-ISSUES.md             †   ← Trading sessons/query-ai-scripts/TOOL-ISSUES.md
│   ├── windows/                       6 section-packages, VERBATIM (inner junk manifests)
│   │   ├── 07-09am_open/  09-10am_open/  10-11am_open/
│   │   └── 11-12am_open/  12-1pm_open/   1-230pm_open/
│   ├── pipeline/                      ← scripts/{core,_shared,shared,shared_features,charttools}
│   ├── tests/                         ← scripts/tests/
│   └── docs/                          ← scripts/docs/
├── index/                                                 (D-DOCS)
│   ├── Trading_Index.md               ‡   ← Trading sessons/Trading_Index.md (R-EXIT-01 → tombstone)
│   └── sessions.tsv                   †   generated: session_date | instrument | report | fills
└── (NO data/ node — §1.3; canonical DB is external and pinned)

OUT OF TREE, PINNED AND NEVER MOVED:
  DB/TradingTools/data/replaydata.duckdb        410,529,792 B  RAW, read_only=True
  DB/TradingTools/data/global_processed.duckdb   20,721,664 B  PROCESSED (+fills,trades,day_rollup)
  DB/TradingTools/data/perf.db                      380,928 B  LEGACY until measured
  DB/TradingTools/data/{historicaldata,news_sentiment}.duckdb   fenced, UNCLASSIFIED
  data/{replaydata.duckdb (12,288 B STUB), features/replay.duckdb, raw/}   FORBIDDEN
```

### 1.3 Why there is no `TradingTools v2/data/` node

Three candidates existed and two are traps:

| Candidate | Measured | Verdict |
|---|---|---|
| `E:/1TradingApp/data/` | 12,288 B, **0 tables, 0 views** + `features/replay.duckdb` (536,576 B) + `raw/` | **FORBIDDEN.** Never opened by any tool; a stub that has already fooled two sections into writing "two copies". |
| `TradingTools v2/data/` (a new copy inside the tree) | does not exist | **REJECTED.** A 410 MB binary duplicated into the tree = two truths + a git problem; the exact failure that produced the stub. |
| `TradingTools/data/` | 5 DBs; `replaydata` 410,529,792 B; `global_processed` 17 tables incl. `bars`/`sessions`/`window_catalog` | **CANONICAL.** Pinned by absolute path + sha256 in `_plan/manifests/06_datasource.tsv`; read_only for raw, `migrate_bars.py --check` for processed. |

A `data/` folder holding only a README would be a folder trap (tinsel's own admission-test objection), so the pointer lives in `evidence/README.md` + the manifest instead.

---

## 2. Node-by-node: what lives there, what arrives, what leaves

| Node | Lives there (grain) | Arrives from | Leaves how | Admission test |
|---|---|---|---|---|
| `rules/` | normative statements, one R-ID per rule | TradingWorkflow root 5 md + `event-list.md` + `query-catalog.md` | never leaves; superseded rules get `RETIRED` tombstone, not deletion | *Does it say what must be done?* If it says how, it is `guidance/`. |
| `guidance/` | method, checklists, prep prose, old-model study | `trade-analysis.md` unique ~35%; `11-24_trading_prep_9_10am.md`; `OpeningUS.md` | dies when the method is absorbed into a report template | *Does it cite R-IDs and never restate them?* |
| `reference/` | lookup tables, schema, pointer map | `perf.db.schema.md`; reduced `trading-reference.md`/`trade-analysis.md` | dies when nothing cites it (`pointer-map.md` is the citation census) | *Is it looked up, never obeyed?* Zero normative sentences. |
| `session/reports/` | **1 file per instrument-day**, the rendered report | renderer output | never edited by hand; re-rendered | `day_rollup` exists and header+footer both render from it (S2 gate 5) |
| `session/journal/` | **1 file per block**, append-only, human-written sections | the 5 prototypes, split at G3 | never edited after block close; superseded by a new fragment, not a rewrite | every line classifies spine\|annotation\|reference (S2 gate 6) |
| `session/template/` | the ONE template | `template_NQ_EU_session.md` merged with S5's Result block | frozen after S2/S5; changes need a version bump | every required field has a `trade_source` (§5) |
| `session/archive/old-model/` | the 11 old reports, true dates | `Feedback/` + `Trading sessons/` | retained; never edited; cited by S4 | one survivor per md5; `08-010` name retired |
| `evidence/fills/` | **the record**: broker rows | 15 CSVs | raw never leaves; normalized regenerated from raw | `Σ normalized = Σ raw = 504`; every row has `source_file` |
| `evidence/findings/` | machine JSON | `Trading sessons/findings/` (54) | re-derivable by `run_section.py` after soak | regenerable ⇒ not a source of truth |
| `evidence/reconciliation/` | disagreements between record and report | G1 | permanent — a resolved gap keeps its record | every row says `matched\|partial\|unreconciled\|not-recoverable` |
| `tooling/live/` | code that runs **today** | `query-ai-scripts/` + classifier + measurers | dies only via S5-G2 with a replacement named | `--help` from the new path, from the pinned venv |
| `tooling/windows/` | 6 section packages, verbatim | `scripts/*_open` | flattened later (S5), never in S1 | inner census matches `04_verbatim-packages.tsv` |
| `index/` | the master index + generated session table | `Trading_Index.md`; generator | regenerated | every row resolves to a report or a fill file |

**2.5 `Trading sessons/` split (B6, measured contents).** 9 `.md` + 2 `.py` + `findings/` (54) + `query-ai-scripts/` (4 `.py` + `TOOL-ISSUES.md` + `__pycache__`):

| Source | Destination |
|---|---|
| `2026-08-010_NQ_US.md`, `2026-08-10_NQ_MID.md` | **die** — same bytes as each other and as `Feedback/(-2026-08-03_NQ_template.md` (md5 `4a827785`); one canonical survivor under `session/archive/old-model/` |
| `2026-08-10_NQ_EU.md`, `2026-08-10_NQ_EU_patterns.md` | `session/archive/old-model/` (distinct hashes `dc7778c7` / `d659ac7f`) |
| `OpeningUS.md` | `guidance/old-model/openings.md` |
| `Trading_Index.md` | `index/Trading_Index.md` |
| `event-list.md` | `rules/event-list.md` (single home) |
| `event_phase_classifier_{plan,status}.md` + `measure_0900_event.py` + `measure_event_bars.py` | `tooling/live/event-classifier/` |
| `findings/` ×54 | `evidence/findings/` |
| `query-ai-scripts/{4 .py, TOOL-ISSUES.md}` | `tooling/live/query-ai/` |
| `query-ai-scripts/__pycache__`, `*.pyc` | **die** (`git check-ignore` row added) |
| the folder itself | **dies**; `Sessons`/`sessons` becomes a validator-rejected token |

> Measured correction to S4 M5: the folder holds **11 non-directory files = 9 `.md` + 2 `.py`**, and the 20-file corpus is 11 (`Feedback/`) + 9 (here). S4's "11 of the 20" is a file count, not an md count. The 4 live scripts are in the `query-ai-scripts/` subfolder — still "in the Trading sessons folder" for any glob that walks it.

---

## 3. The three routerules (where a new artifact goes)

**R1 — Type rule (knowledge).** Does it *say what must be done* → `rules/`. Does it *say how to do it* → `guidance/`. Is it *looked up and never obeyed* → `reference/`. A file that mixes two is split; a file that answers neither is not knowledge and falls to R2/R3.

**R2 — Provenance rule (record).** Did it *happen* (a fill, an export, a machine run)? → `evidence/` with `source_file` + hash, immutable. Was it *written by a human about what happened*? → `session/journal/` (block) or `session/reports/` (day, rendered). **Never both, and never the same number in both**: the fill is the record, the trade row is a claim about it, and `evidence/reconciliation/` is where they are allowed to disagree.

**R3 — Execution rule (code).** Does it *run or produce an artifact*? → `tooling/`. `live/` = runs today and has a `--help` proof; `windows/` = the 6 section packages (verbatim); `pipeline/` = shared libraries. A file that runs but sits in a data or archive folder is **misfiled by definition** — that rule, applied to `Trading sessons/`, is the whole B2 answer.

Corollary (the B5 guard): content that belongs to a *skill* never routes into this tree at all. `.agents/skills` is a junction to `.hermes/skills` — one store. `reference/pointer-map.md` may name a skill path; it may never hold a copy of one.

---

## 4. Migration order with gates

Copy-never-move, phase A folders before phase B content (inherited, not re-argued), plus the five gates this pass adds. **No step runs on a number that a section has not measured.**

| # | Step | Gate (must return the stated result) |
|---|---|---|
| **G0** | Pin roots + datasource: `SRC`, `TGT`, canonical DB sha256, stub status | `06_datasource.tsv` has 1 `ACTIVE` and 1 `FORBIDDEN`; the forbidden one has `objects=0`; no path in the tree resolves to `E:/1TradingApp/data/` |
| **G1** | **Fill census + reconciliation** (before any report work) | `Σ normalized = 504`; 07-27 = **111 fills / $5,852.24** ±0.00; md delta recorded as `65 claimed / 48 tabulated / 46 unaccounted / +$3,141.69`; `02_clock-offsets.tsv` has an anchor row for 07-27 |
| **G2** | **`Trading sessons/` split** (B6) | every one of 11 files + 2 dirs mapped to exactly one node; 4 scripts start from `tooling/live/`; `grep -ri sessons` returns 0 in NEW paths |
| **G3** | **Report grain** (B8): 5 fragments → 2 day files | `Σ block net = day net`, diff 0.00 (11-24: 5,513.40−563.20=4,950.20; 11-25: 2,432.92+1,231.96+1,671.00=5,335.88); second render is a no-op |
| **G4** | **Window transplant** verbatim | 6 dirs; inner file count equals `04_verbatim-packages.tsv`; `section.meta.json` census re-measured (self-report not trusted); no inner rename |
| **G5** | **Knowledge split** (`rules`/`guidance`/`reference`) | every `rules/` file has 0 imperative "how" paragraphs; every `reference/` file has 0 normative sentences; `pointer-map.md` regenerates byte-identically |
| **G6** | **Link + index** (`index/sessions.tsv`, `pointer-map.md`) | every row resolves; 0 dead refs except recorded tombstones |
| **G7** | **DB write** (`fills`, `trades`, `day_rollup` into `global_processed.duckdb`) | `migrate_bars.py --check` green; `replaydata.duckdb` mtime unchanged; `SELECT count(*) FROM fills` = 504 |
| **G8** | **Delete gate, after soak** | manifest equality + `git status` clean + one full session cycle on the new tree; old folders removed only then |

Hard rule: **G1 before G3 before G7.** A day report built before the fill census is a rendering of a report that may be missing 46 fills — the exact laundering S4 warns about.

---

## 5. Field dictionary — MY DELTAS ONLY

(raccoon's 25 fields, tinsel's 12, S2's 12 + hy4's manifest fields stand. S1's deltas are *node and record* fields, because S1 owns the skeleton.)

| Table / node | Field | Type | Source | Req | Why S1 must declare it |
|---|---|---|---|---|---|
| `path_ledger†` | `node_kind` | enum `rules\|guidance\|reference\|report\|journal\|template\|archive\|fill\|finding\|recon\|live_code\|window_pkg\|index` | `07_path-ledger.tsv` | Y | R1–R3 have to be checkable, not prose |
| | `path_origin` | enum `migrated\|verbatim\|new\|external` | ledger | Y | the rename exemption (`verbatim` packages, raw CSV names) is a field, not a footnote |
| | `record_class` | enum `RAW_FILL\|CURATED_TRADE\|DERIVED\|AUTHORED` | ledger | Y | the one field that prevents a report from being treated as a record |
| `fills†` | `fill_id` | text `sha1(source_file, trade_number, entry_ts)` | derived | Y | `Trade number` restarts per export (PROPOSAL_FORMAT §2) — a global id cannot use it alone |
| | `source_file` | text (raw path) | export name | Y | every fill must be traceable to one of the 15 exports |
| | `session_date` | date | **derived from entry/exit clock**, not filename | Y | filenames are export timestamps (`2026-08-02` export = 07-27 session) |
| | `clock_basis` | enum `csv_local\|md_local` | `02_clock-offsets.tsv` | Y | md and CSV clocks differ by ~4 h on 07-27 (S4 M2c) |
| | `profit_usd`, `commission_usd`, `net_usd` | decimal | parsed `$`/`(x)`/`,` | Y | stored numeric; `net = ticks×5`, `profit = net − 5.16` |
| `trades†` | `md_row_ref` | text `file:line` | report table | N | a curated trade must point at the row that claims it |
| | `report_ref` | text (journal fragment) | report | N | block-grain join without copying text |
| `reconciliation†` | `md_trades`, `csv_fills`, `delta` | int | G1 | Y | the gap is a number, never a prose apology |
| | `gap_status` | enum `matched\|partial\|unreconciled\|not_recoverable` | G1 | Y | `NOT-RECOVERABLE` is a literal, distinct from `UNCLASSIFIED` |
| `day_rollup†` | `day_id`, `net`, `blocks`, `as_of_block` | (adopted from S2) | renderer | Y | needed so `session/reports/` is not a folder trap: no rollup ⇒ no report file |
| `report_file†` | `day_id`, `path`, `render_hash` | (adopted from S2) | renderer | Y | "which file is the report" becomes a row, not a naming habit |

---

## 6. Measurements — each with the exact command

All run from `E:/1TradingApp` on 2026-12-07. DB access `read_only=True` via the Hermes venv (`duckdb` CLI is not installed on this box).

| # | Claim | Command | Result |
|---|---|---|---|
| **M1** | `bars_1min` has 26 columns, not 12 | `python -c "import duckdb;con=duckdb.connect('TradingTools/data/replaydata.duckdb',read_only=True);print(len(con.execute(\"select column_name from information_schema.columns where table_name='bars_1min'\").fetchall()))"` | **26**: ohlc/vwap/vol/delta/cvd/trade_count + `bid_price_0`,`ask_price_0`,`spread`,`spread_bps`,`weighted_mid`,`bid_depth_0_5`,`ask_depth_0_5`,`book_imbalance_0_5`,`liquidity_score_0_10`,`vwap_dev_bps` |
| **M2** | `trades` is a tick tape with no mae/mfe/exit_type | same connection, `show tables` + `information_schema` on `trades` + `count(*)` | 18 tables incl. 6 `*_raw`; **`trades` = 1,564,697 rows**, columns `instrument,session_date,ts_ns,side,price,size,nanos` |
| **M3** | root `data/replaydata.duckdb` is a 12,288 B stub with 0 objects | `ls -l data/replaydata.duckdb`; `duckdb.connect('data/replaydata.duckdb').execute('show tables')` | **12,288 B**; `tables=[]`, `views=[]` — it has never held data |
| **M4** | canonical DBs and their sizes | `ls -l TradingTools/data/` | `replaydata 410,529,792` · `global_processed 20,721,664` · `historicaldata 11,546,624` · `news_sentiment 798,720` · `perf.db 380,928` · `perf.db.schema.md 6,073` |
| **M5** | 07-27 fills = 111 / $5,852.24, md = 65 claimed (48 tabulated) | `python` csv walk over all 6 old exports: strip `$`,`,`; `(x)`→`-x`; sum `Profit` per file | `08-02 08-04 PM` **12 / 1,588.08** + `US 08-04 02-41 AM` **99 / 4,264.16** = **111 / 5,852.24**; md `13 + 52` claimed = **65 / 2,710.55**; table rows `26 + 35` = **48**. Other two dates: 08-06 `10/−876.60 + 137/−416.92` = **147 / −1,293.52**; 08-07 `110/2,912.40 + 21/2,661.64` = **131 / 5,574.04** |
| **M6** | 504 rows confirmed = 389 + 31 + 84 | `for f in $(find TradingTools/miniend -iname '*.csv'); do awk 'END{print FILENAME, NR-1}' "$f"; done` | old 6 files **389**; `testing_trading-11_24` **31** (10+1+20); `testing_trading-11_25` **84** (13+16+25+19+4+7); total **504**; 15 files |
| **M7** | CSV header = 24 fields, 23 named + trailing empty | `head -1 "<csv>" \| awk -F',' '{print NF}'` + field dump | `24`; `1 Trade number … 22 ETD 23 Bars 24 ''` |
| **M8** | `Trading sessons/` holds 11 files, 4 of them live scripts | `ls -la "TradingTools/miniend/TradingWorkflow/Trading sessons/"`; same for `query-ai-scripts/` | **9 `.md` + 2 `.py`**; `query-ai-scripts/` = `_raccoon_query.py` 14,974 · `session_startup.py` 11,422 · `chunk_writer.py` 8,468 · `benchmark_subagent.py` 5,042 + `TOOL-ISSUES.md`; `findings/` = **54** |
| **M9** | `raccoon-coach` and `miniend` have no `references/` dir; `operational.md` is single-owner | `ls -l .hermes/skills/{raccoon-coach,miniend,daily-events}/`; `find . -iname operational.md` | both = `SKILL.md` only (17,696 B / 13,012 B); `daily-events/references/` = `operational.md` 8,100 B + `quick-checklist.md` 3,002 B; `find` returns **3 copies, all daily-events** (1 live + 2 in `.hermes/_archive/skills-consolidation-2026-12-04/`) |
| **M10** | `.agents/skills` is one store, junctioned | `ls -la .agents/` | `skills -> /e/1TradingApp/.hermes/skills` (symlink) |
| **M11** | 5 prototype reports / 2 days | `ls TradingTools/miniend/scripts/testing_trading-11_2*/2026*.md \| wc -l` | **5** (11-24 EU, 11-24 0900, 11-25 EU, 11-25 0800, 11-25 0900) → 2 days |
| **M12** | processed store contents | `duckdb.connect('TradingTools/data/global_processed.duckdb')` | **17 tables** incl. `bars` (19,161 rows, 31 cols incl. 4 provenance), `sessions`, `window_catalog`; `max(bucket)=2026-09-15 23:59` |
| **M13** | 15 CSVs, not 12 | `find TradingTools/miniend -iname '*.csv' \| wc -l` | **15** (3 + 6 + 6) |
| **M14** | 07-27 md table rows | `grep -cE '^\| *[0-9]+ *\|' <md>` | `Session_Live` **26** (13 trades printed twice) · `_0815` **35** (claims 52) |
| **M15** | `TradingTools v2/` current contents | `ls -la "TradingTools v2"` | `_plan/` (`briefs/`), `pre_approved_plans/`, `Approved plan (not started)/`, `completed plans/`, `Instruction_short_term.md`, `TRADING_SESSION_SKILLS.md` |
| **M16** | the 5 live reports' source folders exist and hold 14 / 12 files | `find TradingTools/miniend/scripts/testing_trading-11_2* -type f \| wc -l` (per dir) | **14** (6 top-level + 8 in `archive/`) · **12** |
| **M17** | 08-06 has fills but **no session report** | `find TradingTools/miniend -iname '*08-06*'` | 2 Grid CSVs + event/finding JSONs under `*_open/`; **0 session `.md`** |

**Arithmetic note (M5, stated so it is not re-inherited):** the dispatch and S4 say "2.4×". Measured: `5,852.24 / 2,710.55 = **2.16×**` against the md's own claim, and `5,852.24 / 1,982.91 = **2.95×**` against what the tables actually contain (`1,728.51 + 254.40`). The finding stands; the multiplier is 2.16×/2.95×. I am not "fixing" a literal — I am replacing an inherited ratio with its two measured denominators.

---

## 7. Open decisions + recommendation (+ rejected alternative)

| # | Decision | Recommendation | Rejected, and why |
|---|---|---|---|
| **D1** | Is there a `fills` node? | **Yes:** `evidence/fills/{raw,normalized}` + `fills` table; `D-EVIDENCE-DB` holds fills **and** trades, joined only by `reconciliation` | *Trades-only* (v2, raccoon, tinsel) — makes 46 of 111 07-27 fills unrepresentable. *Fills-only* — loses the trader's interpretation, which is the only part a script cannot regenerate |
| **D2** | Canonical data node | **`TradingTools/data/`, external, pinned by abs path + sha256; no `v2/data/`** | *Copy into `TradingTools v2/data/`* (raccoon, tinsel, hy4) — a 410 MB second truth, and the reason a 12 KB stub was ever mistaken for a database |
| **D3** | `Trading sessons/` | **Absorb + retire the spelling** | *Keep as `archive/REPORT-UNSTRUCTURED/`* (tinsel) — archives live code with dead reports. *Rename in place* — leaves the folder as the only place the 4 scripts run from, so the next agent re-discovers them |
| **D4** | Report grain (B8) | **Adopt S2: 2 day files + 5 journal fragments** | *Keep 5 block files* (P2, raccoon, v2) — S2's answer then has no destination, and the day total stays a footer nobody owns |
| **D5** | `reference/` count | **One folder + generated `pointer-map.md`; skill content stays in the junction** | *Three folders* (S6's three namespaces read literally) — `CONTENT.LIBRARY` is skill content; a copy forks the store. *Two (`reference/` + `index/`)* — splits lookup from pointers for no reader's benefit |
| **D6** | Live tooling | **`tooling/live/`, gated by `--help` from the new path** | *Leave in place* (P2 §5: "unexamined content cannot be classified") — S4/S5/S6 examined it; it compiles 4 working scripts into a misspelled archive. *Quarantine* (tinsel `UNCLASSIFIED/`, hy4 "settled") — deletes a working scanner |
| **D7** | Where the 6 unrecoverable fields live | **In `fills` rows (`trade_source=grid_csv`) + `NOT-RECOVERABLE` rows in `evidence/reconciliation/`** | *A `broker_export/` folder* — the export **is** the fills file; a second folder for the same bytes is two names for one record |

---

## 8. Risks

**Load-bearing — the tree can make the old model's incompleteness disappear.** 07-27's md record is short by 46 fills and $3,141.69; the CSV is the only witness. If S1 files the CSVs as "import input" (my v2's position), the migration will report success against 65 trades while the trader's actual activity is 111 fills. The loss is not data — it is a finding, deleted at import. Mitigation is structural: `evidence/fills/` is a node, `reconciliation` is a node, and G1's gate is a number (111) that a green build cannot avoid printing.

**R2 — `session/reports/` is a folder trap until a renderer exists.** S2's day file has no generator in the repo. Creating the folder early yields an empty node and invites hand-editing the "generated" file — the exact failure S2 §8 names. Mitigation: the folder is created at G3 **only** when `day_rollup` has a row; until then `journal/` is the report and `reports/` does not exist (not empty — absent).

**R3 — splitting `Trading sessons/` breaks a hardcoded relative path.** The classifier and measurers were written to run from that folder; `session_startup.py` writes into it. Moving them without a run check leaves four scripts that import fine and fail at runtime. Mitigation: G2's `--help` proof from the new path, and a `README.md` naming the pinned venv (`C:/Users/cosmin/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe`).

**R4 (second-order) — `fill_id` collides across exports.** `Trade number` restarts at 1 per export; two exports for 07-27 both start at 1. A `fill_id` of `(trade_number, ts)` alone merges a 07:04 fill with a 14:xx fill. Mitigation: §5 hashes `source_file` into the id; G1 asserts `count(distinct fill_id)=504`.

**R5 (second-order) — verbatim window packages duplicate `evidence/findings/`.** Six packages carry their own `findings/` and `reports/` (v2 §1.3). Keeping them verbatim and also importing the global 54 means the same JSON can exist twice. Mitigation: verbatim wins inside the package (S1 does not flatten); `evidence/findings/` holds only the global store; the duplicate census is S5's, at G4.

---

## 9. What this version does differently vs my v2, P2_S1, P3_S1, raccoon, tinsel AND hy4 — numbered

1. **`evidence/fills/` exists (vs v2, P2, raccoon, tinsel, hy4: none has it).** The record is 504 broker fills; the 07-27 node is 111/$5,852.24. New.
2. **`D-EVIDENCE-DB` holds fills AND trades, with `reconciliation` as the only join (vs v2 "DB canonical", tinsel "DB is canonical").** New: the DB is **derived**; the CSV is the record.
3. **Canonical DB is external and pinned; no `v2/data/` node (vs raccoon `data/{replaydata,perf.db}`, tinsel `data/{3 DBs}`, hy4 `data/` + overlay).** New: a 410 MB binary is referenced, never relocated; `E:/1TradingApp/data` is `FORBIDDEN` with a measured `objects=0`.
4. **`tooling/live/` with a runnability gate (vs v2 quarantine, tinsel `archive/UNCLASSIFIED/`, raccoon `tooling/query-ai/` as one bucket, hy4 accepting "classifier quarantine" as settled).** New: a script's address is proved by `--help`, not by a label; the classifier is code.
5. **`session/{reports,journal}` — the S2 grain implemented (vs v2/P2/raccoon/tinsel: no reports node; vs hy4: base tree inherited).** This is B8, closed.
6. **Two session names at two grains (vs P2/raccoon/tinsel/v2: one windowed name).** Day report `YYYY-MM-DD_NQ.md`; fragment `YYYY-MM-DD_NQ_<window>.md`.
7. **`evidence/reconciliation/` as a permanent node (vs all six: no home for a disagreement).** A gap is a record, not an apology; `NOT-RECOVERABLE` is a literal in a row.
8. **`Trading sessons/` absorbed, spelling retired (vs v2 "already-covered quarantine", tinsel "archive + UNCLASSIFIED", raccoon "delete old folders after step 12", hy4 inherits).** 9 `.md` + 2 `.py` + 54 findings + 4 scripts split four ways; measured file count (11) corrected from S4's md/count conflation.
9. **Three routerules replace prose (vs all: dispositions were argued per file).** R1 type / R2 provenance / R3 execution, each with an admission test in §2.
10. **`path_ledger` + `record_class` as fields (vs raccoon/tinsel: manifest lists; hy4: root manifest + `.role` markers — the nearest, and I adopt its spirit without the marker files).** `RAW_FILL` vs `CURATED_TRADE` vs `DERIVED` vs `AUTHORED` is the single field that stops a report being read as a record.
11. **`clock_basis` + `02_clock-offsets.tsv` (vs v2 "content attribution", S4 "establish the offset" as advice).** The 07-27 anchor (07:00–08:00 block ↔ `Session_Live` 1:1) is a manifest row, so 99 PM fills have a defensible date.
12. **504 verified instead of doubted (vs v2 "recount, naive `wc -l`=503").** 389+31+84=504 measured; the `503` folklore is dropped rather than inherited.
13. **`reference/` is one folder + a generated pointer map; skill content never copied (vs v2 "reference/ admission test" with no map; vs S6's three namespaces read as folders).** The junction is the guard.
14. **No `reference/operational.md` is minted (vs v2's implicit "references are relocatable").** Two skills point at a file that never existed in either; S6 fixes the pointer, S1 refuses to give the ghost an address.
15. **B7 as a first-class section (vs raccoon/tinsel/hy4, which list deltas but never list their own broken assumptions).** 22 items, each with the fact that broke it and the repair, plus a fact→item coverage index so all ten S1-S6 facts are accounted for.
16. **My own cross-section conflict is named, not hidden (B8).** No competing S1 proposal could catch this: raccoon and tinsel wrote S1 before S2 too, and hy4 explicitly inherits the base tree rather than reconciling it.

---

REVIEW

DONE: Rewrote S1 as the tree that holds the full S1–S6 picture. The spine changed: **fills are the record** (`evidence/fills/`, 111/$5,852.24 on 07-27 vs 65 claimed md trades), the DB is derived, `session/` is authored interpretation at two grains (day report + block fragment), and `D-LIVE-TOOLING` has a real path (`tooling/live/`). B1–B6 answered with node paths, B7 is a 22-item assumption-break table against my own 266-line v2 (with a fact→item coverage index), and **B8 answers NO: my v2 tree did not implement my own S2 report count (0 report nodes vs 2 day files + 5 fragments)** — closed in v3.

WORK: §0 B7 (22 breaks + fact index) + B8 conflict table · §1 verdict table B1–B6 + full path listing (every node, source, destination, new node marked) · §2 node contract + `Trading sessons/` split · §3 R1/R2/R3 routerules · §4 G0–G8 · §5 14 field rows · §6 17 measurements · §7 7 decisions · §8 5 risks · §9 16 numbered deltas.

NEW FINDING (mine, not inherited): `2026-08-06` has **147 fills / −$1,293.52 and no session report in any folder** (M17). The old corpus's md record is not merely short on 07-27 — one whole session exists only as broker exports.

DEFERRED: (1) per-date fill↔trade 1:1 matching for 08-06/08-07 (only 07-27's anchor was measured; G1 owns the rest); (2) whether `chunk_writer.py` survives S5-G2 — S5 owns the kill, S1 only gives it a temporary live address; (3) the 6 window packages' inner duplicate census vs `evidence/findings/` (S5/G4); (4) `historicaldata.duckdb` / `news_sentiment.duckdb` / `features/replay.duckdb` remain `UNCLASSIFIED` — no section has claimed them.

FILES: `TradingTools v2/pre_approved_plans/model_proposals/Proposals_S1/seaglass-alpha/S1_SKELETON_v3_FULL.md`

VERIFIED: M1 `information_schema.columns` on `bars_1min` → **26** cols (S5's "27" is an overcount) · M2 `trades` → **1,564,697** rows, 7 cols, no mae/mfe/exit_type · M3 `duckdb.connect('data/replaydata.duckdb')` → **12,288 B, tables=[], views=[]** · M4 `ls -l TradingTools/data/` → replaydata **410,529,792** B, global_processed 20,721,664 · M5 python CSV walk → 07-27 **12/1,588.08 + 99/4,264.16 = 111/5,852.24**; md 13+52 claimed = 65/2,710.55, tables 26+35 rows; 08-06 **147/−1,293.52**; 08-07 **131/5,574.04** · M6 `awk END{NR-1}` over 15 CSVs → **389+31+84 = 504** · M7 `head -1 | awk -F, '{print NF}'` → **24** (23 named + trailing empty) · M8 `ls` → 9 `.md` + 2 `.py` + 54 findings + 4 scripts · M9 `ls .hermes/skills/{raccoon-coach,miniend,daily-events}/` → no `references/` in the first two, `operational.md` 8,100 B in the third · M10 `ls -la .agents/` → symlink to `.hermes/skills` · M11 5 prototype files / 2 days · M12 `global_processed` 17 tables, `bars` 19,161 rows, max bucket 2026-09-15 23:59 · M13 15 CSVs · M14 26/35 md rows · M15 `TradingTools v2` contents as listed · M16 `find testing_trading-11_2* -type f | wc -l` → **14 / 12** · M17 `find . -iname '*08-06*'` → 2 CSVs, **0 session md**.

UNCERTAIN: (a) whether the 07-27 gap is 46 *distinct* fills or 46 fills including the 17 md trades that exist only in prose — the count is solid, the 1:1 mapping is not; (b) S4's "~4 h clock offset" is a reading that fits all numbers, not a proved constant — G1's anchor proves the 07:00–08:00 block only; (c) whether an external canonical DB will hold once tools are rewritten to a ROOT-anchored namespace (hy4 §2) — I have not tested a path-relative load from `TradingTools v2/`; (d) the dispatch's "2.4×" vs my measured 2.16×/2.95× — I replaced the ratio, not the finding.

NEXT: Take B8 + D4 to the coordinator as a single accept/reject: if S2's day container is accepted, the tree in §1.2 is the only destination it has; if it is rejected, `session/journal/` alone is the report and `reports/` must be deleted from this proposal before approval. Then run G1 (fill census + 07-27 reconciliation) as the first executable step.

FRICTION: S5's "27 columns" and S4's/the dispatch's "2.4×" both had to be re-measured down (26 cols; 2.16×) — three sections quoting one number is not the same as three sections measuring it. Also: `bars_1min` has no seconds, so the 6 broker-only fields can never be bar-derived; S5's "DB (minute proxy)" class is honest but a *proxy* column and a *record* column must not share a name downstream.
