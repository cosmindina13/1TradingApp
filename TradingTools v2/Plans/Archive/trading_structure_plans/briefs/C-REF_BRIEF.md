# BRIEF C-REF — label `trading-reference.md` block by block (the file R04 says duplicates the rule book)

## LABEL VOCABULARY (closed - see EXTENSION PROTOCOL at the end)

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
IN: `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/trading-reference.md` (183 lines) ONLY.
OUT: every other file.

## WHY THIS FILE, SPECIFICALLY
R04 found that this file's 10 hard rules map 1:1 onto rule-book IDs, and its session-phase volume
tables duplicate R-LIQ-06/07 and R-SESSION-01/02/03. That finding must be proven block by block
before the file can be cut. Your rows are the evidence.

## STEP 1 — your FIRST tool call
CREATE `E:/1TradingApp/TradingTools v2/_plan/09_TRADING_REFERENCE.md` with exactly this skeleton:

```
# C-REF - trading-reference.md labelled

## A. Label rows

| block name | lines | element label | content class | report class | destination | fate | duplicates | notes |
|---|---|---|---|---|---|---|---|---|

## B. Duplication verdict

## C. Gaps
```

## STEP 2 — read the file in two pages, label every block
Page 1: `read_file(path="E:/1TradingApp/TradingTools/miniend/TradingWorkflow/trading-reference.md", offset=1, limit=100)`
Page 2: `read_file(..., offset=101, limit=100)`

After each page, append ONE ROW PER BLOCK. This is a short file: expect 20-35 rows.

## ROW FORMAT — eight columns (note: `duplicates` replaces `rule id`)
| block name | lines | element label | content class | report class | destination | fate | duplicates | notes |

- **duplicates** = the exact rule-book ID this block repeats (e.g. `R-ENTRY-01`) or `-` if unique.
  Only name an ID you are confident about from the rule book's own section names.
- **fate**: `KEEP` | `MERGE<target>` | `DROP` | `DECIDE`.
- **notes** max 12 words.

## STEP 3 — section B: duplication verdict
Answer plainly: what fraction of this file duplicates the rule book, which blocks are genuinely unique
and worth keeping, and what should the surviving file be (a stub pointing at the rule book? a reference
of only the unique tables?).

## STEP 4 — section C: gaps
Anything ambiguous, and anything that belongs to another file.

## STEP 5 — HANDOFF (always)
    ## HANDOFF
    ROWS <total rows>
    DUPLICATE-PCT <percent of blocks that duplicate a rule-book ID>
    UNCLEAR-PCT <percent labelled OTHER.UNCLEAR>
    VOCAB-ADDED <label :: definition, or "none">
    WROTE: OK

## HARD RULES
- You may write ONLY `E:/1TradingApp/TradingTools v2/_plan/09_TRADING_REFERENCE.md` and append to `LABEL_VOCAB.md` (EXTENSION PROTOCOL).
- Read ONLY `trading-reference.md`. PLANNING ONLY. No `rm`, no `mv`.
- Do not restate this brief. Your first tool call is STEP 1.
