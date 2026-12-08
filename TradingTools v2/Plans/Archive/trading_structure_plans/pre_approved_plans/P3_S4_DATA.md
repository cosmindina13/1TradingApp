# P3-S4 — OLD MODEL data shape (Phase 3, coordinator-authored)

## 1. Actual table/field shapes found in the files (per old report/template)

**A. Per-trade detail block (07-28 S1, 07-29)** — the richest shape:
`Entry, Exit, Duration, P&L, Exit reason, MAE, MFE, ETD` + `What Actually Happened` + `Entry Quality (vs 5-bar high, vs VWAP)` + `Exit Quality Score = (exit−entry)/(high−entry)` + `Volume/Price Behavior` + `What You Did Right / To Improve / For Next Time`.

**B. Session summary table (07-28 S1, 07-29, 07-27):** `Trade | Entry Time | Exit Time | Entry Price | Exit Price | Pts | Net P&L | Duration` + TOTAL row.

**C. Full trade log (07-27, 52 trades):** `# | Time | Direction | Entry | Exit | Ticks | P&L | Exit Type | Duration | MAE | MFE` — the widest table; the DB target.

**D. Prediction block (08-03 EU):** `Time | EU window | Status | Prediction ≤10 words | Entry rationale | Key levels | Risk plan | Rules used (R-IDs) | Raccoon said | Score` + **Scenario table** `A/B/C | Trigger | Action`.

**E. Prediction scorecard (07-29):** `# | Prediction ≤10 words | Type | Outcome | P&L Impact | Worst?` — per-trade, 2 predictions each.

**F. Rule-compliance table (07-27, 08-03):** `Rule | Trades | Violation` + `Rules followed / Rules violated` per trade.

**G. Temporary-rule candidate block (08-03):** `Rule ID | Name | Trigger | Threshold | Cost observed | Rationale | Check before | Promotion criteria` + **measurement tracker** `Date | Trade# | MFE | MAE | Ratio | Captured | Capture% | ≥85%? | $bled | Promoted?`.

**H. Pattern-log schema (08-10 patterns):** 30-field `SESSION…STATUS` schema (Phase A/B/C/D, ratios, no absolute prices) — already DB-shaped.

**I. Phase breakdown (07-27):** `Phase | Time | Trades | Net P&L | Key Pattern`.

**J. Raccoon feedback prose (all files):** narrative + emoji + "roast" + "Soft Paw Moment" — wrapper, not data.

## 2. Field-level disposition (KEEP / MERGE / DB-ONLY / DROP)

- **DB-ONLY (→ trades table):** Entry, Exit, Time, Direction, Ticks, P&L, Exit Type, Duration, MAE, MFE, ETD — the per-trade numbers.
- **DB-ONLY (→ predictions table):** Prediction ≤10 words, Type, Outcome, P&L Impact, Worst?, Scenario A/B/C, Key levels, Risk plan.
- **DB-ONLY (→ rules_violated table):** Rule ID, Trade#, Violation type.
- **DB-ONLY (→ rule_candidates table):** temp-rule fields + tracker (MFE/MAE/Ratio/Captured/Capture%/Promoted).
- **MERGE (→ 8-section report S3/S4/S6):** Entry Quality, Exit Quality Score, What Actually Happened, What You Did Right/Improve — these are report prose, derived from DB numbers.
- **KEEP (→ reference/pattern-log):** the 30-field pattern schema (H) — already structured.
- **DROP:** Raccoon feedback prose (J), emoji, "roast", "Soft Paw Moment", duplicated headers (07-28 S1 has "Trade 2" header twice, lines 122-124).

## 3. Slop / too verbose / repeated content (file + line)

- **07-28 S1 L122-124:** "Trade 2" header duplicated verbatim.
- **07-28 S1 L25-60:** Raccoon Feedback block (~35 lines) wraps 3 data points — 90% prose.
- **08-03 EU L9-56:** two full temp-rule blocks (R-MGMT-07, R-MGMT-08) embedded in a session report — belong in the rulebook, not the report.
- **08-03 template L7-9 and L40-42:** "Raccoon Pre-Commit Rule Callout" block duplicated verbatim.
- **07-27 L20-75:** 52-row table + L79-94 summary + L97-106 phase breakdown — the same trades counted 3×.
- **07-29 L358-374:** session summary table repeats the per-trade blocks above it.
- **All files:** "What Actually Happened" + "What You Did Right" + "For Next Time" per trade = 3 prose blocks per trade, ~15 lines each.

## 4. Old→new data mapping (source field → target table.field)

- `Entry/Exit/Time/Direction/Ticks/P&L/Exit Type/Duration/MAE/MFE` → `trades.entry_price, exit_price, entry_time, direction, ticks, pnl, exit_type, duration, mae, mfe`
- `Prediction ≤10 words / Type / Outcome / P&L Impact / Worst?` → `predictions.text, type, outcome, pnl_impact, is_worst`
- `Scenario A/B/C / Trigger / Action` → `predictions.scenarios (JSON)`
- `Rule ID / Trade# / Violation` → `rule_violations.rule_id, trade_id, type`
- `Temp-rule fields + tracker` → `rule_candidates (JSON)`
- `Pattern schema (30 fields)` → `pre_london_patterns.*` (already 1:1)
- `Exit Quality Score` → `trades.exit_quality_score` (derived, store)

## 5. Data-quality issues (dupes, missing fields, type, 08-10 pairs, 08-010 typo)

- **08-10 group (4 files):** `2026-08-010_NQ_US.md` (typo date), `2026-08-10_NQ_EU.md`, `2026-08-10_NQ_EU_patterns.md`, `2026-08-10_NQ_MID.md` — `08-010_NQ_US` and `08-10_NQ_MID` are both 5106 bytes (likely byte-identical pair); verify md5.
- **Missing fields:** 07-28 S1 `Risk plan: Stop [TBD] / Target [TBD]` (L19-21) — unfilled.
- **Type:** MAE/MFE stored as "$20 (0.5 pts)" — split into `mae_usd` + `mae_ticks`.
- **Dupes:** 07-28 S1 "Trade 2" header ×2; 08-03 template callout ×2.
- **08-03 pair:** `(-2026-08-03_NQ_template.md` (leading paren in filename) + `temp-2026-08-02_NQ_Session GenTemplate .md` — byte-identity unverified.

## 6. How we validate the migrated data (row counts, md5)

- `SELECT count(*) FROM trades` = sum of per-file trade rows (07-27=52, 07-28 S1=5, S2=5, 07-29=12, 08-03 EU=5).
- md5 the 08-10 group + 08-03 pair before merge.
- Reconcile `sum(pnl)` per session = reported session total.
- Row-count per (session, trade#) — no gaps.

## 7. What must be MEASURED before building

- md5 of the 4 08-10 files + 2 08-03 files.
- Exact trade count per file (grep `^### Trade`).
- Field completeness: which files have MAE/MFE/ETD vs missing.
- The 30-field pattern schema's actual fill rate across 08-10 entries.

## 8. One risk

The corpus is **~258K tokens (3.4× the 76.8K window)** — Bonsai cannot load it. Phase 3 must slice by file-group (1-2 files per run), not by section. The 07-27 file alone (52 trades × 11 fields) is ~13K tokens; the 4-folder read is the wall.