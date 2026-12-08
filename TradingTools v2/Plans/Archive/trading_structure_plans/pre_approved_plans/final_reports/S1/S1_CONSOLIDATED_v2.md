# S1 CONSOLIDATED v2 — SKELETON (iteration 2: buildable reduction)

> Author: coordinator reduction, iteration 2 · Date: 2026-12-07 · Section: S1 SKELETON (the keystone)
> Basis: `S1_CONSOLIDATED_v1`, `P2_S1_FINAL`, `P3_S1_DATA`, raccoon v2, tinsel v2, hy4 v3_FULL, seaglass v3_FULL.
> For S1 the two **v3_FULL** files SUPERSEDE the v2s wherever they disagree.
> Rule: **plans only** — no file moved, no DB written. Every command in §6 was `read_only=True` or a filesystem read.
> Iteration 2 re-ran every contested number itself (§6 P1–P9). A v1 number that could not be reproduced is marked **MEASURE-FIRST**, never silently dropped.

---

## 0. One-line finding

**S1 is the keystone and the oldest, least-revalidated plan — every later section found something that changes it.** The spine is unchanged: **the broker fill is the record, the DB is derived, the md report is authored interpretation.** What iteration 2 adds is the part v1 asserted but never made checkable: *the record is 15 CSVs / 504 fills / $22,374.36 across 5 dates, and the derived store is 73 days behind the raw one.*

---

## 0b. Corrections applied to v1 (each re-measured, not re-argued)

| # | v1 said | Corrected to | Evidence |
|---|---|---|---|
| **C1** | G2: "2 real pairs … `dc7778c7`/`d659ac7f` recorded **distinct, not duplicates**" | They are two **byte-identical cross-tree pairs** (11_25 template twin ↔ 08-10 report), distinct only *from the 4a827785 triple and from each other*. Survivor = the 08-10 report; the 11_25 template twin dies; 2 groups, 2 survivor rows. | P8 `md5sum` → `dc7778c7…` ×2, `d659ac7f…` ×2 |
| **C2** | A7 rules `event-list.md` lives in `tooling/live/`, but the §2 tree omits it | Node added: `tooling/live/event-list.md`; `rules/` carries a pointer only, never a second copy. | P9 `ls "Trading sessons"` → `event-list.md` present (13 entries) |
| **C3** | `perf.db.schema.md` (6,073 B, in `TradingTools/data/`) had **no node at all** — dropped with no "rejected because" | `reference/lookup/perf-db-schema.md`, renamed per the dot-free naming rule. It is *looked up, never obeyed* → A5's reference test, not `rules/`. | P5 `ls TradingTools/data` → `perf.db.schema.md 6073` |
| **C4** | A4: "6 unrecoverable fields | **columns of `fills` rows**" | S5's **6 classes** expand to **7 columns** once entry/exit split price from time: `entry_price, entry_ts, exit_price, exit_ts, duration_s, net_usd, exit_reason`. Keep "6" for the class count; "7" for the column count. | hy4 §5 `unrecoverable_fields`; seaglass §5 `fills` rows |
| **C5** | `R-RETIRED.md`: "5 dead rule IDs **+ R-EXIT-01 + R-DIR-01**" | Double counts if those two are inside the 5. Home stands; **membership is MEASURE-FIRST** at G6 (`grep -o 'R-[A-Z]*-[0-9]*'` census against headings). Only the inherited count is asserted: **5 dead IDs / 14 citations** (S4-hy4, never re-run — outside the reading set). | hy4 §6 M11, declared as inherited |
| **C6** | M3 ratio only: `5,852.24/2,710.55 = 2.1591` ("CSV is 2.16×") | True but direction-biased: **11-24's record is *smaller* than its md** — 31 fills / $4,325.04 vs md day $4,950.20 (Δ −$625.16, one 1-fill export with no block). Authority is a reconciliation, not "the CSV is always bigger". | P7 per-file CSV walk |
| **C7** | §6 M1 gave `bars_1min` NQ "22,984 rows, 2026-07-30 05:00 → 11-27 18:15" with no command | Number **reproduced and now command-backed** (P2). Its *pairing* with the processed store is new and load-bearing: processed `bars` ends **2026-09-15 23:59** (P6). | P2, P6 |

