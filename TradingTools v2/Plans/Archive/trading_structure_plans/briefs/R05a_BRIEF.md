# BRIEF R05a — label rows R-LIQ-01..05, R-ENTRY-01..05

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
`OTHER.UNCLEAR`

If nothing fits, use `OTHER.UNCLEAR` and say why in notes. **Never invent a new element.**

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
IN: `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/TradingRuleBook.md`, the slices below only.
OUT: every other file. No find/grep sweep.

## THE FILE IS SLICED — 33 blocks, 1079 lines
`slices` = `offset` and `limit` for `read_file`. **Read one slice, append its rows, then the next.**
Never read the whole file. Each rule block is 16-52 lines and contains several distinct sub-blocks
(core concept, characteristics, visual, data parameters/SQL, analysis integration, what-to-do-
differently, tags, cross-references). **Label EACH sub-block separately** — that is the granularity
the user asked for: expect dozens of labels from this file, not one per rule.

## STEP 1 — your FIRST tool call
CREATE `E:/1TradingApp/TradingTools v2/_plan/05a_RULEBOOK_LIQ_ENTRY.md` and write exactly this skeleton into it:

```
# R05a - rule book labels: LIQUIDITY + ENTRY

## A. Label rows

| block name | rule id | lines | element label | content class | report class | destination | fate | notes |
|---|---|---|---|---|---|---|---|---|

## HANDOFF
```

## STEP 2 — read a slice, then label EVERY sub-block in it
Read with `read_file(path="E:/1TradingApp/TradingTools/miniend/TradingWorkflow/TradingRuleBook.md", offset=N, limit=L)`.
Then append ONE ROW PER SUB-BLOCK. Most slices will produce 3-7 rows.

| rule id | offset | limit |
|---|---|---|
| R-LIQ-01 | 18 | 28 |
| R-LIQ-02 | 46 | 28 |
| R-LIQ-03 | 74 | 24 |
| R-LIQ-04 | 98 | 38 |
| R-LIQ-05 | 136 | 32 |
| R-ENTRY-01 | 170 | 24 |
| R-ENTRY-02 | 194 | 29 |
| R-ENTRY-03 | 223 | 24 |
| R-ENTRY-04 | 247 | 31 |
| R-ENTRY-05 | 278 | 30 |

## ROW FORMAT — exactly these nine columns
| block name | rule id | lines | element label | content class | report class | destination | fate | notes |

- **block name** = short human name of the sub-block, e.g. `support zone definition`,
  `SQL parameter set`, `violation cost table`, `cross-reference list`.
- **lines** = the line range you actually saw for that sub-block (best effort, e.g. `18-24`).
- Vocabularies are CLOSED (see the block above). Use dotted `AREA.ELEMENT` form.
- **report class** = one of `REPORT-CURRENT` `REPORT-OLD` `REPORT-UNSTRUCTURED` `-` (dash when the
  block is not report content).
- **fate** = `KEEP` | `MERGE<target>` | `DROP` | `DECIDE`. Name the merge target.
- **notes** = max 12 words. Use `has SQL` when SQL is present, `observation only` when it states no
  rule, `duplicates <rule id>` when you recognise repeated content.

## STEP 3 — copy-forward consistency check
Before your last slice, reread the vocabulary block at the top of this brief and confirm the labels
you have been using still match it. If you drifted, correct the earlier rows and say so in notes.

## STEP 4 — if you run out of turns (this WILL happen)
Stop cleanly and append to the END of your plan file:

    ## HANDOFF
    COMPLETED <first rule id> .. <last rule id>
    NEXT <the next unfinished rule id and its offset/limit>
    WROTE: OK

Then say `PARTIAL DONE` - NOT an error, it is expected. The next brief continues from `NEXT`.

## HARD RULES
- You may write ONLY `E:/1TradingApp/TradingTools v2/_plan/05a_RULEBOOK_LIQ_ENTRY.md`.
- Read ONLY `TradingRuleBook.md` with offset+limit. Never the whole file.
- PLANNING ONLY. Never edit, move, delete or create any other file. No `rm`, no `mv`.
- Label vocabulary is CLOSED. Never invent an element label. Unsure -> `OTHER.UNCLEAR` + note.
- Do not restate this brief. Your first tool call is STEP 1.
