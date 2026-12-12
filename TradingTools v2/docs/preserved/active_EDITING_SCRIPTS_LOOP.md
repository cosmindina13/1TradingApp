# EDITING SCRIPTS LOOP — the multi-session operating loop (2026-12-11)
## READ THIS at every session start (with PIPELINE_ORGANISER_SIMPLE.md + BUILD_LOG last
## entry). Owner should never have to re-explain this loop. Authority order on conflict:
## S1_FINAL (architecture) > S7 plan > PIPELINE_ORGANISER_SIMPLE > THIS LOOP > chat.
## Update the STATE section below at every BUILD_LOG entry; dated errata only, never rewrite history.

## Intentions (why we build this way)
- Everything NEW is built in `TradingTools v2/` from the beginning. v1 is frozen
  reference/rollback (copy never cut). Nothing builds app-wide or in v1 anymore.
- Grow many small EDITING SCRIPTS that turn raw CSV/report data into better formats,
  one proven stage at a time — not a big-bang rewrite and not feature->DB chaos.
- The tracer (upload_reports + stages/) is the permanent integration spine: a stage is
  only "done" when it is proven at its own boundary AND through the golden tracer.
- Report SHAPE (separate Trading_Index vs unified day file) is deliberately undecided
  until the legacy path test (below) proves the CSV->index->DB route; session suffix
  is normalized in tests meanwhile. Step 9 remains the owner format freeze.
- Slow and consistent beats fast and scattered: one stage per session burst.

## STATE (update me; details in BUILD_LOG)
- DONE: Step 0 approval + D-SCRIBE-HOME=(b) scripts/live/scribe/ (21); Step 1 G0
  copies/strips + Bonsai server started/probed (22); prototype tracer (24);
  REAL tracer in v2 GOLDEN PASS 40 trades / $3,518.60 (25) — note .56 in old
  plan/report literals is STALE by +0.04, golden_2026-11-26.json is authoritative.
- DONE: legacy Trading_Index pipeline test PASS 7/7 (BUILD_LOG 26) — v2 leaves
  csv_to_index_md + migrate_index_md proven CSV -> temp index -> both parsers ->
  test DB -> census -> idempotent recommit. Key contract: exactly 21 columns,
  one canonical session_id end-to-end (never re-derive suffix), child-row cleanup
  owned by commit stage.
- DECIDED 2026-12-11 (owner stamp): SEPARATE at ingestion, UNIFIED at render.
  Trading_Index/CSV dicts = canonical CORE source for DB; scribe fragments stay
  separate kinds -> their DB zones at Step 9; the _NQ_EU day file is a GENERATED
  render joining them by canonical session_id + trade_ids, never a DB source
  for CORE trades. Assembler = dict-join/render stage, not an MD re-parser.
- DONE (BUILD_LOG 27): `render` leaf live — enriched trades -> reduced
  ## Trades section at miniend/trading_sessions/<date>/trades_render.md
  (owner-corrected home, superseding the journal sink in the first (27)
  draft; GOLDEN-gated at commit+render). Full day-file join
  (predictions/lessons) deferred to Steps 7/8.
