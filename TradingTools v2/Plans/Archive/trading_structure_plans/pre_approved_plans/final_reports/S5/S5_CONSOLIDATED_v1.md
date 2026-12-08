# S5 CONSOLIDATED — TEMPLATES + SCRIPTS (iteration 1: coordinator reduction)

> Author: Raccoon (coordinator) · Date: 2026-12-07 · Section: S5 TEMPLATES+SCRIPTS
> Basis: HANDOVER_PHASE6 §3/§4/§6, P2_S5_FINAL, P3_S5_DATA, and the four proposals
> (raccoon v2, seaglass v2, tinsel v3_FULL, hy4 v3_FULL) + raccoon CONCERNS_FINAL_PASS.
> Rule: **plans only** — no file moved, no DB written.
> **This is a REDUCTION, not a union.** Every retained number names its command; every drop names why.

---

## 0. One-line finding

**S5 is the only section about RUNNING code, and its two live scripts + the real fill record both sit inside folders S4 is about to archive.** The consolidated plan is therefore: extract tooling FIRST (O3), carve the fills out of the archive (O2), fix the two live scripts, merge six templates into ONE 8-section template whose per-trade block is broker-sourced — and never promise auto-fill for the 6 unrecoverable fields.

---

## 1. Build order this section imposes (from HANDOVER §3)

S5 owns the first two constraints, so S5 executes first:

| Order | Constraint | Owner | This section's action |
|---|---|---|---|
| 1 | **O3** `Trading sessons/query-ai-scripts/` moves as a unit to `D-LIVE-TOOLING` BEFORE the archive sweep | S5→S4 | Gate G0 |
| 2 | **O2** Fills before reports; CSVs are the record (07-27 = 111 fills / $5,852.24 vs md 65 / $2,710.55) | S4→S1,S2 | Gate G2b carve-out |
| 3 | **O6** `PHASE_*` ⊥ `R-SESSION-*` — no join exists | S3↔S5 | Gate G5 `window_bounds` bridge |

---

## 2. Artefact census (measured — do not re-propose)

**Scripts** — `Trading sessons/query-ai-scripts/` (misspelled, space; native-path/quoting hazard):

| Script | Lines | Disposition | Why |
|---|---:|---|---|
| `_raccoon_query.py` | 404 | **KEEP → `tooling/live/query-ai/`** | 17 `raccoon-coach` skill refs, 0 code callers |
| `session_startup.py` | 277 | **KEEP → `tooling/live/query-ai/`** | skill-referenced; produces pre-session block |
| `chunk_writer.py` | 223 | **REMOVE** | 0 callers, 0 skill refs, self-declared ~8KB workaround |
| `benchmark_subagent.py` | 138 | **REMOVE** | 0 callers, 0 skill refs, one-off Sep-2026 |
| `TOOL-ISSUES.md` | 164 | **KEEP** (widen) | 9 issues, **0 closed** |

**Templates** (7 artefacts → 1 session template + 1 pattern schema + 1 prep + 1 section-template + 2 name-deaths):

| Artefact | Lines | Disposition |
|---|---:|---|
| `temp-2026-08-02_NQ_Session GenTemplate .md` | 131 | MERGE input (richest per-trade field set) |
| `template_11_25_session.md` | 60 | MERGE input (4-doc skeleton) |
| `(-2026-08-03_NQ_template.md` | 147 | **S4-OWNED** triple md5 `4a827785` — cite, don't re-decide |
| `template_NQ_EU_patterns.md` | 367 | KEEP 25-field schema + 5 heuristics; aggregates DB-only |
| `template_NQ_EU_session.md` | 166 | **DELETE NAME** — md5 `dc7778c7` = filled 08-10 report |
| `11-24_trading_prep_9_10am.md` | 24 | KEEP as `guidance/pre_session_prep.md` (prose, 0 table rows) |
| `scripts/docs/SECTION_TEMPLATE.md` | 178 | **NOT A SESSION TEMPLATE** — `D-GUIDANCE` (section authoring) |

**Grid CSVs — the real per-trade record (15 files / 3 folders; filename = export timestamp, NOT session date):**

| Folder | Files | Fills | Session date (parsed from `Entry time`) |
|---|---|---:|---|
| `miniend/scripts/testing_trading-11_25/` | 6 | 84 | **all 2026-11-25** (13+16+25+19+4+7) |
| `miniend/TradingWorkflow/Old TradingSessons/` | 6 | 111 (two 07-27 files) | **2026-07-27** |
| `miniend/scripts/testing_trading-11_24/` | 3 | not counted | 11-24 expected — verify |

**DB** — canonical `TradingTools/data/replaydata.duckdb` (392 MB), `bars_1min` = **26 columns**, NQ **22,984 rows**, 2026-07-30 05:00 → 2026-11-27 18:15. Root `data/replaydata.duckdb` = **12,288 B stub, 0 tables** (+`features/`+`raw/`).

---

## 3. What dies / merges / moves