---

## 1. Build order this section sits in (HANDOVER §3)

| Constraint | Owner | S1's action |
|---|---|---|
| **O4** S1's tree must implement S2's report grain (day file + fragments) | S1↔S2 | `session/reports/` + `session/journal/` (§2) |
| **O5** Skill-pointer audit BEFORE path freeze (12 dead pointers) | S6→S1 | gate G1 pointer audit |
| **O3** `query-ai-scripts/` + classifier move as a unit before archive | S5→S4 | `tooling/live/` at G1 |
| **O2** Fills before reports (CSVs are the record) | S4→S1 | `evidence/fills/` + G1 per-date reconciliation |

---

## 2. The tree (consolidated spine)

`TARGET_ROOT = E:/1TradingApp/TradingTools v2/` · `SRC = E:/1TradingApp/TradingTools/miniend/` · `CANONICAL_DB = E:/1TradingApp/TradingTools/data/` (external, pinned `sha256 ff377058a5675aee57694529861ab5d37d6a41cdd64c5d8148a4a27cd01f0c01`) · `FORBIDDEN_DB = E:/1TradingApp/data/` (P4: 12,288 B, 0 tables).

```
TradingTools v2/
├── rules/                          # D-RULES — normative only
│   ├── TradingRuleBook.md          # 32 headings; R-MGMT-09 → observations/
│   ├── rule_index.md               # GENERATED from headings (no hand-stored count)
│   ├── Daily_Events_UTC.md         # normative UTC table; ASCII map dies
│   ├── OBV_MFI_RuleBook.md
│   ├── query-catalog.md
│   ├── R-RETIRED.md                # 5 dead IDs / 14 citations (membership: G6, C5)
│   └── (event-list.md = POINTER to tooling/live/ — not a copy)        # C2
├── observations/                   # R-MGMT-09 (OBSERVATION, non-penalizable)
├── guidance/                       # D-GUIDANCE — cites R-IDs, never restates
│   ├── README.md                   # admission test (founder file)
│   ├── prep/2026-11-24_prep_0900-1000.md   # prose, NOT a template (S5 V6)
│   └── old-model/{openings.md, Trading_Index_retired.md}
├── reference/                      # ONE node, THREE typed children (A5)
│   ├── lookup/{pattern-log.md, perf-db-schema.md}                     # C3
│   ├── content-library/            # roast/soft-paw sample prose (skill content stays in the junction)
│   └── pointer-map/{skill-pointer-map.json, junction-registry.json}
├── session/                        # D-SESSION — 4 grains, one store (O4)
│   ├── reports/                    # 2 day files (S2 grain): 2026-11-24_NQ.md, 2026-11-25_NQ.md
│   ├── journal/                    # 5 append-only block fragments
│   ├── template/session_template.md# ONE frozen 8-section template (S5)
│   └── archive/old-model/          # 6 true-session day files; one survivor per md5 group
├── evidence/                       # D-EVIDENCE-DB (files) — machine output + THE RECORD
│   ├── fills/
│   │   ├── raw/                    # 15 CSVs, byte-verbatim, names kept: 6 old + 3 (11-24) + 6 (11-25)
│   │   └── normalized/             # 5 per-date files; Σ = 504 fills / $22,374.36   (P7)
│   │       ├── 2026-07-27_fills.csv   111 /   5,852.24
│   │       ├── 2026-08-06_fills.csv   147 /  −1,293.52   # fills exist, report does not (N1)
│   │       ├── 2026-08-07_fills.csv   131 /   5,574.04
│   │       ├── 2026-11-24_fills.csv    31 /   4,325.04   # md day 4,950.20 → Δ −625.16 (C6)
│   │       └── 2026-11-25_fills.csv    84 /   7,916.56   # md day 5,335.88 → Δ +2,580.68 (N1)
│   ├── findings/                   # 54 JSON → import → cold-retain 1 cycle
│   └── reconciliation/             # per-date rows: 07-27, 08-06, 08-07, 11-24, 11-25
├── tooling/                        # D-TOOLING — code
│   ├── live/                       # A2 — D-LIVE-TOOLING; extracted at G1 BEFORE archive
│   │   ├── query-ai/               # 4 .py + TOOL-ISSUES.md
│   │   ├── event-classifier/       # plan+status + 2 measurers
│   │   └── event-list.md           # A7 — live scanner input, single home           # C2
│   ├── shared/ shared_features/ charttools/   # from scripts/ (triaged)
│   ├── windows/                    # 6 section-packages, VERBATIM (no flatten in S1)
│   └── pipeline/ tests/ docs/
├── index/
│   ├── Trading_Index.md            # NEW rewritten master (old 83-l → guidance/old-model/)
│   └── sessions.tsv                # generated: session_date | instrument | report | fills
├── _plan/manifests/                # 00_source-inventory, 01_fill-sources, 02_clock-offsets,
│                                   # 03_reconciliation/, 05_survivor-map, 06_datasource,
│                                   # 07_path-ledger, 08_overlay.tsv                    # N4
└── (NO data/ node — canonical DB is external + pinned; a 410 MB copy = a second truth)
```

