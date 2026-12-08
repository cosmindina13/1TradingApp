# BRIEF QAS — DESCRIBE the scripts in `query-ai-scripts/` (no labels — descriptions)

## PROJECT PURPOSE (the user's instruction, condensed — this is WHY you are labelling)
`TradingWorkflow` = OLD trading feedback/reports + guidelines for rating a trade.
`testing_trading-11_24` / `testing_trading-11_25` = the NEW model, not fully organised.
Skills + references are indexed in `TRADING_SESSION_SKILLS.md`.

FINAL GOAL: restructure everything trading-related into ONE organised folder (+ one for skills):
new report structure (old+new combined), new session workflow, template keep/change/remove,
long-term folder+DB structure, information taxonomy, skills one-copy-only.

RULES OF THIS WORK:
- PLANNING ONLY. Nothing is modified, moved or deleted. Every output is a plan document.
- Everything that is a COPY dies. Duplicates are flattened to data level and rebuilt.
- Every paragraph, table and list gets a NAME and a LABEL so the rebuild is mechanical.

WHY: the label IS the destination. Blocks sharing a label are rebuilt into the same document.

---

# LABEL VOCABULARY (canonical - use ONLY these, never invent)

You are labelling every block of trading material so it can be REORGANISED later.
**The label IS the destination.** A paragraph labelled `SESSION.STRUCTURAL-EVENT` goes into the
session-structure document. The label decides where it lives after the rebuild.

## LAYER 1 - ELEMENT (granularity: the smallest block that stands alone)
Use dotted form `AREA.ELEMENT`. Pick the most specific that fits.

`LIQUIDITY.SUPPORT-ZONE`      `LIQUIDITY.RESISTANCE-ZONE`   `LIQUIDITY.WALL`
`LIQUIDITY.KEY-LEVEL`         `LIQUIDITY.REGIME`            `LIQUIDITY.CONSUMPTION`
`ENTRY.BAR-CLOSE`             `ENTRY.TREND-ALIGNMENT`       `ENTRY.ONE-BAR`
`ENTRY.ENTRY-vs-VWAP`         `ENTRY.ENTRY-vs-RANGE`        `ENTRY.EXHAUSTION-PRINT`
`ENTRY.DELTA-DIVERGENCE`      `ENTRY.FAKE-REVERSAL`          `ENTRY.POST-CAPITULATION`
`ENTRY.HOPE-TRADE`
`MANAGEMENT.MAE-MFE`          `MANAGEMENT.SCALE-OUT`        `MANAGEMENT.DURATION`
`MANAGEMENT.STOP-PLACEMENT`   `MANAGEMENT.TARGET-LOGIC`     `MANAGEMENT.POSITION-SIZE`
`MISTAKE.COUNTER-TREND`       `MISTAKE.REVENGE`             `MISTAKE.MANUAL-CLOSE`
`MISTAKE.END-OF-SESSION-TILT` `MISTAKE.OVERSIZED`
`SESSION.PRE-LONDON`          `SESSION.LONDON-OPEN`         `SESSION.DIGESTION`
`SESSION.STRUCTURAL-EVENT`    `SESSION.TRANSITION`          `SESSION.POST-SESSION`
`SAFETY.RISK-CAP`             `SAFETY.PLATFORM`             `SAFETY.DATA-INTEGRITY`
`SAFETY.OBSERVATION`
`DATA.SQL-PARAMETER`          `DATA.MEASUREMENT`            `DATA.P-VALUE`
`REPORT.HEADER`               `REPORT.PREDICTION`           `REPORT.TRADE-TABLE`
`REPORT.SESSION-SUMMARY`      `REPORT.LESSONS`              `REPORT.SIGNS-MISSED`
`REPORT.REVIEW`               `REPORT.HYPOTHESIS`
`PROCESS.INDEX`               `PROCESS.TOOL-USAGE`          `PROCESS.WORKFLOW`
`PROCESS.CROSS-REFERENCE`     `PROCESS.TAGS`                `PROCESS.FIELD-SCHEMA`
`PROCESS.METADATA-HEADER`     `PROCESS.VERSION-NOTE`        `PROCESS.TODO-MARKER`
`OTHER.UNCLEAR`

