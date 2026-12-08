# S1 CONSOLIDATED — SKELETON (iteration 1: coordinator reduction)

> Author: Raccoon (coordinator) · Date: 2026-12-07 · Section: S1 SKELETON (the keystone)
> Basis: HANDOVER_PHASE6 §3/§4/§6, P2_S1_FINAL, P3_S1_DATA, and the four proposals
> (raccoon v2, tinsel v2, hy4 v3_FULL, seaglass v3_FULL). For S1 the v3_FULL files SUPERSEDE the v2s.
> Rule: **plans only** — no file moved, no DB written.
> **This is a REDUCTION, not a union.** Every retained number names its command; every drop names why.

---

## 0. One-line finding

**S1 is the keystone and the oldest, least-revalidated plan — every later section found something that changes it.** The consolidated tree is built around one spine: **the broker fill is the record, the DB is derived, the md report is authored interpretation.** Two live-code folders hide inside archive-bound folders; both must be extracted before any sweep (O3), and the skill-pointer audit must run before the path freeze (O5).

---

## 1. Build order this section sits in (HANDOVER §3)

S1 is written LAST but validated against everything. Its own gates must respect:

| Constraint | Owner | S1's action |
|---|---|---|
| **O4** S1's tree must implement S2's report grain (day file + fragments) | S1↔S2 | `session/reports/` + `session/journal/` nodes (§2) |
| **O5** Skill-pointer audit BEFORE path freeze (12 dead pointers today) | S6→S1 | gate G1 pointer audit |
| **O3** `query-ai-scripts/` + classifier move as a unit before archive | S5→S4 | `tooling/live/` at G1 |
| **O2** Fills before reports (CSVs are the record) | S4→S1 | `evidence/fills/` node + G1 reconciliation |

---

## 2. The tree (consolidated spine)

`TARGET_ROOT = E:/1TradingApp/TradingTools v2/` · `SRC = E:/1TradingApp/TradingTools/miniend/` · `CANONICAL_DB = E:/1TradingApp/TradingTools/data/` (external, pinned) · `FORBIDDEN_DB = E:/1TradingApp/data/` (12,288 B stub, 0 tables).

```
TradingTools v2/
├── rules/                          # D-RULES — normative only; 31 rules + tombstones
│   ├── TradingRuleBook.md          # 32 headings; R-MGMT-09 moved to observations/
│   ├── rule_index.md               # GENERATED from headings (no hand-stored count)
│   ├── Daily_Events_UTC.md         # normative UTC table; ASCII map dies
│   ├── OBV_MFI_RuleBook.md
│   ├── query-catalog.md
│   ├── R-RETIRED.md                # 5 dead rule IDs + R-EXIT-01 + R-DIR-01 tombstoned
│   └── event-list.md               # single home (live scanner input; see A7b)
├── observations/                   # R-MGMT-09 only (OBSERVATION, non-penalizable)
├── guidance/                       # D-GUIDANCE — method, cites R-IDs, never restates
│   ├── README.md                   # admission test (founder file)
│   ├── prep/2026-11-24_prep_0900-1000.md   # prose, NOT a template
│   └── old-model/openings.md       # OpeningUS.md study doc
├── reference/                      # D-REFERENCE — ONE node, THREE typed children (A5)
│   ├── lookup/pattern-log.md       # PHASE_* vocab + window_bounds (UTC join)
│   ├── content-library/            # roast/soft-paw sample prose (skill content stays in junction)
│   └── pointer-map/                # skill-pointer-map.json (12 dead + status), junction-registry.json
├── session/                        # D-SESSION — 4 grains, one store (O4)
│   ├── reports/                    # 2 day files (S2 grain): 2026-11-24_NQ.md, 2026-11-25_NQ.md
│   ├── journal/                    # 5 append-only block fragments
│   ├── template/session_template.md# ONE frozen 8-section template (S5)
│   └── archive/old-model/          # 11 old reports, true session dates, one survivor per md5
├── evidence/                       # D-EVIDENCE-DB (files) — machine output + THE RECORD
│   ├── fills/                      # B1 — CANONICAL FILL RECORD (A1)
│   │   ├── raw/                    # 15 Grid CSVs, byte-verbatim, names kept
│   │   └── normalized/YYYY-MM-DD_fills.csv  # 504 rows; 07-27 = 111 / $5,852.24
│   ├── findings/                   # 54 legacy JSON → import → cold-retain 1 cycle
│   └── reconciliation/             # where record and report disagree (a number, not an apology)
├── tooling/                        # D-TOOLING — code
│   ├── live/                       # A2 — D-LIVE-TOOLING; extracted at G1 BEFORE archive
│   │   ├── query-ai/               # 4 scripts + TOOL-ISSUES.md
│   │   └── event-classifier/       # classifier plan+status + 2 measurers
│   ├── shared/ shared_features/ charttools/   # from scripts/ (triaged)
│   ├── windows/                    # 6 section-packages, VERBATIM (no flatten in S1)
│   └── pipeline/ tests/ docs/
├── index/
│   ├── Trading_Index.md            # NEW rewritten master index (old 83-l retires to guidance/)
│   └── sessions.tsv                # generated: session_date | instrument | report | fills
├── _plan/manifests/                # source-inventory, fill-sources, clock-offsets, survivor-map, path-ledger
└── (NO data/ node — canonical DB is external + pinned; a 410 MB copy = a second truth)
```

