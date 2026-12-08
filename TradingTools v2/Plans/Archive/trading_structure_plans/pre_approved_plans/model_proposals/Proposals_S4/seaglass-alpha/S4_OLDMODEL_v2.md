# Seaglass Alpha S4 Proposal — OLD MODEL v2

> Author: seaglass-alpha (opencode worker) · Date: 2026-12-07 · Section: S4 OLD MODEL
> Basis: `_shared_reference/PROPOSAL_FORMAT.md`, `_shared_reference/S4_MANIFEST.tsv` (20-file census), `pre_approved_plans/P2_S4_FINAL.md`, `pre_approved_plans/P3_S4_DATA.md`, `Proposals_S4/raccoon/S4_OLDMODEL_v2.md` (ban A), `Proposals_S4/tinsel-alpha/S4_OLDMODEL_v2.md` (ban B), full reads of `Feedback/2026-08-03_NQ_US.md` and `Feedback/2026-07-28_Session_Summary.md`; grep/python measurements only for other corpus/CSV/DB facts. No other corpus files read.
> Rule: **plans only** — no file moved, no DB written, `pre_approved_plans/` read-only.

---

## 1. The corpus, measured (20 files, 4,468 lines)

Source of record: `S4_MANIFEST.tsv` (header + 20 rows = 21 lines). I did not read the 18 non-allowed corpus files; counts below are manifest-grounded plus targeted grep/python.

| Slice | Files | Lines (manifest sum) | Signal |
|---|---:|---:|---|
| Feedback session reports / summaries / templates | 11 | 3,028 | Mixed encodings (trade blocks vs numbered rows); includes 2 template-like files and 1 summary-only file (Y3) |
| `Trading sessons/` (misspelled dir) | 9 | 1,440 | 08-10 files, OpeningUS, index, event-list, 2 classifier docs; manifest does not list the 2 `.py` but ban A5 already places them (not re-proposed) |
| **Total** | **20** | **4,468** | `S4_MANIFEST.tsv` rows 2-21 |

Encoding/census facts used (already owned by ban A/B, not re-proposed): triple md5 `4a827785` (A1), 07-27 two windows (A2), P3 §6 oracle fictional (A3), dual encoding (A4), live tooling destination (A5), source provenance fields (A6), MAE/MFE dual storage (A7), misspelled dir (A8), evidence-before-archive (A9), OpeningUS destination (A10), truncated 07-27_0815 trade log (A11), CSV mapped (B1), S2 formula match (B2), 08-07 pts-sign errors (B3), 07-28 S1/S2 continuity (B4), prose volume (B5), no Feedback citation of classifier (B6), Trading_Index disposition (B7).

**New corpus-level constraint (Y1/Y2):** the 6 NinjaTrader CSV exports in `Old TradingSessons/` contain **389 fill rows total** and cover trade dates **2026-07-27 to 2026-07-29 only** (not 08-02..08-07; those are export dates in filenames). This means CSV can corroborate some 07-27/07-28/07-29 fills but cannot recover 07-27_0815 missing #36-#52 and cannot cover 08-03/08-07/08-10 md sessions.

## 2. What dies / merges / moves

Cites only locked destinations: `D-SESSION-REPORT-ARCHIVE`, `D-EVIDENCE-DB`, `D-GUIDANCE`, `D-RULES`, `D-SESSION-TEMPLATE`, `D-LIVE-TOOLING`.