If nothing fits, use `OTHER.UNCLEAR` and say why in notes. **Never invent a new element.**

**Keep `OTHER.UNCLEAR` under 5% of your rows.** Cross-reference blocks, tag lists, field schemas,
YAML metadata headers and version notes all have their own `PROCESS.*` label now — use them. Only
use `OTHER.UNCLEAR` when the block genuinely cannot be classified, and always name the reason in
notes. If you find yourself writing `OTHER.UNCLEAR` three times for the same kind of block, that is
a signal the vocabulary is missing something: note it in your HANDOFF block under `VOCAB-NEEDED`.

## LAYER 2 - CONTENT CLASS (one per block)
`GUIDANCE` (how to behave) | `REFERENCE` (stable facts to look up) | `REPORT` (one session's
record) | `EVIDENCE` (machine output) | `TEMPLATE` (skeleton to copy) | `INDEX` (points at others) |
`DERIVED-COPY` (repeats content elsewhere - DIES) | `OBSOLETE` (superseded - DIES) | `UNCLEAR`

## LAYER 3 - REPORT CLASS (only when content class is REPORT)
`REPORT-CURRENT` (11_24 / 11_25 prototypes - the new model) |
`REPORT-OLD` (Feedback/, Old TradingSessons/ - earlier model) |
`REPORT-UNSTRUCTURED` (report-shaped writing with no fixed schema: loose essays, half-filled notes,
commentary mixed with data)

## LAYER 4 - DESTINATION (where it goes after the rebuild)
`D-RULES` (rule book) | `D-GUIDANCE` (behaviour doctrine) | `D-REFERENCE` (lookup tables) |
`D-SESSION-TEMPLATE` | `D-SESSION-REPORT-ARCHIVE` | `D-EVIDENCE-DB` (flatten to DuckDB) |
`D-DOCS` (project documentation) | `D-DELETE` | `D-DECIDE`

## LAYER 5 - FATE
`KEEP` (unique content) | `MERGE<target>` (duplicate - name the file/rule id it merges into) |
`DROP` (no value) | `DECIDE` (needs the user)

## CONSISTENCY RULE (this matters more than speed)
You may run out of context mid-file. When that happens, **reread this vocabulary block from your
brief before labelling the next block.** Two runs labelling the same kind of paragraph must produce
the SAME label. If you are unsure between two elements, prefer the broader AREA and put the doubt
in notes - never make up a third label.


---

# EXTENSION PROTOCOL — you may ADD labels without asking

You are allowed to extend this vocabulary yourself. That is your job: do not force-fit a block into
a label that is wrong, and do not leave a pile of `OTHER.UNCLEAR`.

## How to add a label
Append to the EXTENSIONS section at the very bottom of this file, in exactly this format:

    EXT <LAYER> <LABEL> :: <one-line definition> :: first seen in <file>

Example:
    EXT ELEMENT ENTRY.HOPE-TRADE :: entry taken hoping to recover, without confirmation :: Feedback/2026-08-03_NQ_EU.md

Then USE the new label immediately, in the same run.

## Rules that make this safe
1. **Append only.** Never edit or delete an existing label, never renumber, never reformat the list
   above. Other runs depend on it staying byte-stable.
2. **Add BEFORE you use.** The `EXT` line must already be in the file when a row uses the label.
3. **One label, one meaning.** Check the existing list first. If `ENTRY.POST-CAPITULATION` already
   covers it, use that. Only add when nothing fits.
4. **Prefer the broader AREA over a new label.** If you are unsure between two, use the broader one
   and put the doubt in notes.
5. **Maximum 10 new labels per run.** If you need more, that is a signal the round should stop and
   hand off, not that you should invent a taxonomy.
6. **Naming:** `AREA.ELEMENT` in CAPS with hyphens. Areas may be new ONLY if the existing areas
   (`LIQUIDITY ENTRY MANAGEMENT MISTAKE SESSION SAFETY DATA REPORT PROCESS`) genuinely cannot hold it.
