# P2-S3 — RULEBOOK (stable first iteration, XHIGH)

## 1. The consolidated rulebook (sections, rule-ID ranges)

Five sections, ID-prefix order (old sections 4/5/6 dropped):

- LIQUIDITY — R-LIQ-01..07 (7 rules, lines 18-642): support/resistance zones, walls, regime, key levels, pre-London, London open.
- ENTRY — R-ENTRY-01..10 (10 rules, lines 170-1025): bar close, trend alignment, one-bar, VWAP, range, exhaustion print, range confirmation, delta divergence, fake reversal, post-capitulation.
- MANAGEMENT — R-MGMT-01..09 (8 labelled, lines 312-1041): MAE/MFE, scale-out, duration, stop placement, target logic, hope trade (06), counter-trend MAE>MFE (08), platform safety (09). R-MGMT-07 is referenced in the appendix but labelled in no slice — locate or retire.
- MISTAKE — R-MISTAKE-01..04 (4 rules, lines 462-576): counter-trend, revenge, manual close, end-of-session tilt.
- SESSION — R-SESSION-01..03 (3 rules, lines 854-980): digestion, structural events, transition.

Plus APPENDIX (lines 1045-1074, single index). Two misplacements: R-ENTRY-10 (ENTRY label) in old "Safe Trading"; R-MGMT-09 is observation-only.

## 2. How 09 becomes a pointer-stub (what stays, what dies)

DIES (~65%): every rulebook restatement (Hard Rules 1/4/5/10, Entry Rules 1-3, Risk Rules 6-8, Mindset Rules 9-10), all session tables (merge to R-SESSION-01..03, R-LIQ-04/06/07), strict-feedback/mistake/scale-out/direction-bias quick refs, the cross-reference table, all section headers and pointers.

STAYS (13 unique blocks): Hard Rules 2, 3, 6; Move Rule 4; key levels list; coaching philosophy + table; 3-question rule; key questions; playback workflow; holding-time buckets; what-data-doesn't-capture table; journal note.

Survivor = thin wrapper: rulebook link + coaching/workflow blocks + unique tables. Four blocks need IDs at merge time.

## 3. The locked label vocabulary (one vintage, append-only)

Append-only: new labels added in later versioned changes, never renamed. AREA.ELEMENT labels used by the rulebook:

- LIQUIDITY.SUPPORT-ZONE, LIQUIDITY.RESISTANCE-ZONE, LIQUIDITY.WALL, LIQUIDITY.REGIME, LIQUIDITY.KEY-LEVEL, LIQUIDITY.CONSUMPTION
- ENTRY.BAR-CLOSE, ENTRY.TREND-ALIGNMENT, ENTRY.ONE-BAR, ENTRY.ENTRY-vs-VWAP, ENTRY.ENTRY-vs-RANGE, ENTRY.EXHAUSTION-PRINT, ENTRY.DELTA-DIVERGENCE, ENTRY.FAKE-REVERSAL, ENTRY.POST-CAPITULATION
- MANAGEMENT.MAE-MFE, MANAGEMENT.SCALE-OUT, MANAGEMENT.DURATION, MANAGEMENT.STOP-PLACEMENT, MANAGEMENT.TARGET-LOGIC, MANAGEMENT.POSITION-SIZE
- MISTAKE.COUNTER-TREND, MISTAKE.REVENGE, MISTAKE.MANUAL-CLOSE, MISTAKE.END-OF-SESSION-TILT
- SESSION.PRE-LONDON, SESSION.LONDON-OPEN, SESSION.DIGESTION, SESSION.STRUCTURAL-EVENT, SESSION.TRANSITION
- SAFETY.PLATFORM, DATA.SQL-PARAMETER, DATA.MEASUREMENT, REPORT.SESSION-SUMMARY
- PROCESS.TAGS, PROCESS.CROSS-REFERENCE, PROCESS.METADATA-HEADER, PROCESS.WORKFLOW, PROCESS.INDEX, PROCESS.VERSION-NOTE, OTHER.UNCLEAR

Dormant (unused here): REPORT.PREDICTION, REPORT.TRADE-TABLE, REPORT.SIGNS-MISSED, REPORT.LESSONS.

05d debts (append-only candidates): SAFETY.OBSERVATION (R-MGMT-09 is observation-only); ENTRY.HOPE-TRADE (R-MGMT-06 is a hope trade).

## 4. Open decisions + my recommendation

1. Where do 09's unique blocks live? Merge into the rulebook's coaching section — a second rule-adjacent document defeats single-source.
2. R-MGMT-07: locate and label it — dropping an ID from a closed vocabulary is worse than a gap.
3. SAFETY.OBSERVATION vs SAFETY.PLATFORM for R-MGMT-09? Add SAFETY.OBSERVATION (append-only); move it to Non-Rule Notes.
4. ENTRY.HOPE-TRADE vs ENTRY.FAKE-REVERSAL for R-MGMT-06? Add ENTRY.HOPE-TRADE — the current label is an approximation that will misroute the block.
5. Per-rule tags and cross-refs die; appendix = single index (8 duplicate tag blocks + 8 cross-ref blocks drop, per 05d).

## 5. What must be MEASURED before building

- Verify every rule ID against the appendix table; prove R-MGMT-07's existence and line range.
- Measure 09's duplicate % block-by-block (~65% claimed, 15% unclear) — the unclear part needs line-level reconciliation first.
- Verify whether 09's key levels list and holding-time buckets truly overlap R-LIQ-05 / R-MGMT-03 (claimed unique, unmeasured).
- Confirm the appendix's formatting defect (inconsistent leading pipes) before promoting it to single index.

## 6. One risk

Promoting the appendix to single index while it carries a formatting defect and one unlabelled ID (R-MGMT-07) makes both load-bearing — every future cross-reference inherits them. Fix the appendix first, then promote it.

## 7. Second-order effects the medium run would miss

The 05d persona-voice finding is the trap: analysis-integration blocks carry narrative evidence (session dates, trade numbers, P&L, MAE/MFE) wrapped in mascot voice. The rebuild strips the voice but must preserve the data — treating "wrapper" as "delete block" destroys the only session-specific evidence attached to the rules. That evidence must be flattened into the DuckDB evidence store keyed by trade ID, with rule bodies referencing trade IDs, not narrative. This is why all 7 REPORT.SESSION-SUMMARY blocks merge to the same two sessions (2026-07-27, 2026-08-03 EU), not scatter across rules.
