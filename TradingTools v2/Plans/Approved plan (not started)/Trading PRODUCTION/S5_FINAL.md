# S5 CONSOLIDATED v3 — FINAL BUILDABLE PLAN (iteration 3: FINAL)

> Author: hy4-flash (iteration-3 worker) · Date: 2026-12-07 · Section: S5 TEMPLATES+SCRIPTS
> Basis: `S5_CONSOLIDATED_v1.md`, `S5_CONSOLIDATED_v2.md`, `P2_S5_FINAL.md`, `P3_S5_DATA.md`,
> and the four proposals (raccoon v2, seaglass v2, tinsel v3_FULL, hy4 v3_FULL).
> Rule: **plans only** — no file moved, no DB written, no source file edited. All DB access `read_only=True`.
> Provenance: `RE` = re-measured in the v2 pass (2026-12-07) and **carried unchanged** — iteration 3 is
> read-only and re-runs nothing. A number newly imported from a proposal here is tagged `IN (source)`.
> No number in this document lacks one of those two tags.
---

## 0. One-line finding

**S5 is the only section about RUNNING code; its two live scripts and 504 real fills both sit inside folders S4 is about to archive.** Final plan: extract scripts FIRST (G0), carve the fills out of the archive (G2b — all 389 rows / 3 sessions in `Old TradingSessons/`, not v1's 111), fix the two live scripts, merge seven template artefacts into ONE frozen 8-section template whose per-trade block is broker-sourced, and never promise auto-fill for cells no source can supply.
---

## 0b. v1 factual corrections (8 — carried from v2, all inline below)

1. DB size 392 MB and 410 MB are one file (410,529,792 B = 391.5 MiB). 2. Stale-literal grep yields **9** lines, not 22 (22 = broader regex). 3. raccoon's 278/139/132… are off-by-one vs `wc -l`. 4. "17 skill refs" = 17 *lines* naming either script, not 17 refs to `_raccoon_query.py`. 5. `Old TradingSessons/` = 389 fills / 3 sessions, not 111 / 1. 6. `testing_trading-11_24/` = 31 fills, not "uncounted". 7. Default run emits 2,406 lines *total*, most — not all — BROKE. 8. Template arithmetic: 7 artefacts, not "6 templates" flat.
---

## 1. Build order this section imposes (HANDOVER §3 · `IN`)

| Order | Constraint | Owner | This section's action |
|---|---|---|---|
| 1 | **O3** `Trading sessons/query-ai-scripts/` moves as a unit to `D-LIVE-TOOLING` BEFORE the archive sweep | S5→S4 | Gate G0 |
| 2 | **O2** Fills before reports; CSVs are the record (07-27 = 111 fills / $5,852.24 vs md 65 / $2,710.55) | S4→S1,S2 | G2b + G4e |
| 3 | **O6** `PHASE_*` ⊥ `R-SESSION-*` — no join exists | S3↔S5 | G5 `window_bounds` bridge |
---

## 2. Artefact census (measured — do not re-propose)

### 2.1 Scripts (`wc -l`, **RE**)
Cmd: `cd "E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts" && wc -l _raccoon_query.py session_startup.py chunk_writer.py benchmark_subagent.py TOOL-ISSUES.md` → `404/277/223/138/164` (**RE**, total 1,206; py only 1,042).

| Script | Lines | Disposition | Why |
|---|---:|---|---|
| `_raccoon_query.py` | 404 | **KEEP → `scripts/live/query-ai/`** | skill-referenced, 0 code callers (§8 M6) |
| `session_startup.py` | 277 | **KEEP → `scripts/live/query-ai/`** | skill-referenced; produces pre-session block |
| `chunk_writer.py` | 223 | **REMOVE** | 0 callers, 0 skill refs, self-declared ~8KB workaround |
| `benchmark_subagent.py` | 138 | **REMOVE** | 0 callers, 0 skill refs, one-off Sep-2026 |
| `TOOL-ISSUES.md` | 164 | **KEEP** (widen) | 9 issues, **0 closed** (**RE**) |

> **ERRATUM 2026-12-10 (S7 — _raccoon_query KEEP rationale + ownership boundary):** `_raccoon_query.py` (404L) is the locked-bar query tool: `--date/--from/--lock` (live, excludes future bars) / `--to` (review), `--levels`, `--compact`, `--digestion/--hourly/--mid-setup`; functions `query_bars/query_bars_raw(+extra_cols)`, `query_vwap_at/latest`, `query_overnight_hl`, `query_yesterday_hl`, `query_peak_vol/hourly_vol`, `run_bar_table/digestion/hourly/mid_setup` (example: locked 2026-11-26 06:30→07:00 = 31 bars + POSITION/VWAP + volume). **Why keep:** it is the perception layer for BOTH live coaching (raccoon-coach skill) and scribe `--raw` — correction to §8 M6 "0 code callers": `scribe_pro.py:211,252` embeds its CLI in briefs (measured 2026-12-10), plus START-template and END-prep measurement consumers (S7 plan). **Boundary:** S5 G3/G3a fixes below REMAIN S5-owned and land first (overnight split M14, stale-default purge M5/M15, DB guard+read_only, bound SQL); S7 owns only the later dissection (return-rows lib + byte-compatible CLI wrapper, S7-G2) and must not regress G3a grep=0. Skill pointers remain S6-owned.

Line-count conflict is closed: raccoon v2's 278/139/132/61/148 vs `wc -l` 277/138/131/60/147 (**RE**) — trailing blank line counted; **`wc -l` wins**.

### 2.2 Templates — 7 artefacts (`wc -l`, **RE**: `131/60/147/24/367/166/178`, total 1,073; arithmetic 2 merge + 1 S4-owned + 1 schema + 1 name-death + 1 prep + 1 section-authoring)
| Artefact | Lines | Disposition |
|---|---:|---|
| `temp-2026-08-02_NQ_Session GenTemplate .md` | 131 | MERGE input (richest per-trade field set) |
| `template_11_25_session.md` | 60 | MERGE input (4-doc skeleton) |
| `(-2026-08-03_NQ_template.md` | 147 | **S4-OWNED** triple md5 `4a827785` — cite, don't re-decide |
| `template_NQ_EU_patterns.md` | 367 | KEEP 25-field schema + 5 heuristics; aggregates DB-only |
| `template_NQ_EU_session.md` | 166 | **DELETE NAME** — md5 `dc7778c7` = filled 08-10 report |
| `11-24_trading_prep_9_10am.md` | 24 | KEEP as `guidance/pre_session_prep.md` (prose, 0 table rows) |
| `scripts/docs/SECTION_TEMPLATE.md` | 178 | **NOT A SESSION TEMPLATE** — `D-GUIDANCE` (section authoring) |

### 2.3 Grid CSVs — the real per-trade record (**RE**)
Cmd: `python -c "import glob;print(len(glob.glob('TradingTools/**/*.csv',recursive=True)))"` → `15`; per file `csv.DictReader` + `Counter(Entry time[:10])` and `sum(money(Profit))`. **Filename = export timestamp, never session date.**

| Folder | Files | Rows (= fills) | Session dates parsed from `Entry time` |
|---|---:|---:|---|
| `miniend/scripts/testing_trading-11_25/` | 6 | 84 | all 2026-11-25 (13+16+25+19+4+7) |
| `miniend/TradingWorkflow/Old TradingSessons/` | 6 | **389** | three sessions: 07-27=111 (12+99), 07-28=147 (10+137), 07-29=131 (110+21) |
| `miniend/scripts/testing_trading-11_24/` | 3 | **31** | all 2026-11-24 (10+1+20) |
| **Total** | **15** | **504** | 5 session dates |

### 2.4 Database (**RE** — "392 MB" vs "410 MB" is one file, two units, M1)
| Fact | Value |
|---|---|
| `bars_1min` columns | **26** |
| NQ rows / range | **22,984** · 2026-07-30 05:00 → 2026-11-27 18:15 |
| Canonical `TradingTools/data/replaydata.duckdb` | **410,529,792 B = 391.5 MiB** |
| Root `data/replaydata.duckdb` | **12,288 B stub, 0 tables** (+ `features/` + `raw/`) |
---

## 3. What dies / merges / moves

1. **4 scripts → 2 live + 2 dead.** Live two move as a unit to `scripts/live/query-ai/` (G0); dead two removed after census (G2).
2. **7 template artefacts → 1 `session_template.md`** (frozen 8-section skeleton, §4) at `miniend/trading_sessions/session_template.md`.
3. **Pattern schema extracted** to `miniend/trading_sessions/pattern_schema.md`; event entries + 14-day aggregates → DB-only.
4. **2 name-deaths:** `template_NQ_EU_session` name removed (content = 08-10 report); `(-2026-08-03…` → S4's canonical name. **`SECTION_TEMPLATE.md` kept in `D-GUIDANCE`** — category error to treat as a session template.
5. **NEW input class `grid_csv`** — a broker export the template *consumes*, not a template and not a destination. Carve **all 6 `Old TradingSessons/` CSVs (389 rows, 3 sessions)** out of the S4 sweep (G2b). **6 of 14 order-book columns dropped as `constant_zero`**; `weighted_mid` demoted to `derived`; broker `Bars` is the same species — constant `0` on 504/504 rows (**RE**). No microstructure block in the template.
---

## 4. FROZEN 8-section `session_template.md` skeleton (BUILD SPEC)

> **ERRATUM 2026-12-10 (S7 template origins):** this `session_template.md` is a **GENERATED artifact** — never hand-edit it. Its editable origins are T1 `scribe_pro_prompt.md` (live block templates), T2 `trade-analysis.md` (feedback model), T3 `template_NQ_EU_session.md` (session structure), mapped in `Plans to expand/TEMPLATES.md`. Edit origins once; regeneration carries changes here. The 8-section skeleton below is unchanged.

This is the fixed section list for S5-G4. Eight sections, no ninth. Source class: **AUTO** = self-contained read-only DuckDB query (§8 M1 list embedded); **BROKER** = `grid_csv` export via `miniend/evidence/fills/`; **AUTHOR** = trader/forecast/judgment; **DB-ONLY** = recomputed on demand, never a stored prose copy.

| # | Section (frozen name) | Source class | Required content / provenance block |
|---:|---|---|---|
| 1 | `01_pre_session_data` | AUTO / DB | Overnight H/L/range (`overnight_pre_0700` vs `prev_day_full`, never copied), yesterday H/L, VWAP, first-bar close, round-number S/R, regime/ADX, bar counts. Absorbs both live scripts + `temp-…` "Pre-Session Data Check" (P3 §4). |
| 2 | `02_prediction` | AUTHOR | ≤10-word call, rationale, key levels (stop/target/max loss), Scenario A/B/C, risk plan, prediction type/score. Absorbs all four prediction-bearing templates (P3 §4 `predictions[]`). |
| 3 | `03_result_trade_block` | BROKER + AUTHOR | Per trade: entry/exit price+HH:MM:SS, direction/setup, duration, P&L net of commission, exit reason, MAE/MFE/ETD, violated R-IDs. Absorbs `temp-…` Trade Details + `(-2026-08-03…` Trades/MID (P3 §4 `trades[]`). |
| 4 | `04_scorecard` | AUTHOR | Prediction type, outcome ✅/❌/⚠️, P&L impact, worst? flag. Absorbs `temp-…` Scorecard. |
| 5 | `05_trade_group` | AUTHOR + DB time bounds + BROKER net | Group name/theme/grades/core error/lesson, time HH:MM–HH:MM, net P&L. Absorbs `temp-…` Trade Group + `template_11_25_session.md` cluster table (P3 §4 merge). |
| 6 | `06_signs_missed_tape` | DB-ONLY | OBV/MFI/volume/delta read on demand; **no prose copy**. Absorbs `template_11_25_session.md` "Signs missed" (P3 §4). |
| 7 | `07_session_summary` | AUTHOR + arithmetic | Points, net P&L, duration totals, every count tagged `source_layer`. Absorbs all Summary blocks (P3 §4 `summary`). |
| 8 | `08_lessons_review` | AUTHOR | Lessons, full-session review (Prediction/Reality/Verdict/ROAST/Right/Improve/Next Time), violations by R-ID with `rule_tombstone`. Absorbs `template_11_25_session.md` Lessons + `temp-…` review (P3 §4 `lessons[]`). |

**Frozen rules:** (a) the 6 standing rules are **not a section** — they route to `D-RULES` as `UNMAPPED:<slug>` / tombstone (G4b); folding them into §8 recreates the deleted copies. (b) `11-24_trading_prep_9_10am.md` is a *separate document type* (`guidance/pre_session_prep.md`), not a ninth section. (c) Every field in §1–§8 carries `trade_source` + `units` + `db_derivable`; empty DB cells read `DB_UNRESOLVED`, never a guess. (d) S2 owns canonical labels — if S2's names differ, reconcile **labels only**, never the count or the source classes.
---

## 5. MEASURE-FIRST closure (iteration-3 task)

| Item | Input status | Verdict |
|---|---|---|
| **11-24 verify** | `testing_trading-11_24/` = **31 fills / 3 files / all 2026-11-24** (10+1+20), **RE** (§8 M9) | **CLOSED** — the "verify" flag from v1 is already resolved by measurement; no new run needed. Note: no 11-24 md baseline exists in any of the 8 inputs, so *reconciliation* for 11-24 stays MEASURE-FIRST (see below). |
| **07-28 md baseline** | CSV side **147 fills** (**RE**, M9). No md trade count or net for 07-28 appears in v1, v2, P2, P3, or any of the four proposals. | **STILL MEASURE-FIRST** — inputs truly lack the number. Do **not** assume 07-28 mirrors 07-27's 2.16×. To close: `grep -rln "2026-07-28" TradingTools --include='*.md'` to locate the report, then count its trade rows and sum the `Net` column; record with `source_layer=md_report`. |
| **07-29 md baseline** | CSV side **131 fills** (**RE**, M9). No md trade count or net for 07-29 appears in any input. | **STILL MEASURE-FIRST** — same command pattern with `"2026-07-29"`. Until closed, G4e records the CSV count only and marks the md cell `MEASURE-FIRST`. |

Closest available reference is 07-27 only: `111 / $5,852.24 (grid_csv)` vs `65 / $2,710.55 (md_report)`, `5,852.24/2,710.55 = 2.1591` (**RE**, M13). The 2.16× is a measured fact for 07-27 and must not be projected onto 07-28/07-29/11-24.
---

## 6. Migration order with gates

Inherited **S5-G0..G6**; hard rule **G1 before G2**.

| Gate | Step | Pass condition |
|---|---|---|
| **G0** | Move `query-ai-scripts/` as unit → `scripts/live/query-ai/` | folder moved; S4 archive excludes it; skill pointers updated **in both skill trees** (§11 N4) |
| **G1** | Skill-ref + code-caller census before ANY deletion | every script's `.py` callers AND skill refs recorded; nothing removed on call-graph alone |
| **G1b** | Rule-citation tombstone check | 5 dead R-IDs / 14 citations have tombstone records before any "cite by R-ID" step |
| **G2** | Remove `chunk_writer.py`, `benchmark_subagent.py` | removed; TOOL-ISSUES updated |
| **G2b** | **CSV resolver + carve-out** | all 15 CSVs indexed by *parsed* `fills_session_date`; unique key = (`source_path`, `Trade number`), never price/time (§11 N1); all 6 `Old TradingSessons/` CSVs excluded from the S4 sweep; `MFE − ETD = Profit` asserted on every row (§11 N2) |
| **G3** | Fix 2 live scripts in place | (a) split `overnight_pre_0700` vs `prev_day_full`, never copy; (b) remove/parameterize stale defaults; (c) DB identity guard + `read_only`; (d) bind SQL; (e) `session_startup` explicit `--out` |
| **G3a** | Stale-literal gate | `grep -nE '28621\|28600\|2026-07-27\|2026-08-03' _raccoon_query.py` → **0 code-default hits** (baseline 9, M5) |
| **G4** | Merge templates → ONE, using the **frozen §4 skeleton** | 8 sections exactly; every field carries `trade_source` + `units` + `db_derivable`; 6 UNRECOVERABLE marked `NOT-RECOVERABLE` |
| **G4b** | Standing-rule disposition | 0/6 map to a verified R-ID → park as `UNMAPPED:<slug>`; tombstone 5 dead IDs / 14 citations; delete only confirmed duplicate; **no §8 section for them** |
| **G4d** | 26-column matrix accepted | every Result-block field has a declared source class; **7** constant (`spread_bps` included per S6 F12/X7; `instrument` constant-by-design) + `Bars` excluded; `weighted_mid` derived |
| **G4e** | **Reconciliation gate** | per session CSV fills+net vs md trades+net with `source_layer`; 07-27 must read `111 / $5,852.24 (grid_csv)` vs `65 / $2,710.55 (md_report)`; **07-28 / 07-29 / 11-24 md cells are MEASURE-FIRST per §5** |
| **G4f** | Skill-layer independence | auto-fill uses a self-contained read-only DuckDB query (26-col list embedded); `miniend` optional, never a hard dependency; failure ⇒ `DB_UNRESOLVED`, never a guess |
| **G5** | Pattern schema reconcile + extract | fix 27-declared/32-used drift; add `window_bounds [start_utc,end_utc]`; **no** PHASE_*→R-SESSION token join |
| **G6** | Name-deaths | as §3.4 |
---

## 7. Field dictionary — deltas only

| Field | Type / rule | Why |
|---|---|---|
| `trade_source` | enum `grid_csv` \| `bars_1min` \| `trader_authored` | 3-way source; a bool cannot express broker-only (hy4 V1) |
| `source_layer` | enum `grid_csv` \| `md_report` | 2.16× P&L gap — a count without a layer is meaningless |
| `fills_session_date` | date, parsed from stripped CSV `Entry time` (`%m/%d/%Y %I:%M:%S %p`) | filename is export date; values carry a trailing space (`'7/27/2026 '`) → `strip()` before `strptime` (**RE**) |
| `trade_no` | int, per-export `Trade number` | half of the only valid dedup key (§11 N1) |
| `exports_seen` | text[] of `source_path` | one session spans 2+ non-overlapping exports (07-27 = morning + afternoon block) |
| `fills_node` | path (S1-owned `miniend/evidence/fills/`) | home for the broker fields |
| `not_recoverable` | bool + literal `NOT-RECOVERABLE` | only for cells with **no** grid export; never fabricated from bars |
| `ob_column_status` | enum `real` \| `derived` \| `constant_zero` | 7 real / 1 derived / **7 constant (S6 F12/X7: `spread_bps` included; `instrument` constant-by-design, not a dead signal)** — measured; old "6 constant-zero" cell was under-counted |
| `overnight_window_def` | enum `same_day_pre_0700` \| `prev_calendar_day_full` \| `custom` + start/end | "overnight" is the bug; force a declared window |
| `db_identity` | `{path, size_bytes, bars_1min_rows, max_bucket}` | root stub (12,288 B) vs canonical (410,529,792 B) |
| `etd_unit` | enum `seconds` \| `usd` — **resolved: `usd`** | CSV `ETD` is `$25.16`-shaped on 504/504 rows (§11 N2); closes the S2 `etd_usd` vs tinsel `etd_s` conflict by measurement |
| `rule_tombstone` | text[] dead R-IDs + citation counts | 5 dead IDs / 14 citations; tombstone, don't invent |
| `window_bounds` | `[start_utc, end_utc]` on pattern events | only viable join key to session sections |

**Field × source (20 required Result-block fields): DB-proxy 4 / AUTHOR 10 / UNRECOVERABLE 6; moved: zero** (`IN`, hy4 §5C). With a grid export, 3 of the 4 "DB-proxy" fields (MAE / MFE / ETD) are **exact broker values**, not proxies (§11 N2); bar-proxy is the *fallback*. **`pnl_usd` is net of commission** — `120 ticks × $5 − $5.16 = $594.84` (**RE**); the 5 fee columns are constant `$5.16` and must not be subtracted twice.
---

## 8. Measurements — each with its command

All commands run from `E:/1TradingApp`; DB access `read_only=True`.

| # | Claim | Command | Result | Tag |
|---|---|---|---|---|
| M1 | 26 columns | `python -c "import duckdb;c=duckdb.connect('TradingTools/data/replaydata.duckdb',read_only=True);print(len(c.execute(\"SELECT column_name FROM information_schema.columns WHERE table_name='bars_1min'\").fetchall()))"` | `26` | **RE** |
| M2 | NQ 22,984 rows, 07-30 05:00 → 11-27 18:15 | `SELECT instrument,min(bucket),max(bucket),count(*) FROM bars_1min GROUP BY 1` | `('NQ',2026-07-30 05:00,2026-11-27 18:15,22984)` | **RE** |
| M3 | **7 constant columns** (X7 corrected: `spread_bps` added; `instrument` constant-by-design NQ) | `SELECT count(DISTINCT spread),count(DISTINCT spread_bps),count(DISTINCT bid_depth_0_5),count(DISTINCT ask_depth_0_5),count(DISTINCT book_imbalance_0_5),count(DISTINCT liquidity_score_0_10) FROM bars_1min` | `(1,1,1,1,1,1)` | **RE** |
| M4 | `spread` ≠ ask−bid; `weighted_mid` derived | `SELECT min(spread),max(spread),min(ask_price_0-bid_price_0),max(ask_price_0-bid_price_0) …` · `SELECT count(*) … abs((bid+ask)/2-weighted_mid)<1e-6` | `(0.0,0.0,25.0645,30.3379)` · `22984` | **RE** |
| M5 | stale literals | `grep -nE '28621\|28600\|2026-07-27\|2026-08-03' _raccoon_query.py \| wc -l` | **9** (level hits `:15`,`:46`; July dates `:334`; 7 `2026-08-03` docs) | **RE** |
| M6 | skill references to live scripts | `grep -cE "raccoon_query\|session_startup" .hermes/skills/raccoon-coach/SKILL.md` · `grep -ro "raccoon_query" .hermes/skills \| wc -l` | **17 lines** (either script) · **15 occurrences** repo-wide | **RE** |
| M7 | two skill trees exist | `grep -rc "raccoon_query" .agents/skills` | `raccoon-coach 10 · miniend 2 · session-continuity 3` — identical to `.hermes/skills` | **RE** |
| M8 | 15 CSVs / 3 folders | `glob('TradingTools/**/*.csv',recursive=True)` | `15` = 6 + 6 + 3 | **RE** |
| M9 | per-session fill census | per-file `csv.DictReader` + `Counter(Entry time[:10])` | 11-25: 84 · 07-27: 111 · 07-28: 147 · 07-29: 131 · 11-24: 31 = **504** | **RE** |
| M10 | naive price/time dedup destroys fills | `len({(Entry time,Entry price,Exit time,Exit price,Qty)})` vs row count | 07-27 99-row export → **72**; 11-25 84 → **57** | **RE** |
| M11 | `MFE − ETD = Profit` (USD) | parse `$`/`(x)`, assert `abs(MFE−ETD−Profit) ≤ 0.02` over all rows | **504/504 hold, 0 mismatches** | **RE** |
| M12 | broker columns populated | blank count per column over 504 rows | MAE/MFE/ETD/Profit **0 blank**; `Bars`=`0` **504/504**; `Commission`=`$5.16` **504/504** | **RE** |
| M13 | 07-27 reconciliation | per-file `sum(money(Profit))` | `12 / $1,588.08` + `99 / $4,264.16` = **111 / $5,852.24**; `5852.24/2710.55 = 2.1591`; delta `46 / $3,141.69` | **RE** |
| M14 | overnight split | raccoon `--date 2026-11-25` vs `session_startup.py` same date | `<07:00` `25996.5/25830.5` vs prev-day `26949.5/25998.0` = **953 pt** high diff | **IN** (tinsel M3) |
| M15 | stale default damage | `_raccoon_query.py --date 2026-11-25` default run | **2,406 output lines**, most "BROKE 28621/28600" on a ~25,800 session | **IN** (tinsel M9) |
| M16 | entry bracket | 84-fill join to `bars_1min` on entry minute | `(84,84,74,84,6.47,25.76,28.01)` → 10 fills outside bid-ask | **IN** (hy4 M5) |
| M17 | exit reason | 84 fills grouped by `Exit name` | `Close 48 / Stop1 18 / Target1 17 / Entry 1`; spread & imbalance `0.0` in every group | **IN** (hy4 M6) |
| M18 | 07-27 exports do not overlap | shared `(Entry time, Entry price)` between the two 07-27 files | **0 shared**; blocks 07:04–08:03 vs 13:41+ | **RE** |
| M19 | full scalar sweep (NEW §12 N7) | run both scripts on `--date 2026-11-25` + `sweep.py` (read_only) | overnight range `166.0` vs `951.5`; midpoint `25913.5` vs `26473.75`; "491 ticks below midpoint" cascades from wrong window (price ~70 ticks above raccoon-overnight midpoint); today H/L `26170.25/25027.0` omitted by both; first bar O25971.0/C25983.0/VWAP25983.326171875; VWAP@18:15 `25750.525390625`; SR `25900/26000` vs `28621/28600`; ADX `47.70`; bars 379/417 | **IN** (tinsel §1/E1, M3/M9) |
| M20 | skill-layer drift (NEW §12 N8) | `grep -n "time_region\|book_imbalance\|vwap\|E:\\\\" .hermes/skills/miniend/SKILL.md` | documents 10 cols, only 1 extension (`book_imbalance_0_5`), example `0.15` occurs **0** times; `:135` claims 26 cols; `:139` hardcodes `E:\1TradingApp`; `time_region` example crashes `KeyError:'win_rate'`; 12 broken/wrong targets across 3 skills (S6 M-W1-6) | **IN** (hy4 M10; tinsel E6-8) |
| M21 | cross-template unit/shape drift (NEW §12 N9) | `grep -n "MAE\|MFE\|Ticks\|P&L\|Net" <temp-08-02> ; <template_11_25> ; <(-2026-08-03>` | temp-08-02 `$XXX.XX (X.XX ticks)` + `Pts/Net P&L`; 08-03 `+$X.XX` / `$X (X ticks)` / `$ bled`; 11-25 has **no** MAE/MFE/Ticks/Duration/Exit reason, only Net/W/L | **IN** (seaglass M4/U1) |
| M22 | PHASE_* vs R-SESSION-* (NEW §12 N10) | `grep -rhoE 'PHASE_[A-Z_0-9]+' template_NQ_EU_patterns.md \| sort \| uniq` · `grep -ohE 'R-SESSION-[0-9]+' TradingRuleBook.md \| sort -u` | **20** distinct PHASE_* tokens vs **3** R-SESSION IDs (01/02/03), zero lexical overlap; coordinator fact counts 22 tokens (occurrence vs unique — logged, not re-run) | **IN** (seaglass M6/U4) |
| M23 | TOOL-ISSUES ledger scope (NEW §12 N11) | `grep -nE '^#\|^\*\*\|^- ' TOOL-ISSUES.md` + full read | 9 issues #1–#7/#10/#11, **0 closed**; #1/#7 name `chunk_writer`; #3/#4/#11 operational; **no** issue for overnight-window mismatch or stale `--levels` | **IN** (seaglass M7/U5) |
| M24 | md record incomplete (NEW §12 N12) | inspect `07-27 _0815.md` trade tables | claims **52** trades, tables **35**; 17 missing / `$727.64` — md is not a fallback record | **IN** (hy4 A12) |
---

## 9. Decisions (recommendation + rejected alternative)

| # | Decision | Recommendation | Rejected |
|---|---|---|---|
| D1 | Overnight meaning | split `overnight_pre_0700` vs `prev_day_full`, never copy | keep startup copy — 953 pt error + wrong midpoint (M14, M19) |
| D2 | Stale defaults | remove `--levels` default; parameterize date/window modes | leave — silent July levels on a Dec session (M5, M15) |
| D3 | Fill reconciliation | separate `fills_reconcile` step (S1/S4), NOT inside query scripts | make `_raccoon_query.py` parse CSVs — wrong tool boundary |
| D4 | Order-book fields in template | surface NONE — **7 constant** (`spread_bps` included), 1 derived | surface 3 as "optional context" — identically 0 (M3) |
| D5 | S1 fills node | request `miniend/evidence/fills/`; stay container-agnostic pending D4 | invent a third location — 3-way conflict |
| D6 | Standing rules | park 5 as `UNMAPPED:<slug>`; tombstone dead IDs; delete only confirmed dup; **not a template section** | bulk-delete 6 as "copies" — loses 5 unmapped rules |
| D7 | ETD unit | `etd_unit=usd`, measured; map S2 `etd_usd` explicitly | silent seconds/dollars mix — falsified by M11 |
| D8 | CSV dedup key | `(source_path, Trade number)` | price/time dedup — deletes 27/99 and 27/84 rows (M10) |
| D9 | MAE/MFE/ETD source | `grid_csv` exact first; `bars_1min` proxy only when no export | bar-proxy as default — loses broker precision (M12) |
| D10 | Frozen skeleton | the 8 sections in §4 are fixed; labels reconciled with S2 only | add a 9th section or reintroduce the 6 standing rules as a block |
| D11 | MEASURE-FIRST cells | 11-24 closed (31 fills); 07-28/07-29 md cells marked MEASURE-FIRST (§5) | assume 2.16× for 07-28/07-29/11-24 — no measured md baseline |
---

## 10. Risks

- **R0 (load-bearing): archive sweep kills the coach.** `_raccoon_query.py` is skill-referenced (M6) and lives in the archive folder. G0 is the only guard.
- **R1: stale defaults = wrong-answer output** that looks authoritative (M5, M15).
- **R2: archive eats the fills** — 389 rows / 3 sessions (M9). G2b is the only guard; v1's 111-row carve-out would have saved a third of the folder.
- **R3: auto-fill overpromise** — 6 fields unrecoverable without a broker export; fabricating them poisons the record.
- **R4: node gap** — until S1 names `miniend/evidence/fills/`, broker fields drift back to prose.
- **R5: unit drift** `etd_s` vs `etd_usd` — resolved to `usd` by M11, but only if G4d enforces it.
- **R6: dedup by price/time** silently deletes 27 real fills per session-sized export (M10) — a data-loss bug raising no error.
- **R7 (NEW): cascading midpoint error** — wrong "overnight" propagates into a wrong "491 ticks below midpoint" decision scalar (M19); the fix in G3 is load-bearing for trading decisions, not formatting.
- **R8 (NEW): skill-layer false confidence** — `miniend` documents 10/26 cols, advertises a value that never occurs, and ships a crashing example (M20); a generator that trusts it fails silently as "no data".
---

## 11. What iteration 2 added (carried, N1–N6)

1. **N1 — CSV dedup key.** Unique key `(source_path, Trade number)`; price/time collapses the 99-row 07-27 export to 72 (10 groups hold 2–4 distinct trades) and 11-25 84 → 57 (M10). None of the four proposals tested this.
2. **N2 — `ETD` is USD and redundant.** `MFE_usd − ETD_usd = Profit_usd` on 504/504 (M11); settles `etd_s` vs `etd_usd` by measurement and gives G2b a one-line CSV-integrity assertion.
3. **N3 — broker columns already exist.** MAE/MFE/ETD/Bars/Exit name 0 blank across 504 rows (M12); with an export the block is 9 broker-exact + 10 author + 1 mixed, not "6 unrecoverable + 3 bar-proxies". `Bars`=0 on 504/504 → excluded.
4. **N4 — TWO skill trees.** `.hermes/skills` and `.agents/skills` carry identical pointer counts (10/2/3; M6/M7). Rewrite once, apply twice, verify both.
5. **N5 — CSV has a 24th unnamed column.** `DictReader` yields 24 keys, last `''`; drop it explicitly — `read_csv_auto(header=true)` invents a name.
6. **N6 — carve-out scope understated 3.5×.** `Old TradingSessons/` = 389 rows / 3 sessions (M9); 07-28/07-29 have no md baseline → MEASURE-FIRST (now §5).
---

## 12. What iteration 3 adds (NEW improvements, named — none in v2)

- **N7 — Cascading midpoint bug / full scalar sweep.** v2 recorded only the 953-pt high diff (M14). Iteration 3 imports tinsel's full two-script sweep on 2026-11-25 (M19): overnight range 166.0 vs 951.5, midpoint 25913.5 vs 26473.75, and startup's "491 ticks below midpoint" headline computed from the wrong prev-day window while price sits ~70 ticks above the correct same-day pre-07:00 midpoint. Today H/L 26170.25/25027.0 is omitted by both. This turns D1/G3 from a naming cleanup into a trading-decision fix.
- **N8 — Skill-layer drift quantified.** v2's G4f says "miniend optional" but gives no evidence. M20 adds the measured reason: 10/26 columns documented, one extension column named, example `0.15` occurring zero times, a hardcoded `E:\1TradingApp` path, a crashing `time_region` example, and 12 broken/wrong targets across 3 skills. Concrete fallback justification for G4f; pointer repair stays with S6.
- **N9 — Cross-template unit/shape contract.** M21 measures three incompatible money/time notations across the merge inputs (`$XXX.XX (X.XX ticks)`, `+$X.XX`/`$ bled`, and an 11-25 skeleton with no MAE/MFE/Ticks/Duration/Exit reason). §7's `units` field is now backed by evidence, not assertion — a merged cell must pick one canonical unit per field.
- **N10 — PHASE_* ↔ R-SESSION_* count makes the bridge load-bearing.** M22: 20 distinct PHASE_* tokens vs 3 R-SESSION IDs, zero overlap (coordinator's 22-token count is occurrence-based; logged, not re-run). G5's `window_bounds` is the only join key; there is no vocabulary-level join to rule violations.
- **N11 — S1 landing map + ledger gap.** M23 shows T1/T2 are live code defects absent from TOOL-ISSUES, so a G3 fix can be "done" in chat and lost; G2/G3 must update the ledger. Combined with the S1 tree map (scripts agree at `scripts/live/query-ai/`; template node agrees but name differs `session_template.md` vs `template_NQ_session.md`; prep generic-vs-dated)** — CLOSED by S1 v3: A1/A11 accept `miniend/evidence/fills/` and reject `broker_export/`+`fills/`; S2 day grain accepted. No live fork remains; S5 lands artefacts at S1's frozen nodes.
- **N12 — md is not a fallback record.** M24: the 07-27 md report claims 52 trades but tables 35 (17 missing / `$727.64`). Even where an md baseline exists it is incomplete; G4e must use `source_layer` and the broker file, never md as the record.
---

## 13. Rejected because (explicit)

| Dropped | Because |
|---|---|
| Surface `spread` / `book_imbalance` / `liquidity_score` as template fields | constant-zero across all 22,984 NQ rows (M3) — zero information |
| Surface 3 OB fields as "optional context" (tinsel D4) | the proposed trio is exactly `spread_bps`, `book_imbalance_0_5`, `liquidity_score_0_10` — all constant-zero (M3) |
| Surface `Bars` from the broker CSV | constant `0` on 504/504 rows (M12) — same category error |
| Tighten entry price via bid/ask bracket | 10/84 fills fall outside it (M16) — cannot be a constraint |
| Infer exit reason from order-book | 4 exit names, identical feature vector (M17) |
| Filename-based CSV lookup | filename = export timestamp; a 12-04 export holds the 11-25 session, an 08-02 export holds 07-27 (M8/M9) |
| Dedup CSVs by price/time | deletes 27 distinct fills in one export and 27 in another (M10) |
| Bulk-delete 6 standing rules as "copies" | 0/6 map to a verified R-ID; deletion loses 5 unmapped rules |
| Auto-fill per-trade Result block from `bars_1min` | 6 fields unrecoverable; no seconds column, no order label |
| Treat `ETD` as seconds | measured `$25.16`-shaped and `MFE−ETD=Profit` on 504/504 (M11) |
| Merge `ETD` into `Duration` | distinct broker fields; unit conflict resolved by `etd_unit`, not by collapse (M11/M12) |
| Fill trade cells from md tables | 07-27 md claims 52 trades but tables 35 — 17 missing / `$727.64` (M24) |
| Hard-depend on `miniend` for auto-fill | 10/26 cols, example `0.15` never occurs, crashing example, 12 dead pointers (M20) |
| Project 07-27's 2.16× onto 07-28/07-29/11-24 | no md baseline for those sessions in any input — MEASURE-FIRST (§5) |
| Treat `SECTION_TEMPLATE.md` as a session template | it is section-authoring (178 l, `scripts/docs/`) |
| Re-decide the 08-03 triple in S5 | S4 owns it (md5 `4a827785`) |
| Quote "2,406 BROKE lines" | the run produced 2,406 lines total, *most* BROKE (M15) |
| Report the canonical DB as 392 *and* 410 MB as contradictory | one file: 410,529,792 B = 391.5 MiB (M1) |
---

## REVIEW
```
DONE: S5 FINAL buildable consolidation (iteration 3). v2 structure preserved; MEASURE-FIRST
      closed where inputs allow; 8-section skeleton frozen; 6 new improvements (N7-N12).
WORK: 11-24 CLOSED (31 fills, RE/M9); 07-28 / 07-29 md baselines kept MEASURE-FIRST (no input
      holds the number). Froze 8 named sections + source classes; imported tinsel scalar sweep,
      hy4 skill-drift, seaglass unit/PHASE/ledger measurements as IN-tagged M19-M24.
FILES: E:/1TradingApp/TradingTools v2/pre_approved_plans/final_reports/S5/S5_CONSOLIDATED_v3_FINAL.md
VERIFIED: wc -l on output; grep counts for RE/IN tags, 8 frozen sections, gates G0-G6/G1b/G2b/G3a/G4b/G4d/G4e/G4f,
          decisions D1-D11, and the explicit Rejected-because table.
UNCERTAIN: 07-28 / 07-29 (and 11-24 reconciliation) md baselines absent from all 8 inputs; M14-M18
           and M19-M24 remain IN (not re-run this pass); S2 label reconciliation and S1 fills-node
           ownership are pending coordinator decisions; PHASE_* 20-unique vs 22-token count logged.
NEXT: Build from §4 skeleton at G4; run §5 commands to close 07-28/07-29 before G4e is green;
      take M19/M20 into G3/G4f, coordinate S6 pointer repair and S1 node acceptance.
```


---

## Plan-drift corrections applied at gate P0.3 (2026-12-08)

Source of truth for these: `BUILD_STRATEGY.md` §6. Each was measured against the live tree.

**A — `run_daily.py` was uninventoried.** It is the only orchestrator that runs the DB build
(`run_replay_pipeline` → … → `run_historical_pipeline`) and is the **4th** `perf.db` writer.
It is now in the P1.1 copy set. S5-G0 must account for it when rewiring the root orchestrator.

**B — the 1-min leg is not insertable by any counted script.** `bars_1min` is built by
`add_null_safe_views.py:14` (`DROP VIEW bars_1min; ALTER TABLE bars_1min_raw RENAME TO bars_1min`)
— a CTAS+rename, invisible to any `INSERT INTO bars_1min` grep. S5-G0 must either un-exclude
`build_l1_1sec.py` / `rollup_l1_mtf.py` / `add_null_safe_views.py`, or declare `bars_1min` frozen
with a named builder-owner. A rebuild is a reporting job, not a trading-record job.

**D — S5-G0 does NOT complete `migrate_index_md` / `session_aggregator`.** Their acceptance
(`ETL_ADJUSTMENT` A3.1/A6.1) needs a day file that does not exist until S2's renderer runs.
They are stubbed against a frozen 21-column fixture at P1 and close at P3.4.
