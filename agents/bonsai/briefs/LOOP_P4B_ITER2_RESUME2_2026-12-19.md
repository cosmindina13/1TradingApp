# P4b-resume2 — EXECUTE W1–W4. The 34-col list is RIGHT HERE. Do not hunt for it.

You are the supervisor. Repo: `E:/1TradingApp`. **Do not re-read the plan**. The spec is
below, inline. Everything you need is in this file.

## The 34 columns (exact order — copy verbatim)

```
lesson_id, date, time_utc, window, verdict, block_seq, prediction_ref, observation_ref, trade_ref, event_desc, lesson_text, rule_ids, cluster, A1, A2, A3, A4, B1, B2, B3, B4, C1, C2, C3, C4, outcome, mae_usd, mfe_usd, pnl_usd, exit_type, duration_sec, recurrence_count, escalation_state, source
```
(34 items. `kind` is DROPPED.)

## W1 — edit `TradingTools v2/scripts/core/t4_write.py` (it is 324 lines)

1. `COLUMNS = [...]` (line ~32) → the 34-item list above, same order.
2. In the trade-row dict (line ~175): add
   - `time_utc` = `trade["entry_time"][11:16]`
   - `window` = `_window(trade["entry_time"][11:16])`
   - `prediction_ref` = `-` ; `observation_ref` = `-` (or the linked block, see 5)
   - `event_desc` = side-file value else `-`
   - `mae_usd` = `f"{mae:.2f}"`, `mfe_usd` = `f"{mfe:.2f}"`, `pnl_usd` = `f"{pnl:.2f}"`,
     `exit_type` = `trade["exit_type"]`, `duration_sec` = `extra["duration_sec"]`
   - `lesson_text` = side-file value else `-`  (NOT the f"#{n} … MAE …" string)
   - `rule_ids` = side-file value else `-` ; `cluster` = side-file value else `-`
   - remove `kind` from the dict (keep using `kind` internally only for filtering if needed).
3. Add helper:

```python
def _window(clock: str) -> str:
    try:
        hh, mm = clock.split(":")[:2]
        m = int(hh) * 60 + int(mm)
    except (ValueError, TypeError):
        return "post-session"
    if m < 9 * 60: return "7-9am"
    if m < 10 * 60: return "9-10am"
    if m < 11 * 60: return "10-11am"
    if m < 12 * 60: return "11-12am"
    if m < 13 * 60: return "12-1pm"
    if m < 14 * 60 + 30: return "1-2:30pm"
    return "post-session"
```

4. In the block-row dict (line ~215): add the same new columns;
   `time_utc` = `block["lock_start"][:5]` (lock_start is already `HH:MM`);
   `window` = `_window(time_utc)`; `prediction_ref` = `seq` when `kind=="prediction"` else `-`;
   `observation_ref` = `seq` when `kind=="observation"` else `-`;
   `mae_usd/mfe_usd/pnl_usd/exit_type/duration_sec` = `-`;
   `event_desc`/`lesson_text`/`rule_ids`/`cluster` = side-file value else `-`.
5. Load the side file at the start of `build_rows` (or `main`):

```python
def _load_side(path: Path) -> dict:
    # CSV cols: lesson_id,event_desc,lesson_text,rule_ids,cluster,source
    if not path.exists(): return {}
    with path.open(encoding="utf-8") as fh:
        return {r["lesson_id"]: r for r in csv.DictReader(fh)}
```
default path = `miniend/rules/LESSON-TEXT-2026-11-26.csv` (same `--session` date ->
`LESSON-TEXT-<session>.csv`). Merge into each row by `lesson_id`.
6. Keep `verdict` logic unchanged (COMPLIED 25 / VIOLATED 17 / UNKNOWN 15) and
   `recurrence_count="1"`, `escalation_state="open"`, `source` unchanged.

## W2 — create `TradingTools v2/miniend/rules/LESSON-TEXT-2026-11-26.csv` (57 rows)

Header exactly: `lesson_id,event_desc,lesson_text,rule_ids,cluster,source`
Row order = the 57 `lesson_id`s in `INSTANCE-TABLE-v1.csv` (T01..T40 then B01..B17).
Input for the text = `worksheet.md` in the run dir (each row: trade + facets + block read).
- `event_desc` — 1-2 sentences: what happened + what the trader did.
- `lesson_text` — ONE sentence takeaway. NO `$`, NO `MAE`, NO `MFE`, NO `pnl` numbers.
  If nothing new: `No lesson yet: <what is missing>.`
- `rule_ids` — ids from `CATALOGUE-3cat-v1.csv` col `id` only (prefer `R-*`); else `-`.
- `cluster` — short repeat name; else `-`.
- `source` — `worker` (or `bonsai` if you actually call the local LLM).
Draft it yourself as a worker — do NOT block on Bonsai. Batch it (one Python script that
writes the CSV is fine); do not hand-type 57 rows one tool call each.

## W3 — regenerate and validate

Run:
`E:/1TradingApp/.venv/Scripts/python.exe "TradingTools v2/scripts/core/t4_write.py"`
then print:
- `rows 57 cols 34`
- `empty_event 0`, `empty_lesson 0`, `measurement_leak 0`
- `verdicts` COMPLIED 25 / VIOLATED 17 / UNKNOWN 15
- `rules` distinct list (must be subset of catalogue ids)
- `cmp` of two runs -> identical
- `perf.db` mtime unchanged

## W4 — re-render

`E:/1TradingApp/.venv/Scripts/python.exe "TradingTools v2/scripts/core/lessons_sheets.py"`
`E:/1TradingApp/.venv/Scripts/python.exe "TradingTools v2/scripts/core/lessons_parallel.py"`
Also fix the one guard: `lessons_preview.py` reads `r["kind"]` -> `r.get("kind","")`
(two places: `_author_fields` does not, but check `render`/`_outcome`; `lessons_parallel.py`
imports `_row_section` from it, so keep that import working).

## Acceptance (run exactly, paste output in VERIFIED:)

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

- may edit: `scripts/core/t4_write.py`, `scripts/core/lessons_sheets.py`,
  `scripts/core/lessons_preview.py`, `miniend/rules/INSTANCE-TABLE-v1.csv`,
  `miniend/rules/LESSON-TEXT-2026-11-26.csv`, `miniend/trading_sessions/2026-11-26/lessons_*.md`.
- must NOT touch: `perf.db`, `replaydata.duckdb`, `etl/trades_report/*`, golden JSONs,
  `measure_facets.py`, `facet_query.py`, `lesson-template.md`, `session_template.md`,
  `tests/test_foundation.py`.
- 11-26 only. UTC literal. No live DB writes.
- no new run dir needed; if you make one use `.opencode/team/runs/20261219-p4b-lesson-tpl2/`.

## Report back (REVIEW)

Changed files, the acceptance output, 3 sample sheets (event/lesson/rule visible),
distinct rule ids, anything unfilled.