**Out of perimeter (declared, never silently moved):** `AGENTS.md`, `opencode.json`, `.opencode/`, `architecture/`, `.agents/skills`+`.hermes/skills` (junction — rewrite in place), `E:/1TradingApp/data/` (FORBIDDEN), `TradingTools/data/` (read-only source, now hash-pinned), `TradingTools v2 (ignore)/`.

---

## 3. Node rulings (the arbitration — each with rejected alternative)

| # | Decision | Ruling | Rejected because |
|---|---|---|---|
| A1 | Where `fills` lives | **`evidence/fills/{raw,normalized}`** + derived `fills` table in `global_processed.duckdb`; raw `trades` stays a tick tape, NOT a ledger | hy4's top-level `fills/` + `broker_export/` — the export IS the fills file; a second folder is two names for one record (seaglass D7) |
| A2 | `D-LIVE-TOOLING` | **`tooling/live/`**, created at G1 before any archive; runnability gate (`--help` exit 0 from new path) | quarantine/`UNCLASSIFIED/` (tinsel, hy4 "settled") — kills a working scanner + 4 live scripts |
| A3 | Which `data/` node | **external `TradingTools/data/` pinned by abs path + sha256 + object count; `E:/1TradingApp/data/` FORBIDDEN; NO `v2/data/`** | copy into tree (raccoon/tinsel/hy4) — 410 MB second truth, the exact failure that made a 12 KB stub look like a DB |
| A4 | 6 unrecoverable field **classes** | **7 columns of `fills` rows (`trade_source=grid_csv`); absent → `NOT-RECOVERABLE` row in `reconciliation/`** | `broker_export/` folder (hy4) — duplicates the fills bytes; "backfill from `bars_1min`" — no seconds, no P&L, no exit label |
| A5 | `reference/` split | **ONE `reference/` node, THREE typed children**; `lookup/` gains `perf-db-schema.md` (C3); skill content stays in the junction | three top-level folders (three D-REFERENCE stores) or one undifferentiated folder (species collision); `perf.db.schema.md` inside `rules/` (raccoon/tinsel) fails the "looked up, never obeyed" test |
| A6 | `Trading sessons/` | **Absorb + kill the name**; route every entry by §4; `Sessons`/`sessons` becomes a validator-rejected token in NEW paths | rename in place (keeps a broken archive beside live code); keep (globs miss 55% of corpus) |
| A7 | `event-list.md` home | **`tooling/live/event-list.md`** — consumed by running code (S4 M5); `rules/Daily_Events_UTC.md` stays normative; pointer only (C2) | raccoon `rules/` (content test only, ignores runnability); tinsel `index/` (it is a scanner input, not a doc index) |
| A7b | Two `Trading_Index.md` | **NEW `index/Trading_Index.md`** = rewritten master; OLD 83-l → `guidance/old-model/` (retired, cites ghost R-EXIT-01) | one name for two records — merges a live index with a retired corpus |
| A8 | Report grain (O4) | **S2 day grain: `session/reports/` (2 day files) + `session/journal/` (5 fragments)** | keep 5 block files (P2/raccoon/v2) — S2's answer then has no destination |
| A9 | Overlay home after A3 | **`bars_1min_corrections` is a TABLE in `global_processed` + a row list in `_plan/manifests/08_overlay.tsv`.** No folder, no second copy; `FROM bars` forbidden (Catalog Error today) | hy4's `data/bars_1min_corrections/overlay.json` — v1 deleted the node hy4 housed it in, leaving `overlay_target` a dangling field (N4) |
| A10 | Derived `trades` table name | **`md_trades`** in `global_processed`; bare `trades` is reserved for the raw tick tape | two DBs, one table name, two grains (1,564,697 tick rows vs ~48 md rows) (N3) |

