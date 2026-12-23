# RULES → LESSONS → REPORT: how this section works (operator guide)

> Status: CURRENT, 2026-12-19. The operating manual for the lessons half of a session:
> the templates, the scripts, who fills what (Bonsai), and how it reaches `perf.db`.
> Companion docs: `lesson-template.md` (incl. §1b / §1b.1 END OF DAY),
> `miniend/trading_sessions/session_template.md` (report side).

## 1. The three data types of a session

| type | file | who writes it |
|---|---|---|
| **report** | `trading_sessions/<date>/{archive,sections,renders}` | the golden-gated tracer (`etl/trades_report/`) |
| **lessons** | `miniend/rules/INSTANCE-TABLE-v1.csv` + `LESSON-TEXT-<date>.csv` + `LESSON-EOD-<date>.csv` | scripts + Bonsai |
| **EOD** | `miniend/rules/EOD-<date>.csv` + `trading_sessions/<date>/eod.md` | `eod_write.py` (one lesson row, `kind=lesson`) |

They **point at each other, never duplicate**:

- report → `**Lesson:** L-2026-11-26-T03` (or `**Lesson:** None`) — no lesson content in the report
- lesson → `**Related:** Prediction #5 · Observation 9 · Trades #3` — no prediction text repeated

## 2. The templates (the shape)

| template | path | what it freezes |
|---|---|---|
| lesson sheet | `miniend/docs/rules/lesson-template.md` | the 34-col row, the sheet (§0b), the **A/B/C facet key** (§0d), the EOD row (§1b), the kind ladder |
| END OF DAY | `lesson-template.md` §1b + §1b.1 (`end-of-day-template.md` is a moved-stub) | the day-close block inside the lesson file: verbatim review + script facts + rule check + lesson of the day + verdict |
| report | `miniend/trading_sessions/session_template.md` | 8 sections; §8 Lessons is a pointer only (no lesson content) |
| measurement registry | `miniend/rules/MEASUREMENT-REGISTRY-v1.csv` | what each facet IS + its SQL/formula + SOURCED/OPEN status |

### The 34 columns (lesson row, `INSTANCE-TABLE-v1.csv`)

```
lesson_id, date, time_utc, window, verdict,
block_seq, prediction_ref, observation_ref, trade_ref,
event_desc, lesson_text, rule_ids, cluster,
A1, A2, A3, A4, B1, B2, B3, B4, C1, C2, C3, C4,
outcome, mae_usd, mfe_usd, pnl_usd, exit_type, duration_sec,
recurrence_count, escalation_state, source
```

- ids: `L-<date>-T<nn>` (trade), `L-<date>-B<nn>` (block), `L-<date>-EOD` (day close)
- **A/B/C facets are script-filled**; `?` = unknown, never blank. C1 intent / C3 self /
  C4 risk are manual-tag (left `?` for now — owner 2026-12-19: leave, may remove later)
- `verdict` = `VIOLATED | COMPLIED | CLEAN | UNKNOWN` (EOD: `CLEAN | VIOLATED | MIXED`)
- `event_desc` = 1-2 sentences what happened; `lesson_text` = ONE sentence the takeaway
  (never a measurement, no `$`/`MAE`/`MFE`/`pnl` numbers)

## 3. The scripts (what produces what)

| script | path | reads → writes |
|---|---|---|
| `facet_query.py` | `scripts/core/` | `perf.db` → stdout (`--facet`, `--session`, `--group-by`) — read-only |
| `measure_facets.py` | `scripts/core/` | `perf.db` + `replaydata.duckdb` (`obv_mfi_1min`, `bars_1min`) → A1–A4, B1–B4 values |
| `t4_write.py` | `scripts/core/` | perf.db + replaydata + `LESSON-TEXT-<date>.csv` → **`INSTANCE-TABLE-v1.csv`** (34 cols, 57 rows) |
| `lessons_sheets.py` | `scripts/core/` | the 34-col CSV → `trading_sessions/<date>/lessons_sheets.md` (57 sheets) |
| `lessons_parallel.py` | `scripts/core/` | report sections + sheets → `lessons_parallel.md` (side-by-side) |
| `eod_write.py` | `scripts/core/` | `lessons-<date>.md` quote + perf.db facts → `EOD-<date>.csv`, `LESSON-EOD-<date>.csv` (34-col), `eod.md` |
| `commit_lessons.py` | `scripts/core/` | the 34-col CSV → `perf.db.lessons` (`--apply --db <db>`, guarded, idempotent) |

