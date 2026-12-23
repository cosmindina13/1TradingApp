# P4c — COMPLETE THE 2026-11-26 SESSION: two upload-ready files + the close-out

You are the supervisor. Repo `E:/1TradingApp`. Everything you need is inline below —
**do not hunt for earlier briefs.**

## Goal

The 2026-11-26 lesson prototype exists (`INSTANCE-TABLE-v1.csv`, 57 rows, 34 cols;
`LESSON-TEXT-2026-11-26.csv`, 57 rows; `lessons_sheets.md` rendered). Finish the session
as if it were CLOSED and prepare the **two files to upload to the DB**:
1. the lesson rows (`LESSON-TEXT-2026-11-26.csv` / the 34-col instance table), and
2. the end-of-day review row (from `miniend/docs/rules/end-of-day-template.md`).

## Read first (short, do not wander)

- `TradingTools v2/miniend/docs/rules/lesson-template.md` — the sheet shape (authority)
- `TradingTools v2/miniend/docs/rules/end-of-day-template.md` — the day-close block (new, read §2/§3)
- `TradingTools v2/scripts/core/t4_write.py` — the generator (34 cols, already working)
- `TradingTools v2/scripts/core/commit_lessons.py` — the DB upload path (`--apply --db`)
- `TradingTools v2/miniend/rules/INSTANCE-TABLE-v1.csv` + `LESSON-TEXT-2026-11-26.csv`
- `TradingTools v2/miniend/rules/lessons-2026-11-26.md` — the seed narrative (`- END OF DAY — trader's own review: "…"` at its END OF DAY line)

## Do — 3 deliverables

### D1. End-of-day block (renderer + data row)

- Parse the verbatim quote from `lessons-2026-11-26.md` line
  `- END OF DAY — trader's own review: "…"` (do NOT paraphrase it; the quote is authority).
- Derive the session facts with SQL from `perf.db` session `2026-11-26_NQ`:
  `day_net` (sum of trade pnl), `n_trades`, `n_blocks`, the verdict tally from
  `INSTANCE-TABLE-v1.csv`, `n_lessons` (rows in LESSON-TEXT).
- Write a script `TradingTools v2/scripts/core/eod_write.py` that emits
  `TradingTools v2/miniend/rules/EOD-2026-11-26.csv` with the columns of
  `end-of-day-template.md` §2:
  `session_id, review_verbatim, day_net, n_trades, n_blocks, verdicts, n_lessons, rule_check, lesson_of_day, verdict`
  (CSV one row). `verdict` = VIOLATED if rule_check non-empty else CLEAN.
- `lesson_of_day` = ONE sentence (no `$`, no MAE/MFE) — author it.
- Also render the block into `TradingTools v2/miniend/trading_sessions/2026-11-26/eod.md`
  following the template's §2 shape.

### D2. Two upload-ready files (the deliverable)

Write them in `TradingTools v2/miniend/rules/`:
- `LESSON-TEXT-2026-11-26.csv` — already exists (57 rows); confirm it and treat as file 1.
  **Do NOT change its content**; just verify: 57 rows, header
  `lesson_id,event_desc,lesson_text,rule_ids,cluster,source`, 0 empty, 0 `$`/`MAE`/`MFE`/`pnl`
  in lesson_text.
- `EOD-2026-11-26.csv` — the one-row end-of-day file (D1).
Write a short `TradingTools v2/miniend/rules/UPLOAD-2026-11-26.md` listing both files,
their path, line count, sha256, and the upload command:
`E:/1TradingApp/.venv/Scripts/python.exe TradingTools v2/scripts/core/commit_lessons.py --apply --db <perf.db>`.
Do NOT run `--apply` against the live `perf.db` (owner stamp required) — just document.

### D3. Close the session (state)

- Append to `TradingTools v2/miniend/rules/plans/LOOP-FIRST-BUILD.md` a STATUS line:
  P4b DONE, P4c DONE, session 2026-11-26 = CLOSED (upload-ready, owner stamp pending).
- Do NOT touch `perf.db`, `replaydata.duckdb`, `etl/trades_report/*`, golden JSONs,
  `lesson-template.md`, `session_template.md`, `end-of-day-template.md` (owner edited),
  `tests/test_foundation.py`.
- 11-26 only. UTC literal, never convert. No live DB writes.

## Acceptance (run, paste output in VERIFIED:)

```bash
cd "E:/1TradingApp" && E:/1TradingApp/.venv/Scripts/python.exe -c "
import csv
i=list(csv.DictReader(open('TradingTools v2/miniend/rules/INSTANCE-TABLE-v1.csv',encoding='utf-8')))
t=list(csv.DictReader(open('TradingTools v2/miniend/rules/LESSON-TEXT-2026-11-26.csv',encoding='utf-8')))
e=list(csv.DictReader(open('TradingTools v2/miniend/rules/EOD-2026-11-26.csv',encoding='utf-8')))
print('inst',len(i),len(i[0]),'side',len(t),'eod',len(e))
print('eod cols',list(e[0].keys()) if e else None)
print('eod net',e[0].get('day_net') if e else None,'verdict',e[0].get('verdict') if e else None)
print('empty_lesson',sum(1 for r in t if not r['lesson_text'].strip()))
"
```

Expect: inst 57 x 34; side 57; eod 1; eod cols per template; day_net 3518.60; verdict VIOLATED;
empty_lesson 0.

## Report back (REVIEW)

File list changed, the acceptance output, the rendered eod.md, the two upload-ready file
paths + sha256, and anything you could not fill.