| # | Source (manifest-grounded) | Disposition | Why (new measurement) |
|---|---|---|---|
| 1 | 3-name triple `4a827785` | KEEP ONE canonical, retire 2 names | Ban A1 verified; no re-proposal. |
| 2 | `07-27_Session_Live.md` | MIGRATE as 07-27 window A (session_window=`07:04:47-08:03:23`, clock=`utc_like_csv`) | Y1: md times match CSV clock exactly (07:04:47 == 7:04:47 AM). Y2: CSV 08-02 08-04 PM has 12 rows on 7/27 7:04:47-8:03:23 AM covering this window. |
| 3 | `07-27_Session_Live_0815.md` | MIGRATE as 07-27 window B (session_window=`08:28:10-11:35:54_extracted`, clock=`bst_labeled_ambiguous`) with `trade_count_reported=52`, `trade_count_extracted=35`, `missing_trades=36-52`, `recovery_status=unrecoverable_from_6_csvs` | Y1: title declares `08:15 BST / 07:15 UTC` but trade times start 08:28:10 (BST face), internal contradiction. Y2: no CSV row in any of 6 files falls in 07-27 08:28-11:36 AM; US 08-04 CSV covers 13:41:50 PM-15:57:28 PM instead. M2b gap remains unrecoverable from available CSVs. |
| 4 | `07-28_NQ_Session1.md` + `07-28_NQ_Session2.md` | MERGE into one 07-28 day file, 2 windows preserved | Ban B4 continuity confirmed. Y1: md windows 06:51-07:23 / 07:30-08:12 do not match 07-28 CSV windows (09:10:54-11:02:51 AM, 14:43:15-15:41:16 PM) — CSVs are different sessions same date, not the same trades. |
| 5 | `07-28_Session_Summary.md` | MERGE as derived summary/lessons companion to 07-28 day file; **do not treat as trade source** | Y3: 0 trade blocks, 16 numbered rows; covers S1 (5) + S2 (11) = 16 and adds 7 trading rules / key learnings absent from trade tables. Derived aggregate, not a third session. |
| 6 | `08-03_NQ_EU.md` + `08-03_NQ_MID.md` + `08-03_NQ_US.md` | MERGE into one 08-03 day file with 3 windows (EU/MID/US) + explicit scope note for US TEMPO tail | Y4: disjoint windows 07:24:08-08:29:50, 11:36:00-12:10:00, 14:27:04-14:47:42+. Not duplicates. Y5: US TEMPO references trades 9-54 / 54 total / net negative not present in Session Summary table (which shows 7 committed trades, 8 rows, +$2,358.88). |
| 7 | `08-07_NQ_Session1.md` | MIGRATE; keep sign-error flagging rule | Ban B3 owns sign error; migration must not "fix" pts sign silently. |
| 8 | 6 NinjaTrader CSVs (`Old TradingSessons/`) | `D-EVIDENCE-DB` raw-fill import (`fills_raw`) with per-file clock/TZ metadata; no wholesale session replacement | Y1: no TZ in timestamps; clock alignment is mixed (exact match for 07-27 Session_Live, no match for 07-27_0815/07-28 md windows). Y2: coverage only 07-27..07-29. B1 join recommendation remains but requires per-file clock rule. |
| 9 | `OpeningUS.md` | `D-GUIDANCE` | Ban A10/B7 (no re-proposal). |
| 10 | `Trading_Index.md` | `D-GUIDANCE` after stale R-EXIT-01 audit or retire | Ban B7 (no re-proposal). |
| 11 | `event-list.md`, `event_phase_classifier_{plan,status}.md`, `measure_*.py` | `D-LIVE-TOOLING` before archive sweep | Ban A5 (no re-proposal). |
| 12 | 2 template files / triple member | `D-SESSION-TEMPLATE` keep one canonical | Ban A1 (no re-proposal). |
| 13 | Prose blocks J (raccoon/lessons/coaching) | EXTRACT rule/lesson evidence to DB-linked notes then DROP prose body | Ban B5 quantifies; Y5 shows a concrete case where lesson numbers live outside summary table. |

## 3. The label vocabulary (S3-owned; cite locked destinations only)

Used only (locked): `D-SESSION-REPORT-ARCHIVE`, `D-EVIDENCE-DB`, `D-GUIDANCE`, `D-RULES`, `D-SESSION-TEMPLATE`. Needed by ban A5 and adopted here: `D-LIVE-TOOLING`.

