# S5 CONSOLIDATED v2 — TEMPLATES + SCRIPTS (iteration 2: buildable reduction)

> Author: deepseek (iteration-2 worker) · Date: 2026-12-07 · Section: S5 TEMPLATES+SCRIPTS
> Basis: `S5_CONSOLIDATED_v1.md`, `P2_S5_FINAL.md`, `P3_S5_DATA.md`, and the four proposals
> (raccoon v2, seaglass v2, tinsel v3_FULL, hy4 v3_FULL).
> Rule: **plans only** — no file moved, no DB written, no source file edited. All DB access `read_only=True`.
> **Provenance tags on every number: `RE` = re-measured in this pass (2026-12-07); `IN` = inherited from a named
> proposal, not re-run.** A number without one of those two tags does not belong in this document.

---

## 0. One-line finding

**S5 is the only section about RUNNING code, and its two live scripts plus 504 real fills both sit inside folders
S4 is about to archive.** The plan is therefore: extract tooling FIRST (G0), carve the fills out of the archive
(G2b — but carve **389 rows / 3 sessions**, not the 111 v1 named), fix the two live scripts, merge six templates
into ONE 8-section template whose per-trade block is **broker-sourced**, and never promise auto-fill for the fields
the broker file cannot supply.

---

## 0b. v1 factual corrections (8, all inline below)

1. DB size: 392 MB and 410 MB are one file (410,529,792 B = 391.5 MiB). 2. Stale-literal grep yields **9** lines, not 22 (22 = a broader regex). 3. raccoon's 278/139/132… are off-by-one vs `wc -l`. 4. "17 skill refs" = 17 *lines* naming either script, not 17 refs to `_raccoon_query.py`. 5. `Old TradingSessons/` = 389 fills / 3 sessions, not 111 / 1. 6. `testing_trading-11_24/` = 31 fills, not "uncounted". 7. The default run emits 2,406 lines *total*, most — not all — BROKE. 8. Template arithmetic: 7 artefacts, not "6 templates" flat.

---

## 1. Build order this section imposes (HANDOVER §3 · `IN`)

S5 owns the first two constraints, so S5 executes first:

| Order | Constraint | Owner | This section's action |
|---|---|---|---|
| 1 | **O3** `Trading sessons/query-ai-scripts/` moves as a unit to `D-LIVE-TOOLING` BEFORE the archive sweep | S5→S4 | Gate G0 |
| 2 | **O2** Fills before reports; CSVs are the record (07-27 = 111 fills / $5,852.24 vs md 65 / $2,710.55) | S4→S1,S2 | Gate G2b + G4e |
| 3 | **O6** `PHASE_*` ⊥ `R-SESSION-*` — no join exists | S3↔S5 | G5 `window_bounds` bridge |

---

## 2. Artefact census (measured — do not re-propose)

### 2.1 Scripts — `Trading sessons/query-ai-scripts/` (misspelled, space; native-path/quoting hazard)

Cmd: `cd "E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts" && wc -l _raccoon_query.py session_startup.py chunk_writer.py benchmark_subagent.py TOOL-ISSUES.md` → `404/277/223/138/164` (**RE**, total 1,206; py only 1,042).

| Script | Lines | Disposition | Why |
|---|---:|---|---|
| `_raccoon_query.py` | 404 | **KEEP → `tooling/live/query-ai/`** | skill-referenced, **0 code callers** (§6 M4) |
| `session_startup.py` | 277 | **KEEP → `tooling/live/query-ai/`** | skill-referenced; produces the pre-session block |
| `chunk_writer.py` | 223 | **REMOVE** | 0 callers, 0 skill refs, self-declared ~8KB workaround |
| `benchmark_subagent.py` | 138 | **REMOVE** | 0 callers, 0 skill refs, one-off Sep-2026 |
| `TOOL-ISSUES.md` | 164 | **KEEP** (widen) | 9 issues, **0 closed** |