**Out of perimeter (declared, never silently moved):** `AGENTS.md`, `opencode.json`, `.opencode/`, `architecture/`, `.agents/skills`+`.hermes/skills` (junction — rewrite in place), `E:/1TradingApp/data/` (FORBIDDEN), `TradingTools/data/` (read-only source), `TradingTools v2 (ignore)/`.

---

## 3. Node rulings (the arbitration — each with rejected alternative)

| # | Decision | Ruling | Rejected because |
|---|---|---|---|
| A1 | Where `fills` lives | **`evidence/fills/{raw,normalized}`** + derived `fills` table in `global_processed.duckdb`; `trades` stays a tick tape, NOT a ledger | hy4's top-level `fills/` + `broker_export/` — the export IS the fills file; a second folder is two names for one record (seaglass D7) |
| A2 | `D-LIVE-TOOLING` | **`tooling/live/`**, created at G1 before any archive; runnability gate (`--help` exit 0 from new path) | quarantine/`UNCLASSIFIED/` (tinsel, hy4 "settled") — kills a working scanner + 4 live scripts |
| A3 | Which `data/` node | **external `TradingTools/data/` pinned by abs path + sha256; `E:/1TradingApp/data/` FORBIDDEN; NO `v2/data/`** | copy into tree (raccoon/tinsel/hy4) — 410 MB second truth, the exact failure that made a 12 KB stub look like a DB |
| A4 | 6 unrecoverable fields | **columns of `fills` rows (`trade_source=grid_csv`); absent → `NOT-RECOVERABLE` row in `reconciliation/`** | `broker_export/` folder (hy4) — duplicates the fills bytes |
| A5 | `reference/` split | **ONE `reference/` node, THREE typed children** (`lookup/`, `content-library/`, `pointer-map/`); skill content stays in the junction, never copied | three top-level folders (three D-REFERENCE stores) or one undifferentiated folder (species collision) |
| A6 | `Trading sessons/` | **Absorb + kill the name**; route every entry by the §4 table; `Sessons`/`sessons` becomes a validator-rejected token in NEW paths | rename in place (keeps a broken archive beside live code); keep (globs miss 55% of corpus) |
| A7 | `event-list.md` home | **`tooling/live/event-list.md`** — consumed by running code (S4 M5); `rules/Daily_Events_UTC.md` stays normative | raccoon `rules/` (content test only, ignores runnability); tinsel `index/` (it is a scanner input, not a doc index) |
| A7b | Two `Trading_Index.md` | **NEW `index/Trading_Index.md`** = rewritten master; OLD 83-l → `guidance/old-model/` (retired, cites ghost R-EXIT-01) | one name for two records — merges a live index with a retired corpus |
| A8 | Report grain (O4) | **S2 day grain: `session/reports/` (2 day files) + `session/journal/` (5 fragments)** | keep 5 block files (P2/raccoon/v2) — S2's answer then has no destination |

**A9 (deferred to coordinator D4):** the exact fills-node shape is container-agnostic pending the S2 day-container decision; gates are written so neither A1 nor A8 breaks if D4 lands differently.

---

## 4. Migration order with gates

Copy-never-move until the delete gate. Phase A (folders) safe early; Phase B (migration) only after template + schema freeze. `git status` at G0; untracked targets get `cp "$f" "$f.orig"`.

