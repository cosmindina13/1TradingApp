# NEXT LOOP PERIPHERALS — what is left after the 2026-11-26 loop (for 2026-12-20)

> Status: OPEN. Written 2026-12-19 after the loop plan was declared COMPLETE.
> Parent: `TradingTools v2/miniend/rules/plans/PLAN.md` (COMPLETE) · operator guide:
> `TradingTools v2/miniend/docs/rules/RULES-LESSONS-OPERATOR.md`.
> Scope for the built loop: 2026-11-26 only. Everything below is the *periphery*.

## 0. What is DONE (do not rebuild)

- P0 registry + lesson template · P1 `facet_query.py` · P2 `measure_facets.py` ·
  P3 A2–A4/B1–B4 · P4 `t4_write.py` + `commit_lessons.py` + 57-row instance table ·
  P4b lesson sheets v2 (34-col schema, Bonsai-authored `event_desc`/`lesson_text`/
  `rule_ids`/`cluster`) · P4c EOD (`eod_write.py`, `EOD-2026-11-26.csv`,
  `LESSON-EOD-2026-11-26.csv`) + `UPLOAD-2026-11-26.md`.
- verified: 57 rows × 34 cols, 0 empty, 0 measurement leak, verdicts 25/17/15,
  `cmp` identical, `perf.db` untouched, 14 tests, report GOLDEN PASS (test target),
  commit 58 rows on a temp DB copy (incl. EOD as kind=lesson).

## 1. The owner stamp — the only thing standing between "ready" and "in the DB"

1. `upload_session.py --date 2026-11-26 --fragments … --stamp-create` (review the renders)
2. `upload_session.py … --target live --stamp` (report side: trades/blocks/sessions)
3. `commit_lessons.py --csv INSTANCE-TABLE-v1.csv --apply --db perf.db` (lessons, 57)
4. `commit_lessons.py --csv LESSON-EOD-2026-11-26.csv --apply --db perf.db` (EOD row)
Stop-where: the existing `stamp.json` is the 2026-12-12 one — a live run verifies its
hashes first, so re-stamp is mandatory. Backup `perf.db` first (checklist in
`miniend/docs/operations/upload-session.md`).

## 2. P5 — violation detector (`rule_violations` is 0 rows for 11-26)

- build a detector run for 11-26 (and 11-25/11-24 later); today the EOD `rule_check`
  is *derived* from VIOLATED rows' `rule_ids` (`R-MGMT-01|R-ENTRY-02`), not detected.
- gate: ≥1 violation row for 11-26, or a documented CLEAN with the query that proves it.

## 3. P6 — fact_store findings + `loop_state` LOOP-* gates

- store only findings that survive a gate; `fact_store add {content, origin, keywords, category}`
  (no `fact_id`, no `tags`, no `derived`); every stored fact needs a reproducing query.
- `_loop/loop_state.py --list` is the board; the 79-… loop gates are not yet in it.

## 4. Golden re-baseline — render the two new template elements

- `**Lesson:** L-<date>-T<nn>|None` per block/trade, and the `## END OF DAY — trader's own
  review` block, are documented in `session_template.md` but the renderer
  (`wrap_predictions.py` / `assemble.py`) does not emit them (golden-gated: the
  `golden_2026-11-26.json` `stage_sha` keys parse/load_predictions/normalize/enrich/
  segment_predictions/wrap_predictions/render must be regenerated in one pass).
- gate: re-render → new `stage_sha` → GOLDEN PASS → then the rendered day doc carries both.

## 5. C-facets (C1/C3/C4) — NOT IMPLEMENTED, owner: test them in a live session then judge

- state measured 2026-12-19: **57/57 rows are hard-coded `?`** (`t4_write.py` sets
  `C1="?"`, `C3="?"`, `C4="?"` on every row) — nothing fills them yet.
- owner rule (2026-12-19): keep the columns and **test them in a live trading session**
  to see if `C1 intent` / `C3 self` / `C4 risk` are useful; if not, remove them.
- to test: Bonsai tags C1 (follow|fade|scalp|wait|EXPERIMENT), C3 (patient|hope|
  need-recover|revenge|tilt) and C4 (stop ticks vs swing/ATR, target set pre-entry, size)
  from the block text — same authoring slot as `event_desc`/`lesson_text`; `?` = unknown.
- drop path if judged useless: remove the 3 columns from the 34-col schema in one sweep
  (`t4_write.py` COLUMNS + `lesson-template.md` + `lessons_sheets.py` + tests).

## 6. Wider scope (after the 11-26 loop is CI-green)

- run the same loop on 11-24 and 11-25 (registry facets, `t4_write`, sheets, EOD).
- `report-format.md` / `session_template.md` cross-links to the operator guide.
- `rule_violations` detector also for 11-25/11-24 (P5 widened).
- `D.direction_call_rate`, `A3.level` (needs a levels table) — registry `OPEN` rows.

## 7. Housekeeping done in this cleanup

- `miniend/rules/plans/` = the plan set (PLAN COMPLETE, LOOP-FIRST-BUILD COMPLETE, LOOP-DECISIONS,
  LOOP-REFERENCE, README, PLAN-v1-draft) — this file is the hand-off.
- operator guide: `miniend/docs/rules/RULES-LESSONS-OPERATOR.md` (templates, scripts,
  Bonsai slot, upload commands, verification, known gaps).