**Line-count conflict resolved (v1 left it open):** raccoon v2 reports 278 / 139 / 132 / 61 / 148; `wc -l` returns
277 / 138 / 131 / 60 / 147 (**RE**). raccoon counted a trailing blank line. **`wc -l` wins; no further dispute.**

### 2.2 Templates — 7 artefacts (all `wc -l`, **RE**: `131 / 60 / 147 / 24 / 367 / 166 / 178`, total 1,073)

| Artefact | Lines | Disposition |
|---|---:|---|
| `temp-2026-08-02_NQ_Session GenTemplate .md` | 131 | MERGE input (richest per-trade field set) |
| `template_11_25_session.md` | 60 | MERGE input (4-doc skeleton) |
| `(-2026-08-03_NQ_template.md` | 147 | **S4-OWNED** triple md5 `4a827785` — cite, don't re-decide |
| `template_NQ_EU_patterns.md` | 367 | KEEP 25-field schema + 5 heuristics; aggregates DB-only |
| `template_NQ_EU_session.md` | 166 | **DELETE NAME** — md5 `dc7778c7` = filled 08-10 report |
| `11-24_trading_prep_9_10am.md` | 24 | KEEP as `guidance/pre_session_prep.md` (prose, 0 table rows) |
| `scripts/docs/SECTION_TEMPLATE.md` | 178 | **NOT A SESSION TEMPLATE** — `D-GUIDANCE` (section authoring) |

Arithmetic, stated once: 7 artefacts = **2 merge inputs + 1 S4-owned + 1 pattern schema + 1 name-death + 1 prep + 1 section-authoring**.

### 2.3 Grid CSVs — the real per-trade record (**CORRECTED census**, **RE**)

Cmd: `python -c "import glob;print(len(glob.glob('TradingTools/**/*.csv',recursive=True)))"` → `15`; then per-file
`csv.DictReader` + `Counter(Entry time[:10])` and `sum(money(Profit))`. **Filename = export timestamp, never session date.**

| Folder | Files | Rows (= fills) | Session dates parsed from `Entry time` |
|---|---:|---:|---|
| `miniend/scripts/testing_trading-11_25/` | 6 | 84 | **all 2026-11-25** (13+16+25+19+4+7) |
| `miniend/TradingWorkflow/Old TradingSessons/` | 6 | **389** | **three sessions**: 07-27 = 111 (12+99), 07-28 = 147 (10+137), 07-29 = 131 (110+21) |
| `miniend/scripts/testing_trading-11_24/` | 3 | **31** | all 2026-11-24 (10+1+20) |
| **Total** | **15** | **504** | 5 session dates |

**v1 was wrong twice here, in opposite directions.** (a) It recorded the whole `Old TradingSessons/` folder as
"111 fills / 2026-07-27"; the folder holds **389 rows over 3 sessions** — 278 fills that v1's carve-out did not name.
(b) It left `testing_trading-11_24/` as "not counted — verify"; measured **31 rows, all 11-24**.

### 2.4 Database (**RE**)

| Fact | Value |
|---|---|
| `bars_1min` columns | **26** |
| NQ rows / range | **22,984** · 2026-07-30 05:00 → 2026-11-27 18:15 |
| Canonical `TradingTools/data/replaydata.duckdb` | **410,529,792 B = 391.5 MiB** |
| Root `data/replaydata.duckdb` | **12,288 B stub, 0 tables** (+ `features/` + `raw/`) |

**v1's "392 MB" vs "410 MB" was never a conflict — it is one file in two units** (391.5 MiB ≈ `du -h` "392M";
410,529,792 B decimal). Both v1 values were right; v1 presented them as contradicting numbers.

---

## 3. What dies / merges / moves