| Object class | Destination | Note |
|---|---|---|
| Normalized old session/day reports | `D-SESSION-REPORT-ARCHIVE` | After G5. |
| Trades, fills_raw (CSV), predictions, rule_violations, rule_candidates, lesson-evidence rows | `D-EVIDENCE-DB` | DB-first; provenance required (A6). |
| OpeningUS, Trading_Index (if retained) | `D-GUIDANCE` | Knowledge/index only. |
| Rule IDs referenced by old reports | `D-RULES` | S3-owned; S4 cites only. |
| Canonical surviving template | `D-SESSION-TEMPLATE` | One file. |
| event-list / classifier docs / measure scripts | `D-LIVE-TOOLING` | Must not be archived by folder sweep. |

No new label invented beyond `D-LIVE-TOOLING` (already required by ban A5).

## 4. Migration order with gates

| Gate | Step | Pass condition | Command/check |
|---|---|---|---|
| G0 | Freeze manifest + CSV inventory | 20 md files / 4,468 lines; 6 CSV / 389 rows | `wc -l S4_MANIFEST.tsv` = 21; python row count per CSV (see §6 Y2) |
| G1 | Resolve triple (A1) | 1 canonical name, 2 retired; md5 `4a827785` x3 | `md5sum` (ban A1 evidence) |
| G2 | Declare per-file clock contract (Y1) | Every migrated md/CSV source tagged `clock_basis` (`utc_like`, `bst_labeled_ambiguous`, `us_locale_no_tz`, `unknown`) and `tz_provenance` | manual tag table committed in migration spec; no implicit UTC assumption |
| G3 | Resolve 07-27 window B recoverability (Y2/M2b) | `_0815` marked `missing_trades=36-52 unrecoverable_from_6_csvs` OR recovered from an external export with md5/path evidence | CSV window query (§6 Y2) returns 0 hits for 08:28-11:36 on 7/27 |
| G4 | Extract live tooling (A5) before any folder archive | 4+ tooling files moved/targeted to `D-LIVE-TOOLING` | path check; no archive sweep touches `Trading sessons/` before move |
| G5 | DB-first evidence load (A9) | trades/fills_raw/predictions/rule_violations/rule_candidates + lesson-evidence rows loaded with `source_path,source_line,session_window,clock_basis` (A6) | row counts + reconciliation report; no archive before pass |
| G6 | Migrate day containers | 07-27 (2 windows), 07-28 (2 windows + summary companion), 08-03 (3 windows + scope note), 08-07, 08-10; every trade row traceable | provenance query returns 0 null source_path/source_line |
| G7 | Archive remainder | only after G5+G6 reconcile | reconciliation deltas recorded; no silent "fix" |

**Hard rules:** G5 before G7 (A9). G4 before folder-level archive. G2 before any CSV↔md join.

## 5. Field dictionary — YOUR DELTAS ONLY

Baseline: P3_S4 §4 mapping + ban A6/A7/B1/B2/B3. No re-proposal of those fields. Deltas only:

1. **`clock_basis` + `tz_provenance` (required on trade/fill/session_window rows).** Y1 shows md clocks are not uniform: 07-27 Session_Live clock numbers match CSV AM times exactly; 07-27_0815 declares BST/UTC but uses 08:28+ clock face (BST-like) with no CSV corroboration; 07-28 md windows (06:51-08:10) do not match 07-28 CSV windows (09:10-11:02 AM, 14:43-15:41 PM). Without a per-row/per-window clock tag, any CSV↔md join is a silent 0-60+ minute error.
2. **`recovery_status` + `missing_trade_seq` for truncated sources.** Y2 proves 07-27_0815 #36-#52 are not recoverable from the 6 available CSVs (0 CSV rows in 07-27 08:28-11:36 AM window). M2b's gate (A11) needs an explicit terminal state: `recovered_from_csv` | `unrecoverable_from_available_csvs` | `pending_external_export`.
3. **`source_kind` enum includes `derived_summary`.** Y3 (`07-28_Session_Summary.md`) is 0 trade blocks / 16 rows but contains 7 rule/lesson statements not represented as trade rows. It must be migrated as `source_kind=derived_summary` linked to day 2026-07-28, not as trade evidence and not dropped.
4. **`scope_note` / `window_completeness` for multi-window day files.** Y4/Y5: 08-03 US file contains Session Summary (7 committed trades, 8 rows, +$2,358.88) and also a TEMPO section claiming trades 9-54 / net negative. The report mixes a complete 7-8 trade window summary with an incomplete 46-trade tail narrative. Store `reported_trade_count_in_summary`, `reported_trade_count_in_narrative`, and `narrative_rows_extracted` separately.
5. **`price_bounds_check` (optional QA field) for DB-sanityable days only.** Y6: DB has 0 bars for 2026-07-28 but 1,085 1-min bars for 2026-08-03 (05:00-23:59 UTC, low 28313.0, high 29037.0). Migration may record a bounds-check result (`pass`/`fail`/`no_db_bars`) but must not claim P&L validation from bars.

