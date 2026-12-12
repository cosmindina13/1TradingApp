# S7 SCRIPT REGISTER — every candidate script: verdict, strip list, home, delegate (2026-12-10)
## S7-G0 deliverable (DRAFT for owner approval — no copies/strips until approved)
## Verdicts: KEEP-STRIP · KEEP-PARTIAL · REFERENCE-ONLY · EXCLUDED · REVIEW(v2-only)
## Homes per S7 plan §3. Delegation per §3 below. v1 = copy source, never cut.

## 1. KEEP at least partially — the trades/session pipeline (12 scripts)

| # | Script (v1 path, lines) | v2 home | Keep (mechanics) | Strip / change | Strip done by → tested by |
|---|---|---|---|---|---|
| 1 | `etl/trades_report/csv_to_index_md.py` (936) | `v2/etl/trades_report/` (copy exists) | **Mechanics only (importable functions):** `clean_money`, `parse_timestamp` (UTC as-is), `parse_csv`, `make_fingerprint`, `enrich_exit_quality`, `format_trade_row`, session suffix/date helpers | **Monolith split (S7 §7):** REMOVE index-md sink duties (`parse_index_md`, `parse_full_index_md`, `write_index_md`, `find_latest_csv`, `--commit` main) — sequencing/sinks move to the `upload_reports` orchestrator; hardcoded paths → `_paths.py`. Do NOT copy this script's shape into new scripts | opencode worker (G2 extraction) → golden diff (Hermes) |
| 2 | `etl/trades_report/migrate_index_md.py` (445) | `v2/etl/trades_report/` (copy exists) | Manual-field preservation parse (grades/rules/patterns from MD) as **in-memory parser function — NO JSON output (S7 §6)** | Input becomes FRAGMENTS (+legacy Index mode for historical bulk) parsed to dicts in memory; **OPEN_ISSUES #2: 2 bugs patched, NOT yet executed — verify/fix first** | opencode worker → sample-slice runs (Hermes) |
| 3 | `etl/trades_report/review_trades.py` (320) | `v2/etl/trades_report/` (**copy MISSING — G0 copy**) | Becomes the **review-stamp verifier** (S7 §6): checks fragment sha256 vs approved stamp; NO JSON gate file | Non-interactive mode (stamp TSV in, verdict out) for AI use; keep manual CLI | Bonsai T2 (small) → script tests |
| 4 | `etl/trades_report/commit_trades.py` (247) | `v2/etl/trades_report/` (copy exists) | `--replace` idempotent commit → perf.db zones | Remove BST `config.yaml` offset; paths → `_paths.py`; zone-aware writes when S7-G4 freezes columns | Bonsai T2 → test-DB commit + census |
| 5 | `etl/trades_report/create_trades_schema.py` (191) | `v2/etl/trades_report/` (copy exists) | Schema creation for core tables | Absorb `fix_schema.py` CHECK-relax lesson; add RAW/DERIVED zones at freeze | opencode worker → schema test on copy |
| 6 | `miniend/…/query-ai-scripts/_raccoon_query.py` (404) | `v2/scripts/live/query-ai/` (copy exists) | All bar computations: `query_overnight_hl`, `query_vwap_at`, `query_bars_raw(+extra)`, hourly/VWAP/digestion checks — **useful far beyond scribe: START template (overnight/VWAP/yesterday), live locked reads (raccoon-coach), WAH measurement pack (15s extra_cols), level-distance tests (`--levels`), digestion/mid-setup checks (example run 2026-12-10: locked 06:30→07:00 table + POSITION/VWAP + volume)** | **Dissect (G2): return rows/dicts, CLI becomes thin wrapper** (scribe `--raw` keeps working); no logic change | opencode worker → golden `--raw` dry-run diff |
| 7 | `…/query-ai-scripts/session_startup.py` (277) | `v2/scripts/live/query-ai/` (copy exists) | Pre-Session assembly (overnight/startup/VWAP/sentiment) — **v2 copy already drifted: it has the Round-numbers line current v1 removed (1-line diff measured 2026-12-10; copies freeze, live evolves)** | Keepers ONLY (drop Regime/Round/Bars-verified); consume query LIB not CLI prints; keep filename | Bonsai T3 (2-phase) → 11-26 Pre-Session diff |
| 8 | `miniend/scripts/scribe_v1/scribe_pro.py` (324) | **`v2/scripts/live/scribe/` (NEW home — G0 copy; D-SCRIBE-HOME 2026-12-11 supersedes miniend/scripts/scribe per S1 A2 + Erratum 2)** | Modes `--raw/--inbox/--auto-grid/--probe`, `--lock`, `--dry-run`, fragment staging, dedupe staging | G0: paths/state only. G3: split per mode behind same CLI; **retire auto_grid's CSV parser** (stages script-built rows instead); Python date-filter + fingerprint dedupe (LIMITATIONS #1/#2) | G0: Bonsai T2. G3: opencode → 4-mode behaviour diff + probe fingerprint |
| 9 | `etl/config.py` (204) + `etl/trades_report/config.yaml` | `v2/etl/` (config.py copy exists; yaml in trades_report) | Severity/rule lookups the commit path uses | **Merge to ONE config; DELETE BST `timezone`/`utc_offset_hours:-1` (config.yaml:11-12); paths → `_paths.py`** | Bonsai T2 → commit test |
| 10 | `etl/trades_report/session_queries.py` (480) | `v2/etl/trades_report/` (copy exists) | perf.db query functions (miniend reporting reads) | Decouple from display; paths → `_paths.py` | KEEP-PARTIAL; strip only if coupled — Bonsai T2 |
| 11 | `etl/trades_report/session_aggregator.py` (326) | `v2/etl/trades_report/` (copy exists) | Session metrics from perf.db (`calc_metrics` family) | Runs AFTER commit only; zone-aware at freeze | KEEP-PARTIAL; opencode if schema changes |
| 12 | `etl/build_obv_mfi.py` (146) | `v2/etl/` (copy exists) | OBV+MFI(14) 1-min tables from bars_1min | Paths only. (15s MFI/OBV averaged 1–2min is NEW G2 work in query lib, not this script) | KEEP; Bonsai T2 paths |