1. **4 scripts → 2 live + 2 dead.** Live two move as a unit to `tooling/live/query-ai/` (G0). Dead two removed after census (G2).
2. **6 templates → 1 `session_template.md`** (8-section, S2 grain) at `session/template/session_template.md` (both S1 v3 trees agree on the node).
3. **Pattern schema extracted** to `session/template/pattern_schema.md`; event entries + 14-day aggregates → DB-only.
4. **2 name-deaths:** `template_NQ_EU_session` name removed (content = 08-10 report); `(-2026-08-03…` → S4's canonical name.
5. **`SECTION_TEMPLATE.md` kept in `D-GUIDANCE`** — category error to treat it as a session template.
6. **NEW input class `grid_csv`** — a broker export the template *consumes*, not a template and not a destination. Carve **all 6 `Old TradingSessons/` CSVs (389 rows, 3 sessions)** out of the S4 archive sweep (G2b), or 07-28/07-29 vanish too.
7. **6 of 14 order-book columns dropped as `constant_zero`**; `weighted_mid` demoted to `derived`. No microstructure block in the template. **`Bars` in the broker CSV is the same species** — constant `0` on 504/504 rows (**RE**).

---

## 4. Migration order with gates

Inherited **S5-G0..G6**; hard rule **G1 before G2**.

| Gate | Step | Pass condition |
|---|---|---|
| **G0** | Move `query-ai-scripts/` as unit → `tooling/live/query-ai/` | folder moved; S4 archive excludes it; skill pointers updated **in both skill trees** (§9 N4) |
| **G1** | Skill-ref + code-caller census before ANY deletion | every script's `.py` callers AND skill refs recorded; nothing removed on call-graph alone |
| **G1b** | Rule-citation tombstone check | 5 dead R-IDs / 14 citations have tombstone records before any "cite by R-ID" step |
| **G2** | Remove `chunk_writer.py`, `benchmark_subagent.py` | removed; TOOL-ISSUES updated |
| **G2b** | **CSV resolver + carve-out** | all 15 CSVs indexed by *parsed* `fills_session_date`; **unique key = (`source_path`, `Trade number`)**, never price/time (§9 N1); all 6 `Old TradingSessons/` CSVs excluded from the S4 sweep; `MFE − ETD = Profit` asserted on every row (§9 N2) |
| **G3** | Fix 2 live scripts in place | (a) split `overnight_pre_0700` vs `prev_day_full`, never copy; (b) remove/parameterize stale defaults; (c) DB identity guard + `read_only`; (d) bind SQL; (e) `session_startup` explicit `--out` |
| **G3a** | Stale-literal gate | `grep -nE '28621\|28600\|2026-07-27\|2026-08-03' _raccoon_query.py` → **0 code-default hits** (measured baseline 9, §6 M5) |
| **G4** | Merge session templates → ONE | 8-section; every field carries `trade_source` + `units` + `db_derivable`; 6 UNRECOVERABLE marked `NOT-RECOVERABLE` |
| **G4b** | Standing-rule disposition | 0/6 map to a verified R-ID → park as `UNMAPPED:<slug>`; tombstone 5 dead IDs / 14 citations; delete only confirmed duplicate |
| **G4d** | 26-column matrix accepted | every Result-block field has a declared source class; 6 constant-zero excluded; `Bars` excluded; `weighted_mid` derived |
| **G4e** | **Reconciliation gate** | per session, CSV fills+net vs md trades+net with `source_layer`; 07-27 must read `111 / $5,852.24 (grid_csv)` vs `65 / $2,710.55 (md_report)`. **07-28 / 07-29 have no md baseline → MEASURE-FIRST** |
| **G4f** | Skill-layer independence | template auto-fill uses a self-contained read-only DuckDB query (26-col list embedded); `miniend` optional, never a hard dependency; failure ⇒ `DB_UNRESOLVED`, never a guess |
| **G5** | Pattern schema reconcile + extract | fix 27-declared/32-used drift; add `window_bounds [start_utc,end_utc]`; **no** PHASE_*→R-SESSION token join |
| **G6** | Name-deaths | as §3.4 |

---

## 5. Field dictionary — deltas only

