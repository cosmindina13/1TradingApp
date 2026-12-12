# PIPELINE ORGANISER (SIMPLE) — whole S7 pipeline, how to run every step (2026-12-11)
## One map only. It duplicates nothing: each step points at its owning plan.
## Architecture authority: Trading PRODUCTION/S1_FINAL.md (spine: broker fill = record,
## DB derived, md authored · TARGET_ROOT = TradingTools v2/ · canonical DB external
## TradingTools/data/ pinned, NO v2/data/ node · frozen tree test PASS 50/50 measured today).
## Plan home until promotion: THIS folder (S7 working section, S1 erratum 2026-12-10).
## Code home from day one: ONLY the v2 homes in S7 §3. Nothing builds in v1/app-wide.

## How I organise myself (every session, same rhythm — S7 §1)
START (read, ~15 min): `.venv/Scripts/python.exe "TradingTools v2/_loop/loop_state.py" --list`
  → REFERENCE_INDEX Tier A → S7_SCRIBE_AND_SESSION_PIPELINE.md → BUILD_LOG last entry
  → SKELETON_PIPELINE_PLAN.md step in hand. One step / one unit at a time. A step whose
  acceptance has not passed is not skipped, however small the next step looks.
WORK (per unit, in order): LOCATE v2 home → COPY never cut (v1 frozen, sha256 to BUILD_LOG)
  → STRIP only the register strip-list for that script → TEST exact acceptance command
  → ERRATUM if a legacy doc endorses what testing disproves → LOG BUILD_LOG entry.
END: BUILD_LOG entry written before anything else. No entry = not done.
WHO (full matrix: SCRIPT_REGISTER §4): scripts = all mechanics/tests · opencode free
  workers ($0, --model explicit, background+notify, read only final REVIEW) = multi-file
  refactors · Bonsai local = ≤3-file mechanical strips + live scribe runtime only ·
  Hermes (paid) = judgement/errata/final-accept only · OWNER = Step 0 approval, Step 9
  format freeze, rules content, live review stamps, delete gate. Never delegate_task.
HARD RULES carried in: python = E:/1TradingApp/.venv/Scripts/python.exe always · UTC
  literal, NO timezone conversion (BST shift rejected) · NO JSON leg (stamp gate, S7 §6)
  · copy-never-cut, v1 frozen rollback · rules LAST · HOLD gates P2.3/P3.1/P3.2/P3.4/P4.2
  untouched (golden slice uses a TEST perf.db copy, never live).

## The pipeline (disk tiers mirror DB zones — S7 §§2,4)
RAW `v2/miniend/raw/incoming/<date>/` Grid CSVs (immutable)
 → parse mechanics (etl/trades_report, dicts in memory)
 → query lib `scripts/live/query-ai/` (overnight/VWAP/levels, locked reads)
 → START presession fragment (start_session stage)
 → DURING scribe fragments `v2/miniend/processed/journal/<date>/` (creative slots only)
 → END-PREP stages 1–10: sweep→measure→score/lessons→render→verify→HELD→stamp→upload→handoff (S7 §8)
 → `upload_reports.py` orchestrator (etl/trades_report): parse→enrich→fragments→stamp-check
   →commit --replace (commit_trades)→render+verify · CORE+RAW zones, DERIVED recomputable.