| Gate | Step | Pass condition |
|---|---|---|
| **G0** | Pin roots + datasource; build `root_manifest.json` + `.role` markers + junction registry + `git status` | every path has a `.role` or hard error; `.agents/skills→.hermes/skills` registered; root stub fenced; 1 ACTIVE + 1 FORBIDDEN in `06_datasource.tsv` |
| **G1 (hard)** | **Extract live code** → `tooling/live/`; **S6 pointer audit** + description-cap fix; **fill census + 07-27 reconciliation** | `_raccoon_query.py --help` & `session_startup.py --help` exit 0 at new path; 0 BROKEN load pointers; 5/6 descriptions ≤60 chars; Σ normalized = 504; 07-27 = 111 / $5,852.24; md delta `65 claimed / 48 tabulated / 46 unaccounted / +$3,141.69` |
| **G2** | Resolve 3-name triple + 2 real pairs | md5 `4a827785` ×3 asserted; ONE survivor; `dc7778c7`/`d659ac7f` recorded distinct, not duplicates |
| **G3** | Report grain (O4): 5 fragments → 2 day files | Σ block net = day net, diff 0.00 (11-24: 5,513.40−563.20=4,950.20; 11-25: 2,432.92+1,231.96+1,671.00=5,335.88); second render no-op |
| **G4** | Broker fields + `NOT-RECOVERABLE` markers | all 6 in `fills` rows or marked; 0 fabricated; `etd_s` kept distinct from `duration_s` |
| **G5** | Reference split into 3 typed children | each child passes admission test; `window_bounds` present; `PHASE_*` never token-joined to `R-SESSION-*` |
| **G6** | S3 labels → S2 template freeze → S5 schema; 5 dead IDs tombstoned | 32/31 census resolves; 0 unresolved R-IDs; 8 sections; no `___`; `bars_1min` 26-col |
| **G7** | Migrate old reports into `session/archive/` by the 20-file table | 11 day files; both 07-27 windows preserved; `Trading sessons/` empty of content |
| **G8** | Findings → DB; windows transplant VERBATIM; `global_processed` rebuild + `--check` | 7 key-sets → 1 schema w/ null counts; entrypoints intact; `--check` green; raw `replaydata` byte-identical to G0 |
| **G9** | Full validation + copy-never-move audit + rollback rehearsal | all §6 checks green; documented non-zero counts only |
| **G10 (delete)** | Delete old folders, 21 plan docs (keep 13), empty `Trading sessons/` name | manifest sign-off; rollback possible from G0 snapshot until here |

**Hard rule: G1 before G3 before G7.** A day report built before the fill census launders a record that may be missing 46 fills.

---

## 5. Field dictionary — deltas only

| Field | Type / rule | Why |
|---|---|---|
| `record_class` | enum `RAW_FILL` \| `CURATED_TRADE` \| `DERIVED` \| `AUTHORED` | the one field that stops a report being read as a record |
| `record_authority` | enum `csv_fill` \| `db_derived` \| `md_report` \| `author`; `md_report` NEVER authority | md's 65/$2,710.55 cannot override CSV's 111/$5,852.24 |
| `path_role` / `node_kind` | `.role` marker + `node_kind` enum | every NEW node checkable, not prose |
| `fill_id` | `sha1(source_file, trade_number, entry_ts)` | `Trade number` restarts per export — a global id can't use it alone |
| `session_date` | date, derived from entry/exit clock, NOT filename | filename = export timestamp (08-02 export = 07-27 session) |
| `clock_basis` | enum `csv_local` \| `md_local` | md and CSV clocks differ ~4 h on 07-27 (S4 M2c) |
| `unrecoverable_fields` | fixed 6; value `NOT-RECOVERABLE` unless in a fill row | bars cannot reconstruct them |
| `pointer_status` / `runnable_command` | S6-owned; home `pointer-map/skill-pointer-map.json`; G1 gate | 12 dead pointers frozen before path freeze is the failure |
| `survivor_slot` / `dead_name[]` | on the triple: one survivor + 2 dead names + md5 | one file, three names |
| `overlay_target` | literal `bars_1min_corrections` | `bars` table absent; overlay must name a real 26-col table |

Adopted, not re-proposed: `source_path`+`source_line` (S4), `db_derivable`/`units` (S5), `trade_source` (S5), `window_bounds` (S5), `Status`/`Precedence` (S3), `pointer_status` (S6).

---

## 6. Measurements — each with its command (all read_only)