Run with the **project venv**: `E:/1TradingApp/.venv/Scripts/python.exe` (bare `python3` = WindowsApps stub).

## 4. Who fills what — the loop (Bonsai slot)

| step | actor | what |
|---|---|---|
| 1 | **owner** | proposal / observation; the session's `.csv`; the END-OF-DAY review quote |
| 2 | main model | runs the scripts above (facet_query, measure_facets, t4_write) |
| 3 | main model | builds the **worksheet** (per-row: trade + facets + block read) — `.opencode/team/runs/<id>/worksheet.md` |
| 4 | **Bonsai** | fills the authored slots: `event_desc`, `lesson_text`, `rule_ids`, `cluster` → `LESSON-TEXT-<date>.csv`; the END-OF-DAY `lesson_of_day` sentence |
| 5 | main model | verify (count, grep, byte-identical re-run), render the sheets, `eod_write.py` |
| 6 | owner stamp | then `commit_lessons --apply` + report `upload_session.py --target live --stamp` |

**Bonsai input**: the worksheet file. **Bonsai output**: the 6-col side file
`lesson_id,event_desc,lesson_text,rule_ids,cluster,source` (57 rows), `source=bonsai`.
Rule ids only from `CATALOGUE-3cat-v1.csv`; `lesson_text` must not contain
`$`/`MAE`/`MFE`/`pnl`; a row with nothing learned = `No lesson yet: <what is missing>.`

## 5. The upload (to `perf.db`)

Two separate paths that do **not** join — run both:

```bash
PY="E:/1TradingApp/.venv/Scripts/python.exe"

# 1) report side (golden-gated; writes trades/session_blocks/sessions)
"$PY" "TradingTools v2/etl/trades_report/upload_session.py" \
  --date 2026-11-26 --fragments "TradingTools v2/tests/fixtures/fragments/2026-11-26" \
  --target live --stamp

# 2) lessons side (writes perf.db.lessons; replace-by-lesson_id idempotent)
"$PY" "TradingTools v2/scripts/core/commit_lessons.py" \
  --csv "TradingTools v2/miniend/rules/INSTANCE-TABLE-v1.csv" \
  --apply --db "TradingTools v2/data/duckdb/perf.db"
# then the EOD row (same schema, kind=lesson):
"$PY" "TradingTools v2/scripts/core/commit_lessons.py" \
  --csv "TradingTools v2/miniend/rules/LESSON-EOD-2026-11-26.csv" \
  --apply --db "TradingTools v2/data/duckdb/perf.db"
```

- the report path refuses without `--stamp` (exit 2); the lessons path refuses the live
  path (exit 3) — **the owner stamp is the gate on both**
- proven on a temp perf.db copy: 57 instance rows + 1 EOD row → 58 committed
  (`observation 40, feedback 17, lesson 1`), `lessons` table 0 before
- `UPLOAD-<date>.md` lists the files, sha256, and the exact commands

## 6. Verification (re-run these, don't trust memory)

```bash
# 57 rows x 34 cols, 0 empty, no measurement leak, verdicts 25/17/15
"$PY" -c "
import csv
rows=list(csv.DictReader(open('TradingTools v2/miniend/rules/INSTANCE-TABLE-v1.csv',encoding='utf-8')))
print(len(rows),len(rows[0]),sum(1 for r in rows if not r['lesson_text'].strip()),
      sum(1 for r in rows if 'MAE \$' in r['lesson_text']))
"
# report golden
"$PY" "TradingTools v2/etl/trades_report/upload_session.py" --date 2026-11-26 \
  --fragments "TradingTools v2/tests/fixtures/fragments/2026-11-26"   # expect GOLDEN PASS
# tests
"$PY" -m pytest "TradingTools v2/tests/test_t4_write.py" "TradingTools v2/tests/test_measure_facets.py" -q
```

## 7. Known gaps (documented, not blockers)

- `C1/C3/C4` manual-tag facets stay `?` (owner: leave for now, may remove later)
- the report **renderer** does not yet print the `**Lesson:** <id|None>` pointer — it is
  documented in `session_template.md` §8; emitting it = a golden re-baseline
  (`golden_2026-11-26.json` stage_sha), the only step left for a full rendered
  "session closed". (The END OF DAY block is in the lesson file, §1b.1 — not the report.)
- no `eod` table: the EOD row lives in `lessons` as `kind=lesson`
- `rule_violations` has 0 rows for 11-26 → the EOD `rule_check` is derived from the
  VIOLATED rows' `rule_ids` (`R-MGMT-01|R-ENTRY-02`), not from a detector run
