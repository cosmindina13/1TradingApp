# BRIEF R05 — label every rule in TradingRuleBook.md, then organise by label

## WHAT THIS PROJECT IS (read this before you start — it is the whole context)
The user is restructuring ALL trading material in this repository into one clean, navigable
structure. **Nothing is being changed, moved or deleted — this is PLANNING ONLY.** Every file is
being read so its content can be flattened, de-duplicated and rebuilt under a new architecture.

Why you are checking and labelling: so that when the rebuild starts, every paragraph already has a
destination. **The label IS the destination.** A rule labelled `SESSION-STRUCTURE` goes to the
session-structure document. A rule labelled `MISTAKE` goes to the mistake-pattern document.
Without labels the rebuild is guesswork; with labels it is mechanical.

The four content classes already established in this project:
- **GUIDANCE** — tells the trader how to behave (rules, doctrines, checklists, phase policy)
- **REFERENCE** — stable facts to look up (time tables, level definitions, instrument facts)
- **REPORT** — one session's record of what happened (dated, irrepeatable)
- **EVIDENCE** — machine output underpinning a report (JSON/CSV snapshots, scan results)
There are also **TEMPLATE**, **INDEX**, **DERIVED-COPY** (dies), **OBSOLETE** (dies), **UNCLEAR**.

Two more classifications the user asked for, and they matter for reports:
- **REPORT-CURRENT** — a report in the new model (11_24 / 11_25 prototypes)
- **REPORT-OLD** — a report from an earlier model (Feedback/, Old TradingSessons/)
- **REPORT-UNSTRUCTURED** — report-shaped writing with no fixed schema (loose essays, half-filled
  notes, commentary mixed with data)

## SCOPE
IN: `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/TradingRuleBook.md` only.
Read `E:/1TradingApp/TradingTools v2/_plan/briefs/SCOPE_GATE.md` if you need the boundary rules.
OUT: everything else. Do not open any other file this round. Do not run any `find`/`grep` sweep.

## WHY THE RULE BOOK, AND WHY IT IS SLICED
`TradingRuleBook.md` is 1,079 lines / 69 KB. Read whole it can occupy most of your context, so this
brief gives you EXACT line ranges. **Always use `offset` and `limit` - never read the whole file.**
Every slice is 31-50 lines and covers exactly one rule. Twenty-eight rules, plus the appendix.

All slices are in `E:/1TradingApp/TradingTools/miniend/TradingWorkflow/TradingRuleBook.md`.

## STEP 1 — your FIRST tool call. Write the artifact. Nothing else first.
Write `E:/1TradingApp/TradingTools v2/_plan/05_RULEBOOK_LABELS.md` with exactly this skeleton:

```
# R05 — TradingRuleBook.md: every rule labelled

## A. Rule label table

| rule id | rule name | lines | topic label | content class | report relevance | die? | notes |

## B. Section-level map

## C. What the labels say about the new structure

## D. Gaps
```

## STEP 2 — label the rules, 4 per turn, appending a row after EACH slice
Read each slice with `read_file(path=..., offset=N, limit=L)`. After EVERY slice, append one row.
Do not batch four reads then write - read one, append one.

Use these slices (offset = start line, limit = end-start+1):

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
| R-MGMT-01 | 310 | 30 |
| R-MGMT-02 | 340 | 28 |
| R-MGMT-03 | 368 | 32 |
| R-MGMT-04 | 400 | 29 |
| R-MGMT-05 | 429 | 29 |
| R-MISTAKE-01 | 460 | 30 |
| R-MISTAKE-02 | 490 | 30 |
| R-MISTAKE-03 | 520 | 30 |
| R-MISTAKE-04 | 550 | 30 |
| R-LIQ-06 | 580 | 33 |
| R-LIQ-07 | 613 | 33 |
| R-ENTRY-06 | 646 | 32 |
| R-ENTRY-07 | 678 | 31 |
| R-ENTRY-08 | 709 | 35 |
| R-ENTRY-09 | 744 | 47 |
| R-MGMT-06 | 791 | 29 |
| R-MGMT-08 | 820 | 32 |
| R-SESSION-01 | 854 | 39 |
| R-SESSION-02 | 893 | 52 |
| R-SESSION-03 | 945 | 39 |
| R-ENTRY-10 | 988 | 41 |
| R-MGMT-09 | 1029 | 16 |
| APPENDIX | 1045 | 36 |

## THE COLUMNS — define them exactly like this

**topic label** — pick ONE from this closed list. Do not invent new ones:
`LIQUIDITY` `ENTRY` `MANAGEMENT` `MISTAKE` `SESSION` `SAFETY` `DATA` `OTHER`

**content class** — pick ONE:
`GUIDANCE` `REFERENCE` `REPORT` `EVIDENCE` `TEMPLATE` `INDEX` `DERIVED-COPY` `OBSOLETE` `UNCLEAR`

**report relevance** — which report block would cite this rule. Pick ONE:
`PREDICTION` `TRADE-REVIEW` `SIGNS-MISSED` `LESSONS` `HEADER` `NOT-USED`

**die?** — `KEEP` (unique content) | `MERGE` (duplicate of another rule, name the target in notes) |
`DROP` (obsolete / observation-only / no measurable content)

**notes** — at most 12 words. If you saw the exact same content in another rule, write
`same as R-XXX-NN`. If it references data parameters or SQL, write `has SQL`. If it is an
observation with no rule content, write `observation only`.

## STEP 3 — section B: the section-level map
The file has 6 sections plus an appendix. Note what you actually observed: does each section's rules
share one topic label, or is the sectioning mixed? Write one line per section:
`Section N <name>: rules <ids>, labels <list>, verdict <consistent/mixed>`.

## STEP 4 — section C: what the labels say about the new structure
Answer in 5-8 bullets, entirely from the table you built:
- Which topic label is over-represented, and does it need splitting?
- Which rules are duplicates that must merge?
- Do any rules belong in a different section than the one they sit in?
- Which rules are report-citing (used at prediction/review time) vs dormant reference?
- Name the rule IDs that should die or merge, explicitly.

Section C is the deliverable. It must be derived from your labels, not from imagination.

## STEP 5 — section D: gaps
Bullets. Anything you could not decide, any slice that was cut off, any rule whose topic was
genuinely ambiguous. Include: `Read 32 slices + appendix, lines 1-1080 of 1080.`

## STEP 6 — acceptance, appended to the END
    ## ACCEPTANCE
    RULES_LABELLED=<rows you added to section A>
    WROTE: OK

Then say DONE.

## HARD RULES
- You may write ONLY `E:/1TradingApp/TradingTools v2/_plan/05_RULEBOOK_LABELS.md`.
- Read ONLY `TradingRuleBook.md`, with `offset` + `limit`, never the whole file.
- PLANNING ONLY. Never edit, move, delete or create any other file. No `rm`, no `mv`.
- Label vocabulary is CLOSED. Never invent a topic label or content class.
- If a slice is cut off and you cannot tell the topic, use `OTHER` + `UNCLEAR` and note it.
- Do not restate this brief. Your first tool call is the Step 1 write.
