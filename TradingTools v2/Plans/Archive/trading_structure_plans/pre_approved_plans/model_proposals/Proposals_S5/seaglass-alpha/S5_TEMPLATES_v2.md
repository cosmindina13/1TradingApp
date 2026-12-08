# Seaglass Alpha S5 Proposal — TEMPLATES+SCRIPTS v2

> Author: seaglass-alpha (subagent) · Date: 2026-12-07 · Section: S5 TEMPLATES+SCRIPTS
> Basis: P2_S5_FINAL.md, P3_S5_DATA.md, raccoon S5_TEMPLATES_v2.md (ban A), tinsel-alpha S5_TEMPLATES_v2.md (ban B), `session_startup.py` lines 60-150, `temp-2026-08-02_NQ_Session GenTemplate .md` (full), live DB schema query.
> Rule: **plans only** — no file moved, no DB written. No file content deleted.

---

## 1. The artefact census (templates + scripts, measured)

### Scripts (`TradingWorkflow/Trading sessons/query-ai-scripts/` — misspelled/space; S4/S5 folder collision is ban A1, not re-decided)

| Script | Lines (wc -l) | Notes |
|---|---:|---|
| `_raccoon_query.py` | 404 | live tool per A2 (17 skill refs / 0 code callers — ban A) |
| `session_startup.py` | 277 | live tool per A2 |
| `chunk_writer.py` | 223 | dead per A3 |
| `benchmark_subagent.py` | 138 | dead per A3 |
| `TOOL-ISSUES.md` | 164 | issue ledger |
| **Total py** | **1042** | |

Cmd: `cd "E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts" && wc -l _raccoon_query.py session_startup.py chunk_writer.py benchmark_subagent.py TOOL-ISSUES.md`

### Templates / template-like artefacts

| Artefact | Lines (wc -l) | Kind |
|---|---:|---|
| `TradingWorkflow/Feedback/temp-2026-08-02_NQ_Session GenTemplate .md` | 131 | richest per-trade template (U2 target) |
| `scripts/testing_trading-11_25/template_11_25_session.md` | 60 | 4-doc session skeleton |
| `TradingWorkflow/Feedback/(-2026-08-03_NQ_template.md` | 147 | session template (S4-owned triple, ban A5) |
| `scripts/testing_trading-11_24/11-24_trading_prep_9_10am.md` | 24 | pre-session prep (prose, no schema) |
| `scripts/testing_trading-11_25/template_NQ_EU_patterns.md` | 367 | pattern schema + events/aggregates |
| `scripts/testing_trading-11_25/template_NQ_EU_session.md` | 166 | filled 08-10 report named template (ban A4) |
| `scripts/docs/SECTION_TEMPLATE.md` | 178 | section-authoring template (ban A6) |

Cmd: `cd "E:/1TradingApp/TradingTools/miniend" && wc -l "TradingWorkflow/Feedback/temp-2026-08-02_NQ_Session GenTemplate .md" "scripts/testing_trading-11_25/template_11_25_session.md" "TradingWorkflow/Feedback/(-2026-08-03_NQ_template.md" "scripts/testing_trading-11_24/11-24_trading_prep_9_10am.md" "scripts/testing_trading-11_25/template_NQ_EU_patterns.md" "scripts/testing_trading-11_25/template_NQ_EU_session.md" "scripts/docs/SECTION_TEMPLATE.md"`

**DB (actual schema verified):** `bars_1min` columns = `instrument, bucket, open, high, low, close, volume, vwap, buy_volume, sell_volume, delta, cvd, trade_count, large_trade_count, large_trade_volume, max_trade_size, bid_price_0, ask_price_0, spread, spread_bps, weighted_mid, bid_depth_0_5, ask_depth_0_5, book_imbalance_0_5, liquidity_score_0_10, vwap_dev_bps` (27 cols). Range present: NQ 2026-07-30 05:00:00 → 2026-11-27 18:15:00, 22984 rows. (Cmd in §6.)