| Field | Type / rule | Why |
|---|---|---|
| `trade_source` | enum `grid_csv` \| `bars_1min` \| `trader_authored` | 3-way source; a bool cannot express broker-only (hy4 V1) |
| `source_layer` | enum `grid_csv` \| `md_report` | 2.16× P&L gap — a count without a layer is meaningless |
| `fills_session_date` | date, parsed from stripped CSV `Entry time` (`%m/%d/%Y %I:%M:%S %p`) | filename is export date; values carry a **trailing space** (`'7/27/2026 '`) → `strip()` before `strptime` or every row fails (**RE**) |
| `trade_no` | int, per-export `Trade number` | half of the only valid dedup key (§9 N1) |
| `exports_seen` | text[] of `source_path` | one session can span 2+ exports that do **not** overlap (07-27 = morning block + afternoon block) |
| `fills_node` | path (S1-owned `evidence/fills/`) | names the home for the broker fields |
| `not_recoverable` | bool + literal `NOT-RECOVERABLE` | only for cells with **no** grid export; never fabricated from bars |
| `ob_column_status` | enum `real` \| `derived` \| `constant_zero` | 7 real / 1 derived / 6 constant-zero, measured |
| `overnight_window_def` | enum `same_day_pre_0700` \| `prev_calendar_day_full` \| `custom` + start/end | "overnight" is the bug; force a declared window |
| `db_identity` | `{path, size_bytes, bars_1min_rows, max_bucket}` | root stub (12,288 B) vs canonical (410,529,792 B) |
| `etd_unit` | enum `seconds` \| `usd` — **resolved: `usd`** | CSV `ETD` is `$25.16`-shaped on 504/504 rows (§9 N2); this closes the S2 `etd_usd` vs tinsel `etd_s` conflict by measurement, not by vote |
| `rule_tombstone` | text[] dead R-IDs + citation counts | 5 dead IDs / 14 citations; tombstone, don't invent |
| `window_bounds` | `[start_utc, end_utc]` on pattern events | only viable join key to session windows |

**Field × source (20 required Result-block fields): DB-proxy 4 / AUTHOR 10 / UNRECOVERABLE 6; moved: zero** (`IN`, hy4 §5C).
**v2 delta to that split:** with a grid export present, 3 of the 4 "DB-proxy" fields (MAE / MFE / ETD) are
**exact broker values**, not proxies (§9 N3). Bar-proxy is the *fallback*, never the default.
**`pnl_usd` is net of commission** — measured `120 ticks × $5 − $5.16 = $594.84`; the 5 fee columns are constant
`$5.16` and must **not** be subtracted a second time.

---

## 6. Measurements — each with its command

