# BRIEF D-SKILLS — decide the skills: one copy only, project or global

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
IN: `E:/1TradingApp/TradingTools v2/TRADING_SESSION_SKILLS.md` (97 lines) and the skill folders it
lists. OUT: every other path.

## THE QUESTION (answer it, do not wander)
The user's instruction: *"skills and references — we should keep only one copy, should we keep it
inside the project or global hermes; how do we reorganise the skills so they don't become too large
but not so small that it takes 5 turns just to get to them; what gets to be a skill or a reference to
one."*

## STEP 1 — first tool call
CREATE `E:/1TradingApp/TradingTools v2/_plan/12_SKILLS.md`:

```
# D-SKILLS - skills consolidation

## A. Skills inventory

| skill | size (lines/bytes) | purpose | trading? | duplicate of | keep as skill | move to reference | destination | fate |

## B. Project vs global

## C. Skill vs reference split

## D. Proposed skill set

## E. Gaps

## HANDOFF
```

## STEP 2 — inventory
Read `E:/1TradingApp/TradingTools v2/TRADING_SESSION_SKILLS.md` in full (97 lines, one read).
Then for each skill it lists, run ONE command to get real size:
    bash -c 'wc -l "<skill>/SKILL.md" 2>/dev/null; ls "<skill>/references" 2>/dev/null | wc -l'
Append one row per skill to section A. Do not read every skill's contents - the index plus sizes is
enough for a decision.

## STEP 3 — sections B-D
- **B**: project vs global - state a recommendation and the cost of each.
- **C**: the rule for skill vs reference, e.g. "skill = <200 lines of procedure; reference = stable
  data to look up". Apply it to every row.
- **D**: the proposed final skill set - name each skill that survives, one line of purpose. Everything
  not listed dies or becomes a reference.

## STEP 4 — section E + HANDOFF
Gaps: what you could not determine.
    ## HANDOFF
    SKILLS-COUNTED <n>
    SURVIVE <n>
    DUPLICATES <n>
    UNCLEAR-PCT <percent OTHER.UNCLEAR>
    VOCAB-ADDED <label :: definition, or "none">
    WROTE: OK

## HARD RULES
- You may write ONLY `E:/1TradingApp/TradingTools v2/_plan/12_SKILLS.md` and append to `LABEL_VOCAB.md`. PLANNING ONLY. No `rm`, no `mv`.
- Never read more than 100 lines per call. Do not read whole skills - sizes come from `wc`.
- Do not restate this brief. Your first tool call is STEP 1.