---

## 2. What dies / merges / moves

Cites ban A/B; no re-proposal.

| Item | Disposition | Depends on |
|---|---|---|
| `query-ai-scripts/` (4 py + TOOL-ISSUES) | MOVE as unit to `D-LIVE-TOOLING` (ban A1/A7) | S5-G0 before S4 archive sweep |
| `_raccoon_query.py`, `session_startup.py` | KEEP in `D-LIVE-TOOLING`, fix in place (ban A2) | G1 census gate |
| `chunk_writer.py`, `benchmark_subagent.py` | REMOVE (ban A3) | G1 then G2 |
| `TOOL-ISSUES.md` | KEEP consolidated in `D-LIVE-TOOLING`; add closure/process note (U5) | G2/G3 |
| `template_NQ_EU_session.md` | DELETE NAME, keep content as 08-10 report (ban A4) | G6 |
| `(-2026-08-03_NQ_template.md` | S4-OWNED, cite only (ban A5) | G6 |
| `temp-2026-08-02...` + `template_11_25_session.md` skeleton | MERGE into ONE `session_template.md` in `D-SESSION-TEMPLATE` | G4; U2 matrix defines required fields |
| `template_NQ_EU_patterns.md` | KEEP schema+heuristics; aggregates DB-ONLY (ban B T4 handled) | G5 |
| `11-24_trading_prep_9_10am.md` | KEEP as `pre_session_prep.md` (separate prose doc type, U6) | G4 |
| `SECTION_TEMPLATE.md` | KEEP in `D-GUIDANCE` (ban A6) | no move |

---

## 3. The label vocabulary (cite locked destinations only)

Locked labels cited only: `D-LIVE-TOOLING`, `D-SESSION-TEMPLATE`, `D-GUIDANCE`, `D-EVIDENCE-DB`, `D-RULES`. No new labels.

---

## 4. Migration order with gates

| Gate | Step | Pass condition |
|---|---|---|
| **S5-G0** | Resolve folder collision (ban A1) | `query-ai-scripts/` moved as unit to `D-LIVE-TOOLING`; S4 archive excludes it |
| **S5-G1** | Removal census (ban A2) | For every script: code callers + skill refs recorded; no call-graph-only deletion |
| **S5-G2** | Remove 2 dead scripts (ban A3) | `chunk_writer.py`, `benchmark_subagent.py` removed; TOOL-ISSUES updated |
| **S5-G3** | Fix 2 live scripts in place | T1 overnight naming resolved (ban B); stale literals parameterized (T2); session_startup prev_session naming fixed (lines 60-79 show copy); SQL/f-string risk addressed per P3 |
| **S5-G4** | Merge session templates | ONE `session_template.md` built using U2 field×source matrix; every numeric field carries unit + source class (per A8 fields `db_derivable`/`units` already owned by raccoon — not re-proposed); 6 standing rules disposition follows U3 classification; prep stays separate prose (U6) |
| **S5-G5** | Pattern schema reconcile + extract | PHASE_* vocabulary reconciled (T4) and join key to R-SESSION-* defined or explicitly absent (U4) |
| **S5-G6** | Name-deaths | template_NQ_EU_session name removed (A4); 08-03 triple cited to S4 (A5) |

**Hard rule (carried, ban B): S5-G1 before S5-G2.**

---

## 5. Field dictionary — U2 FIELD×SOURCE MATRIX (priority deliverable)

This is the build spec for the merged `session_template.md` per-trade Result block. Source classes: **DB-derivable** (computable from `bars_1min` given known inputs), **TRADER-AUTHORED** (only trader/journal knows), **UNRECOVERABLE** (cannot be reproduced from DB after the fact if not captured). DB cols available (verified): `instrument,bucket,open,high,low,close,volume,vwap,buy_volume,sell_volume,delta,cvd` (+ 15 more microstructure cols).