## 6. Measurements — each with the exact command

| # | Claim | Exact command | Result |
|---|---|---|---|
| M-SG1 (Y1) | 07-27_0815 md uses BST-labeled clock face while trade times are 08:28+ | `cd "E:/1TradingApp/TradingTools/miniend/TradingWorkflow" && grep -m3 -oE '08:[0-9]{2}:[0-9]{2}' Feedback/2026-07-27_Session_Live_0815.md && echo "===" && grep -m5 'BST\|UTC' Feedback/2026-07-27_Session_Live_0815.md` | Times: `08:28:10,08:33:50,08:35:23,08:38:14,08:46:11,08:52:34`. Header lines include `LIVE REPLAY @ 08:15 BST / 07:15 UTC`, `Session Start: 2026-07-27 07:15:00 UTC (08:15 BST)`, `Clock locked to 2026-07-27 13:11:00 UTC...`. Trade rows use 08:28+ clock face => internal BST/UTC label conflict. |
| M-SG2 (Y1/Y2) | 07-27 Session_Live window matches CSV clock exactly; CSV has 12 rows for that AM window | `cd "E:/1TradingApp/TradingTools/miniend/TradingWorkflow" && "C:/Users/cosmin/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe" -c "import csv; r=list(csv.DictReader(open('Old TradingSessons/NinjaTrader Grid 2026-08-02 08-04 PM.csv',encoding='utf-8-sig'))); print('rows',len(r)); [print(' entry=',row['Entry time'],' exit=',row['Exit time'],' pos=',row['Market pos.'],' entryPx=',row['Entry price'],' exitPx=',row['Exit price'],' profit=',row['Profit']) for row in r[:3]+r[-2:]]"` | `rows 12`; first=`7/27/2026 8:03:23 AM->8:08:09 AM Short 28719.00/28703.75 $299.84`; last=`7/27/2026 7:04:47 AM->7:07:54 AM Long 28709.00/28715.00 $114.84`. Clock numbers align with Session_Live 07:04:47-08:03:23 (same face). |
| M-SG3 (Y2) | CSV date coverage across all 6 files is 07-27..07-29 only; total 389 rows | `cd "E:/1TradingApp/TradingTools/miniend/TradingWorkflow" && for f in "Old TradingSessons/"*.csv; do echo "FILE: $f"; "C:/Users/cosmin/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe" -c "import csv; r=list(csv.DictReader(open(r'''$f''',encoding='utf-8-sig'))); print('  rows',len(r),'first_entry',r[0]['Entry time'],'last_entry',r[-1]['Entry time'],'| first_exit',r[0]['Exit time'],'last_exit',r[-1]['Exit time'])"; done` | 6 files: 08-02 08-04 PM => 12 rows 7/27 8:03:23 AM..7:04:47 AM; 08-06 04-29 PM => 10 rows 7/28 11:02:51 AM..9:10:54 AM; 08-07 03-09 AM => 110 rows 7/29 6:12:02 PM..7:23:09 AM; US 08-04 02-41 AM => 99 rows 7/27 3:57:28 PM..1:41:50 PM; US 08-06 07-15 PM => 137 rows 7/28 3:41:16 PM..2:43:15 PM; US 08-07 03-09 AM => 21 rows 7/29 9:25:00 AM..7:23:09 AM. Total = 389. Dates inside = 7/27,7/28,7/29 only. |
| M-SG4 (Y2) | No CSV row covers 07-27_0815 window 08:28-11:36 AM; the only other 07-27 CSV is 13:41:50 PM-15:57:28 PM | `cd "E:/1TradingApp/TradingTools/miniend/TradingWorkflow" && "C:/Users/cosmin/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe" -c "import csv; from datetime import datetime; r=list(csv.DictReader(open('Old TradingSessons/US NinjaTrader Grid 2026-08-04 02-41 AM.csv',encoding='utf-8-sig'))); print('rows',len(r)); print('first 3:',[x['Entry time'] for x in r[:3]]); print('last 3:',[x['Entry time'] for x in r[-3:]]); hits=[row['Entry time'] for row in r if '7/27/2026' in row['Entry time'] and (lambda dt:(dt.hour>=8 and (dt.hour<11 or (dt.hour==11 and dt.minute<=36))))(datetime.strptime(row['Entry time'],'%m/%d/%Y %I:%M:%S %p'))]; print('hits in 07-27 08:28-11:36 window:',len(hits))"` | `rows 99`; first 3 = 3:57:28 PM,3:54:29 PM,3:51:48 PM; last 3 = 1:51:42 PM,1:47:30 PM,1:41:50 PM; `hits in 07-27 08:28-11:36 window: 0`. |
| M-SG5 (Y1/Y2) | 07-28 CSVs do not cover 07-28 md session windows (06:51-08:12) | `cd "E:/1TradingApp/TradingTools/miniend/TradingWorkflow" && "C:/Users/cosmin/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe" -c "import csv; 
for fn in ['Old TradingSessons/NinjaTrader Grid 2026-08-06 04-29 PM.csv','Old TradingSessons/US NinjaTrader Grid 2026-08-06 07-15 PM.csv']:
 r=list(csv.DictReader(open(fn,encoding='utf-8-sig'))); print(fn); print(' rows',len(r),'range',r[-1]['Entry time'],'to',r[0]['Entry time'])"` | `NinjaTrader Grid 2026-08-06 04-29 PM.csv` rows 10 range 7/28/2026 9:10:54 AM to 11:02:51 AM. `US NinjaTrader Grid 2026-08-06 07-15 PM.csv` rows 137 range 7/28/2026 2:43:15 PM to 3:41:16 PM. Neither overlaps md 06:51:39-08:12. |