**A11 (deferred to coordinator D4):** the exact fills-node shape stays container-agnostic pending the S2 day-container decision; gates are written so neither A1 nor A8 breaks if D4 lands differently.

---

## 4. Migration order with gates

Copy-never-move until the delete gate. Phase A (folders) safe early; Phase B (migration) only after template + schema freeze. `git status` at G0 for the *source* tree; note the **target tree is untracked**, so the md5 manifest — not git — is the rollback proof. Untracked targets get `cp "$f" "$f.orig"`.

| Gate | Step | Pass condition |
|---|---|---|
| **G0** | Pin roots + datasource; build `root_manifest.json` + `.role` markers + junction registry + `git status` | every path has a `.role` or hard error; `.agents/skills→.hermes/skills` registered; `06_datasource.tsv` = 1 ACTIVE (`sha256 ff377058…`, 410,529,792 B, objects 18) + 1 FORBIDDEN (`objects=0`) |
| **G1 (hard)** | **Extract live code** → `tooling/live/`; **S6 pointer audit** + description-cap fix; **per-date fill census + reconciliation** | `_raccoon_query.py --help` & `session_startup.py --help` exit 0 at new path; 0 BROKEN load pointers; 5/6 descriptions ≤60 chars; **Σ per-date = 504 / $22,374.36 across 5 files**; every one of the 15 CSVs has a `01_fill-sources.tsv` row; `count(distinct fill_id)=504`; 07-27 = `111 / $5,852.24` (Δ vs claim `+46 / +$3,141.69`; vs tabulated `+63 / +$3,869.33`); 08-06 recorded `147 fills / 0 md rows` |
| **G2** | Resolve 3-name triple + 2 cross-tree pairs (C1) | md5 `4a827785…` ×3 asserted; ONE survivor; `dc7778c7…`/`d659ac7f…` each = 1 report survivor + 1 dead 11_25 template twin; 2 groups, never "distinct, not duplicates" |
| **G3** | Report grain (O4): 5 fragments → 2 day files | **Report-internal only**: Σ block net = day net, diff 0.00 (11-24: 5,513.40−563.20=4,950.20; 11-25: 2,432.92+1,231.96+1,671.00=5,335.88); second render no-op. **Does not substitute for G1** (N1) |
| **G4** | Broker fields + `NOT-RECOVERABLE` markers | all **7** columns in `fills` rows or marked; 0 fabricated; `etd_s` kept distinct from `duration_s` |
| **G5** | Reference split into 3 typed children + `perf-db-schema.md` | each child passes admission test; `window_bounds` present; `PHASE_*` never token-joined to `R-SESSION-*` |
| **G6** | S3 labels → S2 template freeze → S5 schema; 5 dead IDs tombstoned | 32/31 census resolves to one number; **ID-by-ID census** fixes R-RETIRED membership (C5); 0 unresolved R-IDs; 8 sections; no `___`; `bars_1min` 26-col |
| **G7** | Migrate old reports into `session/archive/old-model/` by true session date | 6 day files; both 07-27 windows preserved; `Trading sessons/` empty of content |
| **G8** | Findings → DB; windows transplant VERBATIM; `global_processed` rebuild + `--check` + **freshness** | 7 key-sets → 1 schema w/ null counts; entrypoints intact; `--check` green; **`(count, max(bucket))` of processed `bars` = raw's** (today 19,161/2026-09-15 vs 22,984/2026-11-27 → NOT green); raw `replaydata` sha256 unchanged |
| **G9** | Full validation + copy-never-move audit + rollback rehearsal + **skill-anchor reach re-timed** | all §6 checks green; documented non-zero counts only; DB re-hashed = G0 value |
| **G10 (delete)** | Delete old folders, 21 plan docs (keep 13), empty `Trading sessons/` name | manifest sign-off; rollback possible from G0 snapshot until here |

