# Tinsel Alpha S4 Proposal — OLD MODEL v2

> Author: tinsel-alpha (opencode worker) · Date: 2026-12-06 · Section: S4 OLD MODEL
> Basis: `_shared_reference/PROPOSAL_FORMAT.md`, `_shared_reference/S4_MANIFEST.tsv` (20-file census), `P2_S4_FINAL.md`, `P3_S4_DATA.md`, `Proposals_S4/raccoon/S4_OLDMODEL_v2.md` (ban list A), full `Feedback/2026-08-07_NQ_Session1.md`, partial `Feedback/2026-07-27_Session_Live_0815.md` (L1-60, L200-224) + grep/CLI measurements. No other corpus files read.
> Rule: **plans only** — no file moved, no DB written, `pre_approved_plans/` read-only.

---

## 1. The corpus, measured (20 files, 4,468 lines)

Source of record: `S4_MANIFEST.tsv` (20 rows, 4,468 lines total, md5/H2/trd/tab per file). I did not read the 15 non-allowed corpus files; counts below come from manifest + grep/python commands.

| Slice | Files | Lines (manifest) | Signal |
|---|---:|---:|---|
| Feedback session reports (incl. templates) | 11 | 3,028 | Actual session evidence + 2 templates; mixed encodings (blocks/rows) |
| `Trading sessons/` (misspelled dir) | 9 | 1,440 | 08-10 files, OpeningUS, index, event-list, 2 classifier docs, 2 .py not in manifest rows but present in dir context; 11 of 20 S4 files live here per raccoon M5 |
| **Total** | **20** | **4,468** | Manifest sum (`wc`-style line counts in TSV) |

Encoding split (manifest `trd` vs `tab`): 48 trade blocks corpus-wide but blockless/row-heavy files exist (e.g. 07-27_0815 trd=0/tab=35 in manifest, 07-28_Summary trd=0/tab=16, 08-07 trd=10/tab=26). Ban A3/A4 already own the oracle/encoding conflict; my measurements extend them with arithmetic and source-layer checks (see §6 X2).

## 2. What dies / merges / moves

Cites only locked destinations per S3 vocabulary: `D-SESSION-REPORT-ARCHIVE`, `D-EVIDENCE-DB`, `D-GUIDANCE`, `D-RULES`, `D-SESSION-TEMPLATE`, `D-LIVE-TOOLING` (proposed by raccoon A5/D3; adopted as needed destination).

| # | Source (manifest-grounded) | Disposition | Why (measured) |
|---|---|---|---|
| 1 | 3-name triple `4a827785` (ban A1) | KEEP ONE canonical, retire 2 names | Byte-identical; corrupt names. (ban A1 — verified, not re-proposed) |
| 2 | `07-27_Session_Live.md` + `07-27_Session_Live_0815.md` | MIGRATE as two `session_window`s under one 07-27 day container (ban A2/D2) | Zero overlap already established; both carry unique evidence. |
| 3 | `07-28_NQ_Session1.md` + `07-28_NQ_Session2.md` | MERGE into one 07-28 day file, preserving window boundaries | X3: disjoint windows, sequential trade numbers 1-5 then 6-16 (9m20s gap). |
| 4 | `07-28_Session_Summary.md` | MERGE summary into 07-28 day file; no separate trade rows | trd=0/tab=16 in manifest; summary-only. |
| 5 | `08-03_NQ_{EU,MID,US}.md` | MERGE into one 08-03 day file (3 windows) | Same-date multi-window structure. |
| 6 | `08-07_NQ_Session1.md` | MIGRATE as day/session file; flatten scorecards/rule refs to DB | Richest scorecard surface (7 H2, 10 trd, 26 tab). |
| 7 | `08-10_NQ_EU.md` + `2026-08-10_NQ_EU_patterns.md` | MIGRATE report; keep pattern schema as structured evidence | Real different hashes per manifest (`dc7778c7`, `d659ac7f`). |
| 8 | 6 NinjaTrader CSVs in `Old TradingSessons/` (X1) | `D-EVIDENCE-DB` raw-fill import (separate table), **not** md replacement | Execution/fill exports (24 cols, 394 lines total). Overlap with mds is partial; CSV carries MAE/MFE/ETD/fees/timestamps md may mangle. |
| 9 | `Trading sessons/event-list.md`, `event_phase_classifier_{plan,status}.md`, `measure_0900_event.py`, `measure_event_bars.py` | MOVE to `D-LIVE-TOOLING` (ban A5) | Running code/docs parked in archive folder. |
| 10 | `Trading sessons/OpeningUS.md` | `D-GUIDANCE` (ban A10) | Study doc; not a session report. |
| 11 | `Trading sessons/Trading_Index.md` | `D-GUIDANCE` index stub or RETIRE after link audit | Index of retired corpus; carries R-EXIT-01 ghost (raccoon M5). No trade data. |
| 12 | Template files (`(-2026-08-03_NQ_template.md` / identical triple member, `temp-2026-08-02_NQ_Session GenTemplate .md`) | KEEP one canonical template in `D-SESSION-TEMPLATE`; retire duplicates after byte-check | Manifest shows template pair/triple relation; keep destination only. |
| 13 | Raccoon/Soft Paw/Lessons/Coaching prose blocks (J) | EXTRACT rule-violation/lesson IDs to `D-EVIDENCE-DB` then DROP prose from migrated report body | X4: 1,037 lines / 41,616 chars in Feedback (29% of 143,165 chars) include rule-violation tables and trade-group causality, not only decoration. |

