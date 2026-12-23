# LOOP FINDINGS — 2026-11-26 (P5 + P6, 2026-12-19)

> Append-only. Facts that survived a gate, each with the query that reproduces it.
> The main model decides what enters `fact_store` (`add {content, origin, keywords, category}`).

## F1 — `rule_violations` was 0 for 11-26; the detector now derives from measured data

- Fact: "perf.db.rule_violations has 616 rows (24 rule_ids) but 0 for 2026-11-26; the
  detector derives VIOLATED from `mae_usd >= mfe_usd` (17 rows) and takes the rule ids
  from the instance table's `rule_ids`; `rule_violations.trade_id` joins `trades.id`."
- Query:
  `select count(*) from rule_violations rv join trades t on t.id=rv.trade_id where t.session_id='2026-11-26_NQ'` → 0
- Output: `miniend/rules/VIOLATIONS-2026-11-26.csv` = **9 rows, 5 rule_ids**
  (`R-ENTRY-02` 3 · `R-ENTRY-03` 2 · `R-ENTRY-05` 1 · `R-ENTRY-10` 2 · `R-MGMT-03` 1),
  all catalogue ids, `cmp` identical on re-run, live DB still 0.
- Caveat: `get_severity` only knows 25 ids → `R-ENTRY-10` lands `minor` (legacy table);
  cost uses `calculate_violation_cost` (R-ENTRY* = MAE × multiplier).

## F2 — the upload is split in two paths; only the stamp is missing

- Fact: "report path (`upload_session.py`, golden-gated) writes trades/session_blocks/
  sessions and leaves `lessons` at 0; `commit_lessons.py --apply` writes the 58 lesson
  rows (57 + `L-<date>-EOD` as kind=lesson); proven on a temp perf.db copy; live
  `perf.db.lessons` = 0."
- Query: `select count(*) from lessons` → 0; temp-copy commit → `inserted 58`.

## F3 — the loop is on the board

- `_loop/loop_state.py --list` now shows **L-P1…L-P5 DONE** (loop-rules-lessons/PLAN.md)
  and **L-STAMP HOLD** (owner stamp pending) — 18/23 gates done, 6 on hold.

## Still open (not a gate)

- `C1/C3/C4` stay `?` (owner: leave for now).
- the report renderer does not yet emit `**Lesson:** <id|None>` / `## END OF DAY`
  (golden re-baseline) — see `NEXT-LOOP-PERIPHERALS-2026-12-20.md` §4.

---

## Addendum — P5+P6 supervisor (2026-12-19, run 20261219-0443-loop-p5p6)

Exact `fact_store` payloads, signature `{content, origin: said|confirmed|inferred, keywords, category}`
(no fact_id, no tags, no 'derived'). NOT committed by this run — main model decides.
Correction to F3 above: the board after the LOOP-* gates reads `19/26 gates done, 7 on hold`
(LOOP-P1..P6 DONE; LOOP-P4-apply + LOOP-P4c-live HOLD "owner stamp pending").

### FACT-1 — rule_violations 0 for 11-26; detector derives 9 rows
- content: "2026-11-26_NQ: perf.db.rule_violations has 0 rows (616 total, 24 rule_ids); rule_violations.trade_id joins trades.id, not trade_num. The read-only violation_detector.py derives 9 violation rows from measured mae_usd>=mfe_usd on the 16 VIOLATED trade rows of INSTANCE-TABLE-v1.csv (8 trades carry recorded rule_ids -> 5 rule_ids: R-ENTRY-02 3, R-ENTRY-10 2, R-ENTRY-03 2, R-ENTRY-05 1, R-MGMT-03 1); MAE>=MFE also holds on 2 COMPLIED ties (T11,T32) which are not emitted."
- origin: confirmed
- keywords: [rule_violations, violation_detector, 2026-11-26, trade_id, mae_mfe]
- category: rules/lessons-loop
- reproducing:
  `python -c "import sqlite3; c=sqlite3.connect('file:TradingTools v2/data/duckdb/perf.db?mode=ro',uri=True); print(c.execute(\"select count(*) from rule_violations rv join trades t on t.id=rv.trade_id where t.session_id='2026-11-26_NQ'\").fetchone()[0])"` -> 0
  `python "TradingTools v2/scripts/core/violation_detector.py"` -> rows=9, rule_ids=5; CSV `miniend/rules/VIOLATIONS-2026-11-26.csv`

### FACT-2 — perf.db.lessons 0 rows; 58-row commit verified on a temp copy only
- content: "perf.db.lessons has 0 rows; commit_lessons --apply against the live perf.db is refused (exit 3) until the owner stamp. On a temp copy of perf.db, 58 rows (57 INSTANCE-TABLE-v1.csv + LESSON-EOD-2026-11-26.csv) commit as kind observation 40 / feedback 17 / lesson 1."
- origin: confirmed
- keywords: [lessons, commit_lessons, owner_stamp, temp_copy, 2026-11-26]
- category: rules/lessons-loop
- reproducing:
  `python -c "import sqlite3; c=sqlite3.connect('file:TradingTools v2/data/duckdb/perf.db?mode=ro',uri=True); print(c.execute('select count(*) from lessons').fetchone()[0])"` -> 0
  temp copy: concatenate INSTANCE-TABLE-v1.csv rows + LESSON-EOD-2026-11-26.csv row (58 lines incl header), then `commit_lessons.py --csv COMBINED.csv --apply --db temp_perf_copy.db` -> inserted=58 replaced=0; `select kind,count(*) from lessons group by 1` -> feedback 17, lesson 1, observation 40; live perf.db mtime still 2026-12-12 02:00:08.694562700 +0000

### FACT-3 — LOOP-* gates on the board
- content: "The 2026-11-26 rules/lessons loop gates are on _loop/loop_state.py+json: LOOP-P1, LOOP-P2, LOOP-P3, LOOP-P4, LOOP-P4b, LOOP-P4c, LOOP-P5, LOOP-P6 are DONE on disk (each with a reproducing command in its verifier); LOOP-P4-apply (commit_lessons --apply live) and LOOP-P4c-live (--target live --stamp) are HOLD with reason 'owner stamp pending'. Board: 19/26 gates done, 7 on hold."
- origin: confirmed
- keywords: [loop_state, LOOP-gates, 2026-11-26, owner_stamp]
- category: rules/lessons-loop
- reproducing: `python "TradingTools v2/_loop/loop_state.py" --list | grep -E "LOOP-|gates done"` -> 10 LOOP-* lines (8 DONE, 2 HOLD) + "19/26 gates done, 7 on hold"
