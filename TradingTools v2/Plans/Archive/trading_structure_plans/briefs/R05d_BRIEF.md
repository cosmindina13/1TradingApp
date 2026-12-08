# BRIEF R05d — rule book labels: SESSION + SAFETY + APPENDIX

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

## GRANULARITY (unchanged, proven twice)
R05a: 10 rules -> 71 rows. R05b: 9 rules -> 73 rows, 0% UNCLEAR. Same density here: every rule block
holds ~5-8 sub-blocks (concept, characteristics, visual, data parameters/SQL, analysis integration,
what-to-do-differently, tags, cross-references, worked examples). **Label EVERY sub-block separately.
Never collapse a rule into one row.**

## STEP 1 — your FIRST tool call
CREATE `E:/1TradingApp/TradingTools v2/_plan/05d_RULEBOOK_SESSION_SAFETY.md` and write exactly this skeleton:

```
# R05d - rule book labels: SESSION + SAFETY + APPENDIX

## A. Label rows

| block name | rule id | lines | element label | content class | report class | destination | fate | notes |
|---|---|---|---|---|---|---|---|---|

## HANDOFF
```

## STEP 2 — read a slice, then label EVERY sub-block in it
Read with `read_file(path="E:/1TradingApp/TradingTools/miniend/TradingWorkflow/TradingRuleBook.md", offset=N, limit=L)`.
Then append ONE ROW PER SUB-BLOCK.

| rule id | offset | limit |
|---|---|---|
| R-MGMT-06 | 791 | 29 |
| R-MGMT-08 | 820 | 32 |
| R-SESSION-01 | 854 | 39 |
| R-SESSION-02 | 893 | 52 |
| R-SESSION-03 | 945 | 39 |
| R-ENTRY-10 | 988 | 41 |
| R-MGMT-09 | 1029 | 16 |
| APPENDIX | 1045 | 36 |

## ROW FORMAT — exactly these nine columns
| block name | rule id | lines | element label | content class | report class | destination | fate | notes |

- **block name** = short human name, e.g. `digestion zone definition`, `structural event SQL`.
- **lines** = the line range you actually saw for that sub-block.
- Vocabularies are CLOSED. Dotted `AREA.ELEMENT` only.
- **report class** = `REPORT-CURRENT` | `REPORT-OLD` | `REPORT-UNSTRUCTURED` | `-`.
- **fate** = `KEEP` | `MERGE<target>` | `DROP` | `DECIDE`.
- **notes** = max 12 words. `has SQL`, `observation only`, `duplicates <rule id>` as applicable.

## STEP 3 — copy-forward consistency check
Before your last slice, reread the vocabulary at the top of this brief and confirm no drift.

## STEP 4 — HANDOFF (always, even on a clean finish)
Append to the END of `E:/1TradingApp/TradingTools v2/_plan/05d_RULEBOOK_SESSION_SAFETY.md`:

    ## HANDOFF
    COMPLETED <first rule id> .. <last rule id>
    ROWS <total rows you wrote>
    UNCLEAR-PCT <percent labelled OTHER.UNCLEAR>
    VOCAB-NEEDED <label you needed but did not have, or "none">
    WROTE: OK

If you run out of turns, add `NEXT <next rule id + offset/limit>` and say `PARTIAL DONE`. Expected, not
an error — the next brief continues from `NEXT`.

## STEP 5 — R05d ALSO writes the analysis sections (this is the payoff round)
After your rows are written, append these three sections to your plan file.

**B - section-level map.** One line per section of the rule book:
`Section N <name>: rules <ids>, labels <list>, verdict <consistent/mixed>`.

**C - what the labels say about the new structure.** 6-10 bullets derived ONLY from the rows you
wrote. Answer these directly:
- which element labels are over-represented and need splitting into sub-documents?
- which blocks are `MERGE` targets (name the rule IDs that must merge, and into what)?
- do any rules sit in the wrong section for their label?
- which labels are report-citing (PREDICTION / TRADE-REVIEW / SIGNS-MISSED / LESSONS) vs dormant?
- name the rule IDs that should DROP outright, with the reason.
- **FLAG THE PERSONA PROBLEM:** some Analysis Integration paragraphs are written in a raccoon/
  mascot voice ("that's a raccoon running into the same trash can"). Under "everything that is a
  copy dies", state whether that voice is CONTENT or WRAPPER, and what should happen to it.
Section C is the deliverable. Derive it from labels, never from imagination.

**D - gaps.** Anything undecided, any cut slice, any ambiguous labelling. Include the line:
`Read all 33 rule blocks + appendix, lines 1-1080 of 1080.`


## HARD RULES
- You may write ONLY `E:/1TradingApp/TradingTools v2/_plan/05d_RULEBOOK_SESSION_SAFETY.md`.
- Read ONLY `TradingRuleBook.md` with offset+limit. Never the whole file.
- PLANNING ONLY. Never edit, move, delete or create any other file. No `rm`, no `mv`.
- Label vocabulary is CLOSED. Never invent a label. Unsure -> `OTHER.UNCLEAR` + reason.
- Do not restate this brief. Your first tool call is STEP 1.