1. **4 scripts → 2 live + 2 dead.** Live two move as a unit to `tooling/live/query-ai/` (G0). Dead two removed after census (G2).
2. **6 templates → 1 `session_template.md`** (8-section, S2 grain) at `session/template/session_template.md` (both S1 v3 trees agree on the node).
3. **Pattern schema extracted** to `session/template/pattern_schema.md`; event entries + 14-day aggregates → DB-only.
4. **2 name-deaths:** `template_NQ_EU_session` name removed (content = 08-10 report); `(-2026-08-03…` → S4's canonical name.
5. **`SECTION_TEMPLATE.md` kept in `D-GUIDANCE`** — category error to treat as a session template.
6. **NEW input class `grid_csv`** — a broker export the template *consumes*, not a template and not a destination. Carve the 6 `Old TradingSessons/` CSVs out of the S4 archive sweep (G2b) or the 111 fills vanish.
7. **6 of 14 order-book columns dropped as `constant_zero`**; `weighted_mid` demoted to `derived`. No microstructure block in the template.

---

## 4. Migration order with gates

Inherited **S5-G0..G6**, hard rule **G1 before G2**. New sub-gates:

| Gate | Step | Pass condition |
|---|---|---|
| **G0** | Move `query-ai-scripts/` as unit → `tooling/live/query-ai/` | folder moved; S4 archive excludes it; skill pointers updated (S6) |
| **G1** | Skill-ref + code-caller census before ANY deletion | every script's `.py` callers AND skill refs recorded; nothing removed on call-graph alone |
| **G2** | Remove `chunk_writer.py`, `benchmark_subagent.py` | removed; TOOL-ISSUES updated |
| **G2b** | **CSV resolver + carve-out** | all 15 CSVs indexed by *parsed* `fills_session_date`; overlapping re-exports deduped; 6 `Old TradingSessons/` CSVs excluded from S4 sweep. Rejected: filename lookup (12-04 export → 11-25 session) |
| **G3** | Fix 2 live scripts in place | (a) split `overnight_pre_0700` vs `prev_day_full`, never copy; (b) remove/parameterize stale defaults; (c) DB identity guard + `read_only`; (d) bind SQL; (e) `session_startup` explicit `--out` |
| **G3a** | Stale-literal gate | `grep -nE '28621|28600|2026-07-27|2026-08-03' _raccoon_query.py` → 0 code-default hits |
| **G4** | Merge session templates → ONE | 8-section; each field carries `trade_source` + `units` + `db_derivable`; 6 UNRECOVERABLE marked `NOT-RECOVERABLE` |
| **G4b** | Standing-rule disposition | 0/6 map to verified R-ID → park as `UNMAPPED:<slug>`; tombstone 5 dead IDs / 14 citations; delete only confirmed duplicate |
| **G4d** | 26-column matrix accepted | every Result-block field has a declared source class; 6 constant-zero excluded |
| **G4e** | **Reconciliation gate** | per session, CSV fills+net vs md trades+net with `source_layer`; 07-27 must read `111 / $5,852.24 (grid_csv)` vs `65 / $2,710.55 (md_report)` |
| **G5** | Pattern schema reconcile + extract | fix 27-declared/32-used drift; add `window_bounds [start_utc,end_utc]`; **no** PHASE_*→R-SESSION token join |
| **G6** | Name-deaths | as §3.4 |

---

## 5. Field dictionary — deltas only

| Field | Type / rule | Why |
|---|---|---|
| `trade_source` | enum `grid_csv` \| `bars_1min` \| `trader_authored` | 3-way source; bool can't express broker-only (hy4 V1) |
| `source_layer` | enum `grid_csv` \| `md_report` | 2.16× P&L gap — a count without a layer is meaningless |
| `fills_session_date` | date, parsed from CSV `Entry time` (`%m/%d/%Y %I:%M:%S %p`) | filename is export date, not session |
| `fills_node` | path (S1-owned `evidence/fills/`) | names the home for the 6 broker fields |
| `not_recoverable` | bool + literal `NOT-RECOVERABLE` | 6 per-trade fields never fabricated from bars |
| `overnight_window_def` | enum `same_day_pre_0700` \| `prev_calendar_day_full` \| `custom` + start/end | "overnight" is the bug; force a declared window |
| `db_identity` | `{path, size_bytes, bars_1min_rows, max_bucket}` | root stub vs canonical 410 MB |
| `etd_unit` | enum `seconds` \| `usd` | resolves `etd_s` vs S2 `etd_usd` from one CSV col |
| `rule_tombstone` | text[] dead R-IDs + citation counts | 5 dead IDs / 14 citations; tombstone, don't invent |
| `window_bounds` | `[start_utc, end_utc]` on pattern events | only viable join key to session windows |

**Field × source (20 required Result-block fields): DB-proxy 4 / AUTHOR 10 / UNRECOVERABLE 6. Moved: zero.**

---

## 6. Measurements — each with its command