**Hard rule: G1 before G3 before G7.** A day report built before the fill census launders a record that may be missing 46 fills — or, on 11-24, 1 fill worth $625.16 that no block claims.

---

## 5. Field dictionary — deltas only

| Field | Type / rule | Why |
|---|---|---|
| `record_class` | enum `RAW_FILL` \| `CURATED_TRADE` \| `DERIVED` \| `AUTHORED` | the one field that stops a report being read as a record |
| `record_authority` | enum `csv_fill` \| `db_derived` \| `md_report` \| `author`; `md_report` NEVER authority | md's 65/$2,710.55 cannot override CSV's 111/$5,852.24 |
| `reconciliation_scope` | enum `report_internal` \| `record_vs_report` | G3's "diff 0.00" and G1's per-date delta are different proofs; conflating them is how a green build hides a gap (N1) |
| `unrecoverable_fields` | **6 classes → 7 columns**: `entry_price, entry_ts, exit_price, exit_ts, duration_s, net_usd, exit_reason`; value `NOT-RECOVERABLE` | bars cannot reconstruct them at template precision (C4) |
| `fill_id` | `sha1(source_file, trade_number, entry_ts)`; gate `count(distinct fill_id)=504` | `Trade number` restarts per export — a global id can't use it alone |
| `session_date` | date, derived from entry/exit clock, NOT filename | filename = export timestamp (`2026-12-04 09-47 AM.csv` exports an 11-24 session) |
| `clock_basis` | enum `csv_local` \| `md_local` | md and CSV clocks differ ~4 h on 07-27 (S4 M2c); the figure is a reading, not a proved constant |
| `overlay_target` | literal `bars_1min_corrections`; home = processed table + `08_overlay.tsv` | `bars` table absent (Catalog Error); the overlay must name a real 26-col table **and have a node** (A9) |
| `md_trade_table` | literal `md_trades` (never bare `trades`) | raw `trades` is a 1,564,697-row tick tape; same name, different grain (A10) |
| `pointer_status` / `runnable_command` | S6-owned; home `pointer-map/skill-pointer-map.json`; G1 gate | 12 dead pointers frozen before path freeze is the failure |
| `survivor_slot` / `dead_name[]` | per md5 **group**: 1 survivor + N dead names + md5 | one file, three names (triple); two files, two names each (pairs) |

Adopted, not re-proposed: `source_path`+`source_line` (S4), `db_derivable`/`units` (S5), `trade_source` (S5), `window_bounds` (S5), `Status`/`Precedence` (S3), `pointer_status` (S6).

---

## 6. Measurements — each with its command

**Re-run in this iteration (2026-12-07, from `E:/1TradingApp`, `read_only=True`):**

