# BRIEF R04 — TEMPLATES: every structure that exists, rated, flattened to data

## THE GOAL (user's words, this overrides everything)
We are PLANNING. Nothing gets modified, moved or deleted. We are reading every file so that every
paragraph can be restructured later. **Everything that is a copy dies.** Duplicates are flattened to
their underlying data and rebuilt in the new template. Your job is to produce the evidence that
makes that possible.

## SCOPE GATE — read `E:/1TradingApp/TradingTools v2/_plan/briefs/SCOPE_GATE.md` first.
Short version — IN SCOPE only:
1. `E:/1TradingApp/TradingTools/miniend/TradingWorkflow`
2. `E:/1TradingApp/TradingTools/miniend/scripts/testing_trading-11_24`
3. `E:/1TradingApp/TradingTools/miniend/scripts/testing_trading-11_25`
4. `E:/1TradingApp/TradingTools v2/TRADING_SESSION_SKILLS.md`

OUT OF SCOPE: `TradingTools/docs` (confirmed NOT trading related — skip it entirely), all other
`miniend/scripts/`, `architecture/`, skills implementations, `.git`, `.venv`.
If unsure: `OUT-OF-SCOPE-LISTED <path>` in the gaps section. Do not open it.

## THE RATING SYSTEM (use it on every file you touch)
Every document you examine gets exactly one `disposition` label:

| label | meaning |
|---|---|
| `GUIDANCE` | tells the trader how to behave — rules, doctrines, checklists, phase tables |
| `REFERENCE` | stable facts to look up — time tables, instrument specs, level definitions |
| `REPORT` | one session's record of what happened — dated, irrepeatable |
| `EVIDENCE` | machine output underpinning a report — JSON/CSV snapshots, scan results |
| `TEMPLATE` | a skeleton meant to be copied and filled |
| `INDEX` | points at other files, holds no content of its own |
| `DERIVED-COPY` | repeats content that exists elsewhere — **this is the class that dies** |
| `OBSOLETE` | superseded, stray, or a one-off experiment nobody will reuse |
| `UNCLEAR` | you genuinely cannot tell — say so, never guess |

Also give a **worth** score 1-5 on every row:
`5` = irreplaceable content, `4` = valuable but duplicated somewhere, `3` = useful detail,
`2` = thin or dated, `1` = noise.

Two more short fields, because restructuring needs them:
- `data core` = the irreducible facts inside the file (what would survive a flatten). One short phrase
  per file, e.g. "9 time-window rows with volume + entry policy" or "19 trade rows".
- `duplicate of` = the path of a file holding the same content, or `-` if none seen.

## STEP 1 — your FIRST tool call. Write the artifact. Nothing else first.
Write `E:/1TradingApp/TradingTools v2/_plan/04_TEMPLATES.md` with exactly this skeleton:

```
# R04 — Templates, dispositions and the duplication map

## A. Disposition table (every file examined)

| file | disposition | worth | data core | duplicate of |

## B. The templates that exist today

## C. Duplication found (what dies)

## D. Verdict: what the new template must contain

## E. Gaps
```

## STEP 2 — read the working docs not yet read (six files, one per turn)
These were NOT read in R03. Read at most 120 lines each. One table row each into section A.

1. `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/trade-analysis.md` (357 lines)
2. `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/trading-reference.md` (183 lines)
3. `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/TradingRuleBook.md` (1079 lines - read
   1-120 only, mark TRUNCATED)
4. `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/TradingRuleBook-index.md`
5. `E:/1TradingApp/TradingTools/miniend/scripts/testing_trading-11_24/2026-11-24_NQ_EU.md`
6. `E:/1TradingApp/TradingTools/miniend/scripts/testing_trading-11_25/2026-11-25_NQ_0800-0900.md`

## STEP 3 — investigate the findings/ folder (one command, then ONE read)
`E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/findings/` holds **54 files**:
`YYYY-MM-DD_event_data.json`, `YYYY-MM-DD_phase.json`, and `open_event_report_<timestamp>.json|.md`.

Run this once and append the output into section E as a code block:
    bash -c 'ls "E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/findings"'

Then read ONE file - the oldest `open_event_report_*.md` you see in that listing (at most 80 lines).
Append ONE row to section A. In `data core`, state whether it looks like a **report a human wrote**
or **machine output from a stray script**. The user's working theory is: stray scripts producing
reports. Confirm or contradict that theory with what you actually saw.

## STEP 4 — the two prototypes' templates (three files, one per turn)
Read these three, at most 120 lines each, one row each:

1. `E:/1TradingApp/TradingTools/miniend/scripts/testing_trading-11_25/template_11_25_session.md`
2. `E:/1TradingApp/TradingTools/miniend/scripts/testing_trading-11_25/template_NQ_EU_session.md`
3. `E:/1TradingApp/TradingTools/miniend/scripts/testing_trading-11_25/template_NQ_EU_patterns.md`

Section B must then answer, in one paragraph per template: what structure it defines, and the
INHERITANCE - `template_NQ_EU_patterns.md` is 20 KB while `template_NQ_EU_session.md` is 7 KB.
Does the bigger one contain the smaller one's content? If yes, say so plainly; it is a duplication
finding for section C.

## STEP 5 — section C: what dies
List every duplication you actually saw, with both paths and what overlaps. Format:

    - <path A> duplicates <path B> -> <what repeats>

Then add a one-line rule per duplication: what the surviving version should hold.

## STEP 6 — section D: the verdict
Answer in trading terms: **what does the new session template have to contain?** Bullet list of
required blocks, each with one line saying where its data comes from (which existing file). Every
bullet must trace to a row in section A.

## STEP 7 — section E: gaps
Be blunt. Include the line:
`docs/ excluded as not trading related (user confirmed).`

## STEP 8 — acceptance, appended to the END
    ## ACCEPTANCE
    ROWS=<number of rows across all tables>
    DUPLICATIONS=<number of bullets in section C>
    WROTE: OK

Then say DONE.

## HARD RULES
- You may write ONLY `E:/1TradingApp/TradingTools v2/_plan/04_TEMPLATES.md`.
- PLANNING ONLY. Never edit, move, delete or create any other file. No `rm`, no `mv`.
- Never read more than 120 lines of any file (80 for the open_event_report).
- Read at most 13 files total in this round.
- Every disposition label must be one of the nine listed. No invented labels.
- Do not restate this brief. Your first tool call is the Step 1 write.