| M-SG6 (Y3) | 07-28_Session_Summary is summary-only: 0 trade blocks, 16 table rows, aggregates S1+S2 | `cd "E:/1TradingApp/TradingTools/miniend/TradingWorkflow" && grep -n "^### Trade" Feedback/2026-07-28_Session_Summary.md | wc -l && echo "---" && grep -n "^| [0-9]" Feedback/2026-07-28_Session_Summary.md | wc -l && echo "---" && grep -n "Session 1\|Session 2\|TOTAL" Feedback/2026-07-28_Session_Summary.md | head -10` | `0` trade blocks; `16` numbered rows; lines include `Session 1 | 06:51-07:23 | 5 | 5 | 0 | +42.25 | +$819.20 | 100%`, `Session 2 | 07:30-08:12 | 11 | 6 | 5 | -0.50 | -$196.76 | 55%`, `TOTAL 16`. |
| M-SG7 (Y4) | 08-03 EU/MID/US are disjoint windows (no overlap) | `cd "E:/1TradingApp/TradingTools/miniend/TradingWorkflow" && for f in Feedback/2026-08-03_NQ_EU.md Feedback/2026-08-03_NQ_MID.md Feedback/2026-08-03_NQ_US.md; do echo "--- $f"; grep -oE '[0-9]{2}:[0-9]{2}:[0-9]{2}' "$f" | head -2; echo "..."; grep -oE '[0-9]{2}:[0-9]{2}:[0-9]{2}' "$f" | tail -2; done` | EU `07:24:08..08:29:50`; MID `11:36:00..12:10:00` (same two timestamps appear); US `14:30:11..14:47:42`. Disjoint windows. |
| M-SG8 (Y5) | 08-03 US lesson references trades/counts absent from Session Summary table | `cd "E:/1TradingApp/TradingTools/miniend/TradingWorkflow" && grep -n 'TEMPO\|Session Summary\|Net P&L\|Total P&L' Feedback/2026-08-03_NQ_US.md | head -20` + full read | Summary at line 174 shows `Trades committed 7`, `P&L +$2,358.88`, 8 table rows (#1-#8). TEMPO at 286 says `Trades 1–8... +,953` and `Trades 9–54 ... -,445`; scorecard says `Total trades 54`, `Total P&L ~+,953 ... ~,445 = net negative`. Narrative tail (9-54) is not in summary table. |
| M-SG9 (Y6) | DB bars_1min: 07-28 absent, 08-03 present (bounds-check only) | `"C:/Users/cosmin/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe" -c "import duckdb; con=duckdb.connect('E:/1TradingApp/TradingTools/data/replaydata.duckdb', read_only=True); print([t[0] for t in con.execute(\"SELECT table_name FROM information_schema.tables WHERE table_schema='main' ORDER BY table_name\").fetchall()]); 
for day in ['2026-07-28','2026-08-03']:
 r=con.execute(f\"SELECT min(bucket), max(bucket), count(*), min(low), max(high) FROM bars_1min WHERE instrument='NQ' AND bucket >= '{day}'::timestamp AND bucket < ('{day}'::date + interval 1 day)::timestamp\").fetchall(); print(day,r)
con.close()"` | 07-28 => `[(None, None, 0, None, None)]`. 08-03 => `[(2026-08-03 05:00:00, 2026-08-03 23:59:00, 1085, 28313.0, 29037.0)]`. |

## 7. Open decisions + recommendation (+ rejected alternative)

| # | Decision | Recommendation | Rejected alternative |
|---|---|---|---|
| D1 (Y1) | How to normalize md/CSV clocks when no TZ is present and _0815 is internally inconsistent | Assign `clock_basis` per source/window (not one global rule): `Session_Live` md = `utc_like_csv_match` (evidence M-SG2); `_0815` md = `bst_labeled_ambiguous` (M-SG1) and exclude from automated CSV join until a human confirms; CSV timestamps = `us_locale_no_tz_export_local` with filename/export metadata retained. Joins allowed only where clock_basis is proven. | Rejected: assume all md times UTC or all CSV times ET globally — contradicted by _0815's BST label and by non-overlapping 07-28 windows. |
| D2 (Y2) | What to do about 07-27_0815 missing #36-#52 | Mark `recovery_status=unrecoverable_from_available_csvs` now (M-SG4 shows 0 covering rows in 6 CSVs). Keep phase aggregates as evidence. Reopen only if a new export covering 07-27 08:28-13:11 (declared clock) is found. | Rejected: "recover from CSV later" with no source identified — current CSV inventory proves absence. |
| D3 (Y3) | How to treat `07-28_Session_Summary.md` | Migrate as `derived_summary` companion linked to 07-28 day file; extract its 7 rule/lesson rows into DB-linked evidence; do not count its 16 rows as trade fills. | Rejected: drop as duplicate (loses rules/learnings) or import as trades (double-counts S1+S2). |
| D4 (Y4/Y5) | 08-03 US scope contradiction (summary has 8 trades, TEMPO claims 54) | Preserve both as separate evidence scopes: `window_summary` (trades 1-8, +$2,358.88) and `narrative_tail` (trades 9-54 claim) with `narrative_rows_extracted=0` until source rows are found. Do not merge into one P&L total. | Rejected: trust TEMPO total over summary or vice versa — neither is fully evidenced in-table; merging would invent a reconciled number. |
| D5 (Y6) | DB validation role | Use `bars_1min` only for bounds/sanity checks where data exists (08-03 yes, 07-28 no). Never treat bar absence as evidence of missing session. | Rejected: require DB P&L reconciliation for all old-model days — DB lacks 07-28 and bars are not fills. |

## 8. Risks

- **R1 (load-bearing): clock/TZ ambiguity breaks joins.** Y1 shows mixed clock faces (`Session_Live` UTC-like matching CSV; `_0815` BST-labeled but 08:28+ trade times; 07-28 md windows disjoint from 07-28 CSV windows). A single timezone assumption can silently mis-join fills to trades.
- **R2 (load-bearing): 07-27_0815 missing 17 trades are unrecoverable from available CSVs.** Y2 proves 0 CSV rows in the 08:28-11:36 AM window; the only 07-27 PM CSV covers 13:41:50-15:57:28 PM. Migration must not imply recovery.
- **R3 (second-order): 07-28 summary double-count / rule loss.** Y3: summary repeats S1+S2 counts and adds rules; wrong disposition either double-counts trades or drops lessons.
- **R4 (second-order): 08-03 US hidden tail.** Y5: TEMPO claims trades 9-54 not present in summary/table; importing only visible rows underreports the session narrative unless scope is explicit.

## 9. What this version does differently vs P2_S4_FINAL, P3_S4_DATA, raccoon AND tinsel — numbered, naming the ban item each is NOT

1. **Y1 clock-contract audit (NOT A2, NOT A6, NOT B1).** A2 proved 07-27 windows don't overlap; A6 required provenance fields; B1 mapped CSV schema. Y1 measures the *clock face* problem: `_0815` title says `08:15 BST / 07:15 UTC` but its trade times are `08:28:10+` (M-SG1), while `Session_Live` md clock matches CSV `7:04:47 AM` exactly (M-SG2), and 07-28 md windows do not match either 07-28 CSV window (M-SG5). This adds a per-source `clock_basis` requirement that B1's join proposal lacks.
2. **Y2 CSV date/window coverage proves the 17 missing 07-27_0815 trades are unrecoverable from the 6 CSVs (NOT A11, NOT B1).** A11 identified the 35/52 truncation; B1 mapped CSVs generally. Y2 measures all 6 CSVs (389 rows, dates only 7/27-7/29) and shows 0 hits in 07-27 08:28-11:36 AM (M-SG3/M-SG4), while the other 07-27 CSV is 13:41:50-15:57:28 PM. This turns M2b from "maybe recoverable via CSV" into a measured dead end for this inventory.
3. **Y3 classifies `07-28_Session_Summary.md` as a derived summary/lesson companion (NOT A2, NOT B4).** A2/B4 address Session1/2 splits; neither classifies the 130-line summary file. M-SG6 shows 0 trade blocks / 16 rows but explicit S1+S2 totals and 7 trading rules — so disposition is `derived_summary`, not third session and not trade-row source.
4. **Y4/Y5 exposes 08-03 US internal scope contradiction (NOT B4, NOT B5).** B4 measured 07-28 window continuity; B5 quantified prose volume. Y4/Y5 shows 08-03 EU/MID/US are disjoint (M-SG7) but the US file's TEMPO lesson cites trades 9-54 / 54 total / net negative while Session Summary table reports 7 committed trades / 8 rows / +$2,358.88 (M-SG8). Migration must carry dual scope counts; summary deletion would orphan the 1-8 aggregate and summary-only import would hide the 9-54 tail claim.
5. **Y6 bounds-check boundary for DB reconciliation (NOT B2).** B2 validated the P&L formula. Y6 checks DB availability: 07-28 has 0 `bars_1min` rows, 08-03 has 1,085 rows 05:00-23:59 UTC low 28313.0 high 29037.0 (M-SG9). Therefore DB can only bound-check 08-03 prices, not validate hand-written P&L or cover 07-28.

## REVIEW

DONE:
- Read only the 8 allowed files (PROPOSAL_FORMAT.md, S4_MANIFEST.tsv, P2_S4_FINAL.md, P3_S4_DATA.md, raccoon S4_OLDMODEL_v2.md, tinsel-alpha S4_OLDMODEL_v2.md, 2026-08-03_NQ_US.md, 2026-07-28_Session_Summary.md) and used grep/python/duckdb commands for measurements.
- Produced S4_OLDMODEL_v2 proposal with 9 sections + REVIEW; answered Y1-Y6 with commands.

WORK:
- Measured CSV inventory (6 files, 389 rows, trade dates 07-27..07-29 only) and checked 07-27 window coverage against _0815.
- Verified clock-face mismatch (07-27 Session_Live matches CSV AM clock; _0815 is BST-labeled but 08:28+ trade times; 07-28 md windows do not match 07-28 CSV windows).
- Classified 07-28_Session_Summary as derived summary (0 blocks/16 rows, S1+S2 aggregate + rules).
- Confirmed 08-03 EU/MID/US disjoint windows and documented US summary-vs-TEMPO scope contradiction.
- Ran DB bounds check (07-28 no bars; 08-03 1,085 bars 28313.0-29037.0).

DEFERRED:
- No row-by-row CSV↔md join (needs per-file clock normalization decision from D1).
- No extraction of 07-27_0815 missing #36-#52 (measured unavailable in the 6 CSVs).
- No verification of non-triple 08-10 md5s beyond manifest values.
- Did not inspect `measure_*.py` contents (outside allowed reads); tooling disposition follows ban A5.

FILES:
- TradingTools v2/pre_approved_plans/model_proposals/Proposals_S4/seaglass-alpha/S4_OLDMODEL_v2.md

VERIFIED:
- M-SG1 (Y1 clock conflict): `grep -m3 -oE '08:[0-9]{2}:[0-9]{2}' .../2026-07-27_Session_Live_0815.md` => 08:28:10,08:33:50,08:35:23,08:38:14,08:46:11,08:52:34; header grep shows `08:15 BST / 07:15 UTC`.
- M-SG2 (Y1/Y2 Session_Live↔CSV): python on `NinjaTrader Grid 2026-08-02 08-04 PM.csv` => 12 rows, 7/27 8:03:23 AM..7/27 7:04:47 AM, prices/profits printed.
- M-SG3 (Y2 coverage): loop over 6 CSVs with python => 12+10+110+99+137+21 = 389 rows; dates inside 7/27-7/29 only.
- M-SG4 (Y2 no _0815 coverage): python window filter on `US NinjaTrader Grid 2026-08-04 02-41 AM.csv` => 99 rows 13:41:50 PM..15:57:28 PM, `hits in 07-27 08:28-11:36 window: 0`.
- M-SG5 (Y1 07-28 mismatch): python ranges => 08-06 04-29 PM CSV 9:10:54 AM-11:02:51 AM; US 08-06 07-15 PM CSV 2:43:15 PM-3:41:16 PM (md was 06:51-08:12).
- M-SG6 (Y3 summary-only): `grep` counts on 07-28_Session_Summary.md => 0 trade blocks, 16 numbered rows, S1/S2/TOTAL lines present.
- M-SG7 (Y4 disjoint): grep timestamps on 08-03 EU/MID/US => EU 07:24:08-08:29:50, MID 11:36:00-12:10:00, US 14:30:11-14:47:42.
- M-SG8 (Y5 scope contradiction): grep + full read 08-03 US => summary 7 committed/8 rows/+$2,358.88; TEMPO claims trades 1-8 + 9-54, total 54, net negative.
- M-SG9 (Y6 DB bounds): duckdb python on `TradingTools/data/replaydata.duckdb` => 07-28 0 rows; 08-03 1085 rows 05:00:00-23:59:00 low 28313.0 high 29037.0.

UNCERTAIN:
- _0815 clock_basis: header states BST/UTC but trade times look BST-faced; without an external export matching 08:28-11:35 it's ambiguous. I tagged as `bst_labeled_ambiguous`.
- 07-27 Session_Live has 12 CSV rows vs 13 trades reported by raccoon (manifest shows 0 trd/26 tab rows for that file) — one-row delta not reconciled row-by-row.
- 08-03 US "trades 9-54" tail: no source table/CSV in allowed evidence; could exist in an unexported log.

NEXT:
- Coordinator reviews D1/D2 (clock contract + _0815 unrecoverable status) and decides whether to search for an external 07-27 08:28-13:11 export; then run G1-G3 and a CSV↔md reconciliation script with per-window clock tags.