## 3. The label vocabulary (S3-owned; cite locked destinations only)

Used only: `D-SESSION-REPORT-ARCHIVE`, `D-EVIDENCE-DB`, `D-GUIDANCE`, `D-RULES`, `D-SESSION-TEMPLATE`, `D-LIVE-TOOLING`.

| Object class | Destination | Note |
|---|---|---|
| Old session report content (normalized) | `D-SESSION-REPORT-ARCHIVE` | After G5 extraction. |
| Trade/fill rows, predictions, rule violations, temp-rule candidates, CSV fills | `D-EVIDENCE-DB` | DB-first (G5 before G7). |
| OpeningUS study doc, Trading_Index (if kept) | `D-GUIDANCE` | Knowledge/index, not report evidence. |
| Rule IDs referenced by reports | `D-RULES` | S3-owned; S4 only cites. |
| Canonical session template | `D-SESSION-TEMPLATE` | One surviving template. |
| Classifier/list/measure scripts + plan/status docs | `D-LIVE-TOOLING` | Code must not be archived. |

No new label invented beyond `D-LIVE-TOOLING` already required by ban A5.

## 4. Migration order with gates

| Gate | Step | Pass condition | Command/check |
|---|---|---|---|
| G0 | Freeze manifest | 20 files / 4,468 lines present | `cat TradingTools\ v2/pre_approved_plans/model_proposals/_shared_reference/S4_MANIFEST.tsv | wc -l` => 21 lines (header+20) |
| G1 | Resolve triple (ban A1) | one canonical name; 2 retired; md5 identical | `md5sum` on the 3 paths = `4a827785` ×3 |
| G2 | Resolve 07-27 windows (ban A2) | two windows preserved (07:04:47→08:03:23, 08:28:10→11:28:37); no row loss | window grep + row-count reconciliation (§6 X2) |
| G3 | Fix row-count oracle (ban A3, extended by X2) | no "79" target; extractor chosen; counted rows + reported totals reconciled | python row-sum script per file; store delta if mismatch |
| G4 | Extract live tooling out of `Trading sessons/` | 4 files moved to `D-LIVE-TOOLING`; classifier still runs | `ls`/`git mv` plan + `python measure_0900_event.py --help` smoke (post-move) |
| G5 | **DB-first evidence load** (ban A9) | trades/predictions/rule_violations/rule_candidates + CSV fills landed with `source_path,source_line,session_window` | row counts + `sum(pnl)` reconciliation queries |
| G6 | Migrate day files | 6 day containers (+ pattern schema kept) with provenance | every migrated trade row has source_path+source_line |
| G7 | Archive remainder | only after G5 reconciles | counts match G5; no unmigrated trade rows |

**G5 before G7 is hard (ban A9).** G4 before any folder-level archive sweep (X5/A5).

## 5. Field dictionary — YOUR DELTAS ONLY (say "No field changes" if none)

Deltas only (P3 §4 mapping remains baseline; ban A6/A7 already cover `source_path/source_line/session_window` and `mae/mfe` dual storage — not re-proposed):

