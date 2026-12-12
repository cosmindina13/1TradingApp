# STEP 9 — Session storage plan: archived docs + DB zones (2026-12-12, BUILD_LOG 39)

Status: BUILT + LIVE-PROVEN (BUILD_LOG 39–49): DB zones, assembler, flattened archive day doc,
append-stub routing, stamp verifier, metrics persistence — all in live perf.db (2026-11-26).
Errata (2026-12-12): the original lines here ("assembler not yet built", "live BLOCKED",
"unclassified DDL only") are superseded by BUILD_LOG 40/43/45/48.

## Naming scheme (archived docs)
- DB canonical identity UNCHANGED: `session_id = <date>_NQ` (trades core; historical live sessions untouched).
- Archived doc filename: `<date>_<REGION>_<section>.md` — e.g. `2026-11-26_EU_7-9am.md`, `2026-11-26_EU_12-1pm.md` (US examples start >14:30, e.g. a future `_US_2:30-4pm`).
- REGION by section start (owner-confirmed 2026-12-12, BUILD_LOG 40): **EU = 07:00–14:30**
  (MID merged into EU); **US = start > 14:30** (own sections after 14:30, names TBD when built).
  All current sections (7-9am…1-2:30pm) are therefore EU.
- Each archived section doc COMBINES trades + blocks for that section in one file (the archive unit).
  Optional day assembly (template §1–8) concatenates section docs at day close: `<date>_NQ_day.md`.

## DB zones (BUILT, `commit_trades.create_block_schema` + `commit_blocks`)
| Table | Contents | Producer today |
|---|---|---|
| `session_blocks` | unified prediction+observation blocks: kind, status(+note), lock start/end, window_section+window_label, all text fields, expected_count, trade_ids JSON, **payload JSON (full source dict) + schema_version=1** | commit stage (this build) |
| `lessons` | lesson_candidate/lesson rows (kind, rule_ids, text, source_block_seq, payload) | DDL only — no producer yet (D5, still open) |
| `unclassified_blocks` | dropped/held blocks (fingerprint, heading, content, reason, payload) | WIRED (BUILD_LOG 45): loader append-stub routing -> commit_unclassified |
| `trades` / `rule_violations` / `trade_patterns` / `sessions` | existing (commit_trades leaf) | commit stage (existing) |
| `daily_sessions` / `metrics` | exist in live perf.db | POPULATED (BUILD_LOG 48): commit_metrics via aggregator; presession cols NULL until cluster A |

Flexibility rule: queried fields are columns; ANY future field rides in `payload` JSON with
`schema_version` bumped only when payload *shape* breaks. Adding a feature = new payload keys,
promote to a column only when something must query/sort by it.

Fresh-DB traps fixed in `create_trades_schema` (BUILD_LOG 39): fresh `sessions` now matches the
commit writer shape (session_name UNIQUE + extended cols); trades CHECKs accept grade `''` and
exit_type `'Entry'` (both occur in real data). Existing DBs are untouched by CREATE IF NOT EXISTS.

## Upload trigger (BUILT)
Pipeline `… segment → wrap → commit → render`: the **commit stage** is the storage trigger.
1. Copies live perf.db read-only → `<out>/test_perf.db` (or reuses with `--reuse-test-db`).
2. `commit_trades` (trades/zones rows) + `commit_blocks` (session_blocks, replace=True — idempotent).
3. Prints `BLOCKS …` + `CENSUS session_blocks …`; golden check still gates the run.
Proven 2026-12-12: 15 blocks (6 predictions + 9 observations), recommit/reuse stays 15, fresh-DB
schema+commit proof PASS (scratch DB).
One-command wrapper `upload_session.py` (BUILD_LOG 42): tracer (GOLDEN gate) -> TEST census ->
optional `--target live --stamp` promotion (canonical snapshot trades + proven blocks, count-verified).
Flattened day doc `archive/<date>_NQ_day.md` is written by the same run; section docs live in `sections/`.

## Assembler (BUILT BUILD_LOG 40)
New pure stage `assemble` after commit, before render (snapshot sha = trades sha, golden-safe):
- Group trades by entry section, blocks by lock section (`window_for_lock` + clamp, as wrap).
- Per section: header (date/region/section/session_id) · Measured Facts (HELD placeholder until
  cluster A) · blocks in section (reuse wrap block rendering) · trades table subset
  (`render.trade_row`) · arithmetic line (section net + day total, script-computed).
- Output channel `ctx.rendered["section_docs"]`; orchestrator writes
  `miniend/trading_sessions/<date>/archive/<date>_<REGION>_<section>.md`.
- Day assembly at close: 8 frozen template sections (`session_template.md`): 1 Header (assembler),
  2 Active Lessons (no producer → HELD), 3 Measured Facts (cluster A → HELD), 4 Predictions (wrap ✓),
  5 Trades (render ✓), 6 Trade Review (review fields — tracer path empty today), 7 Signs Missed
  (no producer → HELD), 8 Lessons (no producer → HELD). Placeholders say HELD + why; never invented.

## Decisions / blockers
- **D1 RESOLVED (owner 2026-12-12):** MID→EU merge (EU 07:00–14:30, US >14:30); DB session_id stays `date_NQ`.
- **D2 (§6 stamp, blocks LIVE promotion only):** live perf.db has no session_blocks yet by design.
  Promotion = run schema on live + commit with live target — needs explicit owner stamp. Everything
  else (TEST copies, fresh scratch DB proof) is done and reversible.
- **D3 (owner-directed temp home):** presession/lessons bundles ride in `sessions.presession_text` /
  `sessions.lessons_text` TEXT columns (NULL until a producer lands; rules re-organisation will give
  them structured homes). Assembler Measured Facts prints the HELD pointer to the bundle column.
- **D4 RESOLVED for parsing (BUILD_LOG 40):** loose 🕕 headings (date-prefixed ranges, POST-SESSION,
  N/A) parse with 🌙/⚪ default statuses; token blocks get no sector linkage (`flags=no-start`, no HELD
  spam) — explicit-ref linkage for post-session prose remains future work.
- **D5:** lessons producer (pattern note → lesson_candidate etc.) not built; table + bundle column ready.

## Acceptance (assembler build, when D1 confirmed)
```
.venv python tests (loader/wrap/segment/render/legacy/tree PASS)
.venv python upload_reports.py --date 2026-11-26 --fragments tests/fixtures/fragments/2026-11-26 --through all
  -> GOLDEN PASS + BLOCKS count=15 + archive/2026-11-26_EU_7-9am.md and _EU_9-10am.md exist,
     section nets sum to day total 3518.60 (script-checked)
```