| # | Claim | Command (run from `E:/1TradingApp`) | Result | Tag |
|---|---|---|---|---|
| M1 | 26 columns | `python -c "import duckdb;c=duckdb.connect('TradingTools/data/replaydata.duckdb',read_only=True);print(len(c.execute(\"SELECT column_name FROM information_schema.columns WHERE table_name='bars_1min'\").fetchall()))"` | `26` | **RE** |
| M2 | NQ 22,984 rows, 07-30 05:00 → 11-27 18:15 | `SELECT instrument,min(bucket),max(bucket),count(*) FROM bars_1min GROUP BY 1` | `('NQ',2026-07-30 05:00,2026-11-27 18:15,22984)` | **RE** |
| M3 | 6 constant-zero columns | `SELECT count(DISTINCT spread),count(DISTINCT spread_bps),count(DISTINCT bid_depth_0_5),count(DISTINCT ask_depth_0_5),count(DISTINCT book_imbalance_0_5),count(DISTINCT liquidity_score_0_10) FROM bars_1min` | `(1,1,1,1,1,1)` | **RE** |
| M4 | `spread` ≠ ask−bid; `weighted_mid` derived | `SELECT min(spread),max(spread),min(ask_price_0-bid_price_0),max(ask_price_0-bid_price_0) FROM bars_1min WHERE instrument='NQ'` · `SELECT count(*) … abs((bid+ask)/2-weighted_mid)<1e-6` | `(0.0,0.0,25.0645,30.3379)` · `22984` | **RE** |
| M5 | stale literals | `grep -nE '28621\|28600\|2026-07-27\|2026-08-03' _raccoon_query.py \| wc -l` | **9** (2 level hits `:15`,`:46`; 1 July-dates line `:334`; 7 `2026-08-03` docs, one overlapping `:15`) | **RE** |
| M6 | skill references to the live scripts | `grep -cE "raccoon_query\|session_startup" .hermes/skills/raccoon-coach/SKILL.md` · `grep -ro "raccoon_query" .hermes/skills \| wc -l` | **17 lines** (either script) · **15 occurrences** repo-wide | **RE** |
| M7 | two skill trees exist | `grep -rc "raccoon_query" .agents/skills` | `raccoon-coach 10 · miniend 2 · session-continuity 3` — **identical to `.hermes/skills`** | **RE** |
| M8 | 15 CSVs / 3 folders | `glob('TradingTools/**/*.csv',recursive=True)` | `15` = 6 + 6 + 3 | **RE** |
| M9 | per-session fill census | per-file `csv.DictReader` + `Counter(Entry time[:10])` | 11-25: 84 · 07-27: 111 · 07-28: 147 · 07-29: 131 · 11-24: 31 = **504** | **RE** |
| M10 | naive price/time dedup destroys fills | `len({(Entry time,Entry price,Exit time,Exit price,Qty)})` vs row count | 07-27 99-row export → **72** (10 groups hold 2–4 distinct `Trade number`s); 11-25 84 → **57** | **RE** |
| M11 | `MFE − ETD = Profit` (USD) | parse `$`/`(x)`, assert `abs(MFE−ETD−Profit) ≤ 0.02` over all rows | **504/504 hold, 0 mismatches** | **RE** |
| M12 | broker columns populated | blank count per column over 504 rows | MAE/MFE/ETD/Profit **0 blank**; `Bars`=`0` **504/504**; `Commission`=`$5.16` **504/504**; 5 fee cols 1 distinct each | **RE** |
| M13 | 07-27 reconciliation | per-file `sum(money(Profit))` | `12 / $1,588.08` + `99 / $4,264.16` = **111 / $5,852.24**; `5852.24/2710.55 = 2.1591`; delta `46 / $3,141.69` | **RE** |
| M14 | overnight split | raccoon `--date 2026-11-25` vs `session_startup.py` same date | `<07:00` `25996.5/25830.5` vs prev-day `26949.5/25998.0` = **953 pt** high diff | **IN** (tinsel M3) |
| M15 | stale default damage | `_raccoon_query.py --date 2026-11-25` default run | **2,406 output lines**, most "BROKE 28621/28600" on a ~25,800 session — *not* 2,406 BROKE lines (v1 overstated) | **IN** (tinsel M9) |
| M16 | entry bracket | 84-fill join to `bars_1min` on entry minute | `(84,84,74,84,6.47,25.76,28.01)` → 10 fills outside bid-ask | **IN** (hy4 M5) |
| M17 | exit reason | 84 fills grouped by `Exit name` | `Close 48 / Stop1 18 / Target1 17 / Entry 1`; spread & imbalance `0.0` in every group → no discrimination | **IN** (hy4 M6) |
| M18 | 07-27 exports do not overlap | shared `(Entry time, Entry price)` between the two 07-27 files | **0 shared**; blocks 07:04–08:03 vs 13:41+ → the 111 sum is not double-counted | **RE** |

---

## 7. Decisions (recommendation + rejected alternative)

