# P3-S2 — NEW REPORT data shape (Phase 3)
## 1. Actual report shapes found (per prototype: sections, fields, line counts)
- `2026-11-24_NQ_EU.md` (253l): Header (Market/Mode/Template basis/Rule principle/Isolation), Inherited doctrines, Local events, Predictions×3, Live read, Trades×10, Session Summary, End-of-session review, Patterns & hypotheses.
- `2026-11-24_NQ_0900-1000.md` (130l): Header, Inherited doctrines, Local events, Predictions×1, Trades×20, Session Summary. No Measured Facts/Lessons.
- `2026-11-25_NQ_EU.md` (167l): Header +`Sentiment`/`Pre-7am volume` (L7–8), Predictions×4, Trades×13 (Ticks+Net), Session Summary, Lessons, Market direction log. No doctrines/Local events/Measured Facts.
- `2026-11-25_NQ_0800-0900.md` (182l): Header, Inherited doctrines+L1–L3, Measured facts (Metric/Value+Read), Predictions×2, Trades×19, Session Summary.
- `2026-11-25_NQ_0900-1000.md` (222l): Header+Prior block/Day so far, Inherited+Lessons carried in, Measured facts, Predictions×3, Trades×25, Session Summary.

Common prediction fields: Time, Window, Status, `Prediction (≤10 words)`, Entry rationale, Key levels, Scenario A/B/C (Scenario/Trigger/Action), Risk plan (Stop/Target), Rules checked, Outcome. 11-25 EU #2–4 substitute Plan/Tape/Read (user).

## 2. Field-level disposition (KEEP / MERGE / DB-ONLY / DROP)
| Field | Disposition |
|---|---|
| Market/Mode/Prior block/Isolation | KEEP Header |
| Prediction, rationale, Scenarios, Risk Stop/Target, Rules checked, Outcome verdict | KEEP Predictions |
| Trades #/Dir/Entry/Exit/Time/Exit/P&L | KEEP Trades (+derived Ticks) |
| Measured facts Metric/Value+Read | KEEP only for defined open blocks, else omit |
| Session Summary metrics; Outcome long re-print; Lessons/End review/Rules-to-drill prose | MERGE → derived from Trades / short verdict+link / one Lessons record |
| Inherited doctrines; Local events; Market direction log; sentiment raw values | DB-ONLY (cite by ID) |
| Key levels derivable from DB bars | DB-ONLY typed fields; keep entry-used levels |
| Live read/Decision/By direction/Exit note prose; pause footers | DROP (fold lessons into Lessons) |
| Blank scaffold `___`/to-fill/to-complete/PENDING | DROP value; store NULL+reason |