- **M1 26 cols:** `SELECT count(*) FROM information_schema.columns WHERE table_name='bars_1min'` → 26; NQ 22,984 rows.
- **M2 constants:** `SELECT DISTINCT spread,spread_bps,bid_depth_0_5,ask_depth_0_5,book_imbalance_0_5,liquidity_score_0_10 FROM bars_1min` → one row `(0,0,0,0,0,0)`; `spread` min=max=0.0 while `ask_price_0−bid_price_0` spans 25.06–30.34; `weighted_mid=(bid+ask)/2` on 22,984/22,984.
- **M3 overnight:** raccoon `<07:00` 25996.5/25830.5 vs startup prev-day 26949.5/25998.0 — **953 pt** high diff; yesterday value matches but startup copies prev-day into both.
- **M4 stale literals:** `grep -nE '28621|28600|2026-07-27|2026-08-03' _raccoon_query.py` → 22 matched lines; `--levels 28621,28600` default emits 2,406 "BROKE" lines on a 25,800 session.
- **M5 reconciliation:** 07-27 `12/$1,588.08 + 99/$4,264.16 = 111/$5,852.24`; `/2,710.55 = 2.1591`; delta `46 / $3,141.69`.
- **M6 CSVs:** `glob **/*.csv` → 15 files; 6 in `testing_trading-11_25/` all dated 2026-11-25.
- **M7 entry bracket:** 84 fills → `(84,84,74,84,6.47,25.76,28.01)`; 10 fills outside bid-ask → soft hint only.
- **M8 exit reason:** 84 fills / 4 exit names, spread=imbalance=0.0 for every group → **no discrimination**.

---

## 7. Decisions (recommendation + rejected alternative)

| # | Decision | Recommendation | Rejected |
|---|---|---|---|
| S5-D1 | Overnight meaning | split `overnight_pre_0700` vs `prev_day_full`, never copy | keep startup copy — 953 pt error + wrong midpoint |
| S5-D2 | Stale defaults | remove `--levels` default; parameterize date/window modes | leave — silent July levels on a Dec session |
| S5-D3 | Fill reconciliation | separate `fills_reconcile` step (S1/S4), NOT in query scripts | make `_raccoon_query.py` parse CSVs — wrong tool boundary |
| S5-D4 | Order-book fields in template | **surface NONE** — 6 constant-zero, 1 derived | surface 3 as "optional context" — they are identically 0 |
| S5-D5 | S1 fills node | request `evidence/fills/`; keep container-agnostic pending D4 | invent a third location — 3-way conflict |
| S5-D6 | Standing rules | park 5 as `UNMAPPED:<slug>`; tombstone dead IDs; delete only confirmed dup | bulk-delete 6 as "copies" — loses 5 unmapped rules |
| S5-D7 | ETD unit | `etd_unit` enum; map S2 `etd_usd` explicitly | silent seconds/dollars mix |

---

## 8. Risks

- **R0 (load-bearing): archive sweep kills the coach.** `_raccoon_query.py` (17 skill refs) lives in the archive folder. G0 is the only guard.
- **R1: stale defaults = wrong-answer output** that looks authoritative (M4).
- **R2: archive eats the fills** (07-27 CSVs in `Old TradingSessons/`). G2b is the only guard.
- **R3: auto-fill overpromise** — 6 fields unrecoverable; fabricating them poisons the record.
- **R4: node gap** — until S1 names `evidence/fills/`, broker fields drift back to prose.
- **R5: unit drift** `etd_s` vs `etd_usd`.

---

## 9. Rejected because (explicit)

| Dropped | Because |
|---|---|
| Surface `spread`/`book_imbalance`/`liquidity_score` as template fields | measured constant-zero across all 22,984 NQ rows (M2) — zero information |
| Tighten entry price via bid/ask bracket | 10/84 fills fall outside it (M7) — cannot be a constraint |
| Infer exit reason from order-book | 4 exit names, identical feature vector (M8) |
| Filename-based CSV lookup | filename = export timestamp; 12-04 export holds the 11-25 session (M6) |
| Bulk-delete 6 standing rules as "copies" | 0/6 map to a verified R-ID; deletion loses 5 unmapped rules |
| Auto-fill per-trade Result block from `bars_1min` | 6 fields unrecoverable; no seconds column, no order label |
| Treat `SECTION_TEMPLATE.md` as a session template | it is section-authoring (178 l, `scripts/docs/`) |
| Re-decide the 08-03 triple in S5 | S4 owns it (md5 `4a827785`) |

---

## REVIEW
```
DONE: S5 consolidated reduction (iteration 1). 7 sections + explicit rejected-because.
      4 scripts→2 live+2 dead; 6 templates→1; grid_csv carved out; 6 constant-zero cols dropped.
WORK: Read P2/P3 + raccoon/seaglass/tinsel/hy4. Adopted 26-col, 2.16×, overnight-split,
      reconciliation gate. Rejected 8 items with reasons.
VERIFIED: numbers carried from HANDOVER §5/§6 correction ledger (coordinator re-derived).
UNCERTAIN: coordinator D4 (S2 day-container) pending; human must confirm which scripts still run (D5).
NEXT: hand to deepseek-free for iteration 2.
```