- **P1 26 cols:** `select column_name from information_schema.columns where table_name='bars_1min'` → **26** (`instrument,bucket,open,high,low,close,volume,vwap,buy_volume,sell_volume,delta,cvd,trade_count,large_trade_count,large_trade_volume,max_trade_size,bid_price_0,ask_price_0,spread,spread_bps,weighted_mid,bid_depth_0_5,ask_depth_0_5,book_imbalance_0_5,liquidity_score_0_10,vwap_dev_bps`).
- **P2 raw span:** `select count(*), min(bucket), max(bucket) from bars_1min where instrument='NQ'` → **22,984 / 2026-07-30 05:00 / 2026-11-27 18:15**.
- **P3 table census:** `count(*)` on `bars_1min`/`trades`/`bars_15sec` → 22,984 / **1,564,697** / **91,634**; `select count(*) from bars` → **Catalog Error (table absent)**.
- **P4 root stub:** `connect('data/replaydata.duckdb'); information_schema.tables` → `[]`; size **12,288 B**.
- **P5 canonical DB dir:** `ls TradingTools/data` → `replaydata 410,529,792` · `global_processed 20,721,664` · `historicaldata 11,546,624` · `news_sentiment 798,720` · `perf.db 380,928` · `perf.db.schema.md 6,073` (**5 DBs**).
- **P6 processed store:** `global_processed` → **17 objects**; `select instrument,count(*),min(bucket),max(bucket) from bars group by 1` → **NQ 19,161 / 2026-07-30 05:00 / 2026-09-15 23:59** ⇒ **3,823 rows / 73 days behind raw** (N2).
- **P7 fills census:** `csv.DictReader` over **all 15 CSVs** (`$`/`,` stripped, `(x)`→`-x`, sum `Profit`) → 6 old = **389** (12/1,588.08 · 10/−876.60 · 110/2,912.40 · 99/4,264.16 · 137/−416.92 · 21/2,661.64) + 11-24 **31** (10/5,513.40 · 1/−625.16 · 20/−563.20) + 11-25 **84** (13/2,432.92 · 16/1,702.44 · 25/1,671.00 · 19/1,231.96 · 4/539.36 · 7/338.88) = **504 fills / $22,374.36**.
- **P8 md5 pairs:** `md5sum` on 4 files → `dc7778c76240dd23168e510385dbd8ca` ×2 (`template_NQ_EU_session.md` = `2026-08-10_NQ_EU.md`); `d659ac7f309e2674f2147852e73ca054` ×2 (`template_NQ_EU_patterns.md` = `2026-08-10_NQ_EU_patterns.md`) (C1).
- **P9 source folder:** `ls "TradingWorkflow/Trading sessons"` → **13 entries = 9 `.md` + 2 `.py` + `findings/` + `query-ai-scripts/`** (`__pycache__`, `_raccoon_query.py`, `benchmark_subagent.py`, `chunk_writer.py`, `session_startup.py`, `TOOL-ISSUES.md`); `find TradingWorkflow -type f` → **94**; `testing_trading-11_24` → **14**; `-11_25` → **12**; `ls -d scripts/*_open` → **6**.

**Inherited (command cited, not re-run in iteration 2):**

- **I1 07-27 md:** S4 M2c/M14 — md claims **65 / $2,710.55**, tables hold **48 distinct rows** (26 printed = 13 distinct, +35) summing **$1,982.91** ⇒ Δ vs claim `+46 / +$3,141.69`, vs table `+63 / +$3,869.33`, ratio `5,852.24/2,710.55 = 2.1591`.
- **I2 triple:** `md5sum` of `Feedback/(-2026-08-03_NQ_template.md`, `Trading sessons/2026-08-010_NQ_US.md`, `2026-08-10_NQ_MID.md` → `4a827785d06f1b24ba39135ebb5efc65` ×3.
- **I3 junction:** `os.lstat('.agents/skills')` → reparse point; entries identical to `.hermes/skills`.
- **I4 desc cap:** `grep description:` over 6 P2-scope skills → daily-events 227, raccoon-coach 221, session-continuity 186, project-structure 148, miniend 142, db-data-pipeline 56 ⇒ **5/6 > 60 chars**.
- **I5 rules:** frontmatter 28 vs `### R-` headings 31 vs index rows 32 — **MEASURE-FIRST** ID-by-ID at G6.
- **I6 findings:** 54 files vs 45 `.json` by glob — **MEASURE-FIRST** (M18) before import.
- **I7 pointer audit:** 12 unique BROKEN/WRONG_PATH targets (S6 M-W1-6).

---

## 7. Risks