### A. Per-trade Result block (`temp-2026-08-02` §3 "Trade Details") — required fields

| # | Field (template label) | Example/value form | Source class | Derivation / caveat (bars_1min) |
|---|---|---|---|---|
| F1 | **Entry** (price + timestamp) | `XXXX.XX at HH:MM:SS UTC` | TRADER-AUTHORED | Actual fill price/time not in bars. DB has 1-min OHLC buckets only; cannot prove fill inside bar. |
| F2 | **Exit** (price + timestamp) | `XXXX.XX at HH:MM:SS UTC` | TRADER-AUTHORED | Same as F1. |
| F3 | **Direction / setup name** (Trade header) | `[Direction] NQ @ [Setup Name]` | TRADER-AUTHORED | Intent/strategy label; no DB field. |
| F4 | **Duration** | `XX seconds` | DB-derivable *from F1/F2* | `exit_ts - entry_ts` once trader provides timestamps; not derivable from DB alone. |
| F5 | **P&L** | `$XXX.XX` | TRADER-AUTHORED / external | Needs fill prices, side, contract multiplier, fees/commission. bars_1min has no position/fill/fee data. |
| F6 | **Exit reason** | `Target1 / Stop1 / Close / Stop` | TRADER-AUTHORED | Order/decision intent; not in bars. |
| F7 | **MAE** | `$XXX.XX (X.XX ticks)` | DB-derivable *from F1,F2,F3* (approx) | Needs entry, exit window, direction. Use `MIN(low)`/`MAX(high)` over buckets between entry/exit for adverse extreme at 1-min granularity. **Approx only:** intra-minute excursion missed (1-min bars store minute high/low but not tick path/order). At 15-sec granularity would be finer; if 15-sec bars not stored for a date, intra-15-sec excursion is unrecoverable. Also unit conversion (ticks↔$) requires contract spec (NQ $5/pt, 0.25 tick) — trader/external constant, not in DB. |
| F8 | **MFE** | `$XXX.XX (X.XX ticks)` | DB-derivable *from F1,F2,F3* (approx) | Same as F7, favorable extreme (`MAX(high)` for long / `MIN(low)` for short). Same 1-min granularity caveat. |
| F9 | **ETD** | `XX.XX seconds` | AMBIGUOUS / partially DB-derivable | Label ambiguous in template (no definition). If "elapsed time to drawdown/MAE": needs MAE timestamp; 1-min bars give bucket of extreme but not second-level timestamp. If seconds precision required → UNRECOVERABLE at 1-min; TRADER-AUTHORED unless defined as bucket delta. |
| F10 | **Violated** | `[Rule IDs]` | TRADER-AUTHORED | Rule judgement; may be assisted by checks but not DB-derivable as stored. |
| F11 | **What Actually Happened** | narrative | TRADER-AUTHORED | Free text. |

### B. Per-trade scorecard / summary fields in same Result area

| # | Field | Source class | Caveat |
|---|---|---|---|
| F12 | Prediction scorecard Outcome (`✅/❌/⚠️`) | TRADER-AUTHORED | Human judgement vs prediction. |
| F13 | Prediction Type (Direction/Confirmation/Level/Time/Microstructure/Volatility) | TRADER-AUTHORED | Classification. |
| F14 | P&L Impact (scorecard) | TRADER-AUTHORED / external | Same as F5. |
| F15 | Worst? flag | TRADER-AUTHORED | Judgement. |
| F16 | Session summary Pts / Net P&L / Duration totals | DB-derivable *from F1,F2,F5,F4* | Arithmetic once trade rows known; not DB-alone. |

### C. Pre-session fields referenced by template (DB-derivability check, because they feed trade context)