1. **`pnl_usd` is authoritative; `pts`/`ticks` sign is not.** X2 shows 08-07 rows where pts sign contradicts profitable long P&L (e.g. Trade 3/4: negative pts but positive $279.84/$459.84 while move was +14.25/+23.25 pts). Store `pnl_usd` (from md/CSV), `points` as signed magnitude, and `pnl_reconciled = round(points*20 - 5.16,2)`; flag mismatch. Do not derive P&L from possibly wrong sign.
2. **CSV fill import is a separate raw table, keyed for join.** X1: 6 NinjaTrader CSVs (24 cols incl. MAE/MFE/ETD/Bars/fees/Cum net profit) are fill exports with different scope than md session slices. Add `fills_raw` (or `trade_fills`) with all CSV columns + `source_file,row_num`; join key `(account,instrument,entry_time_utc,exit_time_utc,entry_price,exit_price,qty)`; never assume 1 CSV row == 1 md row.
3. **`reported_net_usd` vs `computed_net_usd` per session window.** X2: 07-27_0815 52 time-rows sum to $956.68 but file reports +$982.04 (delta $25.36). Store both and a `reconciliation_delta_usd`; migration does not "fix" the report.
4. **`trade_seq` preserves source numbering (including cross-file continuation).** X3: 07-28 S2 continues numbering 6–16 after S1 1–5. Store original trade number/text id to avoid collapsing distinct windows.

## 6. Measurements — each with the exact command

