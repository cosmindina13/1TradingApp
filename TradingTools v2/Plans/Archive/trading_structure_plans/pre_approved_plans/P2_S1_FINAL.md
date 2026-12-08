# P2-S1 — SKELETON (stable first iteration)

## 1. The tree (folder + file layout)

```
TradingTools v2/
+-- rules/            # D-RULES — single source of truth (TradingRuleBook.md, TradingRuleBook-index.md, Daily_Events_UTC.md, OBV_MFI_RuleBook.md, query-catalog.md, perf.db.schema.md, event-list.md, trading-reference.md, trade-analysis.md; last two reduced)
+-- guidance/         # D-GUIDANCE — methodology; rules cited by R-ID, never restated
+-- reference/        # D-REFERENCE — stable lookup data
+-- session/          # D-SESSION — exactly ONE session store
|   +-- template/     # ONE session_template.md (8 sections) + pattern-log schema
|   +-- 5 current reports (11-24, 11-25; named per §2)
|   +-- archive/      # REPORT-OLD / REPORT-UNSTRUCTURED (07-27..08-10)
+-- evidence/         # D-EVIDENCE-DB — machine output, re-derivable
|   +-- findings/     # 54 machine-generated files
+-- index/            # D-DOCS — Trading_Index.md, event-list.md
+-- data/             # D-EVIDENCE-DB — replaydata.duckdb, perf.db
+-- _plan/            # this plan's output (01..13)
```

Skills live OUTSIDE the tree: `.hermes/skills` (miniend, raccoon-coach, daily-events).

## 2. Naming rules
- Session report: `YYYY-MM-DD_NQ_<window>.md` (UTC date, instrument, window = `EU` or `HHMM-HHMM`).
- Reference doc: `<topic>.md`, lowercase-hyphen, no date.
- Evidence file: `<type>_<YYYYMMDD>_<HHMMSS>.<ext>`.
- Lessons are NOT separate files — section S8 inside the session report.

## 3. What dies (and why)
- 11_25 `template_NQ_EU_*` report content — reports wearing a template's name (originals exist).
- 11_25 patterns event entries + 14-day aggregates — re-derivable from replaydata.duckdb.
- `trading-reference.md` rule content — 1:1 duplicate of the rule book; reduced to pointers.
- `trade-analysis.md` field details — duplicates rule-book fields; skeleton survives.
- One copy of each byte-identical 08-10 pair (md5 dc7778c7..., d659ac7f...) — duplicates.
- All 54 `findings/` files — machine output, re-derivable; evidence, never a reference.
- Blank "key levels" blocks (11-24 EU) — empty scaffold.
- Placeholder "rules checked" lines (11-24 EU) — unfilled.
- Prediction outcome blocks duplicating the trades table — DERIVED-COPY.
- Session summary metrics + narrative + scorecards (11-24) — DERIVED-COPY.
- "Pause playback" footers (11-24 EU, 0900-1000) — PROCESS.TODO-MARKER.
- "Inherited doctrines" master volume table (both 11-24 files) — merged into the rule book.
- The 21 plan documents after the rebuild — stale mapping output; 13 survives.
- Old folders after step 12 — superseded by the new tree.

## 4. Migration order
1. Build empty target folders.
2. Copy rule book + reference docs into rules/.
3. Create ONE canonical template (8 sections).
4. Migrate CURRENT reports (11-24, 11-25) into session/; apply deletions.
5. Migrate OLD reports into session/archive/; keep one copy per 08-10 pair.
6. Copy findings/ into evidence/findings/.
7. Copy reference docs into reference/.
8. Reduce trading-reference.md + trade-analysis.md.
9. Trim the 3 trading skills.
10. Rewrite Trading_Index.md, move to index/.
11. Run full §8 validation.
12. Delete old folders + 21 plan docs (keep 13).

Each step is verified before the next (ls, file presence, 8 sections, md5). Critical rule: copy, never move, until step 12.

## 5. Open decisions + my recommendation
- `11-24_trading_prep_9_10am.md` (unstructured pre-session plan) — keep as the pre-session prep template in session/template/. Why: only pre-session artifact.
- `event_phase_classifier_plan.md` + `event_phase_classifier_status.md` (unexamined) — leave in place; examine in a later round. Why: unexamined content cannot be classified.
- Standalone lesson files — do NOT create; lessons stay in S8. Why: re-creates the parallel-store problem.

## 6. What must be MEASURED before building
- Top-level mismatch: inventory says "4 dirs + 5 loose docs", listing shows 3 + 6 — re-measure with `ls -la` before step 1.
- File counts (verified 4/4): TradingWorkflow 94/36 md; 11_24 14/10; 11_25 12/6; docs 6/6.
- Byte-identity of the 08-10 pairs — re-verify before step 5.
- Findings coverage: only 1 of 54 read; verify the machine-output pattern for the rest.
- Skill line counts — measure for reducibility to < 200 lines.

## 7. One risk
The top-level classification mismatch is load-bearing: one misclassified item makes the whole tree wrong from step 1. Fix: one `ls -la` before step 1; skip it and the tree must be rebuilt.