| # | Field | Source class | bars_1min derivation |
|---|---|---|---|
| P1 | Overnight High/Low/Range | DB-derivable (definition-dependent) | `MAX(high),MIN(low)` over chosen window. **But window is ambiguous** (T1 ban B: same-day pre-07:00 vs prev-day full). Derivable only after window is named. |
| P2 | Yesterday's High/Low | DB-derivable | `MAX(high),MIN(low)` where `date(bucket)=prev_date`. |
| P3 | VWAP | DB-derivable (anchor-dependent) | `vwap` column exists; anchor/time must be specified (T1). |
| P4 | Current price zone / price at open | DB-derivable | `open/close` from first/selected bucket. |
| P5 | Nearest S/R | PARTIAL / TRADER-AUTHORED | Can compute round numbers from price (session_startup does); "nearest S/R" as trading level is judgement. |
| P6 | Market regime (Trending/Ranging/Transition) | PARTIAL / DB-derivable with formula | session_startup computes simplified ADX from 14 closes (lines 104-144) but marks it simplified/not comparable (P3 §5); reproducible only if formula versioned. |
| P7 | Volume/delta confirmation | DB-derivable | `volume, buy_volume, sell_volume, delta, cvd` exist in bars_1min. |

### D. U2 matrix conclusion (the spec)

