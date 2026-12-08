# BRIEF R03 — trading CONTENT census (strict scope + filename sweep)

You are mapping TRADING MATERIAL — reports, feedback, rules, session notes, trade records, and the
scripts that live INSIDE the trading folders. You are NOT mapping report generators or the app.

## SCOPE — this is the whole brief. Do not widen it.
### IN SCOPE (read and map the contents)
1. `E:/1TradingApp/TradingTools/miniend/TradingWorkflow`  (incl. `Feedback/`, `Old TradingSessons/`,
   `Trading sessons/` and its `findings/` + `query-ai-scripts/` sub-dirs)
2. `E:/1TradingApp/TradingTools/miniend/scripts/testing_trading-11_24`
3. `E:/1TradingApp/TradingTools/miniend/scripts/testing_trading-11_25`
4. `E:/1TradingApp/TradingTools/docs`   (its `templates/` sub-dir included)

### OUT OF SCOPE — never open, never read, never map
- **Everything else under `E:/1TradingApp/TradingTools/miniend/scripts/`** except the two
  `testing_trading-*` folders named above. That includes `07-09am_open/`, `_shared/`, `queries/`.
  Those are report generators and app plumbing, not trading material.
- `architecture/`, `.hermes/skills/`, `.opencode/`, `.dsh/`, `node_modules`, `.venv`, `.git`,
  `NinjaTrader Data/`.
- Any `.py` file whose job is generating, rendering, importing or transforming data.

### SWEEP — filename-only, one pass, report only
Look for trading-content files that may be SCATTERED outside the four in-scope folders. Do NOT open
them. These were already found by the coordinator and are REPORTED to you, not searched again:

  `TradingTools/etl/trades_report/enriched_trades.json`   (20 KB)
  `TradingTools/etl/trades_report/migrated_trades.json`   (12 KB)
  `TradingTools/etl/trades_report/reviewed_trades.json`   (22 KB)

Record those three in section E as `SCATTERED — trading records living in the ETL folder`. Do not
read their contents.

## STEP 1 — your FIRST tool call. Write the artifact. Nothing else first.
Write `E:/1TradingApp/TradingTools v2/_plan/03_WORKFLOW.md` with exactly this skeleton:

```
# R03 — Trading content census (in scope: TradingWorkflow, 11_24, 11_25, docs)

## A. TradingWorkflow: what is in it

## B. Feedback/ and Trading sessons/: the session archive

## C. The two prototypes: 11_24 vs 11_25

## D. docs/ and templates

## E. Scattered trading files found outside the scope

## F. Gaps
```

## STEP 2 — three listings, one command each, append each as a code block
    bash -c 'ls -la "E:/1TradingApp/TradingTools/miniend/TradingWorkflow"'

    bash -c 'ls -la "E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons"'

    bash -c 'ls -la "E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Feedback"'

Append them into sections A and B respectively. Do not read the files yet.

## STEP 3 — read SIX trading documents, one per turn, one row each
Read these six. At most 120 lines of each (`limit=120`); mark `TRUNCATED` if longer.

1. `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Daily_Events_UTC.md` (212 lines)
2. `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/OBV_MFI_RuleBook.md`
3. `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/TradingRuleBook-index.md`
4. `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/Trading_Index.md`
5. `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Feedback/2026-07-28_NQ_Session1.md` (392 lines, read 1-120)
6. `E:/1TradingApp/TradingTools/miniend/scripts/testing_trading-11_25/template_11_25_session.md`

For each, append ONE row to a table at the end of the matching section:

| document | lines | what it is | sections it contains | keep? |

- `what it is`  = one sentence, in trading terms (a rule list, a session report, an index…).
- `sections it contains` = the actual headings you saw, comma separated.
- `keep?` = `core`, `merge`, `archive`, or `unclear`. This is a first impression only — the user
  decides later. Never leave it blank.

**Do not describe code. These are trading documents; describe what a trader would use them for.**

## STEP 4 — section C: the two prototypes, by comparison
From the listings and the template you read, write a short comparison:

- 11_24 has: <list the .md files from its listing>
- 11_25 has: <list the .md files from its listing>
- The extra files in 11_25 that 11_24 lacks: <list>
- The extra files in 11_24 that 11_25 lacks: <list>
- Verdict for the user: which one is further along, and why (2 sentences, based only on the file
  names and the template you read).

## STEP 5 — section E: scattered files
Record the three `etl/trades_report/*.json` paths with their sizes. Say explicitly:
`Not opened — these are trade records outside the trading folders and must be considered when the
new structure is designed.`

## STEP 6 — section F: gaps
Bullet list. What you could not determine. Include the line:
`Out of scope by instruction: all other scripts under miniend/scripts.`

## STEP 7 — acceptance, appended to the END
    ## ACCEPTANCE
    DOCS_READ=<rows you added across all tables>
    WROTE: OK

Then say DONE.

## HARD RULES
- You may write ONLY `E:/1TradingApp/TradingTools v2/_plan/03_WORKFLOW.md`.
- Read ONLY files inside the four in-scope folders. Nothing else, ever.
- Never open a `.py` file that generates, renders or imports data.
- Never edit, move, delete or create anything except the one artifact. No `rm`, no `mv`.
- Never read more than 120 lines of any one document.
- Do not restate this brief. Your first tool call is the Step 1 write.
- Every row must come from something you actually saw this run.
