# P4b-resume — LESSON TEMPLATE ITERATION 2 (execute W1–W4, worksheet already built)

The previous supervisor run built the prep and then stopped: spec, plan and the 57-row
worksheet exist in `.opencode/team/runs/20261219-p4b-lesson-tpl2/` (`spec.md`, `plan.md`,
`worksheet.md`, `make_worksheet.py`). **Do not redo that prep.** Read those two files and
the worksheet, then EXECUTE the four remaining steps. Repo: `E:/1TradingApp`.

## Read first (short list)

1. `.opencode/team/runs/20261219-p4b-lesson-tpl2/spec.md` — pinned decisions (34-col
   order, `kind` dropped, window clamp, side-file 6 cols incl. `source`). **Follow it.**
2. `.opencode/team/runs/20261219-p4b-lesson-tpl2/plan.md` — steps W1–W4.
3. `.opencode/team/runs/20261219-p4b-lesson-tpl2/worksheet.md` — 57 rows of context
   (trade/facets/block read). This is the authoring input.
4. `TradingTools v2/scripts/core/t4_write.py` — the generator to extend.
5. `TradingTools v2/miniend/docs/rules/lesson-template.md` — v2 sheet shape.

## Do — execute in order, no re-planning detours

### W1 — extend `t4_write.py` (delegate to a worker or do it yourself)
- `COLUMNS` = the 34-col order from the brief (drop `kind`).
- `time_utc` (HH:MM from `entry_time`/`lock_start`), `window` (the clamp from spec),
  `prediction_ref`/`observation_ref` from `session_blocks.kind` + `block_seq`,
  `event_desc`, numeric `mae_usd/mfe_usd/pnl_usd/exit_type/duration_sec`.
- Read the side file `miniend/rules/LESSON-TEXT-2026-11-26.csv` if present to fill
  `event_desc/lesson_text/rule_ids/cluster`; else `-`.
- `lesson_text` default `-` (NEVER the old measurement string).
- guard: `lessons_preview.py` reads `r["kind"]` -> change to `r.get("kind","")`.

### W2 — author the side file `miniend/rules/LESSON-TEXT-2026-11-26.csv` (57 rows)
Cols: `lesson_id,event_desc,lesson_text,rule_ids,cluster,source`.
Source content = `worksheet.md` (per-row trade + block read). Rules:
- `event_desc` = 1–2 sentences: what happened in the market + what the trader did.
- `lesson_text` = ONE sentence, the takeaway. Must NOT contain `$`/`MAE`/`MFE`/`pnl`
  numbers. If nothing new: `No lesson yet: <what is missing>.`
- `rule_ids` = ids from `CATALOGUE-3cat-v1.csv` col `id` only (prefer `R-*`), or `-`.
- `cluster` = short repeat name or `-`.
- `source` = `bonsai` if drafted by local LLM, else `worker`.
Use the local Bonsai server at `http://127.0.0.1:8080/v1` if it is up (check
`curl -s -m 5 http://127.0.0.1:8080/slots`); if down or too slow, draft it as worker.

### W3 — regenerate + validate
Run `t4_write.py`, then check & print:
- `wc -l` 58; 34 cols every row; 0 blank cells
- `verdict` 25/17/15; `event_desc` non-empty on 57; `lesson_text` contains no `MAE $`
- `rule_ids` subset of the catalogue
- re-run twice -> `cmp` IDENTICAL; `perf.db` mtime unchanged

### W4 — re-render
Run `lessons_sheets.py` + `lessons_parallel.py`; confirm sheets show Event/Lesson/Rule/
Cluster filled (no `-` in Event/Lesson).

## Acceptance (paste command + output in VERIFIED:)

```bash
E:/1TradingApp/.venv/Scripts/python.exe -c "
import csv
rows=list(csv.DictReader(open('TradingTools v2/miniend/rules/INSTANCE-TABLE-v1.csv',encoding='utf-8')))
print('rows',len(rows),'cols',len(rows[0]))
print('empty_lesson',sum(1 for r in rows if not r['lesson_text'].strip()))
print('empty_event',sum(1 for r in rows if not r['event_desc'].strip()))
print('measurement_leak',sum(1 for r in rows if 'MAE \$' in r['lesson_text']))
print('rules',sorted({x for r in rows for x in r['rule_ids'].split('|') if x not in ('-','')}))
print('verdicts',{v:sum(1 for r in rows if r['verdict']==v) for v in ('COMPLIED','VIOLATED','UNKNOWN')})
"
```

## Scope / do-not

- **may edit**: `TradingTools v2/scripts/core/t4_write.py`,
  `…/scripts/core/lessons_sheets.py`, `…/scripts/core/lessons_preview.py` (only the `kind`
  guard), `…/miniend/rules/INSTANCE-TABLE-v1.csv`,
  `…/miniend/rules/LESSON-TEXT-2026-11-26.csv` (new),
  `…/miniend/trading_sessions/2026-11-26/lessons_sheets.md`, `…/lessons_parallel.md`,
  `…/trading_sessions/2026-11-26/lessons_preview.md`.
- **must NOT touch**: `perf.db`, `replaydata.duckdb`, `etl/trades_report/*`, golden JSONs,
  `measure_facets.py`, `facet_query.py`, `lesson-template.md`, `session_template.md`,
  `tests/test_foundation.py`.
- 11-26 only. UTC literal, never convert. No live DB writes.
- If Bonsai is off, don't start it — draft as worker.
- Never spawn a worker whose model is absent from `opencode models`.

## Report back (REVIEW)

File list changed, W3 check output, 3 sample sheets, distinct rule ids, anything not filled.