- **DB can supply (given entry/exit/direction inputs):** MAE/MFE approximations at 1-min bar granularity, duration arithmetic, pre-session OHLCV/VWAP/delta context, round-number levels. 
- **DB cannot supply:** actual fills (entry/exit price+time), P&L dollars, exit reason, rule violations, scorecard judgements, narrative, ETD-at-second precision.
- **Unrecoverable after the fact if not captured:** exact fill timestamps/prices, true intra-minute MAE/MFE/ETD, commission/fee-adjusted P&L, trader intent (exit reason, violated rules).
- **Granularity caveat (dispatch example confirmed):** "Exit Quality Score = (exit−entry)/(high−entry)" would be DB-derivable at 1-min only if entry/exit/high are known and 1-min high is accepted as proxy; impossible at 15-sec precision when only 1-min stored. Same applies to MAE/MFE/ETD second precision. Template must declare granularity + source class per field (raccoon A8's `db_derivable`/`units` fields are the carrier — cited, not re-proposed).

**No field changes proposed beyond citing A8 (`db_derivable`, `units`) and B7 fields as already-owned; U2 supplies the matrix those fields must cover.**

---

## 6. Measurements — each with the exact command

| # | Claim | Command | Result |
|---|---|---|---|
| M1 | Script line counts 404/277/223/138/164 (total 1206 incl TOOL-ISSUES; 1042 py only) | `cd "E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts" && wc -l _raccoon_query.py session_startup.py chunk_writer.py benchmark_subagent.py TOOL-ISSUES.md` | as shown |
| M2 | Template line counts 131/60/147/24/367/166/178 | `cd "E:/1TradingApp/TradingTools/miniend" && wc -l "TradingWorkflow/Feedback/temp-2026-08-02_NQ_Session GenTemplate .md" "scripts/testing_trading-11_25/template_11_25_session.md" "TradingWorkflow/Feedback/(-2026-08-03_NQ_template.md" "scripts/testing_trading-11_24/11-24_trading_prep_9_10am.md" "scripts/testing_trading-11_25/template_NQ_EU_patterns.md" "scripts/testing_trading-11_25/template_NQ_EU_session.md" "scripts/docs/SECTION_TEMPLATE.md"` | 1073 total |
| M3 | `bars_1min` real schema (27 cols) includes dispatch-named 12 plus microstructure cols | `cd "E:/1TradingApp" && "C:/Users/cosmin/AppData/Local/hermes/hermes-agent/venv/Scripts/python.exe" -c "import duckdb; con=duckdb.connect('TradingTools/data/replaydata.duckdb', read_only=True); print(con.execute(\"SELECT column_name, data_type FROM information_schema.columns WHERE table_name='bars_1min' ORDER BY ordinal_position\").fetchall()); print(con.execute(\"SELECT instrument,min(bucket),max(bucket),count(*) FROM bars_1min GROUP BY 1\").fetchall()); con.close()"` | 27 cols listed; NQ 2026-07-30 05:00:00→2026-11-27 18:15:00, 22984 rows |
| M4 (U1) | MAE/MFE/P&L/Ticks unit/shape drift across 3 templates | `cd "E:/1TradingApp/TradingTools/miniend" && grep -n "MAE\|MFE\|Ticks\|P&L\|Net" "TradingWorkflow/Feedback/temp-2026-08-02_NQ_Session GenTemplate .md" | head -20` ; same for `scripts/testing_trading-11_25/template_11_25_session.md` ; same for `"TradingWorkflow/Feedback/(-2026-08-03_NQ_template.md"` | temp: `MAE: $XXX.XX (X.XX ticks)`, `MFE` same, `P&L $XXX.XX`, `Pts/Net P&L`. 08-03: `P&L +$X.XX`, `MAE $X (X ticks)`, `MFE $X (X ticks)`, also `$ bled` col. 11-25: only `Net P&L / Win rate / Avg win-loss` and cluster `Net W/L`; **no MAE/MFE/Ticks/Duration/Exit reason fields**. |
| M5 (U3) | 6 standing rules text (template_11_25_session.md:55-61) | `cd "E:/1TradingApp/TradingTools/miniend" && grep -B2 -A8 "Standing rule" "scripts/testing_trading-11_25/template_11_25_session.md" | head -30` | 6 rules captured verbatim (see §9/U3). |
| M6 (U4) | PHASE_* vocabulary present (20 tokens) vs R-SESSION-* (3 IDs) — no shared namespace | `cd "E:/1TradingApp/TradingTools/miniend" && grep -rhoE 'PHASE_[A-Z_0-9]+' scripts/testing_trading-11_25/template_NQ_EU_patterns.md | sort | uniq -c | head -20` ; `grep -ohE 'R-SESSION-[0-9]+' TradingWorkflow/TradingRuleBook.md | sort -u | head -20` | PHASE_*: 20 distinct tokens (PHASE_A_AVGVOL..PHASE_D_RECOVERED_BY_07_30). R-SESSION-*: R-SESSION-01,02,03 only. Zero lexical overlap. |
| M7 (U5) | TOOL-ISSUES ledger scope | `cd "E:/1TradingApp/TradingTools/miniend" && grep -nE '^#|^\*\*|^- ' "TradingWorkflow/Trading sessons/query-ai-scripts/TOOL-ISSUES.md" | head -40` (+ full read 164 lines earlier) | 9 issues visible (#1-#7,#10,#11), 0 closed markers; #1/#7 name chunk_writer; #3/#4/#11 operational for running scripts; no issue documents overnight-window mismatch (T1) or stale hardcoded levels (T2). |
| M8 (U6) | Prep template is 24 lines, no table/schema rows | `cd "E:/1TradingApp/TradingTools/miniend" && wc -l "scripts/testing_trading-11_24/11-24_trading_prep_9_10am.md" && echo "===" && grep -n "^|" "scripts/testing_trading-11_24/11-24_trading_prep_9_10am.md" | head -10` | 24 lines; no `|` rows. |
| M9 | session_startup.py prev_session copies overnight (lines 77-79) and overnight = prev calendar day (lines 60-75) | `read session_startup.py lines 60-150` | line 66: `date(bucket) = '{prev_date}'` for "overnight"; lines 77-79: `prev_session_high/low = overnight_high/low`. Confirms T1 mechanism (not re-proposed). |

---

## 7. Open decisions + recommendation (+ rejected alternative)

| # | Decision | Recommendation | Rejected alternative |
|---|---|---|---|
| D1 | U2: MAE/MFE/ETD precision contract | Declare MAE/MFE as **1-min bar approximation** when source is `bars_1min` (`high`/`low` per bucket), with `granularity=1min` and `approx=true`; require 15-sec source only if stored. ETD must be defined (seconds-to-MAE vs other) or dropped from required fields. | Store MAE/MFE/ETD as exact seconds/ticks with no granularity label — implies false precision and becomes unrecoverable/auditing poison. |
| D2 | U1: Unit normalization for P&L/MAE/MFE/Ticks | Pick one canonical storage unit per field in merged template: `pnl_usd` (USD, signed), `mae_usd` + optional `mae_ticks`, `mfe_usd` + optional `mfe_ticks`, `duration_sec`; require a conversion note (`NQ: 1 tick=0.25pt=$5.00`) in template header, not per-row prose. | Keep mixed `$X (X ticks)` free text — prevents aggregation (T6 gap) and repeats P3 §7 ambiguity. |
| D3 | U3: 6 standing rules disposition | Classify then route: (1) "flat is a position" = **(c) new rule candidate** (session-behavior constraint, mint R-*); (2) "Never average down / first stop = accept flip" = **(a) rulebook-adjacent** to R-MGMT/R-MISTAKE but not verbatim — mint explicit R-* or map; (3) "lower high+lower low = trend" = **(a) rulebook-adjacent** (R-LIQ-04/R-ENTRY-02 concept) — cite existing IDs after human confirm; (4) "3 layers agree" = **(c) new rule candidate** (entry model, not in rulebook); (5) "Need to recover = size to zero" = **(a/b)** adjacent to R-MISTAKE-04 tilt but different trigger — mint/merge deliberately; (6) Master table = **(c) new rule candidate** (volume-vs-price decision table, not in rulebook). No silent deletion. | Delete as "copies, cited by R-ID" (P2) without mapping — loses 5/6 unmapped operational rules (T5 evidence). |
| D4 | U4: PHASE_* ↔ R-SESSION-* join | Add explicit `session_phase` / `rule_phase` mapping field in pattern schema: PHASE_A-D are **event micro-phases** (pre-London build/resistance/selloff/recovery), R-SESSION-01..03 are **session-regime rules**. They are different vocabularies; no implicit join. Require a declared mapping table if join to rule violations is needed. | Assume names align because both contain "session/phase" — false join; blocks S3 evidence story. |
| D5 | U5: TOOL-ISSUES process | Add issue for "overnight window semantic mismatch (T1) + stale hardcoded defaults (T2)" before S5-G3; mark #1/#7 resolved-by-removal when chunk_writer removed (G2). Treat ledger as gate checklist, not prose. | Leave ledger as-is — known defects (T1/T2) remain undocumented in the same place ops looks. |
| D6 | U6: Prep doc shape | Keep pre-session prep as **prose checklist** (`pre_session_prep.md`), not a DB-shaped template. Minimum required header only: `Date, Instrument, Session, Prepared-by, Status`. No trade-field schema. | Force prep into session_template schema — adds empty trade/result fields to a pre-trade doc. |

---

## 8. Risks

- **R0 (load-bearing, carried from A1):** folder-level archive can kill live coach scripts. (ban A1/A2; not re-proposed.)
- **R1 (U2): False precision.** Merged template can claim MAE/MFE/ETD/P&L as exact when DB only yields 1-min approximations or nothing. Without source/granularity labels, historical sessions become unauditable.
- **R2 (U1): Unit drift blocks aggregation.** Mixed `$`/ticks/pts/Net across templates makes session totals and comparisons non-computable without manual conversion proof.
- **R3 (U3): Rule loss by "copy deletion".** 5/6 standing rules have no verified R-ID (T5); deleting them as duplicates discards unmapped operational rules.
- **R4 (U4): Broken evidence join.** PHASE_* event micro-phases and R-SESSION-* rule IDs share no vocabulary; pattern-log evidence cannot support rule-violation analysis without an explicit mapping.
- **R5 (U5 process): Known bug not in ledger.** T1 overnight mismatch is measured in code but not recorded in TOOL-ISSUES; fix can be "done" in chat and lost again.

---

## 9. What this version does differently vs P2_S5_FINAL, P3_S5_DATA, raccoon AND tinsel — numbered, naming the ban item each is NOT

Ban A (NOT re-proposed): A1 folder collision, A2 skill-ref removal test, A3 chunk_writer+benchmark dead, A4 EU_session md5=report, A5 08-03 triple S4-owned, A6 SECTION_TEMPLATE not session template, A7 D-LIVE-TOOLING, A8 `source_lines/source_path` + `db_derivable: bool` + `units` enum. Ban B (NOT re-proposed): T1 overnight two-range disagreement, T2 ~36 hardcoded literals, T3 TOOL-ISSUES tabulation, T4 pattern schema drift counts, T5 R-ID mapping 0/6, T6 field-union gap, G0-G6/S5-G1-before-G2.

1. **U2 — Field×source matrix for temp-2026-08-02 per-trade Result block (NEW, priority).** Built F1-F16/P1-P7 matrix classifying each field as DB-derivable / TRADER-AUTHORED / UNRECOVERABLE against real `bars_1min` schema (27 cols verified). Adds granularity caveat on actual fields: MAE/MFE DB-derivable only as 1-min bar approximation given entry/exit/direction; ETD second-precision unrecoverable at 1-min; P&L/exit reason/violations/fills trader-authored. NOT A8 (does not propose `db_derivable`/`units` fields again; supplies the matrix those fields must cover). NOT T6 (T6 listed union gaps; U2 classifies per-field computability against DB schema).
2. **U1 — Unit/shape consistency check across 3 templates (NEW).** Measured MAE/MFE/P&L/Net/Ticks presence and form: temp-08-02 uses `$XXX.XX (X.XX ticks)` and `Pts/Net P&L`; 08-03 uses `+$X.XX`, `$X (X ticks)`, `$ bled`; 11-25 has no MAE/MFE/Ticks/Duration/Exit reason in skeleton (only Net/W/L). Conclusion: no consistent unit contract; merged template needs conversion-proof rule. NOT T6 (gap list) and NOT A8 (field proposal).
3. **U3 — Standing-rule meaning classification (a/b/c) (NEW).** Classified the 6 rules by meaning: (1) flat-is-position=c new rule candidate; (2) no-average-down=a/b adjacent to R-MGMT/R-MISTAKE but unmapped; (3) lower-high/lower-low=a adjacent to R-LIQ-04/R-ENTRY-02 concept; (4) 3-layers=c new rule candidate; (5) need-to-recover=a/b adjacent to R-MISTAKE-04; (6) master volume table=c new rule candidate. NOT T5 (T5 measured R-ID mapping 0/6; U3 classifies semantics and disposition consequence).
4. **U4 — PHASE_* vs R-SESSION-* joinability (NEW).** Measured 20 PHASE_* tokens vs 3 R-SESSION-* IDs; zero lexical overlap. Pattern micro-phases (A-D build/resistance/selloff/recovery) and session-regime rules are different vocabularies; no join key exists, so pattern log cannot be joined to rule violations without explicit mapping. NOT T4 (T4 measured schema drift inside pattern file; U4 measures cross-vocabulary join).
5. **U5 — TOOL-ISSUES process/ranking delta (NEW).** Ranked impact on surviving tools (#4 venv, #11 WindowsApps stub operationally affect both surviving scripts; #3 affects invocation; #1/#7 only chunk_writer). Process finding: T1 overnight mismatch and T2 stale literals are live code defects but **absent from TOOL-ISSUES** (0 issues mention overnight/28621/prev_session). Known defects not ledgered = process gap. NOT T3 (T3 tabulated scope/closure counts; U5 adds surviving-tool impact ranking + missing-defect process finding).
6. **U6 — Prep template needs no trade schema (NEW).** `11-24_trading_prep_9_10am.md` is 24 lines, 0 table rows, prose plan. Recommendation: keep prose; add only minimal header (Date/Instrument/Session/Prepared-by/Status) if any structure is needed. NOT A6 (A6 was SECTION_TEMPLATE category; U6 concerns prep doc type).

## REVIEW

DONE:
- Read dispatch + 7 required files (P2_S5_FINAL, P3_S5_DATA, raccoon S5, tinsel S5, session_startup.py:60-150, temp-2026-08-02 full) and produced proposal.

WORK:
- Built U2 field×source matrix (F1-F16 per-trade/result + P1-P7 pre-session) against verified `bars_1min` schema (27 cols). 
- Measured U1 unit/shape drift across 3 templates; U3 classified 6 standing rules (a/b/c); U4 checked PHASE_* (20) vs R-SESSION-* (3) joinability (no overlap); U5 ranked TOOL-ISSUES by surviving-tool impact and identified missing T1/T2 ledger entries; U6 confirmed prep is 24-line prose with no tables.
- Confirmed script/template line counts and session_startup.py overnight/prev_session copy mechanism.

DEFERRED:
- Did not re-measure raccoon A2 skill-ref count locally (ban A acknowledges it; local skill path not required by dispatch). 
- Did not run DB query to compute a sample MAE/MFE from bars_1min (would require picking a real trade window; matrix states derivability/approximation rule instead). 
- Did not read `_raccoon_query.py`/chunk_writer/benchmark (dispatch forbid).

FILES:
- `TradingTools v2/pre_approved_plans/model_proposals/Proposals_S5/seaglass-alpha/S5_TEMPLATES_v2.md`

VERIFIED:
- M1 scripts: `wc -l _raccoon_query.py session_startup.py chunk_writer.py benchmark_subagent.py TOOL-ISSUES.md` → 404/277/223/138/164 (1042 py).
- M2 templates: `wc -l ...` → 131/60/147/24/367/166/178 (1073 total).
- M3 DB schema/range: python duckdb (read_only, TradingTools/data/replaydata.duckdb) → 27 cols incl instrument,bucket,open,high,low,close,volume,vwap,buy_volume,sell_volume,delta,cvd,...; NQ 2026-07-30 05:00:00→2026-11-27 18:15:00, 22984 rows.
- M4 U1: grep MAE/MFE/Ticks/P&L/Net across temp-08-02, template_11_25, 08-03 template → unit/field-shape drift as recorded.
- M5 U3: grep Standing rules in template_11_25_session.md → 6 rules verbatim.
- M6 U4: `grep -rhoE 'PHASE_[A-Z_0-9]+' ... | sort|uniq -c` → 20 tokens; `grep -ohE 'R-SESSION-[0-9]+' TradingRuleBook.md | sort -u` → R-SESSION-01..03 only.
- M7 U5: TOOL-ISSUES grep/read → 9 issues #1-7,#10,#11, no closed markers; no overnight/28621/prev_session issue entry.
- M8 U6: `wc -l` + `grep -n "^|"` on prep file → 24 lines, 0 table rows.
- M9: read session_startup.py:60-150 → overnight queried from prev_date (L66), prev_session_high/low copied from overnight (L77-79).

UNCERTAIN:
- ETD meaning in temp-08-02 is not defined in-file ("Elapsed Time to Drawdown"?); classified ambiguous.
- Whether 15-sec bars exist for relevant dates was not queried (dispatch allowed grep/DB but priority was matrix); granularity caveat stated conditionally.
- Standing-rule R-ID adjacency (U3) is semantic judgment from grep evidence + rule names; human confirmation needed before mint/merge.

NEXT:
- Use U2 matrix as the field contract for S5-G4 template merge; decide D1-D3 (granularity, units, standing-rule routing) before writing merged template.
- Add T1/T2 to TOOL-ISSUES and execute S5-G0/G1 before any deletion (ban A1/A2/A3).