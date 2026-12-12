# SKELETON PIPELINE PLAN — v2 session pipeline, beginning → end (2026-12-10, PRODUCTION-READY)
## The single execution checklist for the new production session. Planning is CLOSED:
## remaining items are production-time steps below, except rules content + DB column
## freeze (explicit checkpoints Step 9 / Step 12). Sources: S7 plan, TEMPLATES.md,
## SCRIPT_REGISTER.md, APPROACH_PROTOTYPE_FIRST.md, PROPOSAL_RAW_FILES_TO_DB.md.

Session-start: REFERENCE_INDEX Tier A → S7 plan → BUILD_LOG last entry →
`loop_state.py --list`. Every unit: Locate-home → Copy → Strip → Test →
Erratum → Log (S7 §1). Copy never cut; v1 frozen live/reference until Step 6 passes.

## Step 0 — Register approval (owner) + prerequisites
Approve SCRIPT_REGISTER verdicts (§§1-3). Confirm Bonsai server plan (probe
fingerprint b12178-03ec60072) and opencode worker availability. No code yet.

## Step 1 — G0 copies + Step-0 strips (foundation in place)
Copy `review_trades.py` → `v2/etl/trades_report/`; copy scribe →
`v2/miniend/scripts/scribe/`; stamp shas in BUILD_LOG. Strips: delete BST
config (`config.yaml:11-12`, no consumers — measured), paths→`_paths.py`,
state→`<session>/.scribe/`. Accept: py_compile clean, `--help` exits 0,
scribe `--probe` fingerprint ok, test_tree_frozen PASS.

## Step 2 — Production investigations R1/R2/R5/R6 (before trusting foundations)
R1 execute/verify migrate_index_md #2 bugfix on a sample. R2 canonical pick
per diverged duplicate (enrich/parse_*) by golden-trade diff. R5 DESCRIBE
news_sentiment schema. R6 inspect one section's event_data shape.
Accept: BUILD_LOG entries with evidence; picks recorded in register.

## Step 3 — Query-lib dissection (G2a; S5 G3 boundary respected)
First S5-G3/G3a must-dos if not already landed by that section: stale-default
purge (grep 28621/28600/July dates → 0), overnight split. Then dissect
`_raccoon_query`: query_* return rows, thin CLI wrapper byte-compatible
(scribe briefs hardcode it, scribe_pro.py:211,252). Accept: CLI output diff
vs v1 on 11-26 locked example identical; G3a grep still 0.

## Step 4 — Parser mechanics extraction (G2b)
csv_to_index_md stripped to functions (clean_money/parse_csv/fingerprint/
enrich_exit_quality/format_trade_row); sink duties removed. migrate_index_md
→ in-memory fragment/Index parser, deduped per Step 2 picks. No JSON anywhere.
Accept: 11-26 CSVs parse in memory → 40 unique fingerprint trades, P&L sums
+$3,518.56 == CSV cum.net.

## Step 5 — Start of session (G2c)
session_startup contents replaced on query lib (keepers only; ADX/round-SR
deleted); Phase Schedule extractor from event_data (R6 output); sentiment
lookup (R5) with stale-date flag (missing date → HELD line, never invented);
`start_session` orchestrator stage writes presession fragment + folders.
Accept: regenerated 11-26 Pre-Session+Schedule diff-clean vs prototype values.

## Step 6 — Golden slice through orchestrator (G1 — the proof)
`upload_reports.py` skeleton stages: parse → measure/enrich → build fragments
→ stamp-check → commit --replace (TEST perf.db copy) → render → verify.
11-26 raw tier already in `miniend/raw/incoming/2026-11-26/`. Stamp created
by owner/Hermes on the prototype fragments. Accept: 40 trades committed,
summary P&L == +$3,518.56, rerun = no-op, rendered grep-unique, tree PASS.
**This pass freezes contracts: row dicts, fragment header, stamp format.**

## Step 7 — Scribe expansion (G3, after slice passes)
Split scribe_pro per mode behind unchanged CLI; auto-grid stages script-built
rows (parser retired); Python date-filter + fingerprint dedupe; retire
scribe_bridge. Accept: 4 modes behaviour-identical, --dry-run clean, repeat
auto-grid free no-op, probe fingerprint unchanged.

## Step 8 — End-prep completion (stages 3-4-6-10 filled)
Prediction scoring slots, lessons draft (creative, script facts), verify
ladder as code, HELD/unclassified writer, handoff fragment writer.
Accept: full 11-26 day renders from fragments; scoring slots enforce
PENDING/PARTIAL vocab; empty Window/Lock/Source impossible.

## Step 9 — FORMAT FREEZE (owner sign-off; DB columns checkpoint)
Field-by-field union table drafted from TEMPLATES.md sources → owner ticks
rows → freeze fragment header + CORE zone columns (predictions/observations/
lessons/unclassified). Until this step: columns provisional (PROPOSAL §4).
This is the deferred "DB" item — decided here, in production, with evidence.

## Step 10 — Backlog loop proof (G5)
One Feedback-era + one Index-era session: copy → `raw/backlog/` (row active)
→ unify to template → render/verify/stamp/upload → row `unified`.
MID/US variants of start template specified as encountered (production item).

## Step 11 — Bulk (G6)
Per-session upload_reports --replace over all sessions (484 canon trades per
OPEN_ISSUES #14; reconcile the 481 figure-hop in #4 by census print), sample
rule intact, news_sentiment re-copied fresh. Accept: DB census == CSV census
per session, discrepancies named in BUILD_LOG.

## Step 12 — Rules LAST + promotion
Rules files copy in (revision-owned content untouched by S7), region counters.
Then: S7 three files + this plan promote into Trading PRODUCTION/ (MANIFEST
amendment+hashes), loop_state registration, skills pointer cutover (S6-owned).
Coverage audit (#16) + delete gate (P4.2) proceed as whole-restructure items.

## Deferred-by-design (not planning gaps)
Rules content/taxonomy (Step 12), key-levels recipe/Delta/MFI-15s/WAH
thresholds (freeze when their measurement step runs; each blocks only itself),
measure_*/v2-extras verdicts (R7/R8 — settle at Step 2 spare capacity),
session_queries coupling (R10 — only if Step 9 zones touch it).