- **R1 (load-bearing): CSV-vs-md authority.** Treating the md table as record loses 46 fills/$3,141.69 on 07-27 with every check green. Guard: `record_class` + G1's 111 hard gate.
- **R2 (load-bearing): archive kills live code.** `Trading sessons/` holds classifier + 2 measurers + 4 scripts. Guard: G1 `--help` gate.
- **R3: wrong `data/` root.** Binding to the 12 KB stub empties every query. Guard: `FORBIDDEN_DB` + `.role` hard error at G0.
- **R4: fabricated per-trade fields.** Guard: `NOT-RECOVERABLE` on all 7 columns, never blank.
- **R5: `session/reports/` folder trap.** No renderer exists yet; create the folder at G3 only when `day_rollup` has a row (absent, not empty).
- **R6: `fill_id` collision across exports.** `Trade number` restarts at 1. Guard: hash `source_file` in + `count(distinct)=504`.
- **R7: dead pointers frozen.** 12 broken pointers rewritten against moving paths. Guard: pointer audit at G1 before freeze.
- **R8 (new, load-bearing): green `--check` on a stale derived store.** `global_processed.bars` ends 2026-09-15 while raw ends 2026-11-27 (P6). A rebuild that exits 0 without a freshness assert certifies 3,823 missing rows. Guard: G8 asserts `(count, max(bucket))` equality.
- **R9 (new): direction bias in "the CSV wins".** On 11-24 the record is **short** $625.16 versus the md day (C6), because one 1-fill export has no block. A rule written as "CSV > md" would import a fill with no session attribution instead of raising it. Guard: `reconciliation_scope` + per-date rows; a gap is a record, not a rounding.
- **R10 (new): cross-DB name collision.** `trades` = tick tape in `replaydata`, and seaglass's B4 would give that name to md-trade rows in `global_processed`. Guard: A10 `md_trades`.

---

## 8. Rejected because (explicit)

| Dropped | Because |
|---|---|
| Top-level `fills/` + `broker_export/` (hy4) | the export IS the fills file; a second folder is two names for one record |
| Copy the 410 MB DB into `v2/data/` (raccoon/tinsel/hy4) | a second truth + git problem — the exact failure that produced the 12 KB stub; the pin is a **hash**, not a copy |
| Quarantine/`UNCLASSIFIED/` for live scripts (tinsel/hy4) | kills a working scanner + the 4 scripts the coach calls |
| Keep 5 block report files (P2/raccoon/v2) | S2's day grain then has no destination (O4) |
| Three top-level reference folders | `CONTENT.LIBRARY` is skill content; a copy forks the junction store |
| `perf.db.schema.md` inside `rules/` (raccoon/tinsel) | it is looked up, never obeyed — fails the A5 test; it lands in `reference/lookup/` |
| `event-list.md` → `rules/` (raccoon) | it is a scanner input consumed by running code, not a rule reference |
| One name for both `Trading_Index.md` files | merges a live index with a retired corpus and its ghost R-EXIT-01 |
| `bar_corrections` overlay on `bars` | `bars` table does not exist; overlay must target real 26-col `bars_1min` |
| `overlay_target` with no node (v1 A9 gap) | a field that names no path is unenforceable; overlay = processed table + manifest row |
| Reconciling 07-27 only (v1 G1) | 4 of 5 dates stay unreconciled; 11-24 and 11-25 each have their own Δ (N1) |
| G3's "diff 0.00" as the record gate | report-internal arithmetic: it passes while the 31-fill 11-24 export set nets $4,325.04 against a $4,950.20 day |
| `--check` exit 0 as G8's freshness proof | exits green on a 73-day-stale store (P6) |
| Bare `trades` for md-trade rows in `global_processed` | collides with the 1,564,697-row raw tick tape (A10) |
| hy4's "`dc7778c7`/`d659ac7f` distinct, not duplicates" | `md5sum` proves each is a byte-identical cross-tree pair; "distinct" is true only between groups (C1) |

---

## 9. Iteration-2 additions (named)

