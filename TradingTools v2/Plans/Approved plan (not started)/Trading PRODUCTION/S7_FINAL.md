# S7 — SCRIBE & SESSION PIPELINE (working section, born 2026-12-10 in Plans to expand)

> **Promotion + doc locations (2026-12-12, BUILD_LOG 52–54):** promoted into Trading PRODUCTION
> as `S7_FINAL.md`. Proof/build record: `S7_REFERENCE.md` (same folder). Canonical operating docs:
> `TradingTools v2/miniend/docs/` (INDEX.md is the map; per-script rules in `rules/editing/`).
> Foundational history (BUILD_LOG, LOOP, organiser, templates, STEP9 plan, archives):
> `TradingTools v2/docs/preserved/`. Remaining features: `NEXT_FEATURES_PLAN.md` (same folder).
## Owner of: scribe live mechanics · CSV→fragments→DB pipeline · one-template unification
## Status: WORKING (not yet frozen). Promote to Trading PRODUCTION/ + MANIFEST hash
## only after the golden prototype passes (APPROACH Step 1). Annexes in this folder:
## EXPANSION_PLAN · MASTER_BUILD_PLAN · PROPOSAL_RAW_FILES_TO_DB ·
## APPROACH_PROTOTYPE_FIRST (§§7-8) · REFERENCE_INDEX · TEMPLATES.md · BUILD_LOG.md

Decision (owner, 2026-12-10): **Option B — build in v2 → test → update plan → repeat.**
v1 miniend stays frozen live/reference + rollback until the v2 prototype passes
the golden diff. S1–S6 spine untouched; S7 touches them only via dated errata
(the BST protocol, APPROACH §5). This file + TEMPLATES.md + BUILD_LOG.md are the
section; everything in this folder that contradicts them is superseded history.

## 1. The consistency protocol (same steps every session, no random places)
Every build unit — script, template, session import — follows these six steps
in order. A unit that skips a step is not done, whatever its code does.
1. **LOCATE** — find the unit's canonical home (§3 table). If it has none, stop
   and add it here first. Nothing is built in v1, desktop, or session folders.
2. **COPY** — copy (never cut/move) from v1 into that home; v1 original stays.
   Stamp the copy's register row (BUILD_LOG) with source path + sha256.
3. **STRIP** — apply the strip list (APPROACH §4) mechanically; keep proven
   math byte-behaviour where correct. No redesign in this step.
4. **TEST** — golden slice or the unit's own acceptance command (py_compile,
   `--probe`, `--dry-run`, golden diff, P&L==cum.net). Bonsai may execute;
   scripts verify. No ladder pass = no progress claim.
5. **ERRATUM** — if stripping/testing exposes legacy mechanics an S-final or
   we_forgot_etl doc endorses: dated erratum in that plan + MANIFEST
   amendment/hash + one line in REFERENCE_INDEX standing facts.
6. **LOG** — one BUILD_LOG entry: date, unit, home, source, strip actions,
   test evidence (exact output), errata caused, next step.
Session start: loop_state --list → this file → BUILD_LOG last entry →
REFERENCE_INDEX Tier A. Session end: BUILD_LOG entry written before anything else.

## 2. Lifecycle tiers (disk AND db mirror each other — one design, two media)
```
TIER 0 RAW        data/raw/sessions-<YYYY-MM-DD>/     Grid CSV exports, user notes.
                  Immutable. Never edited, never parsed in place. sha256 in BUILD_LOG.
TIER 1 PROCESSED  miniend/journal/<date>/<HHMMSS>_<kind>.md   live fragments (scribe)
  LIVE            miniend/backlog/<generation>/…      old sessions COPIED in, awaiting
                                                        unification (status manifest)
TIER 2 RENDERED   miniend/reports/<date>_NQ.md        generated from fragments, one-way
TIER 3 EVIDENCE   miniend/evidence/fills/{raw,normalized}/, findings/, reconciliation/
                  normalized JSON ready for DB; raw fills = verbatim historical copies
TIER 4 DB         data/duckdb/perf.db zones (§4)      core record; derived from above
```
Rules: promotion only moves DOWN the tiers (raw→processed→evidence→db);
backlog is the only tier-1 workbench for old sessions — a backlog copy becomes
unified by producing journal fragments + a Tier-2 render + Tier-3 evidence,
then its manifest row flips to `unified` pointing at those outputs. Archive
(S1 `archive/old-model/`) stays terminal/frozen — backlog ≠ archive.
**CONSOLIDATED 2026-12-10 (supersedes the tier folder list above — measured: all
evidence/journal/archive dirs were empty shells): `miniend/` has exactly FIVE
folders — `raw/` (incoming drops + backlog + verbatim fills + archive/old-model,
immutable), `processed/` (journal fragments + findings + reconciliation +
normalized fills + observations — the working/session tier), `reports/`
(rendered unified day files only), `rules/` (`reports/` = rules FOR reports:
format/render; `analysis/` = rules FOR analysing reports: rulebook pointers/
counters), `trading_sessions/` (T1/T2/T3 origins + GENERATED session_template.md +
prep/).** Old nodes evidence/fills, evidence/findings, evidence/reconciliation,
journal, template, archive, observations, guidance are superseded by this
mapping (S1 Erratum 2 + root_manifest updated; tree test PASS 50/50).
`data/raw/sessions-*` remains the bulk/sample staging precedent at v2 root;
live session drops land in `miniend/raw/incoming/<date>/`.