**v2-only extras needing REVIEW verdict at G0:** `trade_format_filter.py` (291,
already in v2 — overlaps TEMPLATES.md union work; likely REFERENCE), 
`export_normalized_fills.py` (157, already in v2 — likely KEEP-PARTIAL for
Tier-3 evidence export). Neither was in the v1 census; register them before use.

## 2. REFERENCE-ONLY (read for mechanics, never import into v2 pipeline)
| Script | Why reference-only |
|---|---|
| `etl/trades_report/parse_grid_csv.py` (277) | Superseded parser; its −1h BST shift is the rejected bug. `clean_money` already lives in #1 |
| `miniend/scripts/scribe_v1/scribe_bridge.py` (156) | Legacy v0 JSON bridge; retire at G3 |
| `etl/trades_report/fix_schema.py` (44) | One-time CHECK-relax; lesson absorbed into #5 |
| `etl/trades_report/session_display.py` (543) | Streamlit UI — out of the live path (no-Streamlit rule); reporting = rendered MD + miniend queries |
| `TradingTools/run_daily.py`, `import_session.py`, `create_perf_db.py` (root) | Root reporting/legacy DB writers (4th perf.db writer). EXCLUDED by ETL adjustment C3 — routed around, archived with v1 at delete gate. `run_daily` was the known uninventoried hole: now registered here as excluded-with-reason |

## 3. EXCLUDED from S7 scope (market-data layer owns these; v2 copies where they exist)
`build_l1_1sec.py`, `build_l2_1sec.py`, `build_historical_1sec.py`,
`rollup_l1_mtf.py`, `csv_to_parquet.py`, `historical_txt_to_parquet.py`,
`build_trades.py`, `run_replay_pipeline.py`, `run_historical_pipeline.py`,
`setup_schema.py`, `create_trade_view.py`, `add_null_safe_views.py`,
`support_tools/audit_ninjatrader_replay.py`, `_check_db.py`, `_verify_db.py`.
Reason: bars/features/DB-build layer (db-data-pipeline section), not the
trading-session pipeline. S7 CONSUMES their outputs (bars_15sec etc.) read-only.
Also excluded/retired: `chunk_writer.py` (retired 2026-12-10, not imported),
`benchmark_subagent.py` (one-off, delete candidate at S5-G2).

