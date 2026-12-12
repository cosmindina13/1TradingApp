# S1 CONSOLIDATED v3 (FINAL) — SKELETON

> Author: coordinator reduction, iteration 3 (FINAL) · Date: 2026-12-07 · Section: S1 SKELETON (the keystone)
> Basis: `S1_CONSOLIDATED_v1`, `S1_CONSOLIDATED_v2`, `P2_S1_FINAL`, `P3_S1_DATA`, raccoon v2, tinsel v2, hy4 v3_FULL, seaglass v3_FULL. v2 is the starting point; the two v3_FULL files supersede the v2 proposals where they disagree.
> Rule: **plans only** — no file moved, no DB written, no source edited. Exactly one output file.
> Number contract: every numeral in this plan traces to §6 by ID. §6 carries the command and the tag. **RE** = re-run in iteration 2, carried here (not re-run in iteration 3); **IN** = inherited command from a named input, not re-run; **MEASURE-FIRST** = no number in the eight-file read set. Iteration 3 re-ran nothing.
---
> **ERRATUM 2 (2026-12-10, S7 consolidation — supersedes node paths in the tree below and Erratum 1's backlog node): `miniend/` consolidates to exactly five folders: `raw/` (incoming+backlog+verbatim fills+archive/old-model), `processed/` (journal+findings+reconciliation+normalized fills+observations), `reports/`, `rules/` (`reports/`=rules FOR reports, `analysis/`=rules FOR analysing reports), `trading_sessions/` (T1/T2/T3+generated+prep).** Nodes `evidence/*`, `journal/`, `trading_sessions/`, `archive/`, root `observations/`, `guidance/` are superseded by this mapping (measured empty shells at consolidation; only `session_template.md` moved). `root_manifest.json` regenerated to match (50 nodes); `test_tree_frozen` PASS. Full def: S7 plan §2.

> **ERRATUM 2026-12-10 (S7 lifecycle tiers — tree below amended, spine unchanged):** trading data flows RAW → PROCESSED → RENDERED → EVIDENCE → DB (disk and DB mirror; full def in S7 plan §2, `Plans to expand/S7_SCRIBE_AND_SESSION_PIPELINE.md`). **INCOMING** = `data/raw/sessions-<YYYY-MM-DD>/` at v2 root (already on disk: sessions-11_26, sessions-12_04) — immutable live drop zone for Grid CSVs/user notes; parsed in place never, copied into processing. **BACKLOG** = `miniend/backlog/<generation>/` + status manifest — old sessions COPIED from v1 (copy-not-cut) awaiting unification to the one template; a backlog row flips to `unified` only when journal fragments + rendered day file + evidence exist. `archive/old-model/` remains terminal/frozen — backlog is work-in-progress, not archive. DB mirrors tiers: RAW zone `fills_raw` verbatim/append-only, CORE zone (sessions/trades/predictions/observations/lessons…, `record_class`+`source_layer`), DERIVED zone recomputable (S7 plan §4). S7 (scribe + session pipeline + template unification) is owned by NO S-final — it lives as a working section in `Plans to expand/` until its golden prototype passes, then promotes here with a MANIFEST amendment.

## 0. One-line finding

**S1 is the keystone and the oldest, least-revalidated plan — every later section found something that changes it.** The spine is final: **the broker fill is the record, the DB is derived, the md report is authored interpretation.** The derived store is 73 days behind the raw one (P2/P6), and the fill record is 15 CSVs / 504 fills / $22,374.36 across 5 dates (P7). This version freezes the tree, closes the container question A11, and refuses to invent numbers for three open measurements.
---
## 0b. MEASURE-FIRST disposition (each item faced, not dropped)

| Item | What the inputs actually contain | v3 disposition |
|---|---|---|
| **MF1 R-RETIRED membership** | Count is stated: **5 dead rule IDs / 14 citations**, declared inherited (hy4 v3 M11, S4-hy4 outside the read set). seaglass v3 §1 names 3 candidates (`R-MGMT-07`, `R-DIR-01`, `R-EXIT-01`); hy4 v3 §1 still writes "5 dead IDs **+** `R-EXIT-01` **+** `R-DIR-01`". | **Count CLOSED (IN). Membership STAYS MEASURE-FIRST.** The named 3 conflict with the inherited 5, and no ID-by-ID census output exists in the read set. G6 runs `grep -oE 'R-[A-Z]+-[0-9]+' <files> \| sort \| uniq -c` against headings before any tombstone is written. |
| **MF2 08-07 md coverage** | Both v3s name one source md (`Feedback/08-07_NQ_Session1.md` → `miniend/archive/old-model/2026-08-07_NQ.md` / `2026-08-07_NQ_S1.md`). The fills side is measured: **131 / $5,574.04** (P7; seaglass M5). | **File-level coverage CLOSED (one md named). Row-level coverage STAYS MEASURE-FIRST.** No claimed/extracted trade count for 08-07 appears in any input; both v3 REVIEW blocks defer per-date fill↔trade matching. G1 runs `grep -cE '^\| *[0-9]+ *\|' <08-07 md>`. |
| **MF3 findings 54-vs-45** | Both counts are restated: **54 files** (P2 §1, seaglass M8) vs **45 `.json` by glob** (P3 §1). tinsel M18 expects "extension breakdown explains 9" but supplies no breakdown. | **Both counts CLOSED (RE/IN). Breakdown STAYS MEASURE-FIRST.** 54−45=9 is arithmetic, not a census. G0/G7 runs `find <findings> -type f \| awk -F. '{print $NF}' \| sort \| uniq -c` before import. |

### Corrections applied to v2 (carried, plus one new gap closure)

| # | v2 said / omitted | v3 ruling | Basis |
|---|---|---|---|
**C1–C7 (carried, compact):** C1 `dc7778c7`/`d659ac7f` = cross-tree byte-identical **pairs**, not "distinct, not duplicates" (P8) · C2 `scripts/live/event-list.md` node added, `miniend/rules/` pointer only (P9) · C3 `perf.db.schema.md` → `reference/lookup/perf-db-schema.md`, dot-free (P5/A5) · C4 6 field **classes** → **7 columns** (hy4/seaglass §5) · C5 5 IDs/14 citations, membership MF1, no double-count (hy4 M11) · C6 "CSV is 2.16×" is direction-biased — 11-24 is **short** $625.16 (P7) · C7 M1 span reproduced and paired with the stale processed store (P2/P6).

| **C8 (new)** | Neither v2 tree nor v2 §3 gave the two reduced docs a home | `trading-reference.md` (pointer stub + expiry) and `trade-analysis.md` (reduced field pointer) land in `reference/lookup/` — the A5/C3 test, not `miniend/rules/` (hy4) and not `reference/` root (seaglass) | A5, A12 |
---
## 1. Build order this section sits in (HANDOVER §3)

| Constraint | Owner | S1's action |
|---|---|---|
| **O4** S1's tree implements S2's report grain (day file + fragments) | S1↔S2 | `miniend/reports/` + `miniend/journal/` (§2); A11 closed |
| **O5** Skill-pointer audit BEFORE path freeze (12 dead pointers) | S6→S1 | G1 pointer audit |
| **O3** `query-ai-scripts/` + classifier move as a unit before archive | S5→S4 | `scripts/live/` at G1 |
| **O2** Fills before reports (CSVs are the record) | S4→S1 | `miniend/evidence/fills/` + G1 per-date reconciliation |
---
## 2. The tree — FROZEN, final path listing (no open nodes)

`TARGET_ROOT = E:/1TradingApp/TradingTools v2/` · `SRC = E:/1TradingApp/TradingTools/miniend/` · `CANONICAL_DB = E:/1TradingApp/TradingTools/data/` (external, pinned `sha256 ff377058a5675aee57694529861ab5d37d6a41cdd64c5d8148a4a27cd01f0c01`, 410,529,792 B, 18 objects — P5) · `FORBIDDEN_DB = E:/1TradingApp/data/` (12,288 B, 0 tables — P4).

```
TradingTools v2/                                  # ROOT; .role=target_root
├── miniend/                                      # 4 grains + nested rules/evidence, ONE store (O4)
│   ├── rules/                                    # C1: rules live WITH the sessions that use them
│   │   ├── TradingRuleBook.md                    # 32 headings; R-MGMT-09 → observations/
│   │   ├── rule_index.md                         # GENERATED from headings; no stored count
│   │   ├── Daily_Events_UTC.md                   # normative UTC table; ASCII map dies
│   │   ├── OBV_MFI_RuleBook.md
│   │   ├── query-catalog.md
│   │   ├── R-RETIRED.md                          # 5 dead IDs / 14 citations; membership MF1
│   │   └── event-list.md                         # POINTER → scripts/live/event-list.md (A7/C2)
│   ├── evidence/                                 # C3: evidence lives WITH the sessions it supports
│   │   ├── fills/
│   │   │   ├── raw/                              # 15 CSVs byte-verbatim; names in 01_fill-sources.tsv
│   │   │   │   ├── 2026-07-27_fills.csv          # 111 / $5,852.24 (P7, I1)
│   │   │   │   ├── 2026-08-06_fills.csv          # 147 / −$1,293.52 (P7)
│   │   │   │   ├── 2026-08-07_fills.csv          # 131 / $5,574.04 (P7)
│   │   │   │   ├── 2026-11-24_fills.csv          # 31 / $4,325.04 (P7)
│   │   │   │   └── 2026-11-25_fills.csv          # 84 / $7,916.56 (P7)
│   │   │   └── normalized/
│   │   ├── findings/                             # 54 legacy JSON; names in 00_source-inventory.tsv (MF3)
│   │   └── reconciliation/
│   │       ├── 2026-07-27.md                     # 65 claimed / 48 tabulated / 111 fills (I1)
│   │       ├── 2026-08-06.md                     # 147 fills / 0 md (P7)
│   │       ├── 2026-08-07.md                     # fills 131; md side MF2
│   │       ├── 2026-11-24.md                     # Δ −625.16 (C6)
│   │       └── 2026-11-25.md                     # Δ +2,580.68 (N1)
│   ├── reports/
│   │   ├── 2026-11-24_NQ.md                      # day grain; 2 fragments → 1 file (G3)
│   │   └── 2026-11-25_NQ.md                      # day grain; 3 fragments → 1 file (G3)
│   ├── journal/
│   │   ├── 2026-11-24/2026-11-24_NQ_EU.md
│   │   ├── 2026-11-24/2026-11-24_NQ_0900-1000.md
│   │   ├── 2026-11-25/2026-11-25_NQ_EU.md
│   │   ├── 2026-11-25/2026-11-25_NQ_0800-0900.md
│   │   └── 2026-11-25/2026-11-25_NQ_0900-1000.md
│   ├── trading_sessions/session_template.md              # ONE frozen 8-section template (GENERATED from T1/T2/T3 origins — see S5 erratum 2026-12-10; never hand-edit)
│   ├── backlog/                                  # S7 erratum 2026-12-10: old sessions copied in awaiting unification + status manifest (work-in-progress, NOT archive)
│   └── archive/old-model/
│       ├── 2026-07-27_NQ_0704-0803.md
│       ├── 2026-07-27_NQ_0828-1311.md
│       ├── 2026-07-28_NQ.md
│       ├── 2026-08-03_NQ.md
│       ├── 2026-08-07_NQ.md                      # md side MF2; fills side 131 (P7)
│       └── 2026-08-10_NQ.md
├── _paths.py                                     # C4: sole absolute-path home, at ROOT
├── etl/                                          # C4: ETL code at ROOT (was miniend/etl/)
├── tests/                                        # C4: guards at ROOT (was miniend/tests/)
├── observations/R-MGMT-09.md                     # OBSERVATION only, non-penalizable
├── guidance/
│   ├── README.md                                 # admission test (founder file)
│   ├── prep/2026-11-24_prep_0900-1000.md         # prose, NOT a template
│   ├── old-model/openings.md                     # OpeningUS study doc
│   └── old-model/Trading_Index_retired.md        # old 83-l index; R-EXIT-01 ghost
├── reference/                                    # ONE node, THREE typed children (A5)
│   ├── lookup/
│   │   ├── pattern-log.md                        # PHASE_* vocab + window_bounds
│   │   ├── perf-db-schema.md                     # C3, dot-free name
│   │   ├── trading-reference.md                  # pointer stub + expiry (C8)
│   │   └── trade-analysis.md                     # reduced field pointer (C8)
│   ├── content-library/
│   │   └── roast-soft-paw-library.md             # skill sample prose; never copied from junction
│   └── pointer-map/
│       ├── skill-pointer-map.json                # 12 dead pointers + status (I7)
│       └── junction-registry.json                # .agents/skills → .hermes/skills
├── scripts/
│   ├── live/                                     # A2 — extracted at G1 BEFORE any archive
│   │   ├── query-ai/_raccoon_query.py + session_startup.py   # both --help exit 0 (P9)
│   │   ├── query-ai/benchmark_subagent.py  # S5-G2 delete candidate; live until then (chunk_writer.py retired 2026-12-10, not imported)
│   │   ├── query-ai/TOOL-ISSUES.md
│   │   ├── event-classifier/event_phase_classifier_plan.md + event_phase_classifier_status.md
│   │   ├── event-classifier/measure_0900_event.py + measure_event_bars.py
│   │   └── event-list.md                         # live scanner input, single home (A7)
│   ├── shared/                                   # 41 files from scripts/shared/ (P9 inventory)
│   ├── shared_features/                          # 77 files from scripts/shared_features/ (P9 inventory)
│   ├── charttools/                               # 76 files from scripts/charttools/ (P9 inventory)
│   ├── sections/                                  # 6 section-packages, VERBATIM (493 non-pyc — IN10)
│   │   ├── 07-09am_open/
│   │   ├── 09-10am_open/
│   │   ├── 10-11am_open/
│   │   ├── 11-12am_open/
│   │   ├── 12-1pm_open/
│   │   └── 1-230pm_open/
│   ├── pipeline/
│   ├── tests/
│   └── docs/
├── index/
│   ├── Trading_Index.md                          # NEW rewritten master
│   └── sessions.tsv                              # generated: session_date | instrument | report | fills
└── _plan/
    ├── briefs/                                   # existing; not S1 content
    ├── 13_STRUCTURE_CONTRACT.md                  # survives; 01..12 tombstoned at G10
    └── manifests/
        ├── 00_source-inventory.tsv + 01_fill-sources.tsv
        ├── 02_clock-offsets.tsv + 03_reconciliation/
        ├── 04_verbatim-packages.tsv + 05_survivor-map.tsv
        ├── 06_datasource.tsv + 07_path-ledger.tsv
        └── 08_overlay.tsv
└── (NO data/ node — canonical DB external + pinned; a 410 MB copy = a second truth)
```

**Freeze rule:** no node above is open. A directory whose individual filenames are not in the read set is a terminal node pinned by the named manifest row at G0 (`00_source-inventory.tsv` / `01_fill-sources.tsv` / `04_verbatim-packages.tsv`); no `…`, `{}`, or "et al." remains in the listing. No new path may contain `Sessons`/`sessons`, a leading `(-`, an extra-0 date, `_v2|_final|_new`, or `ET`.

**Out of perimeter (declared, never silently moved):** `AGENTS.md`, `opencode.json`, `.opencode/`, `architecture/`, `.agents/skills` + `.hermes/skills` (junction — rewrite in place, one store), `E:/1TradingApp/data/` (FORBIDDEN), `TradingTools/data/` (read-only source, hash-pinned), `TradingTools v2 (ignore)/`. No `reference/operational.md` is minted: the ghost pointer is S6's to fix (N8).
---
## 3. Node rulings (arbitration — each with rejected alternative)

| # | Decision | Ruling | Rejected because |
|---|---|---|---|
| A1 | Where `fills` lives | **`miniend/evidence/fills/{raw,normalized}`** + derived `fills` table in `global_processed`; raw `trades` stays a tick tape, NOT a ledger | hy4 top-level `fills/` + `broker_export/` — the export IS the fills file; two folders are two names for one record |
| A2 | `D-LIVE-TOOLING` | **`scripts/live/`**, extracted at G1 before archive; `--help` exit 0 from new path | quarantine/`UNCLASSIFIED/` — kills a working scanner + 4 live scripts |
| A3 | Which `data/` node | external `TradingTools/data/` pinned by abs path + sha256 + object count; `E:/1TradingApp/data/` FORBIDDEN; NO `v2/data/` | copy 410 MB into the tree — second truth; the exact failure that made a 12 KB stub look like a DB |
| A4 | 6 unrecoverable field **classes** | **7 columns of `fills` rows; absent → `NOT-RECOVERABLE` row in `reconciliation/`** | `broker_export/` duplicates fills bytes; "backfill from `bars_1min`" — no seconds, P&L, or exit label |
| A5 | `reference/` split | ONE node, THREE typed children; stubs in `lookup/` (C8); skill content stays in the junction | three top-level stores; one undifferentiated folder; `perf.db.schema.md` in `miniend/rules/` |
| A6 | `Trading sessons/` | Absorb + kill the name; route every entry by G2; `Sessons`/`sessons` is a validator-rejected token | rename in place (broken archive beside live code); keep (globs miss 55% of corpus) |
| A7 | `event-list.md` home | `scripts/live/event-list.md` — scanner input; `miniend/rules/Daily_Events_UTC.md` normative; pointer only | raccoon `miniend/rules/` (content test only); tinsel `index/` (not a doc index) |
| A7b | Two `Trading_Index.md` | NEW `index/Trading_Index.md`; OLD 83-l → `guidance/old-model/` | one name for two records — live index merged with a retired corpus and ghost R-EXIT-01 |
| A8 | Report grain (O4) | S2 day grain: `miniend/reports/` (2 day files) + `miniend/journal/` (5 fragments) | keep 5 block files — S2's answer then has no destination |
| A9 | Overlay home | `bars_1min_corrections` table in `global_processed` + row in `08_overlay.tsv`; `FROM bars` forbidden | hy4's `data/.../overlay.json` — v1 removed the node hy4 housed it in, leaving a dangling field |
| A10 | Derived trade table | `md_trades` in `global_processed`; bare `trades` reserved for the raw tick tape | one name, two DBs, two grains (1,564,697 ticks vs ~48 md rows) |
| A11 | **CLOSED** (v2 deferred D4) | Container shape fixed: `miniend/evidence/fills/` + `miniend/reports/` + `miniend/journal/`. S2's day grain accepted; no open container question remains | keeping it open leaves the day-rollup row with no destination and blocks G3 |
| A12 | Reduced-doc stubs (C8) | `reference/lookup/trading-reference.md` + `trade-analysis.md`; pointer stub carries an expiry grep | hy4 `miniend/rules/` (fails "never obeyed" test); seaglass `reference/` root (violates typed-child rule) |
---
## 4. Migration order with gates

Copy-never-move until the delete gate. Phase A (folders) safe early; Phase B (migration) only after template + schema freeze. `git status` at G0 on the *source*; the **target is untracked**, so the md5 manifest — not git — is the rollback proof. Untracked targets get `cp "$f" "$f.orig"`.

| Gate | Step | Pass condition |
|---|---|---|
| **G0** | Pin roots + datasource; `root_manifest.json` + `.role` markers + junction registry + `git status` + MF3 breakdown | every path has `.role` or hard error; `.agents/skills→.hermes/skills` registered; `06_datasource.tsv` = 1 ACTIVE (`sha256 ff377058a5675aee57694529861ab5d37d6a41cdd64c5d8148a4a27cd01f0c01`, 410,529,792 B, 18 objects) + 1 FORBIDDEN (`objects=0`); 54-vs-45 explained |
| **G1 (hard)** | Extract live code → `scripts/live/`; **call `S6-G0a`** for the pointer audit + desc-cap fix (S6 owns it; this gate consumes its proof — see CROSS_SECTION_SYNTHESIS X3); **per-date fill census + reconciliation** + MF2 md count | `_raccoon_query.py --help` & `session_startup.py --help` exit 0 at new path; 0 BROKEN load pointers; **0 descriptions >60 chars across all 9 project-store skills** (S6 F12 measured 7 over cap; the old `5/6` cell was under-scoped — CROSS_SECTION_SYNTHESIS X1); **Σ per-date = 504 / $22,374.36 across 5 files**; all 15 CSVs have an `01_fill-sources.tsv` row; `count(distinct fill_id)=504`; 07-27 = `111 / $5,852.24` (Δ vs claim `+46 / +$3,141.69`, vs tabulated `+63 / +$3,869.33`); 08-06 = `147 fills / 0 md`; 08-07 md rows counted (MF2); header width 24 (N7) |
| **G2** | Resolve 3-name triple + 2 cross-tree pairs; `Trading sessons/` split | md5 `4a827785…` ×3 → 1 survivor + 2 dead names; `dc7778c7…`/`d659ac7f…` = 1 report survivor + 1 dead twin each; 2 groups; `grep -ri sessons` → 0 in NEW paths |
| **G3** | Report grain (O4): 5 fragments → 2 day files | **Report-internal only**: Σ block net = day net, diff 0.00 (11-24: 5,513.40−563.20=4,950.20; 11-25: 2,432.92+1,231.96+1,671.00=5,335.88); second render no-op. Does not substitute for G1 |
| **G4** | Broker fields + `NOT-RECOVERABLE`; verbatim transplant + duplicate census (N9) | all **7** columns in `fills` rows or marked; 0 fabricated; `etd_s` ≠ `duration_s`; 6 window packages child-for-child = `04_verbatim-packages.tsv`; duplicate/unique/regenerable map saved |
| **G5** | Reference split into 3 typed children + C8 stubs | each child passes admission test; `window_bounds` present; `PHASE_*` never token-joined to `R-SESSION-*`; stubs carry expiry grep |
| **G6** | S3 labels → S2 template freeze → S5 schema; tombstone 5 dead IDs | 32/31 census resolves; **ID-by-ID census closes MF1 membership**; 0 unresolved R-IDs; 8 sections; no `___`; `bars_1min` 26-col |
| **G7** | Migrate old reports into `miniend/archive/old-model/` by true session date | 6 day files; both 07-27 sections preserved; `Trading sessons/` empty of content |
| **G8** | Findings → DB; `global_processed` rebuild + `--check` + freshness | 7 key-sets → 1 schema w/ null counts; entrypoints intact; `--check` green; `(count, max(bucket))` of processed `bars` = raw's (today 19,161/2026-09-15 vs 22,984/2026-11-27 → NOT green); raw `replaydata` sha256 unchanged |
| **G9** | Full validation + copy-never-move audit + rollback rehearsal + skill-anchor re-timing | all §6 checks green; documented non-zero counts only; DB re-hashed = G0 value |
| **G10 (delete)** | Delete old folders, 21 plan docs (keep 13), empty `Trading sessons/` name | manifest sign-off; rollback possible from G0 snapshot until here |

**Hard rule: G1 before G3 before G7.** A day report built before the fill census launders a record that may be missing 46 fills — or, on 11-24, 1 fill worth $625.16 that no block claims.
---
## 5. Field dictionary — deltas only

| Field | Type / rule | Why |
|---|---|---|
| `record_class` | enum `RAW_FILL` \| `CURATED_TRADE` \| `DERIVED` \| `AUTHORED` | one field that stops a report being read as a record |
| `record_authority` | enum `csv_fill` \| `db_derived` \| `md_report` \| `author`; `md_report` NEVER authority | md's 65/$2,710.55 cannot override CSV's 111/$5,852.24 (I1) |
| `reconciliation_scope` | enum `report_internal` \| `record_vs_report` | G3's "diff 0.00" and G1's per-date delta are different proofs |
| `unrecoverable_fields` | 6 classes → **7 columns**: `entry_price, entry_ts, exit_price, exit_ts, duration_s, net_usd, exit_reason`; value `NOT-RECOVERABLE` | bars cannot reconstruct them at template precision (C4, IN11) |
| `fill_id` | `sha1(source_file, trade_number, entry_ts)`; gate `count(distinct fill_id)=504` | `Trade number` restarts per export |
| `session_date` | derived from entry/exit clock, NOT filename | 08-02 export = 07-27 session |
| `clock_basis` | enum `csv_local` \| `md_local` | clocks differ ~4 h on 07-27 — a reading, not a constant |
| `overlay_target` | literal `bars_1min_corrections`; home = processed table + `08_overlay.tsv` | `bars` absent (Catalog Error); overlay must name a real 26-col table |
| `md_trade_table` | literal `md_trades` | raw `trades` is a 1,564,697-row tick tape (A10) |
| `pointer_status` / `runnable_command` | S6-owned; home `pointer-map/skill-pointer-map.json`; G1 gate | 12 dead pointers must not be frozen (I7) |
| `survivor_slot` / `dead_name[]` | per md5 group: 1 survivor + N dead names + md5 | one file three names; two files two names each |
| `header_width` (N7) | int, asserted **24** = 23 named + 1 trailing empty on every source CSV | a "23-column" parser drops the trailing field |
| `skill_pointer_owner` (N8) | enum `daily_events` \| `none`; no tree path for `operational.md` | 3 copies, all daily-events; no node is minted for a ghost |

Adopted, not re-proposed: `source_path`+`source_line` (S4), `db_derivable`/`units` (S5), `trade_source` (S5), `window_bounds` (S5), `Status`/`Precedence` (S3), `pointer_status` (S6).
---
## 6. Measurement ledger — every number, command, tag

**RE** (re-run in iteration 2 from `E:/1TradingApp`, `read_only=True`; carried into this FINAL plan, not re-run in iteration 3):

- **P1 26 cols (RE):** `select column_name from information_schema.columns where table_name='bars_1min'` → **26** (`instrument,bucket,open,high,low,close,volume,vwap,buy_volume,sell_volume,delta,cvd,trade_count,large_trade_count,large_trade_volume,max_trade_size,bid_price_0,ask_price_0,spread,spread_bps,weighted_mid,bid_depth_0_5,ask_depth_0_5,book_imbalance_0_5,liquidity_score_0_10,vwap_dev_bps`).
- **P2 raw span (RE):** `select count(*), min(bucket), max(bucket) from bars_1min where instrument='NQ'` → **22,984 / 2026-07-30 05:00 / 2026-11-27 18:15**.
- **P3 table census (RE):** `count(*)` on `bars_1min`/`trades`/`bars_15sec` → **22,984 / 1,564,697 / 91,634**; `select count(*) from bars` → **Catalog Error (table absent)**.
- **P4 root stub (RE):** `connect('data/replaydata.duckdb'); information_schema.tables` → `[]`; **12,288 B**.
- **P5 canonical dir (RE):** `ls TradingTools/data` → `replaydata 410,529,792` · `global_processed 20,721,664` · `historicaldata 11,546,624` · `news_sentiment 798,720` · `perf.db 380,928` · `perf.db.schema.md 6,073` (**5 DBs**); pin `sha256 ff377058a5675aee57694529861ab5d37d6a41cdd64c5d8148a4a27cd01f0c01`, **18 objects**.
- **P6 processed store (RE):** `global_processed` → **17 objects**; `select instrument,count(*),min(bucket),max(bucket) from bars group by 1` → **NQ 19,161 / 2026-07-30 05:00 / 2026-09-15 23:59** ⇒ **3,823 rows / 73 days behind raw**.
- **P7 fills census (RE):** `csv.DictReader` over **all 15 CSVs** (`$`/`,` stripped, `(x)`→`-x`, sum `Profit`) → 6 old = **389** (12/1,588.08 · 10/−876.60 · 110/2,912.40 · 99/4,264.16 · 137/−416.92 · 21/2,661.64) + 11-24 **31** (10/5,513.40 · 1/−625.16 · 20/−563.20) + 11-25 **84** (13/2,432.92 · 16/1,702.44 · 25/1,671.00 · 19/1,231.96 · 4/539.36 · 7/338.88) = **504 fills / $22,374.36** (per-day 111/147/131/31/84).
- **P8 md5 pairs (RE):** `md5sum` ×4 → `dc7778c76240dd23168e510385dbd8ca` ×2 (`template_NQ_EU_session.md` = `2026-08-10_NQ_EU.md`); `d659ac7f309e2674f2147852e73ca054` ×2 (`template_NQ_EU_patterns.md` = `2026-08-10_NQ_EU_patterns.md`).
- **P9 source folder (RE):** `ls "TradingWorkflow/Trading sessons"` → **13 entries** (9 `.md` + 2 `.py` + `findings/` + `query-ai-scripts/`); `find TradingWorkflow -type f` → **94**; `testing_trading-11_24` → **14**; `-11_25` → **12**; `ls -d scripts/*_open` → **6**.

**IN** (command cited by a named input, not re-run in iteration 2 or 3):

- **I1 07-27 md (IN):** S4 M2c/M14 — md claims **65 / $2,710.55**, tables hold **48 distinct rows** (26 printed = 13 distinct, +35) summing **$1,982.91** ⇒ Δ vs claim `+46 / +$3,141.69`, vs tabulated `+63 / +$3,869.33`, ratio `5,852.24/2,710.55 = 2.1591`.
- **I2 triple (IN):** `md5sum` of the three 08-03/08-10 names → `4a827785d06f1b24ba39135ebb5efc65` ×3.
- **I3 junction (IN):** `os.lstat('.agents/skills')` → reparse point, entries identical to `.hermes/skills`.
- **I4 desc cap (IN, denominator corrected by X1):** `grep description:` over 6 P2-scope skills → daily-events 227, raccoon-coach 221, session-continuity 186, project-structure 148, miniend 142, db-data-pipeline 56 ⇒ **5/6 > 60 chars in the P2 subset**. Store-wide (`awk` over all 9 `.hermes/skills/*/SKILL.md`): `modern-web-guidance` 1 (malformed), `db-data-pipeline` 56, then `miniend` 142, `run-daily` 146, `project-structure` 148, `session-continuity` 186, `raccoon-coach` 221, `daily-events` 227, `free-worker-dispatch` 237 ⇒ **7 of 9 over cap (plus 1 malformed)**. The P2 subset is a valid historical measurement but is NOT the gate denominator; §5 G1 and S6-G0h use the 9-skill store. See CROSS_SECTION_SYNTHESIS X1.
- **I5 rules (IN):** frontmatter **28** vs `### R-` headings **31** vs index rows **32** — ID-by-ID MEASURE-FIRST at G6 (MF1).
- **I6 findings (IN):** **54** files vs **45 `.json`** by glob — breakdown MEASURE-FIRST (MF3).
- **I7 pointer audit (IN):** **12** unique BROKEN/WRONG_PATH targets (S6 M-W1-6).
- **IN8 header width (IN, new):** `head -1 "<csv>" | awk -F',' '{print NF}'` → **24** = 23 named + 1 trailing empty (seaglass M7); S5's "23-column" is an undercount (N7).
- **IN9 ghost pointer (IN, new):** `ls -l .hermes/skills/{raccoon-coach,miniend,daily-events}/`; `find . -iname operational.md` → **3 copies, all daily-events** (live **8,100 B / 159 l** + 2 archive copies); the other two skills have no `references/` dir (seaglass M9; N8).
- **IN10 window packages (IN, new):** `find scripts/*_open -type f` / non-pyc census → **6 dirs, 493 non-pyc** (29–142 each), **262** `.pyc` (P3 §1; tinsel §1.2).
- **IN11 field matrix (IN, new):** `grep -n` of `temp-2026-08-02` Result block `:54-105` + `DESCRIBE bars_1min` → **20 fields = 4 DB / 10 AUTHOR / 6 UNRECOVERABLE**; only pre-session `:15-20`,`:32` auto-fill (S5 V1 via hy4 M9).

**MEASURE-FIRST** (no number in the eight-file read set — see §0b for the full disposition):

- **MF1 (MEASURE-FIRST):** count **5 dead IDs / 14 citations** is IN; membership has no census output here. G6: `grep -oE 'R-[A-Z]+-[0-9]+' <files> | sort | uniq -c`.
- **MF2 (MEASURE-FIRST):** one 08-07 md file is named; claimed/extracted trade count absent. G1: `grep -cE '^\| *[0-9]+ *\|' <08-07 md>`.
- **MF3 (MEASURE-FIRST):** **54** and **45** are RE/IN; extension breakdown absent. G0/G7: `find <findings> -type f | awk -F. '{print $NF}' | sort | uniq -c`.
---
## 7. Risks

- **R1 (load-bearing): CSV-vs-md authority.** Treating the md table as record loses 46 fills/$3,141.69 on 07-27 with every check green. Guard: `record_class` + G1's 111 hard gate.
- **R2 (load-bearing): archive kills live code.** `Trading sessons/` holds classifier + 2 measurers + 4 scripts. Guard: G1 `--help` gate.
- **R3: wrong `data/` root.** Binding to the 12 KB stub empties every query. Guard: `FORBIDDEN_DB` + `.role` hard error at G0.
- **R4: fabricated per-trade fields.** Guard: `NOT-RECOVERABLE` on all 7 columns, never blank.
- **R5: `miniend/reports/` folder trap.** No renderer exists; create the folder at G3 only when `day_rollup` has a row (absent, not empty).
- **R6: `fill_id` collision.** `Trade number` restarts at 1. Guard: hash `source_file` in + `count(distinct)=504`.
- **R7: dead pointers frozen.** 12 broken pointers rewritten against moving paths. Guard: pointer audit at G1 before freeze.
- **R8 (load-bearing): green `--check` on a stale store.** processed `bars` ends 2026-09-15, raw 2026-11-27 (P2/P6). Guard: G8 `(count, max(bucket))` equality.
- **R9: direction bias in "CSV wins".** On 11-24 the record is short $625.16 (C6). Guard: `reconciliation_scope` + per-date rows.
- **R10: cross-DB name collision.** bare `trades` would collide with the 1,564,697-row tick tape. Guard: A10 `md_trades`.
- **R11 (new): header-width drift.** A parser assuming "23 columns" silently drops the trailing empty field of the 24-field CSV header (IN8). Guard: N7 assert at G1.
- **R12 (new): duplicate findings via verbatim packages.** 6 window packages carry their own `findings/`/`reports/`; keeping them verbatim while importing the global 54 can store the same JSON twice. Guard: N9 census at G4; no auto-drop.
---
## 8. Rejected because (explicit)

| Dropped | Because |
|---|---|
| Top-level `fills/` + `broker_export/` (hy4) | the export IS the fills file; a second folder is two names for one record |
| Copy the 410 MB DB into `v2/data/` (raccoon/tinsel/hy4) | second truth + git problem — the exact failure that produced the 12 KB stub; the pin is a hash, not a copy |
| Quarantine/`UNCLASSIFIED/` for live scripts (tinsel/hy4) | kills a working scanner + the 4 scripts the coach calls |
| Keep 5 block report files (P2/raccoon/v2) | S2's day grain then has no destination (O4) |
| Three top-level reference folders | `CONTENT.LIBRARY` is skill content; a copy forks the junction store |
| `perf.db.schema.md` inside `miniend/rules/` (raccoon/tinsel) | looked up, never obeyed — fails the A5 test; lands in `reference/lookup/` |
| `event-list.md` → `miniend/rules/` (raccoon) or `index/` (tinsel) | scanner input consumed by running code, not a rule or doc index |
| One name for both `Trading_Index.md` files | merges a live index with a retired corpus and its ghost R-EXIT-01 |
| `bar_corrections` overlay on `bars` | `bars` does not exist; overlay must target real 26-col `bars_1min` |
| `overlay_target` with no node (v1 A9 gap) | a field naming no path is unenforceable; overlay = processed table + manifest row |
| Reconciling 07-27 only (v1 G1) | 4 of 5 dates stay unreconciled; 11-24 and 11-25 each have their own Δ (N1) |
| G3's "diff 0.00" as the record gate | report-internal arithmetic passes while the 31-fill 11-24 set nets $4,325.04 vs a $4,950.20 day |
| `--check` exit 0 as G8's freshness proof | exits green on a 73-day-stale store (P6) |
| Bare `trades` for md-trade rows in `global_processed` | collides with the 1,564,697-row raw tick tape (A10) |
| "`dc7778c7`/`d659ac7f` distinct, not duplicates" (hy4) | `md5sum` proves each is a byte-identical cross-tree pair; "distinct" holds only between groups (C1) |
| `trading-reference.md`/`trade-analysis.md` in `miniend/rules/` (hy4) or at `reference/` root (seaglass) | reduced stubs are looked up, never obeyed; `reference/` root has no children by A5 (C8/A12) |
| A "23-column" CSV parser (S5 undercount) | measured header width is 24 = 23 named + trailing empty (IN8/N7) |
| Minting `reference/operational.md` for the ghost pointer (seaglass v2 pattern) | 3 copies are all daily-events; two skills have no `references/` dir — invent an address, invent a store (IN9/N8) |
| Dropping per-window `findings/` silently at the verbatim transplant | duplicates must be mapped before retention; a green import can store one JSON twice (N9) |
---
## 9. NEW improvements in this FINAL plan (not in v2)

| # | Improvement | Measured basis | Lands at |
|---|---|---|---|
| **N7** | **CSV header-width gate.** Every source CSV is asserted at 24 fields (23 named + 1 trailing empty) before `csv.DictReader` import; "23 columns" is rejected. | `head -1 <csv> \| awk -F',' '{print NF}'` → 24 (IN8, seaglass M7) | G1, §5 `header_width`, R11, §8 |
| **N8** | **Ghost-pointer no-node rule.** `operational.md` gets no tree node and no `references/` copy; its single ownership is a manifest field and the pointer is S6-owned. | `find . -iname operational.md` → 3 copies, all daily-events; 8,100 B live (IN9) | §2 out-of-perimeter, §5 `skill_pointer_owner`, G1 pointer audit, §8 |
| **N9** | **Verbatim-package duplicate census.** Before the global 54 findings are imported, map each of the 6 window packages' own `findings/`/`reports/` as duplicate / unique / regenerable; no auto-drop. | 6 packages / 493 non-pyc (IN10) + global 54 (I6); seaglass R5 | G4, R12, §8 |

(S1 additions inherited from v2 and retained: **N1** reconcile every date; **N2** derived-store freshness gate; **N3** cross-DB name-collision guard; **N4** overlay gets a home; **N5** Windows-aware naming validator; **N6** two-tree inventory + real DB pin.)
---
## 10. Finality statement

A11 is closed; §2 has no open node; §0b gives each MEASURE-FIRST item its exact missing number and its command; §6 tags every number RE / IN / MEASURE-FIRST. Nothing in this plan may be executed as a write: G0–G10 are gates for the owning sections, not actions taken here. Acceptance is §4's pass conditions with only the documented non-zero counts permitted.

## REVIEW

```
DONE: S1 consolidated v3 (FINAL). Frozen tree, no open nodes; 3 MEASURE-FIRST items dispositioned; 3 new improvements (N7-N9); C1-C8, A1-A12, G0-G10, R1-R12, explicit Rejected because.
WORK: Read v1, v2, P2, P3, raccoon v2, tinsel v2, hy4 v3_FULL, seaglass v3_FULL. No re-measurement; no writes outside the one output file.
FILES: TradingTools v2/pre_approved_plans/final_reports/S1/S1_CONSOLIDATED_v3_FINAL.md
VERIFIED: eight inputs read; §0b dispositions checked against all eight; §6 carries command + RE/IN/MEASURE-FIRST tag for every carried number; no source/DB modified.
UNCERTAIN: MF1 membership, MF2 08-07 md row count, MF3 extension breakdown — read set lacks the numbers; "~4 h" clock offset remains a reading.
NEXT: G1 per-date reconciliation as the first executable step (owned by the implementation sections), with MF1-MF3 measured at G0/G1/G6.
```