## 3. Canonical homes (the only places S7 code may live)
| Unit | Home (under `TradingTools v2\`) | Source (v1, copy-only) |
|---|---|---|
| One parser + template builder + migrate/review/commit | `etl/trades_report/` | `TradingTools/etl/trades_report/` |
| Bar query library + session startup | `scripts/live/query-ai/` | `miniend/TradingWorkflow/Trading sessons/query-ai-scripts/` |
| **Scribe runner (NEW home)** | `scripts/live/scribe/` (D-SCRIBE-HOME 2026-12-11: S1 A2 live-code home; supersedes `miniend/scripts/scribe/` — S1 Erratum 2 keeps miniend a 5-folder data store) | `miniend/scripts/scribe_v1/` |
| Template origins T1/T2/T3 | this folder (TEMPLATES.md pointers) → generated artifact at `miniend/trading_sessions/session_template.md` | see TEMPLATES.md |
| Fragments / day files / evidence | `miniend/{processed/journal,reports,processed,raw}/` (5-folder consolidation §2) | corpus copies per §2 |

## 4. DB zones (perf.db design — raw and processed never mix)
- **RAW zone:** `fills_raw` — all 24 CSV cols verbatim + `source_file,row_num,sha256`,
  append-only, never updated. (S4 already names this table; S7 zones it.)
- **CORE zone:** `sessions, trades, predictions, observations, lessons,
  rule_violations, trade_patterns, daily_sessions, unclassified_blocks` —
  every row `record_class`+`source_layer` (P2.4). Predictions/observations/
  lessons/unclassified are S7-new (provisional columns in PROPOSAL §4 until
  TEMPLATES.md sign-off freezes them).
- **DERIVED zone:** `metrics`, trade measurements — fully recomputable from
  CORE+RAW; safe to drop and rebuild. Never hand-edit.
Broker CSV is the record → RAW zone is its mirror; CORE is derived; md is authored.

## 5. Gates (S7 owns these; build order = APPROACH Steps 0–4)
| Gate | Work | Acceptance |
|---|---|---|
| S7-G0 | Register+copy+Step-0 strip (all homes §3) | BUILD_LOG register complete; compile/help/probe checks pass |
| S7-G1 | Golden prototype slice (11-26, Tier0→4, test DB) | 40 unique trades; P&L==+$3,518.56; rerun no-op; render grep-unique |
| S7-G2 | Query-lib dissection + template builder extraction | Golden slice still passes (regression) |
| S7-G3 | Scribe split + auto-grid script-rows + bridge retire | 4 modes identical behaviour; --dry-run; repeat no-op |
| S7-G4 | ONE template: TEMPLATES.md union + owner sign-off → generated `session_template.md` | Sign-off recorded; unblocks P2.3/P3.1 (issue #13) |
| S7-G5 | Backlog unification loop defined + first old session unified | One backlog row todo→unified with outputs linked |
| S7-G6 | Bulk: per-session `--replace`, census reconciled (481/484/504 per OPEN_ISSUES #4/#14) | DB census == CSV census; discrepancies named |
Promotion to frozen: G1+G2 pass → copy S7/TEMPLATES/BUILD_LOG into
`Trading PRODUCTION/`, MANIFEST amendment + hashes. Rules-last and P4.2 delete
gate unchanged (APPROACH Step 4).

## 6. JSON decision (2026-12-10): SKIP the JSON conversion; keep trigger + review stamp
Supersedes EXPANSION_PLAN Q4's "one reviewed JSON before commit" (that predates
typed fragment headers). **No JSON file is produced or consumed anywhere in the
new chain.** CSV→dicts and fragments→dicts happen in memory; the governed path is:
`upload_reports --date <d> [--dry-run]` (the trigger: parses incoming CSV +
fragments, reconciles fingerprint/P&L/grades, writes CORE+RAW zones with
`--replace`) gated by a **review stamp** — `processed/reconciliation/<date>_review.tsv`
listing sha256 of every fragment the owner/Hermes approved. Any fragment edit
changes its hash → stamp mismatch → trigger refuses to commit. Review happens
on the fragments/rendered MD (human-readable), not on a JSON shadow copy.
Legacy `reviewed_trades.json` remains a read-only historical input for bulk
imports only. `migrate_index_md` survives as an in-memory parser function
(legacy Index mode for historical manual fields); `review_trades` becomes the
stamp verifier. This kills both historical JSON schemas and MD→JSON scrape drift.

## 7. Architecture decision (2026-12-10): strip god-scripts to mechanics + ONE orchestrator
`csv_to_index_md.py` (936L) and `migrate_index_md.py` (445L) are NOT templates
for future scripts — measured duplication proves the pattern already drifts:
migrate re-implements `enrich_exit_quality`, `parse_pattern_tags`,
`parse_trade_refs`, `parse_index_md` from csv_to_index. Building every new
script in their shape (own parsing + own paths + own sink + own commit
shortcut) would multiply exactly that drift (the BST/config duplication is
the same disease). Instead:
- **Leaf scripts = pure mechanics, importable functions, dicts in/out, no sink
  ownership:** csv_to_index keeps `clean_money/parse_csv/make_fingerprint/
  enrich_exit_quality/format_trade_row` (+date/suffix helpers); migrate_index
  becomes the fragment/Index parser function (dedupe against csv_to_index —
  shared helpers live in ONE place); commit_trades already models this
  (`commit_trades(trades, conn, replace)` :87) — keep that shape everywhere.
- **Orchestrator = `upload_reports.py` (etl/trades_report, NEW):** owns stage
  order, `_paths.py` resolution, logging, fail-fast/HELD handling, dry-run,
  and the §6 stamp gate. Stages: parse CSV → measure/enrich → build fragments
  → (scribe, creative slots only, live path) → stamp-check → commit --replace
  → render+verify. Scribe's Python-side pre-dispatch (auto-grid/inbox prep)
  calls the same build stages; the orchestrator never does live deduction.
- **Rule for every future file-editing script:** register as a stage/function
  in the orchestrator; a script that opens its own sink, resolves its own
  paths, or writes the DB outside commit_trades is rejected at review.

## 8. Session bookends (established 2026-12-10 — the two ends of the pipeline)
**START (orchestrator `start_session` stage → presession fragment):** create
`raw/incoming/<date>/` + `processed/journal/<date>/`; fill Starting Session
Template (TEMPLATES.md: overnight/startup/VWAP/yesterday/range/sentiment/
phase schedule; key-levels definition OPEN). Scripts: `session_startup`
(contents replaced, query-lib based — **adopted foundation ancestor, mapped
function-by-function in TEMPLATES.md "Foundation map"**; its data dict +
markdown sections are the skeleton `start_session` reproduces). Hermes/user adds only intent slot.
**DURING:** scribe `--raw/--inbox/--auto-grid` (PROPOSAL §4) — unchanged.
**END PREP (orchestrator stages, in order):** 1 final auto-grid sweep (new
trades filed or HELD listed) → 2 measurement pack on all trades →
3 prediction scoring slots (Outcome incl. PARTIAL/PENDING — Bonsai/Hermes
creative, facts script-supplied) → 4 lessons draft (creative; rule counters
deferred to rules-last) → 5 render day file → 6 verify ladder (trade-number
grep unique, summary P&L == CSV cum.net, no empty Window/Lock/Source) →
7 unclassified/HELD list written to `processed/reconciliation/` →
8 **review stamp created by owner/Hermes** (sha256 of approved fragments) →
9 `upload_reports --date` trigger (§6: stamp-check → RAW+CORE commit
`--replace` → post-commit census print) → 10 handoff fragment
(`kind=handoff`: BUG/OBS + tomorrow pointer; NO records carried to next folder).
**BACKLOG loop (per old session):** copy to `raw/backlog/` (manifest row
`active`) → parse to fragments in the unified template → render → verify →
stamp → upload → manifest row `unified` with output links.
**Still-open definitions (not forgotten, tracked):** key-levels recipe, true
Delta data, MFI/OBV 15s averaging, WAH thresholds freeze, rules taxonomy —
each blocks only its own measurement (PROPOSAL §2), none blocks G0–G2.

### Closing foundation map (adopted 2026-12-10 — same philosophy as start)
Closing ancestors mapped per piece, exactly like session_startup at START:
| Ancestor piece | End-prep stage it feeds | Verdict |
|---|---|---|
| session_startup Post-Session blanks (:207-215: P&L, win rate, direction L/S, MAE/MFE L/S, biggest mistake, keep, fix) | Stage 5 render summary skeleton + stage 4 lessons slots | KEEP fields (they are the summary's seed); blanks replaced by computed values + creative slots |
| 11-26 Session Summary (trades/P&L/win-rate/predictions scored) + Lessons kinds | Stage 5 render, stage 3-4 slots | KEEP shape; EXTEND with capture rate + drill-next (FORMAT_FILTER) |
| `session_aggregator.calculate_session_metrics(trades, violations, patterns)` | Stage 2/9 metrics (pure function — ideal leaf) | KEEP mechanics; runs in-memory pre-commit AND post-commit derived zone |
| `csv_to_index_md` summary/merge mechanics (fingerprint rows) | Stage 1 final sweep | KEEP mechanics per register #1; sink duties already stripped to orchestrator |
| scribe `--inbox --lock POST-SESSION` | Stages 3-4 creative filing (scoring/lessons text) | KEEP mode as-is (bulk profile); numbers script-supplied via inbox |
| `review_trades` + `commit_trades --replace` | Stages 8-9 stamp + upload | KEEP mechanics; stamp verifier + zone writes per §§6-7 |
**Unknown editing scripts protocol:** the end-prep stage list is a living
registry, not a frozen design. Each future editing script joins ONLY by:
(1) foundation map entry (ancestors/keepers), (2) stage slot with dict
input/output contract, (3) acceptance test, (4) BUILD_LOG impact note.
Stage numbers may change as scripts arrive; stage *order guarantees* may not:
sweep → measure → score/lessons → render → verify → stamp → upload → handoff.

## 9. Planning completeness audit (2026-12-10 — besides rules + DB columns, what remains)
COVERED: approach/sequence (APPROACH), homes+tiers+DB zones (this plan §§2-4),
script register+strip lists+delegation (§§1-3 register), templates+origins+
union sources (TEMPLATES.md), start/end bookends (§8 + foundation maps),
JSON-skip+stamp gate (§6), orchestrator shape (§7), Bonsai roles (§7 APPROACH),
S-final errata protocol + S1/S4/S5 amendments applied, folder consolidation
(5-folder miniend, tree test PASS), reference index for token-cheap sessions.
STILL TO PLAN/DECIDE (none blocks G0 copies/strip):
1. **Field-by-field union table** (TEMPLATES.md sign-off artifact — generation
   contributions listed, per-field rows not yet drafted) → freezes DB columns.
2. **Fragment machine-header schema** (exact fields: kind/date/lock/window/
   source/trade_ids/sha) — proposed, not frozen.
3. **Orchestrator stage signatures** (upload_reports/start_session dict in/out
   per stage) — order fixed, signatures at G1/G2 build time.
4. **Golden-slice test harness design** (fixture locations, throwaway perf.db
   copy path, diff commands) — acceptance defined, harness unbuilt.
5. **Investigations R1–R6** (register §6): migrate bug verification, diverged-
   duplicate canonical picks, _raccoon_query CLI contract, regime/ADX
   consumers, sentiment schema, event_data extractor shape. R7–R10 verdicts.
6. **MID/US window variants** of the start template (EU is the measured base;
   windows/schedules differ — backlog generations include MID/US).
7. **Sentiment refresh ownership** (upstream daily job that fills
   news_sentiment.duckdb; S7 only reads — stale/missing-date behaviour TBD).
8. **Loop registration + promotion**: S7-G0..G6 in loop_state, skills pointer
   cutover (S6-owned), coverage audit (#16) + delete gate (P4.2) — whole-
   restructure items, unchanged by S7, listed so they are not mistaken for done.
Tracked separately: rules content/taxonomy (last), R11 definitions (key levels,
Delta, MFI/OBV-15s, WAH thresholds) — each blocks only its own field.
**Closed 2026-12-10:** items 1–8 above are production-time steps inside
`SKELETON_PIPELINE_PLAN.md` (Steps 2–12), not planning blockers. Planning for
this section is complete except rules content + the Step‑9 DB-column freeze.