## Steps 0–12 — do in order (detail owner: SKELETON_PIPELINE_PLAN.md)
| Step | Work (short) | Who | Acceptance (exact, from SKELETON) |
|---|---|---|---|
| 0 | Register approval + prereqs (Bonsai fingerprint b12178-03ec60072, opencode avail) | OWNER ticks | Approval recorded in BUILD_LOG. No code before this. |
| 1 | G0 copies+#3 review_trades,#8 scribe → v2 homes; Step-0 strips (BST config delete, `_paths.py` root, scribe state) | Bonsai T2 → Hermes verifies | py_compile clean, --help 0, scribe --probe ok, test_tree_frozen PASS |
| 2 | Investigations R1 migrate#2 bugs, R2 canonical picks, R5 sentiment schema, R6 event_data shape | Hermes/opencode per register §6 | BUILD_LOG evidence entries; picks recorded |
| 3 | Query-lib dissection (S5-G3/G3a first if not landed; wrapper byte-compatible) | opencode | CLI diff vs v1 on 11-26 example identical; G3a grep 0 |
| 4 | Parser mechanics extraction (functions only, sinks→orchestrator) | opencode | 11-26 CSVs → 40 fingerprint trades, P&L +$3,518.56 == CSV cum.net |
| 5 | start_session: presession + phase schedule + sentiment lookup (missing date → HELD, never invented) | Bonsai T3 | 11-26 Pre-Session+Schedule diff-clean vs prototype |
| 6 | GOLDEN SLICE through upload_reports (TEST perf.db): parse→measure→fragments→stamp→commit→render→verify — freezes contracts | opencode → Hermes judge | 40 trades, P&L +$3,518.56, rerun no-op, tree PASS |
| 7 | Scribe expansion: split per mode, auto-grid stages script rows, retire bridge | opencode | 4 modes identical, --dry-run clean, repeat no-op, probe unchanged |
| 8 | End-prep completion (scoring slots, lessons draft, verify ladder as code, HELD+handoff writers) | opencode/Bonsai | Full 11-26 day renders; Window/Lock/Source never empty |
| 9 | FORMAT FREEZE: field union table (TEMPLATES.md) → fragment header + CORE columns | OWNER sign-off | Signed union table. Columns provisional until here. |
| 10 | Backlog loop proof: 1 Feedback-era + 1 Index-era session → unified | Hermes+workers | manifest rows todo→unified with outputs linked |
| 11 | Bulk per-session --replace, census reconcile (484 canon; settle #4 481 figure-hop by print), fresh news_sentiment copy | scripts | DB census == CSV census per session; gaps named |
| 12 | Rules LAST (~4 files) + promotion: S7 3 files + this plan → Trading PRODUCTION/, MANIFEST hashes, loop_state, skills cutover (S6) | OWNER+Hermes | Promotion recorded; coverage audit #16 + delete gate P4.2 unchanged |

Deferred by design (block only themselves): rules content (Step 12), key-levels/Delta/
MFI-15s/WAH thresholds (freeze at their measurement step), R7/R8 verdicts (Step 2 spare).

## Feature-building rule — contract-first stages + golden tracer (DECIDED 2026-12-11)
Yes, simplest pipeline first — but built as a THIN VERTICAL TRACER with stable stage
contracts, not as a big-bang collection of features, and not feature->DB every time.
- The orchestrator (`upload_reports.py`, S7 §7) owns order, paths, logging, stamp gate,
  commit, render. Editing scripts are LEAF STAGES: pure importable functions, rows/dicts
  in -> rows/dicts out, no own sink/path/DB ownership. A script that opens its own sink
  is rejected at review.
- Step 6 golden slice = the tracer: stages not yet built are stubs/pass-throughs, commit
  goes to a TEST perf.db copy, and each stage emits an inspectable snapshot. Its build
  must include a `--through <stage> --dry-run` mode + per-stage snapshot diff (counts
  in/out, HELD/dropped rows, field diffs, invariants) so a feature can be SEEN working
  at its own boundary without traversing the whole chain.
- Per-feature promotion ladder (one slot at a time): fixture at that stage's boundary
  -> unit + contract tests (tiny synthetic edge cases + 11-26 golden rows) -> register
  the stage (input/output schema versions, acceptance command, BUILD_LOG impact;
  S7 §8 unknown-scripts protocol) -> `--through` dry-run snapshot reviewed -> full
  golden slice passes -> stage enabled. DB is touched only by the final commit stage.
- Control = observability + reversibility, not correctness magic: versioned contracts
  (additive fields OK; breaking change = erratum + golden re-baseline), fixed stage
  ORDER guarantees (S7 §8), any stage can be disabled back to its stub, census
  invariants (unique fingerprints, P&L == CSV cum.net, rerun no-op) at every gate.
- Rejected alternatives: build-all-features-then-integrate (contract drift, big-bang
  integration) and feature->DB-every-time (slow; conflates stage bugs with downstream
  DB/render bugs). Build at the boundary, prove locally, promote slot-by-slot to DB.

## Step 0 checklist — OWNER ticks in BUILD_LOG, nothing ticked for you
[ ] SCRIPT_REGISTER §§1–3 verdicts (12 KEEP rows, REFERENCE-ONLY ×5, EXCLUDED group)
[ ] v2-extras verdicts R8: trade_format_filter.py, export_normalized_fills.py
[x] D-SCRIBE-HOME DECIDED 2026-12-11 (BUILD_LOG 21): (b) `v2/scripts/live/scribe/`
    (S1 A2 live-code home). S7 §3 + register row #8 errata patched same turn.
[ ] Bonsai server plan confirmed (probe fingerprint b12178-03ec60072)
[ ] opencode worker availability confirmed (--model explicit at dispatch)

## Measured today (2026-12-11, commands run this session — re-run, never quote from memory)
- loop_state --list: 11/16 DONE, HOLD P2.3/P3.1 (#13), P3.2 (#10), P3.4, P4.2 (#15+#16).
- test_tree_frozen.py: RESULT PASS (50 nodes, missing 0, .role 0).
- Step 1 targets: v2 review_trades.py MISSING · v2 miniend/scripts/scribe/ MISSING.
- v2 config.yaml:11-12 BST lines still present (Step-1 strip pending); v2/_paths.py exists.
- Sources ready to copy: scribe_pro.py sha-prefix bd04f7ae6753 (16,783 B),
  review_trades.py sha-prefix f34dd4d1b0c3 (12,698 B) — full sha stamped at copy time.

*Hoard the map, not every leaflet — this file + SKELETON + BUILD_LOG last entry = session start. 🦝*