## 4. Delegation — which agent gets what (decision matrix, apply per row above)
| Agent | Gets | Never gets | Why |
|---|---|---|---|
| **Deterministic scripts** (no agent) | Parse, dedupe, measure, order, arithmetic, render, commit, ALL tests/golden diffs | Judgement calls | Zero model turns; fail-fast reruns; the verification ladder itself |
| **opencode free workers** (`supervisor`/`dex` via oc-team, $0) | Multi-file refactors: #1 extraction, #6 dissection, #8 G3 split, #2/#5 schema work | Plan-content decisions; live-session work | Cloud-free, parallel-capable; Hermes verifies via git diff + acceptance command (coordinator rules) |
| **Bonsai 27B local** ($0, GPU) | ≤3-file mechanical strips (T2), 2-phase (T3), offline template/filing tests, golden transcription; live scribe runtime | Plan derivation from files; `.duckdb` edits; deletes/git; trusted verification | Local/free + already the scribe runtime; slow (~1–3 min) and VRAM-bound — never parallel with GPU jobs, never blocks trading |
| **Hermes/main (paid)** | Deductions, template-union draft, errata, review-gate judgements, final judge on every acceptance | Mechanical transcription/formatting (the original scribe sin) | Only role that costs money — spend it only where judgement lives |
| **Owner (you)** | Format sign-off (#13), live review-gate commits, rules content, delete gate | — | Frozen decisions stay frozen |

Rules of engagement: every delegated brief carries its acceptance command;
`--model` explicit for opencode; Bonsai briefs carry the answer (verify/
execute, never derive); background+notify for anything live; Hermes reads
only final REVIEW/diff, never intermediate steps; one session per long task
(`--continue`), never switch model mid-session.

## 5. Sequence from here (S7-G0 → G1)
**G0 (approve this register) →** copy #3 + #8 into v2 homes (copy-not-cut,
sha-stamped in BUILD_LOG); register the two v2-only extras; Step-0 strips
only (BST config, paths, state) by Bonsai T2s; compile/`--help`/`--probe`
checks. **G1:** golden 11-26 slice on stripped copies (Tier0 `raw/incoming`
→ parser → measurements → fragments → reviewed JSON → TEST commit → render).
Then G2 dissection/extraction with the slice as regression test.

## 6. Remaining investigations (mapping phase closed 2026-12-10 — what still needs a verdict)
Closed by measurement this session: BST config has NO live consumer (only
`config.yaml:11-12` + legacy `parse_grid_csv` — safe delete at G0); excluded
root writers have NO live v2 imports (comments only in create_trades_schema);
`pre_london_scanner_v3.py` does not exist anywhere (patterns aggregates
irreproducible — section recompute accepted instead).

| # | Investigation | Why / blocks | Measured starting point |
|---|---|---|---|
| R1 | `migrate_index_md` OPEN_ISSUES #2 bugs — patched, NOT executed: verify fix on a sample before any strip | Blocks trusting migrate as parser foundation (G1) | Issue text in OPEN_ISSUES.md #2 |
| R2 | Diverged duplicates csv_to_index vs migrate: `enrich_exit_quality` 51v60 lines, `parse_pattern_tags` 22v35, `parse_trade_refs` 19v30, `parse_index_md` 120v77 — pick canonical per function by golden-trade diff, not by copy | Blocks dedupe in G2; wrong pick silently changes enrichment | Measured non-identical 2026-12-10 |
| R3 | `_raccoon_query` CLI contract scribe depends on: flags `--date/--from/--lock/--compact` hardcoded in scribe_pro.py:211,252 briefs + OPERATING locked-query command | Blocks dissection (G2): wrapper must stay byte-compatible for Bonsai | Grep scribe_pro.py |
| R4 | `session_startup` downstream consumers of regime/ADX/round-SR fields (miniend queries, daily_sessions cols) — report fields die, DB cols may stay | Blocks deleting :104-156 safely | grep regime_at_open/adx_at_open in miniend queries |
| R5 | Sentiment lookup concrete schema (`news_sentiment.duckdb` tables/cols for divergence/AI/crowd/news) — startup never queried it; 11-26 values were manual | Blocks presession sentiment field (G2) | DESCRIBE the db |
| R6 | Phase Schedule extractor: `scripts/sections/*/event_data` + findings JSON shapes → window/doctrine rows ≤14:30 | Blocks presession schedule (G2) | Inspect one section's event_data |
| R7 | `measure_0900_event.py` (101L) + `measure_event_bars.py` (170L, generic 15s/1min stats) vs section tools — REFERENCE or keep-partial? | G0 verdict; likely superseded by sections' event tools | v2 copies in scripts/live/event-classifier/ |
| R8 | v2-only `trade_format_filter.py` (291L) + `export_normalized_fills.py` (157L) verdicts | G0 verdict; already inside v2, must not become shadow pipeline | Read headers vs TEMPLATES/upload path |
| R9 | `build_obv_mfi.py` extend-to-15s vs new query-lib calc (MFI/OBV 15s averaged 1–2min) | G2 measurement; data question (bars_15sec columns) | DESCRIBE bars_15sec |
| R10 | `session_queries`/`session_aggregator` coupling (display/Streamlit imports, perf zones) | G3+; only if schema zones change | Import grep |
| R11 | Key-levels recipe · true Delta · WAH thresholds · rules taxonomy (already tracked) | Owner/measurement decisions; block only their own fields | TEMPLATES.md + PROPOSAL §2 |

Everything not listed here has a verdict in §§1–3. R1–R6 sequence before/with
G0–G2; R7–R10 are verdict-only (half-day); R11 is owner-paced.
