# BRIEF R05b — rule book labels: MANAGEMENT + MISTAKE

## PROJECT PURPOSE (the user's own instruction, condensed — this is WHY you are labelling)
`TradingWorkflow` = OLD trading feedback/reports + guidelines for rating a trade.
`testing_trading-11_24` and `testing_trading-11_25` = the NEW model, not fully organised, some files
have no full identity. Skills + references are indexed in `TRADING_SESSION_SKILLS.md`.

FINAL GOAL: restructure everything trading-related into ONE organised folder (+ one for skills),
robust, flexible, easy to navigate: new report structure (old+new combined), new session workflow,
template keep/change/remove, long-term folder+DB structure, information taxonomy (guidance vs
documentation vs reports), skills one-copy-only.

RULES OF THIS WORK:
- PLANNING ONLY. Nothing is modified, moved or deleted. Every output is a plan document.
- Everything that is a COPY dies. Duplicates are flattened to data level and rebuilt.
- Every paragraph, table and list gets a NAME and a LABEL so the rebuild is mechanical.

WHY: the label IS the destination. Blocks sharing a label are rebuilt into the same document.
Accurate granular labels beat a fast report.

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
`MANAGEMENT.MAE-MFE`          `MANAGEMENT.SCALE-OUT`        `MANAGEMENT.DURATION`
`MANAGEMENT.STOP-PLACEMENT`   `MANAGEMENT.TARGET-LOGIC`     `MANAGEMENT.POSITION-SIZE`
`MISTAKE.COUNTER-TREND`       `MISTAKE.REVENGE`             `MISTAKE.MANUAL-CLOSE`
`MISTAKE.END-OF-SESSION-TILT` `MISTAKE.OVERSIZED`
`SESSION.PRE-LONDON`          `SESSION.LONDON-OPEN`         `SESSION.DIGESTION`
`SESSION.STRUCTURAL-EVENT`    `SESSION.TRANSITION`          `SESSION.POST-SESSION`
`SAFETY.RISK-CAP`             `SAFETY.PLATFORM`             `SAFETY.DATA-INTEGRITY`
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


## SCOPE
IN: `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/TradingRuleBook.md`, slices below only.
OUT: every other file. No find/grep sweep.

## ABOUT THE FILE AND THE GRANULARITY (unchanged from R05a)
Each rule block is 28-32 lines and holds several distinct sub-blocks: core concept, characteristics,
visual (heatmap/DOM), data parameters (often SQL), analysis integration (violation cost), what to do
differently, tags, cross-references, and sometimes worked examples. **Label EVERY sub-block
separately.** R05a turned 10 rules into 71 rows - aim for the same density. Do NOT collapse a rule
into one row.

**NOTE ON THE VOCABULARY:** since R05a it gained `PROCESS.CROSS-REFERENCE`, `PROCESS.TAGS`,
`PROCESS.FIELD-SCHEMA`, `PROCESS.METADATA-HEADER`, `PROCESS.VERSION-NOTE`, `PROCESS.TODO-MARKER`.
Cross-ref and tag blocks used to leak into `OTHER.UNCLEAR`; they now have labels. Keep
`OTHER.UNCLEAR` under 5% of your rows.

## STEP 1 — your FIRST tool call
CREATE `E:/1TradingApp/TradingTools v2/_plan/05b_RULEBOOK_MGMT_MISTAKE.md` and write exactly this skeleton:

```
# R05b - rule book labels: MANAGEMENT + MISTAKE

## A. Label rows

| block name | rule id | lines | element label | content class | report class | destination | fate | notes |
|---|---|---|---|---|---|---|---|---|

## HANDOFF
```

## STEP 2 — read a slice, then label EVERY sub-block in it
Read with `read_file(path="E:/1TradingApp/TradingTools/miniend/TradingWorkflow/TradingRuleBook.md", offset=N, limit=L)`.
Then append ONE ROW PER SUB-BLOCK. Expect 5-8 rows per rule.

| rule id | offset | limit |
|---|---|---|
| R-MGMT-01 | 310 | 30 |
| R-MGMT-02 | 340 | 28 |
| R-MGMT-03 | 368 | 32 |
| R-MGMT-04 | 400 | 29 |
| R-MGMT-05 | 429 | 29 |
| R-MISTAKE-01 | 460 | 30 |
| R-MISTAKE-02 | 490 | 30 |
| R-MISTAKE-03 | 520 | 30 |
| R-MISTAKE-04 | 550 | 30 |

## ROW FORMAT — exactly these nine columns
| block name | rule id | lines | element label | content class | report class | destination | fate | notes |

- **block name** = short human name of the sub-block, e.g. `MAE/MFE definition`,
  `scale-out SQL parameters`, `revenge-trading trigger list`, `cross-reference list`.
- **lines** = the line range you actually saw for that sub-block (best effort, e.g. `310-318`).
- Vocabularies are CLOSED. Dotted `AREA.ELEMENT` form only.
- **report class** = `REPORT-CURRENT` | `REPORT-OLD` | `REPORT-UNSTRUCTURED` | `-` (dash for rules).
- **fate** = `KEEP` | `MERGE<target>` | `DROP` | `DECIDE`.
- **notes** = max 12 words. `has SQL` when SQL present, `observation only` when it states no rule,
  `duplicates <rule id>` when you recognise repeated content.

## STEP 3 — copy-forward consistency check
Before your last slice, reread the vocabulary at the top of this brief. Confirm the labels you used
match it. If you drifted, correct the earlier rows and note it.

## STEP 4 — HANDOFF block (always write it, even on a clean finish)
Append to the END of `E:/1TradingApp/TradingTools v2/_plan/05b_RULEBOOK_MGMT_MISTAKE.md`:

    ## HANDOFF
    COMPLETED <first rule id> .. <last rule id>
    ROWS <total rows you wrote>
    UNCLEAR-PCT <percent of rows labelled OTHER.UNCLEAR>
    VOCAB-NEEDED <any label you needed but did not have, or "none">
    WROTE: OK

If you run out of turns, write the same block with `NEXT <next rule id + offset/limit>` added and say
`PARTIAL DONE`. That is expected, not an error - the next brief continues from `NEXT`.

## HARD RULES
- You may write ONLY `E:/1TradingApp/TradingTools v2/_plan/05b_RULEBOOK_MGMT_MISTAKE.md`.
- Read ONLY `TradingRuleBook.md` with offset+limit. Never the whole file.
- PLANNING ONLY. Never edit, move, delete or create any other file. No `rm`, no `mv`.
- Label vocabulary is CLOSED. Never invent an element label. Unsure -> `OTHER.UNCLEAR` + reason.
- Do not restate this brief. Your first tool call is STEP 1.
