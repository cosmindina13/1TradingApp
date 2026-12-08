# BRIEF SS-A — Trading sessons/ labels — the small mixed files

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
IN: `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/` — the files listed below.
OUT: `findings/` (already classified as machine EVIDENCE — do not enter it), every other path.
No find/grep sweep.

## WHAT THIS ROUND IS
`Trading sessons/` is a MIXED folder: session reports, an index, abandoned plans, and
free-form notes. Label every block so the rebuild can sort them. Expect a real spread of content
classes here - this is the folder where `REPORT-UNSTRUCTURED` and `OBSOLETE` finally get used.


## THE FILES (read in this order, one per turn)
| # | file | lines |
|---|---|---|
| 1 | `event_phase_classifier_plan.md` | 40 |
| 2 | `event_phase_classifier_status.md` | 42 |
| 3 | `event-list.md` | 79 |
| 4 | `Trading_Index.md` | 82 |
| 5 | `2026-08-010_NQ_US.md` | 147 |
| 6 | `2026-08-10_NQ_MID.md` | 147 |
| 7 | `2026-08-10_NQ_EU.md` | 166 |

## STEP 1 — your FIRST tool call
CREATE `E:/1TradingApp/TradingTools v2/_plan/07_SESSIONS_LABELS.md` with exactly this skeleton:

```
# SS-A - Trading sessons/ labels

## A. Per-file label rows

| block name | file | lines | element label | content class | report class | destination | fate | notes |
|---|---|---|---|---|---|---|---|---|

## B. What is in here vs the new model

## C. What survives

## D. Duplications and gaps

## HANDOFF
```

## STEP 2 — read one file, label EVERY block in it
Read with `read_file(path="E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/<name>")`.
**At most 150 lines per call.** For files over 150 lines use `offset` and `limit`, label what you saw,
then read the next page. Never read a whole 367-line file in one call.

Then append ONE ROW PER BLOCK into section A.

## ROW FORMAT — exactly nine columns
| block name | file | lines | element label | content class | report class | destination | fate | notes |

- **content class**: `REPORT` for session records, `GUIDANCE` for doctrine/rules, `REFERENCE` for
  lookup tables, `INDEX` for index files, `EVIDENCE` for machine data, `TEMPLATE` for skeletons,
  `OBSOLETE` for abandoned plans.
- **report class**: `REPORT-CURRENT` (matches the 11_24/11_25 structure) | `REPORT-OLD` (earlier
  model) | `REPORT-UNSTRUCTURED` (prose with no repeating schema) | `-` for non-report blocks.
- **destination**: `D-SESSION-REPORT-ARCHIVE` | `D-EVIDENCE-DB` | `D-RULES` | `D-GUIDANCE` |
  `D-REFERENCE` | `D-DELETE` | `D-DECIDE`.
- **fate**: `KEEP` | `MERGE<target>` | `DROP` | `DECIDE`.
- **notes** max 12 words. Use `duplicates <file>`, `has table`, `prose only`, `old plan` as useful.

## STEP 3 — section B: this folder vs the new model
Bullets. Which files here look like the 11_24/11_25 model, which are clearly older, which are not
reports at all but guidance/plans/indexes? Name them.

## STEP 4 — section C: what survives
Per file: keep / merge into `<target>` / drop, one line each, with the reason.

## STEP 5 — section D: duplications and gaps
Cross-file duplicates, notably whether `2026-08-010_NQ_US.md` and `2026-08-10_NQ_MID.md` are the same
session (both are 147 lines — check and say). Plus anything you could not finish.

## STEP 6 — HANDOFF (always)
    ## HANDOFF
    FILES-DONE <count>
    NEXT <next file + offset, or "none">
    ROWS <total rows>
    UNCLEAR-PCT <percent labelled OTHER.UNCLEAR>
    VOCAB-ADDED <label :: definition, or "none">
    WROTE: OK

Run out of turns -> still write HANDOFF with `NEXT` and say `PARTIAL DONE`.

## HARD RULES
- You may write ONLY `E:/1TradingApp/TradingTools v2/_plan/07_SESSIONS_LABELS.md` and append to `LABEL_VOCAB.md` (EXTENSION PROTOCOL, append-only).
- PLANNING ONLY. Never edit, move or delete a session file. No `rm`, no `mv`. Never enter `findings/`.
- Never read more than 150 lines per call.
- Label vocabulary CLOSED except through the EXTENSION PROTOCOL.
- Do not restate this brief. Your first tool call is STEP 1.
