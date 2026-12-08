# BRIEF FB-A — Feedback/ labels — the six short files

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
IN: these 6 files in `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Feedback/` ONLY.
OUT: every other path. No find/grep sweep.

## WHAT THIS ROUND IS
`Feedback/` is the OLD-MODEL session archive. These are REPORT-OLD blocks. Your job is to label every
paragraph, table and list inside them so the new report template can be rebuilt from what is good in
them and the duplicates can die.

**You may extend the vocabulary yourself** — see the EXTENSION PROTOCOL at the end of the vocab
block above. You may write to BOTH your plan file AND
`E:/1TradingApp/TradingTools v2/_plan/briefs/LABEL_VOCAB.md` (append only, never edit or delete).
Report anything you added in your HANDOFF as `VOCAB-ADDED <label> :: <definition>`.

## THE FILES (read in this order, one per turn)
| # | file | lines |
|---|---|---|
| 1 | `2026-07-27_Session_Live.md` | 152 |
| 2 | `2026-07-27_Session_Live_0815.md` | 223 |
| 3 | `2026-07-28_Session_Summary.md` | 129 |
| 4 | `(-2026-08-03_NQ_template.md` | 147 |
| 5 | `temp-2026-08-02_NQ_Session GenTemplate .md` | 131 |
| 6 | `2026-08-03_NQ_MID.md` | 112 |

## STEP 1 — your FIRST tool call
CREATE `E:/1TradingApp/TradingTools v2/_plan/06a_FEEDBACK_SMALL.md` with exactly this skeleton:

```
# FB-A - Feedback/ labels (REPORT-OLD)

## A. Per-file label rows

| block name | file | lines | element label | content class | report class | destination | fate | notes |
|---|---|---|---|---|---|---|---|---|

## B. Report anatomy: what these old reports actually contain

## C. What survives into the new template

## D. Duplications and gaps

## HANDOFF
```

## STEP 2 — read one file, label EVERY block in it
Read with `read_file(path="E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Feedback/<name>")`.
These files are 112-801 lines. **Read at most 150 lines at a time** using `offset` and `limit`, and
label the blocks you saw before reading the next page. Never read a whole 800-line file in one call.

Then append ONE ROW PER BLOCK into section A.

## ROW FORMAT — exactly nine columns
| block name | file | lines | element label | content class | report class | destination | fate | notes |

- **content class** for these files is almost always `REPORT` — say `REPORT` and let the report
  class column carry the detail.
- **report class**: `REPORT-OLD` for all of these (they are the earlier model). Use
  `REPORT-UNSTRUCTURED` for any file that is clearly free prose with no repeating schema, and
  `REPORT-CURRENT` only if you find one that already matches the 11_24/11_25 structure.
- **destination** for report blocks: `D-SESSION-REPORT-ARCHIVE`, or `D-EVIDENCE-DB` when the block is
  raw numbers, or `D-DELETE` when it is commentary with no data.
- **fate**: `KEEP` | `MERGE<target>` | `DROP` | `DECIDE`.
- **notes** max 12 words. Say `duplicates <file>` when you recognise the same content in another file,
  `has table` / `has SQL` / `prose only` where useful.

## STEP 3 — section B: report anatomy
Answer in bullets, from what you read: what sections do these old reports actually have, in what
order, and which of those sections repeat across files? Name the recurring ones explicitly.

## STEP 4 — section C: what survives
For each distinct report section type you found, say in one line: keep as-is, merge into
`<section>`, or drop, and why. This is what R04's new template will be checked against.

## STEP 5 — section D: duplications and gaps
- duplications between the files (same session recorded twice?).
- files you could not finish and what remains.
- any label you added, and why the existing list could not hold it.

## STEP 6 — HANDOFF (always write it, even on a clean finish)
    ## HANDOFF
    FILES-DONE <how many of the 6 entirely labelled>
    NEXT <the next file + line offset to continue from, or "none">
    ROWS <total rows written>
    UNCLEAR-PCT <percent labelled OTHER.UNCLEAR>
    VOCAB-ADDED <label :: definition, or "none">
    WROTE: OK

If you run out of turns, still write the HANDOFF with `NEXT` and say `PARTIAL DONE`. Expected.

## HARD RULES
- You may write ONLY `E:/1TradingApp/TradingTools v2/_plan/06a_FEEDBACK_SMALL.md` and append to `LABEL_VOCAB.md`. Nothing else. No `rm`, no `mv`.
- PLANNING ONLY. Never edit, move or delete a Feedback/ file.
- Never read more than 150 lines per read call. Use offset+limit for the big files.
- Label vocabulary is CLOSED except through the EXTENSION PROTOCOL (append-only, max 10).
- Do not restate this brief. Your first tool call is STEP 1.
