# S7 REFERENCE — what was built + proof (2026-12-12, BUILD_LOG 52)
Companion to `S7_FINAL.md` (16650 bytes, sha256 c4ac5f08affa644a…). This is the evidence record for the
S7 scribe/session pipeline: what exists, where, and the measured proof that it works.
Canonical operating docs live in `TradingTools v2/miniend/docs/` (INDEX is the map).
Foundational history (full BUILD_LOG 1–53, LOOP, organiser, templates, archives): `TradingTools v2/docs/preserved/`.

## What was built (end-to-end pipeline, all in TradingTools v2)
| Piece | Home | Proof |
|---|---|---|
| 12-stage tracer: parse → load_predictions → normalize → sweep → enrich → segment_predictions → wrap_predictions → commit → assemble → render → verify → handoff | `etl/trades_report/stages/` + `upload_reports.py` orchestrator | GOLDEN PASS on 2026-11-26 (40 trades, $3,518.60); 10/10 stage test suites PASS |
| Unified prediction/observation template + status vocab + Window sections + loose token headings | loader/wrap stages | test_load_predictions_stage + test_wrap_predictions_stage PASS (hand-derived expectations) |
| Step 9 DB zones: session_blocks / lessons / unclassified_blocks + bundle columns | `commit_trades.create_block_schema/commit_blocks/commit_unclassified` | Live census 2026-12-12: 17 blocks (11 obs + 6 pred), 6 unclassified append-stubs |
| Metrics persistence | `commit_metrics` (aggregator) | Live metrics row: total_pnl 3518.6, win_rate 62.5%, profit_factor 2.0, expectancy $87.965; daily row long/short split, presession NULL |
| Flattened archive day doc (one file per session in archive/) | assemble stage | `trading_sessions/2026-11-26/archive/2026-11-26_NQ_day.md` sole archive file; section nets sum to day net |
| Stamp verifier + one-command upload | `upload_session.py --stamp-create / --target live --stamp` | Tampered fragment copy refused exit 2; legit stamped run promoted + count-verified live |
| Handoff writer | handoff stage → `processed/journal/<date>/handoff.md` | test_handoff_stage PASS (records-excluded assertion) |
| Scribe producer in v2 | `scripts/live/scribe/` (adapted, ROOT via _paths) | LIVE PROOF 2026-12-12: probe PASS fingerprint=b12178-03ec60072; `--raw` filing landed `journal/2026-11-26/070500_prediction.md` (locked read 26229.75, +3.64t above VWAP); v2 loader consumed it (LOAD predictions=1) |
| Backlog loop (second session) | raw/incoming copy → full tracer | 2026-11-25 TEST run: 115 raw rows → 57 trades (+$5,335.88), 31 other-date HELD, SWEEP/VERIFY PASS, archive+metrics written (BUILD_LOG 53) |
| Editing rules per script + matrix | `miniend/docs/rules/editing/` (17 docs) | Script check: zero broken links, numbering 0-12 sequential |
| Miniend documentation structure | `miniend/docs/` (INDEX, operations/, rules/, areas/, archive/) | test_tree_frozen PASS with .role markers |

## Live proof snapshot (2026-12-12, perf.db read-only census)
- Session `2026-11-26_NQ`: 40 trades / $3,518.60 (25W/15L) — exactly the CSV-derived golden
- session_blocks 17 · unclassified_blocks 6 (append-stubs, 0 remaining in blocks) · metrics 1 · daily_sessions 1
- Pre-stamp backups in scratch `live_backups/` (perf_pre_stamp / perf_pre_optionc / perf_pre_48)

## What S7 does NOT cover (see NEXT_FEATURES_PLAN.md)
Presession cluster A producers, measurement pack G, Delta F, MFI/OBV stage D, schedule B,
counters C/H, lessons producer, US sections. Deferred owner decisions live there too.