| # | Claim | Exact command | Result |
|---|---|---|---|
| M-X1a | CSV schema/size (one opened + all counted) | `cd "E:/1TradingApp/TradingTools/miniend/TradingWorkflow" && head -3 "Old TradingSessons/NinjaTrader Grid 2026-08-07 03-09 AM.csv" && echo "===" && wc -l "Old TradingSessons/"*.csv` | 24-col header (`Trade number,Instrument,Account,Strategy,Market pos.,Qty,Entry price,Exit price,Entry time,Exit time,Entry name,Exit name,Profit,Cum. net profit,Commission,Clearing Fee,Exchange Fee,IP Fee,NFA Fee,MAE,MFE,ETD,Bars,` trailing empty). 6 files, 394 lines total (13,11,111,100,138,21). |
| M-X1b | CSV is fill export with wider scope than md slice | `cd ... && python -c "import csv; rows=list(csv.DictReader(open('Old TradingSessons/NinjaTrader Grid 2026-08-07 03-09 AM.csv',encoding='utf-8-sig'))); print('cols=',len(rows[0].keys())); print('total_rows=',len(rows)); print('first_entry=',rows[0]['Entry time'],'last_entry=',rows[-1]['Entry time']); ... profit_sum ..."` | cols=24, total_rows=110, first_entry=7/29/2026 6:12:02 PM, last_entry=7/29/2026 7:23:09 AM, profit_sum=$2912.40. US 08-07 CSV has 21 rows; first row `21 Short 27831.75 27827.00 7/29/2026 9:25:00 AM 9:26:35 AM $89.84 MAE $105 MFE $235`. Confirms fills/fees/MAE/MFE/ETD present; scope != one md session. |
| M-X2a | 07-27_0815 trade rows counted by time-row pattern | `cd ... && python - <<'PY' ... re.findall(r'^\|\s*\*?\*?(\d+)\*?\*?\s*\|\s*\*?\*?\d{2}:\d{2}:\d{2}', text, re.MULTILINE) ... PY` | 52 time-rows (`first=1..3,last=50..52`). |
| M-X2b | 07-27_0815 reported total vs sum of row P&L | same python script extracting P&L cell per trade row; also `re.search(r'\*\*Net P&L\*\* ...')` | `trade_rows_found=52`, `sum=956.68`, `reported=+$982.04`, delta = -$25.36 (reported minus sum). |
| M-X2c | Tick/point formula matches S2 oracle on sampled rows | `cd ... && python - <<'PY'` (rows R1/R12/R14/R40/R52: `calc = pts*20 - 5.16`) | All 5 match exactly (`104.84, 4.84, -615.16, -35.16, 59.84`). Confirms old model uses same 20*points-5.16 (commission included) formula; "Ticks" column is points. |
| M-X2d | 08-07 Session1 internal sign inconsistency (md) | manual check from allowed file `Feedback/2026-08-07_NQ_Session1.md` table rows 3-4: `Trade 3 long 27808.50→27822.75 Pts -14.25 Net P&L $279.84`; `Trade 4 long 27799.50→27822.75 Pts -23.25 Net P&L $459.84` | Move is +14.25/+23.25 pts for long; `14.25*20-5.16=279.84`, `23.25*20-5.16=459.84` matches P&L but sign column is wrong. P&L USD is internally consistent; pts sign is not. |
| M-X3a | 07-28 Session1/2 windows and overlap | `cd ... && echo "---S1---" && grep -oE '^\|\s*[0-9]+\s*\|\s*[0-9]{2}:[0-9]{2}:[0-9]{2}' Feedback/2026-07-28_NQ_Session1.md && echo "---S2---" && grep -oE '^\|\s*[0-9]+\s*\|\s*[0-9]{2}:[0-9]{2}:[0-9]{2}' Feedback/2026-07-28_NQ_Session2.md && echo "---S1-tail---" ... tail -3 && echo "---S2-tail---" ... tail -3` | S1: 1-5 @ 06:51:39..07:20:59. S2: 6-16 @ 07:30:19..08:10:00. No time overlap; 9m20s gap; trade numbers continue across files. |
| M-X4a | Feedback prose size (Raccoon/Soft Paw/Lessons/Coaching sections) | `cd ... && python - <<'PY'` (scan Feedback/*.md, count lines/chars inside headings matching Raccoon|Soft Paw|Lessons|Coaching Takeaways|ROAST) | Per-file fb_lines/chars: (-2026-08-03 template 11/623, 07-27_Live 34/1855, 07-27_0815 47/2110, 07-28_S1 84/4788, 07-28_S2 739/27631, 08-07 75/3563, temp template 47/1046). TOTAL 1,037 lines / 41,616 chars; Feedback dir total 143,165 chars. |
| M-X4b | Raccoon Feedback heading presence | `cd ... && wc -c Feedback/*.md | tail -1 && echo "===" && grep -c 'Raccoon Feedback' Feedback/*.md && echo "===" && grep -rl 'Raccoon Feedback' Feedback/*.md | wc -l` | 143165 bytes total; 5 files contain "Raccoon Feedback" (10 occurrences). |
| M-X5 | Classifier/OpeningUS/event-list citations from reports | `cd ... && grep -rln 'event_phase\|OpeningUS\|event-list' Feedback/ "Trading sessons/" | head -20` | Matches only inside `Trading sessons/` (`event_phase_classifier_plan.md`, `event_phase_classifier_status.md`, `Trading sessons/findings/SESSION_STATUS.json`). No Feedback/ report cites these names. |
| M-X6 | No-trade/index/tooling files (manifest-grounded) | `cd "E:/1TradingApp/TradingTools v2/pre_approved_plans" && python - <<'PY'` manifest rows where trd==0 and tab==0 (or no trade content): print file,H2,trd,tab | Candidates: OpeningUS.md (H2=6,trd=0,tab=0), Trading_Index.md (4,0,0), event-list.md (3,0,0), event_phase_classifier_status.md (5,0,0), event_phase_classifier_plan.md (4,0,0). Also template-like low-trade files visible in manifest: (-2026-08-03 template (7,1,1), 08-010/08-10_MID same hash, temp GenTemplate (3,2,2)). |

## 7. Open decisions + recommendation (+ rejected alternative)

| # | Decision | Recommendation | Rejected alternative |
|---|---|---|---|
| D1 | How to treat CSV vs md when they disagree (X1) | Treat **CSV as authoritative for fill facts** (entry/exit time/price, MAE/MFE/ETD, fees, profit) and **md as authoritative for session boundary, narrative, rule IDs, lessons**. Import CSV to raw fills table; link md trade rows by join key + manual-review queue for unmatched rows. | Rejected: "CSV or md is authoritative wholesale" — CSV scope is wider (110 rows vs 12-trade session slice) and md carries rule/lesson data CSV lacks. |
| D2 | 07-27_0815 row-count / total mismatch (X2) | Preserve reported total as `reported_net_usd` and computed sum as `computed_net_usd`; flag $25.36 delta for human review; do not silently "fix". Also use 52 time-rows as the row extraction target for this file (manifest tab=35 is not a safe oracle). | Rejected: overwrite reported total with recomputed sum — destroys auditability and hides the source inconsistency. |
| D3 | 07-28 Session1/Session2 container (X3) | One 07-28 day file with two `session_window` records (06:51:39–07:20:59, 07:30:19–08:10:00), preserving original trade_seq 1-5/6-16. | Rejected: merge into one undifferentiated window — loses the 9m20s gap and makes replay/audit ambiguous; also rejected: keep as two unrelated day files (contradicts S2 day-container principle). |
| D4 | Prose block J handling (X4) | Extract rule-violation tables / lesson-rule mappings / trade-group causality into `D-EVIDENCE-DB` (or structured lesson rows) before dropping prose; keep only IDs/links in report body. | Rejected: drop J wholesale as decoration — loses rule-violation evidence (e.g. 07-27_0815 rule-violation table, 08-07 group lesson) that is not fully represented in A-F fields. |
| D5 | Trading_Index.md + event-list/classifier docs (X6) | `Trading_Index.md` -> `D-GUIDANCE` only after stripping/fixing stale R-EXIT-01 reference (or retire); `event-list.md` + classifier plan/status -> `D-LIVE-TOOLING` with code. | Rejected: archive index/tooling docs with session reports — index becomes a stale ghost and tooling docs get separated from code. |

## 8. Risks

- **R1 (load-bearing): CSV/md join ambiguity.** X1 shows CSV exports cover wider time/account scope than a session md (110 rows, $2912.40 profit sum, times spanning 7/29/2026 7:23:09 AM–6:12:02 PM in one export) while md is a curated session slice. A naive "import CSV as the session" will pollute session totals; a naive "ignore CSV" loses MAE/MFE/ETD/fee fidelity. Mitigation: raw `fills_raw` table + explicit join keys + unmatched-row report.
- **R2 (second-order): arithmetic/sign drift hides bad data.** X2 shows 07-27_0815 reported-vs-sum delta ($25.36) and 08-07 has pts-sign errors while P&L USD matches the move. Migration that trusts pts/sign or auto-recomputes totals can silently rewrite history. Mitigation: store reported + computed + delta; P&L USD authoritative.

## 9. What this version does differently vs P2_S4_FINAL, P3_S4_DATA and raccoon — numbered, naming the ban item each is NOT

1. **X1 — maps the raw NinjaTrader CSV layer (NOT A1-A10).** Measured 6 CSVs/394 lines, 24-column NinjaTrader fill schema, 110-row sample with MAE/MFE/ETD/fees/profit sum $2912.40; concludes CSV is fill-fact authority but not 1:1 with md session slices (join required). P2_S4 says "CSVs → D-EVIDENCE-DB flatten" without schema/authority rule; P3 doesn't inspect CSVs.
2. **X2 — verifies old-report arithmetic against S2 formula and finds reconciliation drift (NOT A3, NOT A7).** A3/A7 say P3 oracle is fictional; X2 adds new evidence: 07-27_0815 has 52 time-rows summing $956.68 vs reported $982.04 (delta $25.36), sampled rows match `20*points-5.16` exactly, and 08-07 has pts-sign errors while P&L USD is correct. This defines migration reconciliation rules, not the oracle-count correction.
3. **X3 — explains why 07-28 is one day file by sequence continuity (NOT A2).** A2 is about 07-27 two-session split; X3 measures 07-28 S1 06:51:39–07:20:59 (1-5) and S2 07:30:19–08:10:00 (6-16), 9m20s gap, continuous numbering. Supports one day container but for a different reason than P3's generic "one day file per date".
4. **X4 — quantifies J/prose cost and shows it contains rule evidence (NOT A4).** A4 identifies dual encoding; X4 measures prose volume (1,037 lines / 41,616 chars, 29% of Feedback chars) and flags that rule-violation/group-lesson evidence inside J would be lost by wholesale drop. Proposes extract-then-drop.
5. **X5 — measures citation surface for classifier/OpeningUS/event-list (NOT A5, NOT A10).** A5/A10 assign destinations; X5 adds a citation measurement: no Feedback/ report references `event_phase|OpeningUS|event-list` (matches only inside Trading sessons/ classifier/status/json). This lowers orphan-citation risk for reports but confirms tooling extraction still needed.
6. **X6 — classifies the no-trade index/tooling docs (NOT A8, NOT A10).** A8 notes misspelled dir and A10 classifies OpeningUS; X6 classifies remaining no-trade files from manifest (Trading_Index.md -> D-GUIDANCE/retire after stale R-EXIT-01 audit; event-list.md + classifier plan/status -> D-LIVE-TOOLING) with manifest H2/trd/tab evidence.

## REVIEW

DONE: Wrote S4_OLDMODEL_v2 proposal with 9 sections + REVIEW; answered X1-X6 (6 items) with commands. No corpus files read beyond the 7 allowed; all other evidence via grep/python/wc/head.
WORK:
- Read allowed 7 files (format, manifest, P2, P3, raccoon proposal, 08-07 full, 07-27_0815 L1-60/L200-224) and ran X1-X6 measurements.
- Measured NinjaTrader CSV layer (schema/rows/scope) and old-model arithmetic/sign drift; measured 07-28 window continuity; quantified prose block size; checked classifier citations.
- Wrote plan-only proposal with DB-first gates and reconciliation deltas.
DEFERRED:
- Did not reconcile every CSV row to every md row (needs join implementation; only schema/scope measured).
- Did not verify 08-10 pair md5s directly (ban A1 already covers triple; other 08-10 hashes are in manifest but not re-verified by me).
- Did not inspect the 4 .py classifier scripts beyond manifest/dir context (would require reading files outside the 7; classified by name/location/citation grep only).
FILES:
- TradingTools v2/pre_approved_plans/model_proposals/Proposals_S4/tinsel-alpha/S4_OLDMODEL_v2.md
VERIFIED:
- X1 CSV schema+count: `cd "E:/1TradingApp/TradingTools/miniend/TradingWorkflow" && head -3 "Old TradingSessons/NinjaTrader Grid 2026-08-07 03-09 AM.csv" && echo "===" && wc -l "Old TradingSessons/"*.csv` -> 24-col header; 6 files total 394 lines.
- X1 CSV scope/profit sum: python csv.DictReader on 08-07 03-09 AM.csv -> cols=24 rows=110 first_entry=7/29/2026 6:12:02 PM last_entry=7/29/2026 7:23:09 AM profit_sum=2912.40.
- X2 07-27_0815 row sum: python regex time-row+P&L parse -> 52 rows, sum=956.68, reported=+$982.04 (delta -$25.36).
- X2 formula: python sample calc `pts*20-5.16` for R1/R12/R14/R40/R52 -> all exact matches.
- X2 sign inconsistency: inspected allowed 08-07 table rows 3/4 (long 27808.50->27822.75 pts shown -14.25 but P&L $279.84; long 27799.50->27822.75 pts -23.25 but P&L $459.84) -> P&L matches move, pts sign wrong.
- X3 07-28 windows: grep time rows on Session1/Session2 -> S1 06:51:39-07:20:59 trades 1-5; S2 07:30:19-08:10:00 trades 6-16; no overlap, 9m20s gap.
- X4 prose size: python heading-block scan over Feedback/*.md -> 1037 fb_lines / 41616 fb_chars; total Feedback 143165 chars; 5 files contain "Raccoon Feedback".
- X5 citations: `grep -rln 'event_phase\|OpeningUS\|event-list' Feedback/ "Trading sessons/" | head -20` -> only Trading sessons/event_phase_classifier_{plan,status}.md and Trading sessons/findings/SESSION_STATUS.json.
- X6 no-trade candidates: manifest rows show OpeningUS (H2 6 trd0 tab0), Trading_Index (4,0,0), event-list (3,0,0), classifier_status (5,0,0), classifier_plan (4,0,0).
UNCERTAIN:
- 07-27_0815 delta ($25.36) source is unknown (rounding/omitted row/fee treatment) — needs row-by-row reconciliation against CSV fills.
- CSV timestamps are US-locale with no TZ in header; mapping to UTC session windows needs explicit timezone assumption (likely ET for US grids, but not proven here).
- Manifest `tab` count for 07-27_0815 is 35 while time-row grep finds 52; I used the 52 time-rows (visible in file) but did not re-derive manifest's counting rule.
NEXT:
- Human/coordinator: review X1 join key + X2 reconciliation policy; then run G1-G3 measurements on full corpus and build a CSV↔md reconciliation script before any migration.
