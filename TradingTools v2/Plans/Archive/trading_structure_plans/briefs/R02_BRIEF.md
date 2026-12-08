# BRIEF R02 — take the best of every existing report and design ONE new report structure

You are a designer, not a clerk. Your job: look at what trading reports exist today, take the best
of each, and propose ONE unified report structure. You write your findings to a file, section by
section, as you go.

## GROUND TRUTH (measured by the previous round, do not re-measure)

- `TradingTools/miniend/TradingWorkflow` = 94 files, 36 of them `.md`, 4 top dirs + 5 loose docs.
  Its top level: Daily_Events_UTC.md, Feedback/, OBV_MFI_RuleBook.md, Old TradingSessons/,
  trade-analysis.md, Trading sessons/, trading-reference.md, TradingRuleBook.md, TradingRuleBook-index.md
- `testing_trading-11_24` = 14 files (10 md), `testing_trading-11_25` = 12 files (6 md).
- USER DECISION: the two day-folders `testing_trading-11_24` and `testing_trading-11_25` are
  **ONE template, two sessions.** Treat them as one design input, never as two competing models.
- USER DECISION: we are not preserving the old layout. We take the best from everything and rebuild
  from scratch — tables, paragraphs, files, folders, scripts. Nothing is sacred, but nothing is
  dropped without recording what it was and why it went.

## STEP 1 — your FIRST tool call, before anything else
Create the file `E:/1TradingApp/TradingTools v2/_plan/02_REPORT_STRUCTURE.md` with exactly this
skeleton, then stop and continue to Step 2:

```
# R02 — New trading report structure

## A. What exists today (inventory of report types)
| # | report / doc | where | what it does | keep? why |

## B. Rejected: what dies and why

## C. The new structure (proposal)

## D. The report template (sections in order)

## E. Costs and tradeoffs

## MEASURED
```

Write that file with the `write_file` tool. Do not read anything yet.

## STEP 2 — read the real reports (read only, never write to them)
Read these files with `read_file`, one per turn. They are the raw material:
1. `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/trade-analysis.md` (357 lines, read it all)
2. `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/trading-reference.md` (183 lines, read it all)
3. `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/TradingRuleBook.md` (1079 lines — read ONLY
   lines 1-200 with `limit=200`, and mark its row `TRUNCATED: read 1-200 of 1079`)

**After EACH file you read**, append ONE row to section A of
`E:/1TradingApp/TradingTools v2/_plan/02_REPORT_STRUCTURE.md`. Use `patch` to insert the row into
the table, or `write_file` after reading the artifact in full. One row per file, real content.

## STEP 3 — find the actual session reports
Run ONE command:
    bash -c 'find "E:/1TradingApp/TradingTools/miniend/scripts/testing_trading-11_25" -type f -name "*.md" | head -20'

The directory already contains session reports named like `2026-11-25_NQ_0800-0900.md`,
`2026-11-25_NQ_0900-1000.md`, `2026-11-25_NQ_EU.md`, plus templates named
`template_11_25_session.md`, `template_NQ_EU_session.md`, `template_NQ_EU_patterns.md`.

Read TWO of these (max 200 lines each) — prefer one `template_*.md` and one real
`2026-11-25_NQ_*.md`. Append one row each to section A. Say specifically which parts are worth
keeping: a table, a section order, a verdict block, a scoring block.

## STEP 4 — write the design (this is the real work)
Fill sections B, C, D, E of the artifact. Rules:

- **Section C must be ONE structure**, not three options. Commit to a recommendation.
- **Section D must be the actual section order** a future session report will follow, top to bottom,
  with one line per section saying what belongs in it.
- **Section E (costs) is mandatory**: for every major choice say what it costs — migration effort,
  information lost, or a habit broken. A recommendation with no cost is rejected.
- Section B: name what dies. "Nothing dies" is not acceptable.

## STEP 5 — acceptance
Append these two lines to the END of the artifact:

    ## ACCEPTANCE
    SECTIONS=<count of ## headings in this file>
    WROTE: OK

Then say DONE.

## HARD RULES
- You may write ONLY `E:/1TradingApp/TradingTools v2/_plan/02_REPORT_STRUCTURE.md`.
- Never edit, move, delete or create anything else. No `rm`, no `mv`, no new folders.
- Read at most 6 files total. Never read a file over 400 lines in full; use `limit=200`.
- Never run `find` or `grep` outside the exact paths given above.
- Do not restate this brief. Your first tool call writes the skeleton file.
- Every row in section A must be something you actually read in this run.
- If you cannot read a file, write `UNREADABLE <path> <error>` in its row and move on.