7. **Record it in your HANDOFF** as `VOCAB-ADDED <label> :: <definition>`, so the coordinator can
   confirm the extension is sensible.

## Why this exists
The coordinator should not have to intervene every time reality is one label richer than the list.
You found `SAFETY.OBSERVATION` and `ENTRY.HOPE-TRADE` yourself. Keep doing that — but do it in the
file, in the format above, so the next run (and the rebuild) inherits the same vocabulary.

## EXTENSIONS (append below this line, never reorder)


## SCOPE
IN: the 5 files in `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts/`:
| file | lines |
|---|---|
| `_raccoon_query.py` | 404 |
| `chunk_writer.py` | 223 |
| `session_startup.py` | 277 |
| `benchmark_subagent.py` | 138 |
| `TOOL-ISSUES.md` | 164 |

OUT: every other path. Do not enter `findings/`. No find/grep sweep.

## WHAT THIS ROUND IS — READ THIS CAREFULLY
The user says: *"query-ai-scripts/ probably has old scripts, so it would be nice if it could check
what they do and provide a description instead of labels. There are only a few scripts and a
description would be more useful. Most are old anyway, so few will survive the re-organisation."*

So this round is DIFFERENT from the labelling rounds. **Do NOT use the label vocabulary here.**
For each script, write a plain DESCRIPTION in trading/workflow terms, plus a survival verdict.

## STEP 1 — your FIRST tool call
CREATE `E:/1TradingApp/TradingTools v2/_plan/08_QUERY_AI_SCRIPTS.md` with exactly this skeleton:

```
# QAS - what the query-ai-scripts actually do

## A. Script descriptions

## B. TOOL-ISSUES.md

## C. Which survive the reorganisation

## D. Gaps
```

## STEP 2 — describe each script, one per turn
Read each with `read_file`. The scripts are 138-404 lines: read the first 120 lines with `limit=120`,
and if the script's behaviour is still unclear read a second page with `offset=121, limit=120`.
Do NOT read a 404-line script in one call.

After each script, append a section to `## A` in this EXACT shape:

```
### <filename> (<lines> lines)
- **What it does:** 2-4 sentences, plain language. No jargon dump.
- **Inputs:** files, DBs, CLI args it actually uses.
- **Outputs:** files, DB writes, console output.
- **Who runs it:** manual, or called by another script (name it).
- **Still relevant?** `SURVIVE` | `MERGE` | `ARCHIVE` | `DELETE` - plus one sentence why.
- **Notes:** anything odd, broken, hardcoded, or dated.
```

Be concrete. "It queries DuckDB and prints a table" is useless. Name the table, the window, the
columns, the CLI flags.

## STEP 3 — `## B. TOOL-ISSUES.md`
That file is 164 lines of notes, not code. Read it (limit=120, then the rest if needed) and summarise
in bullets: what problems it records, whether they are still live, and whether it is guidance the new
structure should keep.

## STEP 4 — `## C. Which survive the reorganisation`
A table summarising your verdicts:

| file | verdict | one-line reason |

Then 2-4 sentences: if only ONE or TWO of these should survive, which, and what role do they play in
the new workflow?

## STEP 5 — `## D. Gaps`
Anything you could not determine, any script whose entry point you never found, any dependency you
could not resolve. Include `Read 5 of 5 files.`

## STEP 6 — HANDOFF (always)
    ## HANDOFF
    SCRIPTS-DESCRIBED <count>
    SURVIVE <how many you marked SURVIVE>
    VOCAB-ADDED none
    WROTE: OK

## HARD RULES
- You may write ONLY `E:/1TradingApp/TradingTools v2/_plan/08_QUERY_AI_SCRIPTS.md`. Do NOT touch `LABEL_VOCAB.md` this round - it is not a labelling round.
- PLANNING ONLY. Never edit, move or delete a script. No `rm`, no `mv`.
- Never read more than 120 lines per call.
- Never execute any script. Read only.
- Do not restate this brief. Your first tool call is STEP 1.
