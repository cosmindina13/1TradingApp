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
