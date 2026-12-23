# Coverage audit — does A/B/C (CATALOGUE-3cat-v1) cover everything in rules/?

Method: every heading-block and every rulebook sub-field in the 8 source files
(1,825 lines total, catalogue itself excluded) classified against the 58 CSV rows.
Scripted counts, 2026-12-13.

## Verdict in one line
A/B/C covers **every numbered rule/doctrine ID** — but the files contain **two
more data types** that are not rules: **MEASUREMENT recipes** and **INSTANCE
evidence**. Plus a small meta/process residue. So yes: a 3rd template exists
(in fact a 3rd *and* 4th).

## 1. rulebook-v1.md (1,086 lines) — sub-field audit (951 field-lines)

| sub-field (×31 rules) | lines | in CSV? |
|---|---|---|
| Concept + Characteristics + What to Do Differently | 62+191+70 = 323 | YES — trigger/action/facets |
| **Data Parameters (SQL etc.)** | **292** | **NO — MEASUREMENT recipe** |
| **Visual (Heatmap/DOM)** | **58** | **NO — MEASUREMENT signature** |
| Analysis Integration (detection+cost) | 70 | partial (diagnostics only) |
| Tags + Cross-references | 62+136 = 198 | NO — navigation (replaced by facet codes) |
| Appendix summary table + headings | ~135 | NO — duplicate navigation |

350+ lines (Visual+Data Parameters) per rulebook are *how to observe/compute a
facet* (SQL, thresholds, DOM picture) — not if-then decisions. A/B/C worksheet
needs exactly this to stop values being vibes.

## 2. Other files — block audit

| file / block | lines | type | in CSV? |
|---|---|---|---|
| obv §0 definitions + master principle | 15 (+16 hdr) | MEASUREMENT/glossary | NO (master principle not a row) |
| obv §1 rules table | 20 | RULE | YES (OBV-01..10) |
| obv §2 Examples log EX-1/EX-2 | 20 | INSTANCE | referenced only, not stored |
| obv §3 Open questions | 11 | OPEN | U9/U14/U15 partially |
| lessons-11-24 summary/clusters/signs/interpretations/resources/docs | ~57 of 73 | INSTANCE + META | instances referenced, resources/meta NO |
| lessons-11-24 corrected-rules table | 16 | RULE | YES (U1..U4) |
| lessons-11-25 summary+lessons | 20 | INSTANCE+RULE | YES rule distilled; metrics NO |
| lessons-11-26 carried doctrines | 16 | RULE | YES |
| lessons-11-26 Lessons bullets (45, incl. 6 appendix repeats) | 48 | mixed: ~15 rule-tagged, ~20 dated trade instances (time/P&L/MAE/MFE), ~4 OPEN/plan/read | rules YES; instances/plans NO (stored nowhere structured) |
| feedback-legacy Lessons + TEMP rules/signals | ~56 | RULE | YES |
| feedback-legacy prediction-vs-reality + roast + scorecard + soft-paw | ~140 | INSTANCE (prediction scored) + session record | NO |
| feedback-notes Analysis (script "What Actually Happened", auto-triggers) + Phase-Schedule critique | ~34 | PROCESS/TOOLING proposal | NO |
| rulebook-index quick-table/cheat-sheet/tag-index/xrefs | 174 | NAVIGATION | superseded by worksheet, not rows |
| INDEX.md provenance | 20 | META | NO |

## 3. The missing templates

**T3 — MEASUREMENT** ("how do I fill an A/B/C facet from data?")
One row per *observable*, not per rule: `facet | definition | source (SQL/visual/threshold) | resolution (1m/15s) | script?`
Sources already exist: Data Parameters ×31, Visual ×29, OBV §0, tempo-signal
definitions, thresholds scattered in Characteristics (vol>2×10avg, range−50%, CVD±50).
This is the scriptable-determinism layer.

**T4 — INSTANCE** ("dated scenario: facet values → action → outcome")
One row per dated event: `date/time UTC | A values | B code | C state | action | P&L/MAE/MFE | prediction-scored? | rules fired | verdict`
Sources: EX-1/EX-2, 11-26's ~20 trade bullets, legacy prediction tables,
session scorecards/metrics. This is promotion evidence (TESTING→HOLDS needs
3 clean instances — currently prose, uncountable) and repeat-counting per cell.

**Residue (fold into T3 backlog or docs/, not trading data):** tooling proposals
in feedback-notes (auto-script measurements), resources/doc-pointers, tag/xref
navigation. ~200 lines of navigation in rulebook-v1 alone (Tags+Cross-refs).

## Recommendation
Keep T1 RULE (A/B/C card, done) + T2 LESSON-DOCTRINE (U-rows, done) as-is.
Add T3 MEASUREMENT (extract Data Parameters/Visual/§0 into facet recipes — the
worksheet's data sources) and T4 INSTANCE (one structured row per dated trade/
event; 11-26 bullets + EX-1/EX-2 are the seed). Without T3+T4, A/B/C cells can
be named but not filled or promoted by measurement.