## 3. Slop / too verbose / repeated content (file + line)
- Doctrines re-printed ×4, drifting: `11-24_NQ_EU.md:9-23`; `11-24_NQ_0900-1000.md:9-25`; `11-25_NQ_0800-0900.md:9-24`; `11-25_NQ_0900-1000.md:9-24` (file stems abbreviated hereafter).
- Local-events 09:00 rows duplicated: `11-24_NQ_EU.md:33-35` vs `11-24_NQ_0900-1000.md:33-35`.
- Same 09:00 event planned twice: `11-24_NQ_EU.md:129-163` (Pred#3 awaiting 8:45) vs `11-24_NQ_0900-1000.md:43-77` (Pred#1).
- Blank scaffold: `11-24_NQ_EU.md:60-64,103-107,141-145,157-158`; `11-24_NQ_0900-1000.md:55-59,71-72`; `11-25_NQ_0900-1000.md:68-72,84`.
- Placeholders: Rules `11-24_NQ_EU.md:80,123,161`; PENDING `11-25_NQ_EU.md:69,76,99,122`; `11-25_NQ_0800-0900.md:130`.
- Outcome/Summary re-print Trades: `11-24_NQ_EU.md:82,125` (Outcome), `:199-200` vs Net `:189`; `11-25_NQ_EU.md:46-49`.
- Story told 3×: `11-24_NQ_EU.md:195` Summary, `:214` End review, `:232` Patterns; footers repeat it: `:254`, `11-24_NQ_0900-1000.md:131`, `11-25_NQ_0800-0900.md:183`.

## 4. Old→new mapping (prototype field -> target table.field)
S2 FINAL names sections, not tables; `†`=proposed field.
- Market/Mode/Prior block/Isolation -> `Header.market†/mode†/prior_block†/isolation_note†`
- Metric/Value, Read -> `Measured Facts.metric†/value†/read†`
- Prediction text/rationale -> `Predictions.prediction_text†/rationale†`; Key levels -> `key_levels†`; Scenario rows -> `scenarios†`; Stop/Target -> `risk_plan†`; Rules checked -> `rules_checked†`; Outcome -> `outcome_verdict†+trade_ref†`
- Trades fields -> `Trades.trade_no†/dir†/entry_price†/exit_price†/entry_time†/exit_time†/exit_reason†/pnl_usd†/ticks†`
- Lessons/End review/Rules-to-drill -> `Lessons.cluster†/root_cause†/corrected_rule_ref†` (new, S2 FINAL §1.8)
- Doctrines/Local events/Direction log -> DB-ONLY reference `†`, cite by ID

## 5. Data-quality issues (dupes, missing fields, 08-10 pairs)
- No byte-identical pair among the 5 (md5 differ, §6). 11-25 0800 vs 0900: complementary contiguous blocks (close 08:56:22 vs entry 08:59:17), shared scaffold only, `diff`=298 lines. Assign crossing trade (#1 08:59:17→09:00:26) by entry time.
- 11-24: EU header claims 07:49–10:00, trades run 8:00:45→8:55:59; 0900 file runs 08:59:36→09:58:00. Trades complement; 09:00 planning duplicates (§3).
- Header windows false: `11-25_NQ_EU.md:1` claims 07:00–11:30, trades end 07:46:29; Pred#2–4 PENDING (`:76,99,122`) yet summary claims scored 4/13 (`:148`). No prediction→trade map exists (13 preds vs 87 trades).
- Schema drift: `11-24_NQ_EU.md:177` `#|dir|entry|exit|time|exit|P&L`; `11-25_NQ_0900-1000.md:170` `#|Dir|Entry → Exit|Time|Exit|P&L`; `11-25_NQ_EU.md:127` adds Ticks/Net. Net row absent `11-24_NQ_0900-1000.md:104`, `11-25_NQ_EU.md:141`.
- Free-text exits: `Stop1 (dragged)` (`11-25_NQ_EU.md:132`), `Entry` as exit (`11-24_NQ_0900-1000.md:86`).
- Formats: `8:00:45→8:01:35` (`11-24_NQ_EU.md:179`) vs `08:59:36→09:00:26` (`11-24_NQ_0900-1000.md:85`) vs en-dash (`11-25_NQ_EU.md:129`); commas inconsistent (`+$5513.40` vs `+$1,231.96`).
- Concurrent trades (`11-24_NQ_EU.md:187-188`, `11-25_NQ_EU.md:133-134`): time is not a key. No `08-010` typo in these 5 (grep none) — hunt corpus-wide later.
- Single-file sections: Sentiment/Direction log (11-25 EU), Live read (11-24 EU), Measured facts (11-25 blocks) — schema must allow absence.

## 6. How we validate (row counts, md5)
Run later, read-only. Reconcile to: predictions 3+1+4+2+3=13; trades 10+20+13+19+25=87; nets +$5513.40/−$563.20/+$2,432.92/+$1,231.96/+$1,671.00.
- `wc -l` sources (253/130/167/182/222) unchanged after copy; `md5sum` sources archived now.
- Target export sorted by PK must md5-match canonical re-export; second transform run → empty diff (idempotent).
- `grep -c '^### Prediction'` + trade-row counts vs loaded rows; awk-sum P&L per file vs nets above (≤$0.01).
- Every Outcome `trade_ref†` resolves; every R-ID resolves in rulebook; no NULL trade times/exit reason.

## 7. What must be MEASURED before building
- Blank census per file (`___`/to-fill/PENDING counts) → NULL-vs-backfill per field.
- Prediction→trade linkage: 13 preds vs 87 trades; which trades unowned (cf. `11-25_NQ_EU.md:148`).
- P&L formula on all 87: `ticks×$5−$5.16`? Sample `11-25_NQ_EU.md:46-49` (+104t → +$514.84); derive Ticks where absent.
- Exit vocabulary census (Close/Stop1/Target1/Entry/dragged) → closed enum.
- MAE/MFE: only `11-25_NQ_EU.md:48` (108/14t); bar coverage for other 86 trades?
- OBV/MFI continuous DB series vs episodic values (`11-25_NQ_EU.md:164-165`) for Signs Missed?
- One regex/decimal rule parses all 87 time+price strings (§5)?
- Identical-line census (0800-vs-0900 diff=298) to size DB-ONLY reference set.

## 8. One risk
Blank `Key levels/Stop/Target` (`11-24_NQ_EU.md:141-145`) were never filled at entry. NOT NULL schema forces invention or backfill from later bars — leaking future data into the pre-trade record and corrupting the prediction→outcome gap.