| # | Decision | Recommendation | Rejected |
|---|---|---|---|
| S5-D1 | Overnight meaning | split `overnight_pre_0700` vs `prev_day_full`, never copy | keep startup copy — 953 pt error + wrong midpoint (M14) |
| S5-D2 | Stale defaults | remove `--levels` default; parameterize date/window modes | leave — silent July levels on a Dec session (M5, M15) |
| S5-D3 | Fill reconciliation | separate `fills_reconcile` step (S1/S4), NOT inside the query scripts | make `_raccoon_query.py` parse CSVs — wrong tool boundary |
| S5-D4 | Order-book fields in template | **surface NONE** — 6 constant-zero, 1 derived | surface 3 as "optional context" — they are identically 0 (M3) |
| S5-D5 | S1 fills node | request `evidence/fills/`; stay container-agnostic pending D4 | invent a third location — 3-way conflict |
| S5-D6 | Standing rules | park 5 as `UNMAPPED:<slug>`; tombstone dead IDs; delete only confirmed dup | bulk-delete 6 as "copies" — loses 5 unmapped rules |
| S5-D7 | ETD unit | `etd_unit=usd`, measured; map S2 `etd_usd` explicitly | silent seconds/dollars mix — falsified by M11 |
| S5-D8 | CSV dedup key | `(source_path, Trade number)` | price/time dedup — deletes 27/99 07-27 rows and 27/84 11-25 rows (M10) |
| S5-D9 | MAE/MFE/ETD source | `grid_csv` exact first; `bars_1min` proxy only when no export | bar-proxy as the default — needlessly loses precision the broker already sent (M12) |

---

## 8. Risks

- **R0 (load-bearing): archive sweep kills the coach.** `_raccoon_query.py` lives in the archive folder and is skill-referenced (M6). G0 is the only guard.
- **R1: stale defaults = wrong-answer output** that looks authoritative (M5, M15).
- **R2: archive eats the fills** — 389 rows across 3 sessions in `Old TradingSessons/` (M9). G2b is the only guard; v1's 111-row carve-out would have saved a third of the folder.
- **R3: auto-fill overpromise** — 6 fields unrecoverable without a broker export; fabricating them poisons the record.
- **R4: node gap** — until S1 names `evidence/fills/`, broker fields drift back to prose.
- **R5: unit drift** `etd_s` vs `etd_usd` — now resolved to `usd` by measurement (M11), but only if G4d enforces it.
- **R6: dedup by price/time** silently deletes 27 real fills per session-sized export (M10) — a data-loss bug that raises no error.

---

## 9. What iteration 2 adds (named, each with its evidence)

1. **N1 — the CSV dedup key.** Unique key = (`source_path`, `Trade number`); cross-export overlap tested on full rows minus `Trade number`. Measured cost of the obvious key: the 99-row 07-27 export collapses to **72** under a price/time key because 10 groups hold 2–4 genuinely distinct trades (`69,70,71,72` identical at `2:57:59 PM / 28386.25 → 3:02:28 PM / 28322.50`); 11-25 collapses 84 → 57 (M10). One account (`Playback101`), rows differ only by `Trade number` → real contract-level fills, not re-export duplicates. **None of the four proposals tested this; v1 inherited "dedup" as an undefined word.**
2. **N2 — `ETD` is USD, and it is redundant.** `MFE_usd − ETD_usd = Profit_usd` on **504/504** rows (M11). This (a) settles `etd_s` vs `etd_usd` by measurement, (b) makes ETD derivable and therefore checkable, (c) gives G2b a one-line CSV-integrity assertion, and (d) corrects seaglass F9 ("seconds — AMBIGUOUS") and hy4 row 8 ("ETD seconds — DB proxy"): in an export the value is exact USD.
3. **N3 — MAE/MFE/ETD/Bars/Exit name are already broker columns.** 0 blank across 504 rows (M12). With an export the block is **9 broker-exact** (the 6 UNRECOVERABLE + MAE/MFE/ETD) **+ 10 author + 1 mixed** (trade-group time), not "6 unrecoverable + 3 bar-proxies". Bar-proxy is the fallback for sessions with no export. `Bars` = `0` on 504/504 → excluded, same species as the 6 constant-zero DB columns.
4. **N4 — there are TWO skill trees.** `.hermes/skills` and `.agents/skills` carry identical pointer counts (10 / 2 / 3 lines; M6/M7). A G0/S6 rewrite that touches one leaves the other pointing at the archived path. **Fix once, apply twice, verify both** (`grep -rc raccoon_query .hermes/skills .agents/skills` must match).
5. **N5 — the CSV has a 24th, unnamed column.** `DictReader` yields 24 keys, last is `''`; 23 named (RE). Ingest keying on "all 23 broker columns" silently carries a null, and `read_csv_auto(header=true)` invents a name. Drop it explicitly.
6. **N6 — carve-out scope was understated 3.5×.** `Old TradingSessons/` = **389 rows / 3 sessions**, not "111 / 07-27" (M9). 07-28 (147) and 07-29 (131) have **no md baseline** → their reconciliation is **MEASURE-FIRST**, not assumed to mirror 07-27's 2.16×.