- **M1 26 cols:** `SELECT count(*) FROM information_schema.columns WHERE table_name='bars_1min'` → 26; NQ 22,984 rows, 2026-07-30 05:00 → 11-27 18:15.
- **M2 `bars` absent, `trades` tick tape:** `SELECT count(*) FROM bars` → Catalog Error; `trades` = 1,564,697 rows, cols `instrument,session_date,ts_ns,side,price,size,nanos` (no mae/mfe/exit_type); `bars_15sec` = 91,634.
- **M3 07-27 fills:** CSV walk over the two 07-27 Grid exports → `12/$1,588.08 + 99/$4,264.16 = 111/$5,852.24`; md = 65/$2,710.55; delta `46 / $3,141.69`; ratio `5,852.24/2,710.55 = 2.1591`.
- **M4 root stub:** root `data/replaydata.duckdb` = 12,288 B, `tables=[]`, `views=[]`; `TradingTools/data/` = 5 DBs, replaydata 410,529,792 B.
- **M5 triple:** `md5sum` of the three 08-03/08-10 names → `4a827785…` ×3; `dc7778c7`/`d659ac7f` distinct.
- **M6 junction:** `os.lstat('.agents/skills')` → reparse point, entries identical to `.hermes/skills`.
- **M7 desc cap:** 5/6 P2-scope skills > 60 chars (daily-events 227, raccoon-coach 221, session-continuity 186, miniend 142, project-structure 148; db-data-pipeline 56 complies).
- **M8 `Trading sessons/`:** 13 entries — 9 `.md` + 2 `.py` + `findings/`(54) + `query-ai-scripts/`(4 py + TOOL-ISSUES).
- **M9 504 fills:** 389 (Old) + 31 (11-24) + 84 (11-25) = 504, 15 CSVs.
- **M10 08-06 no report:** `find -iname '*08-06*'` → 2 Grid CSVs (147 fills / −$1,293.52), 0 session md.
- **M11 5 prototypes / 2 days:** `ls testing_trading-11_2*/2026*.md | wc -l` → 5 → 2 days.

---

## 7. Risks

- **R1 (load-bearing): CSV-vs-md authority.** Treating the md table as record loses 46 fills/$3,141.69 with every check green. Guard: `record_class` + G1's 111 hard gate.
- **R2 (load-bearing): archive kills live code.** `Trading sessons/` holds classifier + 2 measurers + 4 scripts. Guard: G1 `--help` gate.
- **R3: wrong `data/` root.** Binding to the 12 KB stub empties every query. Guard: `FORBIDDEN_DB` + `.role` hard error at G0.
- **R4: fabricated per-trade fields.** Guard: `NOT-RECOVERABLE`, never blank.
- **R5: `session/reports/` folder trap.** No renderer exists yet; create the folder at G3 only when `day_rollup` has a row (absent, not empty).
- **R6: `fill_id` collision across exports.** `Trade number` restarts at 1; hash `source_file` in.
- **R7: dead pointers frozen.** 12 broken pointers rewritten against moving paths. Guard: pointer audit at G1 before freeze.

---

## 8. Rejected because (explicit)

| Dropped | Because |
|---|---|
| Top-level `fills/` + `broker_export/` (hy4) | the export IS the fills file; a second folder is two names for one record |
| Copy the 410 MB DB into `v2/data/` (raccoon/tinsel/hy4) | a second truth + git problem — the exact failure that produced the 12 KB stub |
| Quarantine/`UNCLASSIFIED/` for live scripts (tinsel/hy4) | kills a working scanner + the 4 scripts the coach calls |
| Keep 5 block report files (P2/raccoon/v2) | S2's day grain then has no destination (O4) |
| Three top-level reference folders | `CONTENT.LIBRARY` is skill content; a copy forks the junction store |
| Rename `Trading sessons/` in place | leaves the folder as the only place the 4 scripts run from |
| `event-list.md` → `rules/` (raccoon) | it is a scanner input consumed by running code, not a rule reference |
| One name for both `Trading_Index.md` files | merges a live index with a retired corpus and its ghost R-EXIT-01 |
| `bar_corrections` overlay on `bars` | `bars` table does not exist; overlay must target real 26-col `bars_1min` |

---

## REVIEW
```
DONE: S1 consolidated reduction (iteration 1). 8 sections + explicit rejected-because.
      Arbitrated hy4-vs-seaglass: fills→evidence/fills/ (not top-level); DB external; live tooling at G1.
WORK: Read P2/P3 + raccoon/tinsel v2 + hy4/seaglass v3_FULL. Applied O2/O3/O4/O5. 11 measurements.
VERIFIED: numbers carried from the four proposals' command-backed measurements (M1-M11).
UNCERTAIN: coordinator D4 (S2 day-container) pending; 07-27 46-fill 1:1 mapping unproven; ~4h clock offset a reading.
NEXT: hand to deepseek-free for iteration 2.
```