| # | Addition | Measured basis | Lands at |
|---|---|---|---|
| **N1** | **Reconcile every date, not just 07-27.** A per-date table replaces the single-date gate; `reconciliation_scope` splits "report-internal" from "record-vs-report". | 11-24: 31 fills / $4,325.04 vs md day $4,950.20 (Δ −625.16, 1 unattributed export) · 11-25: 84 / $7,916.56 vs $5,335.88 (Δ +2,580.68, 3 unattributed exports) · 08-06: 147 / −$1,293.52 vs 0 md (P7) | G1, G3, §5, R9 |
| **N2** | **Derived-store freshness gate.** `--check` proves internal consistency, not recency; G8 also asserts `(count, max(bucket))` equality with raw. | processed `bars` 19,161 / 2026-09-15 23:59 vs raw 22,984 / 2026-11-27 18:15 (P2, P6) | G8, R8 |
| **N3** | **Cross-DB name-collision guard.** The md-trade table is `md_trades`; `trades` is reserved for the raw tick tape. | raw `trades` 1,564,697 rows, 7 cols (`instrument,session_date,ts_ns,side,price,size,nanos`) vs ~48 md rows (P3, I1) | A10, §5, R10 |
| **N4** | **The overlay gets a home.** A3 removes `v2/data/`, so `bars_1min_corrections` becomes a processed table + `08_overlay.tsv`; no folder, no copy. | `FROM bars` → Catalog Error (P3); 26-col target (P1) | A9, §2, §5 |
| **N5** | **Executable, Windows-aware naming validator.** v1 banned one token; the validator is a regex + calendar check + case-collision check run on the *target* manifest. Kills `2026-08-010`, leading `(-`, `_v2|_final|_new`, `ET`. | corpus defects: `2026-08-010_NQ_US.md`, `(-2026-08-03_NQ_template.md` (P9); Windows is case-insensitive | G2, G3 |
| **N6** | **Two-tree inventory completeness gate + a real DB pin.** 94 + 14 + 12 source files each get exactly one target or an `UNCLASSIFIED` row; `06_datasource.tsv` carries an actual `sha256` and object count, re-hashed at G9. | 94 / 14 / 12 files (P9); `sha256 ff377058…`, 410,529,792 B, 18 objects (P5) | G0, G9, §4 |

---

## REVIEW

DONE: S1 consolidated v2 — v1's 9-section structure kept, 4 factual errors fixed (C1–C4), 3 gaps closed (C5–C7), 6 named additions (N1–N6), every number command-backed or MEASURE-FIRST.
WORK: Read v1 + P2/P3 + raccoon v2 + tinsel v2 + hy4 v3_FULL + seaglass v3_FULL. Re-ran 9 read-only probes; found 2 new load-bearing facts (stale processed store; 11-24's negative record delta).
FILES: `TradingTools v2/pre_approved_plans/final_reports/S1/S1_CONSOLIDATED_v2.md`
VERIFIED: `information_schema.columns bars_1min` → 26 · `count(*),min,max(bucket) bars_1min NQ` → 22,984 / 07-30 05:00 / 11-27 18:15 · `count(*)` trades 1,564,697, bars_15sec 91,634, `from bars` → Catalog Error · root stub 12,288 B / `tables=[]` · `ls TradingTools/data` → 5 DBs + schema md · `global_processed` 17 objects, `bars` 19,161 → 2026-09-15 23:59 · `csv.DictReader` ×15 → 504 fills / $22,374.36 (per-date fills 111/147/131/31/84) · `md5sum` ×4 → `dc7778c7…`×2, `d659ac7f…`×2 · `ls "Trading sessons"` → 13 entries; `find -type f` 94/14/12; `ls -d scripts/*_open` 6 · `sha256(replaydata.duckdb)` → ff377058…, 410,529,792 B.
UNCERTAIN: R-RETIRED membership (5 dead IDs vs the 2 named) MEASURE-FIRST at G6; 08-07 md coverage unmeasured; "~4 h clock offset" is a reading, not a constant; findings 54-vs-45 unresolved.
NEXT: iteration 3 = accept/reject N1–N6 + A9/A10, then run G1 per-date reconciliation as the first executable step.
