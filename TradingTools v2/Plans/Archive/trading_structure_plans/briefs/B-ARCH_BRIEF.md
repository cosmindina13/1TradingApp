# BRIEF B-ARCH — label the 4 real trading files in `11_24/archive/` (old-model session split into four)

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


## WHAT HAS ALREADY BEEN DECIDED (read this instead of the raw label tables)

**The new session report is ONE FILE with 8 sections, in this order:**
1. Header (market, mode, prior block, isolation note — no carried trades or P&L)
2. Active Lessons (one line per lesson, cited L1/L2, never re-quoted)
3. Measured Facts (table of statistical edge: first-bar direction count/total + p-value, volume gate,
   shape, resistance peak, flow peak, consumption, then a one-line read)
4. Predictions (one block per trade: time+window, status, prediction <=10 words, entry rationale,
   key levels, scenario A/B/C table, risk plan, rules checked by ID, outcome)
5. Trades (table: #, dir, entry->exit, time, exit reason, P&L, net row, short note)
6. Trade Review (per-trade: entry quality, direction alignment, MAE/MFE, exit-quality score,
   rules violated by ID; then cluster level: net per cluster, damage cluster, common factor)
7. Signs Missed (table: time, close, vol, OBV, MFI, read — only bars the trader did not act on)
8. Lessons (what happened, the failure with root cause, interpretations tagged
   disproven-by-data/supported/subjective-unproven, corrected rules as L-IDs, rules to drill next)

**KILLED BY DECISION (do not resurrect them):**
- the 4-docs-per-session split (session log / trade analysis / signs missed / lessons as separate files)
- the "inherited doctrines" header that re-quotes the volume table and prior lessons in every report
- the frozen pattern library from trade-analysis.md (survivors already live as rule-book IDs)
- the raccoon/mascot coaching voice — it is WRAPPER, not CONTENT. The instruction behind it is kept,
  the voice is stripped.
- free-text "rules checked" placeholders — rules are cited by ID only

**WHAT THE OLD MODEL WAS MISSING (why the new one is not a compromise):**
- no MAE/MFE per trade anywhere except the 07-27 files
- no prediction scorecard at all
- therefore the new template = old structure + those two additions

**TEXTBOOK RULE-KEEPING:** the rule book is the single source of truth for rules. Reports CITE rule
IDs (`R-ENTRY-01`) and never re-print rule text. Per-rule Tags and Cross-references blocks duplicate
the appendix and die; the appendix is the single index.

**KNOWN DUPLICATIONS TO DIE:**
- `trading-reference.md` -> 65% duplicates rule-book IDs, becomes a stub
- all per-rule `PROCESS.TAGS` (22) and `PROCESS.CROSS-REFERENCE` (21) blocks -> appendix
- analysis-integration narratives for 2026-07-27 and 2026-08-03 EU repeat across 5+ rules -> merge
- `2026-08-010_NQ_US.md` and `2026-08-10_NQ_MID.md` are BYTE-IDENTICAL (verified md5) -> one dies
- `2026-07-28_NQ_Session1.md` + `Session2.md` are the same trading day -> one session record
- `findings/` (54 files) is machine EVIDENCE, re-derivable from replaydata.duckdb -> flatten, not keep

**LABELLING CONVENTIONS IN ALREADY-DONE FILES:** element labels are dotted `AREA.ELEMENT`
(LIQUIDITY.*, ENTRY.*, MANAGEMENT.*, MISTAKE.*, SESSION.*, SAFETY.*, DATA.*, REPORT.*, PROCESS.*).
Content classes: GUIDANCE / REFERENCE / REPORT / EVIDENCE / TEMPLATE / INDEX / DERIVED-COPY /
OBSOLETE / UNCLEAR. Report classes: REPORT-CURRENT / REPORT-OLD / REPORT-UNSTRUCTURED.
Destinations: D-RULES / D-GUIDANCE / D-REFERENCE / D-SESSION-TEMPLATE / D-SESSION-REPORT-ARCHIVE /
D-EVIDENCE-DB / D-DOCS / D-DELETE / D-DECIDE. Fates: KEEP / MERGE<target> / DROP / DECIDE.


## SCOPE
IN: these four files in
`E:/1TradingApp/TradingTools/miniend/scripts/testing_trading-11_24/archive/`:

| # | file |
|---|---|
| 1 | `2026-12-02_NQ_EU.md` |
| 2 | `2026-12-02_NQ_EU_lessons.md` |
| 3 | `2026-12-02_NQ_EU_signs_missed.md` |
| 4 | `2026-12-02_NQ_EU_trade_analysis.md` |
| 5 | `11-24_trading_prep.md` |

**EXPLICITLY OUT OF SCOPE - do not read, do not label:**
`bonsai_critique_11-24.md`, `bonsai_review.txt`, `bonsai_vs_main_11-24_compare.md`.
Those are model tool output (they carry a `system_fingerprint` and token usage), not trading content.
Record them in section D with ONE line: `Bonsai tool output - OBSOLETE, D-TOOLING, do not rebuild.`

## WHY THIS MATTERS
This quartet is ONE old-model session deliberately split into four files
(report / lessons / signs-missed / trade-analysis). That is exactly the structure the redesign kills.
Your labels are the evidence for why the split dies and what information it was hiding.

## STEP 1 — your FIRST tool call
CREATE `E:/1TradingApp/TradingTools v2/_plan/11_ARCHIVE.md` with exactly this skeleton:

```
# B-ARCH - the 11_24 archive session (old-model four-file split)

## A. Label rows

| block name | file | lines | element label | content class | report class | destination | fate | target section | notes |
|---|---|---|---|---|---|---|---|---|---|

## B. The four-file split: what it costs

## C. Mapping to the 8-section template

## D. Not trading content

## HANDOFF
```

## STEP 2 — read and label, one file per turn
Read each with `read_file`. Pages of 100 lines maximum. Append ONE ROW PER BLOCK.

## ROW FORMAT — TEN columns
| block name | file | lines | element label | content class | report class | destination | fate | target section | notes |

- **report class** = `REPORT-OLD` for these (earlier model).
- **target section** = `S1`..`S8` from the design digest, or `NO-FIT`, or `-`.
- **fate** = `KEEP` | `MERGE<target>` | `DROP` | `DECIDE`.
- **notes** max 12 words.

## STEP 3 — section B: the cost of the four-file split
Bullets. For one session, how many files must a reader open? Which content is repeated across the
four? Which file holds facts the others refer to by hand? Be concrete about what breaks.

## STEP 4 — section C: mapping to the 8 sections
Which of S1..S8 each of the four files feeds, and what the four files contain that the 8 sections
would lose if merged naively.

## STEP 5 — section D: not trading content
The single line about the three Bonsai files, plus anything else you judged non-trading.

## STEP 6 — HANDOFF (always)
    ## HANDOFF
    FILES-DONE <count>
    ROWS <total rows>
    NO-FIT-BLOCKS <count>
    UNCLEAR-PCT <percent labelled OTHER.UNCLEAR>
    VOCAB-ADDED <label :: definition, or "none">
    WROTE: OK

## HARD RULES
- You may write ONLY `E:/1TradingApp/TradingTools v2/_plan/11_ARCHIVE.md` and append to `LABEL_VOCAB.md` (EXTENSION PROTOCOL).
- Do NOT read the three bonsai_* files in that folder.
- PLANNING ONLY. Never edit, move or delete anything. No `rm`, no `mv`.
- Never read more than 100 lines per call.
- Do not restate this brief. Your first tool call is STEP 1.