---

## 10. Rejected because (explicit)

| Dropped | Because |
|---|---|
| Surface `spread` / `book_imbalance` / `liquidity_score` as template fields | constant-zero across all 22,984 NQ rows (M3) — zero information |
| Surface `Bars` from the broker CSV | constant `0` on 504/504 rows (M12) — same category error as the zero columns |
| Tighten entry price via bid/ask bracket | 10/84 fills fall outside it (M16) — cannot be a constraint |
| Infer exit reason from order-book | 4 exit names in 11-25, identical feature vector (M17) |
| Filename-based CSV lookup | filename = export timestamp; a 12-04 export holds the 11-25 session, an 08-02 export holds 07-27 (M8/M9) |
| Dedup CSVs by price/time | deletes 27 distinct fills in one export and 27 in another (M10) |
| Bulk-delete 6 standing rules as "copies" | 0/6 map to a verified R-ID; deletion loses 5 unmapped rules |
| Auto-fill per-trade Result block from `bars_1min` | 6 fields unrecoverable; no seconds column, no order label |
| Treat `ETD` as seconds | measured `$25.16`-shaped and `MFE−ETD=Profit` on 504/504 (M11) |
| Treat `SECTION_TEMPLATE.md` as a session template | it is section-authoring (178 l, `scripts/docs/`) |
| Re-decide the 08-03 triple in S5 | S4 owns it (md5 `4a827785`) |
| Quote "2,406 BROKE lines" | the run produced 2,406 lines total, *most* of them BROKE (M15) |
| Quote the folder as "6 files / 111 fills" | it holds 389 rows over 3 sessions (M9) |
| Report the canonical DB as 392 *and* 410 MB as if contradictory | one file: 410,529,792 B = 391.5 MiB (M1/§2.4) |

---

## REVIEW
```
DONE: S5 consolidation v2 — 11 sections, 6 named new items (N1-N6), 8 factual corrections, explicit rejected-because.
WORK: Re-measured DB schema/size, script+template line counts, 15 CSVs (504 rows, 5 sessions), dedup-key damage,
      MFE-ETD=Profit identity, skill-pointer trees. Kept v1 structure and every gate; fixed census, M5 dead-literal
      count, ETD unit, dedup rule, carve-out scope.
VERIFIED: python duckdb read_only (26 cols; 22984 NQ rows; 410,529,792 B; stub 12,288 B; DISTINCT 6 OB cols -> 1 each);
      wc -l scripts 404/277/223/138/164, templates 131/60/147/24/367/166/178; glob 15 CSVs -> 84/111/147/131/31;
      price/time dedup 99->72 and 84->57; MFE-ETD=Profit 504/504; grep stale literals 9.
UNCERTAIN: 07-28 / 07-29 md baselines unmeasured (MEASURE-FIRST); M14-M17 inherited (IN).
NEXT: iteration 3 — close MEASURE-FIRST items, freeze the 8-section skeleton.
```
