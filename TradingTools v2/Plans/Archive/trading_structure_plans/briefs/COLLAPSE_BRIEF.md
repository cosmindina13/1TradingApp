# BRIEF COLLAPSE — write the ONE structure contract (08_STRUCTURE.md)

# LABEL VOCABULARY — closed lists. Element labels use dotted AREA.ELEMENT. Never invent one.

ELEMENT:
LIQUIDITY.SUPPORT-ZONE RESISTANCE-ZONE WALL KEY-LEVEL REGIME CONSUMPTION
ENTRY.BAR-CLOSE TREND-ALIGNMENT ONE-BAR ENTRY-vs-VWAP ENTRY-vs-RANGE EXHAUSTION-PRINT
ENTRY.DELTA-DIVERGENCE FAKE-REVERSAL POST-CAPITULATION HOPE-TRADE
MANAGEMENT.MAE-MFE SCALE-OUT DURATION STOP-PLACEMENT TARGET-LOGIC POSITION-SIZE
MISTAKE.COUNTER-TREND REVENGE MANUAL-CLOSE END-OF-SESSION-TILT OVERSIZED
SESSION.PRE-LONDON LONDON-OPEN DIGESTION STRUCTURAL-EVENT TRANSITION POST-SESSION
SAFETY.RISK-CAP PLATFORM DATA-INTEGRITY OBSERVATION
DATA.SQL-PARAMETER MEASUREMENT P-VALUE
REPORT.HEADER PREDICTION TRADE-TABLE SESSION-SUMMARY LESSONS SIGNS-MISSED REVIEW HYPOTHESIS
PROCESS.INDEX TOOL-USAGE WORKFLOW CROSS-REFERENCE TAGS FIELD-SCHEMA METADATA-HEADER VERSION-NOTE TODO-MARKER
OTHER.UNCLEAR
(prefix each with its AREA, e.g. LIQUIDITY.WALL, SAFETY.OBSERVATION)

CONTENT CLASS: GUIDANCE | REFERENCE | REPORT | EVIDENCE | TEMPLATE | INDEX | DERIVED-COPY | OBSOLETE | UNCLEAR
REPORT CLASS (only for REPORT content): REPORT-CURRENT | REPORT-OLD | REPORT-UNSTRUCTURED | -
DESTINATION: D-RULES | D-GUIDANCE | D-REFERENCE | D-SESSION-TEMPLATE | D-SESSION-REPORT-ARCHIVE | D-EVIDENCE-DB | D-DOCS | D-DELETE | D-DECIDE
FATE: KEEP | MERGE<target> | DROP | DECIDE

KEEP OTHER.UNCLEAR UNDER 5%. Prefer the broader AREA over a new label.
EXTEND ONLY BY APPENDING to the END of LABEL_VOCAB.md:
    EXT <LAYER> <LABEL> :: <one-line definition> :: first seen in <file>
Append-only: never edit, reorder or delete existing labels. Max 10 per run. Check the list first.
Report additions in HANDOFF as `VOCAB-ADDED <label> :: <definition>`.


## WHAT THIS ROUND IS
The mapping phase is finished: 21 plan documents in `_plan/` labelled ~965 blocks. Now collapse them
into ONE contract that a future reader can follow without reading any of them.

## SCOPE
IN: read the plan files listed below (they are YOUR OWN earlier output) plus the four target folders.
OUT: every other path. Do NOT re-read the raw trading files - the labels already captured them.

## STEP 1 — your FIRST tool call
CREATE `E:/1TradingApp/TradingTools v2/_plan/08_STRUCTURE.md`:

```
# 08 - THE STRUCTURE CONTRACT

## 1. The tree

## 2. What lives where

## 3. File naming rules

## 4. What a skill is vs a reference

## 5. The report template (the 8 sections)

## 6. What dies

## 7. Migration order

## 8. How to check a session folder obeys this
```

## STEP 2 — read your own evidence, in this order (one per turn)
1. `E:/1TradingApp/TradingTools v2/_plan/04_TEMPLATES.md` (dispositions + duplication map)
2. `E:/1TradingApp/TradingTools v2/_plan/10a_PROTO_1124.md` (prototype anatomy)
3. `E:/1TradingApp/TradingTools v2/_plan/12_SKILLS.md` (skill decisions)
4. `E:/1TradingApp/TradingTools v2/_plan/01_INVENTORY.md` (what exists)

Read each in pages of 100 lines. Do NOT read all 21 plan documents - these four carry the decisions.

## STEP 3 — write the contract, one section per turn
- **§1 The tree**: a literal folder tree, ASCII, with comments. One folder for trading content, one
  for skills. Show where reports, guidance, references, evidence and templates live.
- **§2 What lives where**: one line per content class -> its exact folder. Use the classes you used
  when labelling (GUIDANCE / REFERENCE / REPORT / EVIDENCE / TEMPLATE / INDEX).
- **§3 File naming**: the rule for a session report (`YYYY-MM-DD_NQ_<window>.md`), a lesson file, a
  reference doc. Every rule must have a reason.
- **§4 Skill vs reference**: the threshold you already decided (procedure <200 lines = skill; stable
  lookup data = reference), plus where each lives (project vs global) and why.
- **§5 The 8 report sections**: the section list, one line each. This is the report contract.
- **§6 What dies**: the concrete deletion list from the labels - merged files, duplicate blocks,
  the four-file split, the byte-identical pair, stale plans. Name files, not categories.
- **§7 Migration order**: numbered steps, safest first, so the user can migrate in stages without
  ever breaking the current setup.
- **§8 How to check**: what a validator would test for, as a bullet list of checkable rules
  (file exists, name matches pattern, no REPORT content inside the guidance folder, etc.)

## STEP 4 — HANDOFF
    ## HANDOFF
    SECTIONS-WRITTEN <1-8>
    DELETIONS-LISTED <count in section 6>
    CHECKS-LISTED <count in section 8>
    WROTE: OK

If you run out of turns, write HANDOFF with `NEXT <section number>` and say PARTIAL DONE.

## HARD RULES
- You may write ONLY `E:/1TradingApp/TradingTools v2/_plan/08_STRUCTURE.md`. Do not modify any plan file or any trading file.
- PLANNING ONLY. No `rm`, no `mv`. You are writing a contract, not performing it.
- Never read more than 100 lines per call.
- Every deletion in section 6 must already be supported by a label document. Do not invent deletions.
- Do not restate this brief. Your first tool call is STEP 1.
