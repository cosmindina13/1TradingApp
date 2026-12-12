# EDITING RULES INDEX — which script is responsible for what
Last updated: 2026-12-12 (BUILD_LOG 38). One doc per script in this folder — read only the doc you need.
Pipeline order is fixed in `TradingTools v2/etl/trades_report/stages/__init__.py` (STAGE_ORDER); the orchestrator owns snapshots, golden check and file sinks.

## Matrix (tracer order)
| # | Script | Adds (new data) | Edits / mutates | Persists | Config doc |
|---|---|---|---|---|---|
| 0 | [upload_reports](upload_reports.md) (orchestrator) | ctx, snapshots+SHA lines, golden verdict, render file writes | nothing in rows (owns ctx channels) | snapshots/, test_perf.db copy dir, trading_sessions renders | [doc](upload_reports.md) |
| 1 | [parse](parse.md) | trade dicts from Grid CSVs (29 keys/row) | nothing (pure leaf output) | nothing | [doc](parse.md) |
| 2 | [load_predictions](load_predictions.md) | ctx.predictions + ctx.observations dicts, unified Status vocabulary | ctx lists only; trades untouched (same object) | nothing | [doc](load_predictions.md) |
| 3 | [normalize](normalize.md) | canonical session_id, sort, contiguous trade_num 1..N | trade dicts in place: session_id, order, trade_num | nothing | [doc](normalize.md) |
| 4 | [sweep](sweep.md) | fingerprint delta sweep (new/missing -> HELD, never merges) | nothing (pure; ctx.held/notes only) | nothing | [doc](sweep.md) |
| 5 | [enrich](enrich.md) | potential_ticks_2min, potential_pnl_2min, max_adverse_2min, exit_timing_quality | those 4 fields in place (snapshot-restored on failure) | nothing (DuckDB read-only) | [doc](enrich.md) |
| 6 | [segment_predictions](segment_predictions.md) | trade_ids on auto predictions/observations, overflow_count | prediction/observation dicts only; trades never | nothing | [doc](segment_predictions.md) |
| 7 | [wrap_predictions](wrap_predictions.md) | predictions_md text: blocks, linked tables, Facts lines, section-first Window | nothing (pure; ctx.rendered/notes/held only) | nothing (orchestrator writes file) | [doc](wrap_predictions.md) |
| 8 | [commit](commit.md) | census lines; TEST db trades + session_blocks rows via leaf | TEST db copy only (live perf.db read-only backup source) | <out>/test_perf.db | [doc](commit.md) |
| 9 | [assemble](assemble.md) | per-section archived docs (grouped trades+blocks, arithmetic) | nothing (pure; ctx.rendered only) | nothing (orchestrator writes archive/) | [doc](assemble.md) |
| 10 | [render](render.md) | trades_md text (11-col table + Total) | nothing (pure) | nothing (orchestrator writes file) | [doc](render.md) |
| 11 | [verify](verify.md) | VERIFY PASS/FAIL gate (5 checks incl. TEST-db census; failure = PipelineError) | nothing (pure + ro census) | nothing | [doc](verify.md) |
| 12 | [handoff](handoff.md) | journal handoff doc from kind=handoff blocks (knowledge only, no records) | nothing (pure; ctx.rendered only) | nothing (orchestrator writes processed/journal/) | [doc](handoff.md) |
| L1 | [csv_to_index_md](csv_to_index_md.md) (leaf) | parse_csv dicts, fingerprint, enrich fields, index-MD writers/readers | enrich fields in place when called | index MD files only via its CLI/main | [doc](csv_to_index_md.md) |
| L2 | [commit_trades](commit_trades.md) (leaf) | trades/rule_violations/trade_patterns/sessions rows | DB rows (replace mode deletes then inserts) | whichever DB the caller opens (stage: TEST copy; CLI main: LIVE perf.db) | [doc](commit_trades.md) |
| X | [legacy](legacy.md) (not in tracer) | Trading_Index MD parse/write, manual review fields, schema creation, session metrics | legacy DB/files | Trading_Index.md, perf.db (legacy paths) | [doc](legacy.md) |
| OPS | [upload_session](upload_session.md) | one command: pipeline + DB upload + flattened archive day doc | LIVE perf.db only with `--target live --stamp` | test/live DB + trading_sessions archive | [doc](upload_session.md) |

## Find by task (change X -> edit Y)
| Want to change… | Script |
|---|---|
| CSV column mapping / which CSV cols survive | csv_to_index_md.parse_csv via [parse](parse.md) |
| Fragment labels, pred-meta keys, Status vocabulary/icons, claim-vs-observation gates | [load_predictions](load_predictions.md) |
| session_id derivation, dedupe, renumbering | [normalize](normalize.md) |
| Exit-quality enrichment fields/source | [enrich](enrich.md) + csv_to_index_md.enrich_exit_quality |
| Linkage windows, caps (3), 15-min expiry, sector attachment | [segment_predictions](segment_predictions.md) |
| Rendered block format, Facts line, Window section/clamp | [wrap_predictions](wrap_predictions.md) (Window), labels/Facts there too |
| Trades table columns/format | [render](render.md) |
| DB tables/columns, violation severity/cost, session row | [commit_trades](commit_trades.md) (+ create_trades_schema, see [legacy](legacy.md)) |
| CLI flags, golden baseline, snapshot/sink locations | [upload_reports](upload_reports.md) |
| Stage order | stages/__init__.py STAGE_ORDER (see [upload_reports](upload_reports.md)) |

## Cross-cutting rules (all scripts)
- Provenance (counts, sources, HELD) lives ONLY in ctx.notes / ctx.held — never inside trade dicts (golden SHAs hash the dicts).
- Pure stages (segment/wrap/render) never mutate trade dicts and return the same list object.
- Scripts never invent verdict meaning: status/outcome prose is owner/Bonsai judgement passed through; scripts verify numbers only.
- Live perf.db is written ONLY by commit_trades.main() / legacy paths; the tracer always commits to a TEST copy.