- DONE (BUILD_LOG 28): `wrap_predictions` leaf — first event (06:55,
  Prediction #1 pending + #2 CONFIRMED [trades 1,2]) recreated by script from
  the small-sample CSV slice; predictions_render.md lands beside
  trades_render.md in trading_sessions/<date>/. Next event on owner pick.
- DONE (BUILD_LOG 29): `segment_predictions` leaf — auto-links absent
  trade_ids by lock windows (minute tolerance, boundary/stale/tail flags);
  all 6 predictions render with zero hand guidance for #3-#6. Explicit wins.
- DONE (BUILD_LOG 30): segment v2 — 15-min expiry from lock (by entry),
  max_trades default 3, overflow unlinked-but-mentioned with session total.
  (Built opencode-quota-death -> Bonsai T2 -> owner stop; Hermes verified.)
- DONE (BUILD_LOG 33): `load_predictions` leaf (Step 7 fragment loader) —
  MD fragments -> prediction dicts in memory, --fragments CLI; fragments-run
  render byte-identical to JSON-path run (sha c114fbd2...). S7 no-JSON chain
  now holds end-to-end (JSON stays test scaffold only).
- DONE (BUILD_LOG 34): Template v2 + observations — bold Time/Window render,
  window fallback 07:00-14:30, Source removed, 🕕 observations parsed/attached/
  interleaved with Facts (9 obs on 11-26 fixture). OBV/MFI pending owner call.
- DONE (BUILD_LOG 36, amended 37): Window line section-first (owner order) — script section
  from lock clock leads (`7-9am (London Open)`), source label in parens; outside
  07:00-14:30 clamps to nearest section (pre-7am -> `7-9am (Pre-London)`), so every
  Window line leads with a section.
- DONE (BUILD_LOG 38): Unified template — Prediction line = claim-bearing (loader
  promotes/HELDs by Status gate), obs statuses 🕕/⏸️/🌙/⚪ unscored, wrap obs renders
  Status/Outcome. EDITING_RULES/INDEX.md matrix + one doc per script (adds/edits/config).
- DONE (BUILD_LOG 39): Step 9 DB zones on TEST copies — session_blocks (unified,
  payload-flexible) + lessons/unclassified DDL, commit stage = storage trigger;
  fresh-DB schema traps fixed. Plan: STEP9_SESSION_STORAGE_PLAN.md.
- DONE (BUILD_LOG 40): D1 confirmed MID->EU (EU 07:00-14:30, US >14:30); assemble
  stage built (archive/<date>_<REGION>_<section>.md, arithmetic script-checked);
  loose 🕕 headings parse 17/17 (🌙 POST-SESSION / ⚪ FILLS ONLY defaults);
  sessions.presession_text/lessons_text temp bundle columns. Live promotion: §6 stamp only.
- DONE (BUILD_LOG 42): one-command `upload_session.py` (pipeline -> GOLDEN gate -> DB upload;
  live behind --target live --stamp, count-verified) + flattened `archive/<date>_NQ_day.md`
  (section docs now in sections/). Live promotion proven on scratch copy; real live untouched.
- DONE (BUILD_LOG 43): LIVE stamp run PASS (2026-11-26 in real perf.db: 40 trades, 23 blocks,
  idempotent on rerun; pre-stamp backup in scratch live_backups/). Permanent docs home created:
  TradingTools v2/miniend/docs/ (INDEX + operations/ + rules/editing/ copied + archive/).
- DONE (BUILD_LOG 44): new miniend documentation written in v2/miniend/docs — expanded INDEX
  (by area/task), areas/ one doc per miniend area with identical template, operations/pipeline.md,
  rules/README guide. Same structure everywhere by design.
- DONE (BUILD_LOG 45): option (c) live — append-stubs route to unclassified_blocks (6 on 11-26),
  session_blocks now 17; clean documented end-to-end run TEST+LIVE verified by census.
- DONE (BUILD_LOG 46): scribe_v1 import audit — already in v2 (scripts/live/scribe adapted
  official home; pipeline copy byte-identical; 2 stale copies flagged). Usable via
  --fragments chain; scribe ops page added to v2 miniend/docs.
- AUDIT (BUILD_LOG 47): Plans set built except (1) presession cluster A + plumbing leftovers
  (owner Qs, scribe live test, end-prep verifier/stamp/handoff, metrics population, backlog
  proof, stale-doc errata, git HELD). Features deferred by design, listed in 47.
- DONE (BUILD_LOG 48): plumbing #3/#4/#5 built+live-proven — metrics/daily rows in perf.db,
  stamp.json verifier (tamper refused exit 2), handoff stage -> processed/journal/<date>/.
  Remaining: sweep/verify-ladder stages, scribe live test, backlog proof, git HELD.
- DONE (BUILD_LOG 49): sweep (stage 4) + verify (stage 11) built, ALL_STAGE fix (verify/
  handoff now run under --through all), docs renumbered 0-12 + sweep/verify editing docs.
  Remaining: scribe live test, backlog proof, stale-doc errata, git HELD, cluster A.
- ALSO (BUILD_LOG 27): miniend/templates/ renamed miniend/trading_sessions/
  (owner order; S-plan docs are owner domain). Git commit HELD pending stamp.
- RULEBOOK started 2026-12-11: REPORT_RULEBOOK.md (this folder) - report-FORMAT
  law for models/scripts, errata process inside; RPT-4 provisional until (28).
  Trading doctrine rules still LAST (separate book, Phase 6).
- HANDOFF (BUILD_LOG 31/32, reset-safe): report leaves DONE (27-30); dispatcher
  unified 68k default patched+verified; KV cache test DONE: append-only turns
  hit cache (1.9s @56k), early divergence = full re-read, --cache-reuse 256
  measured NO benefit (do not add) - keep server up + stable prefix is the fix;
  git HELD; pending owner stamps: format v1.1, git commit, next leaf pick.
- NEXT SESSION START HERE (refreshed 2026-12-12, BUILD_LOG 49-50; supersedes the
  2026-12-11 BUILD_LOG 33-35 handoff): read
  loop_state --list -> THIS STATE -> BUILD_LOG last entry -> RULEBOOK RPT-4.
  Core tracer loop COMPLETE+verified incl. sweep/verify/handoff stages
  (fragments->dicts->sweep->segment->wrap->commit(+metrics)->assemble->render->
  verify->handoff), Template v2, observations, Step 9 zones LIVE (43-49).
  NEXT BUILD in queue order:
  (1) presession cluster A leaves (needs owner Q-A1/A2/A3/A5 definitions,
  A4 key-levels needs Q-A4 first);
  (2) scribe live probe/filing test in v2 (server up);
  (3) backlog-loop proof on a second (Feedback/Index-era) session (S7-G5);
  (4) rules re-org housekeeping (move RULEBOOK canonical into v2 docs, prune
  frozen v1 EDITING_RULES copies, reports/ prototype archival) + git stamp.
  DEFERRED owner calls: OBV/MFI
  format (inline vs separate file), Outcome auto-score semantics, deeper
  observation design, tools-considered Source replacement, git commit
  (scoped paths BUILD_LOG 31). Folder: 8 live docs at root, superseded
  plans in Archive/ (REFERENCE_INDEX updated).

## THE LOOP — per editing script, every time, in order
| # | Step | Output / evidence | Who |
|---|---|---|---|
| 1 | PICK one slot from UPDATE_5_5_PLAN clusters (or register row). State its contract BEFORE code: NAME, input row schema+version, output additive fields, ctx needs, invariants, HELD/failure semantics. Breaking change = owner erratum first. | Contract in stage docstring + register entry | Hermes drafts, OWNER approves breaking |
| 2 | FIXTURE at that stage boundary: tiny synthetic edge cases + golden rows sliced from tracer snapshots. Expected values derived from raw inputs, never copied from the code under test. | Fixture data under v2 (tests/ or etl tests/) | Worker builds, Hermes checks derivation |
| 3 | BUILD the leaf in v2: `etl/trades_report/stages/<name>.py`, pure `run(trades, ctx) -> trades`, dicts in/out, provenance ONLY in ctx (notes/held), no own paths/sinks/DB writes. Reuse leaves read-only; extraction of god-script functions = copy mechanics, never copy sink shape. | New stage file(s) only in v2 | opencode (multi-file) / Bonsai ≤3 files (server up) |
| 4 | PROVE LOCALLY: unit + contract tests (exit-code checker), then `upload_reports --through <stage>` snapshot reviewed: counts in/out, HELD, field diffs, stage SHA. See it working at ITS boundary — no full-pipe traversal needed. | Test output + snapshot sha printed | Scripts verify; worker reports raw output |
| 5 | INTEGRATE: register in `stages/__init__.py` STAGE_ORDER/REGISTRY (order guarantees fixed, S7 §8). Run full tracer `--through all`: GOLDEN PASS required; re-baseline golden ONLY for intentional evidence-backed change, recorded. | GOLDEN PASS/FAIL line + census | Hermes judges |
| 6 | LEGACY CHECK where formats touch Trading_Index: run tests/test_legacy_index_pipeline.py; divergences listed, never silently absorbed. | Checker RESULT + WARN list | Scripts |
| 7 | INDEPENDENT VERIFY (coordinator, never the builder's word): rerun acceptance commands myself, ro census on test DB, test_tree_frozen PASS, grep for writable live-DB connects, git status scoped to the change. | My rerun output | Hermes |
| 8 | LOG + PROMOTE: BUILD_LOG entry (home, source+sha, strip/contract, exact test evidence, errata, next) BEFORE anything else; update STATE above + register/organiser if changed. Live DB commit only after owner stamp; any stage can be disabled back to stub. | BUILD_LOG (n) | Hermes writes, OWNER stamps |

## Session rhythm (multi-session survival)
START: loop_state --list (.venv python) -> REFERENCE_INDEX Tier A -> PIPELINE_ORGANISER
-> THIS LOOP (state section) -> BUILD_LOG last entry -> the ONE step/cluster in hand.
END: BUILD_LOG entry written before anything else. No entry = not done.
One stage/feature per burst; unfinished stage = stub/pass-through in registry, never a
half-wired stage in the default order.

## Roles & rails (pointer: skill worker-route is the authority)
- Scripts: all mechanics, tests, census — the verification ladder itself.
- opencode free workers ($0, --model explicit, background+notify, read only final
  REVIEW): default for multi-file project work. Hermes verifies via diff + reruns.
- Bonsai local ($0 GPU): ≤3-file mechanical adapters/strips, live scribe runtime.
  Server must be STARTED first (`dispatch_bonsai.py --start-only --server-profile
  thinking`) and probe-verified (fingerprint b12178-03ec60072) before any send.
- Orca-hy4 (Hermes sub-agent / CLI hermes -z): fallback for bounded drafting if
  opencode quota dies — not the default build rail.
- Hermes (paid): contracts, errata, final-accept judgement only — never mechanical bulk.
- OWNER: breaking contracts, report-shape/Step-9 freeze, review stamps, rules, delete gate.

## Hard rules carried in every session
.venv python always · UTC literal, NO timezone conversion · NO JSON leg (stamp gate) ·
v1 frozen, copy-never-cut · TEST db copies only until owner stamp (writable connects
grep-able) · golden truth is CSV-derived ($3,518.60) · rules LAST · HOLD gates
P2.3/P3.1/P3.2/P3.4/P4.2 untouched · incremental live updates use fingerprint delta
against snapshots; full rebuild is the reconciliation/recovery path and must hash-equal
the incremental result.

## Definition of done (one editing script)
[ ] Contract + fixture exist before/with code   [ ] Leaf pure, provenance in ctx only
[ ] Local tests pass (exit 0, raw output kept)  [ ] --through snapshot reviewed
[ ] Registered; full tracer GOLDEN PASS        [ ] Legacy check run if format-touching
[ ] Hermes independent rerun clean             [ ] BUILD_LOG entry + STATE updated

## Candidate queue (from UPDATE_5_5_PLAN, owner Qs pending there)
A presession numbers (overnight/startup/VWAP/sentiment; key-levels after Q-A4) ->
G WAH flat-row core (definitions Q-G2 first) -> F measure_lock/Delta aggregation ->
E/D validators in scribe Step 7 -> D MFI/OBV stage -> B schedule extractor ->
A4 key-levels recipe -> C/H counters after Step 9/12. Reorder only by owner decision
recorded here.
