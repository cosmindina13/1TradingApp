# Loop REFERENCE — rules, lessons, reports, pipeline, rails, DB (long-term)

> **Status:** CURRENT companion to `PLAN.md` — read this when you need a *fact*, not a decision.
> Measured 2026-12-18. Re-measure before quoting a number; the command is in the same row.
> Scope: `TradingTools v2/miniend/rules/` loop (rules → lessons → report → DB → query).
> Owner of this file: main model. Update when a fact in it stops being true.

---

## 1. One-paragraph orientation

A trading session enters as a **Grid CSV** (trades) plus **scribe fragments** (predictions /
observations written as Markdown). `upload_session.py` runs a fixed 12-stage tracer that turns
them into `perf.db` rows (`trades`, `session_blocks`, `metrics`, `daily_sessions`) and into the
human session docs (`trades_render.md`, `predictions_render.md`, `sections/`, the ONE
`archive/<date>_NQ_day.md`). The **loop** this plan builds wraps that: a **T3 measurement
registry** says how to turn a *facet* (A/B/C cell) into a number, a **`measure_facets` tool**
computes those numbers from the committed rows + `replaydata.duckdb`, a **T4 instance table**
records one row per trade/block with its facet values and verdict, and a **`commit_lessons`
leaf** writes the authored lessons into `perf.db.lessons` (0 rows today — the first real writer).
A **facet query** then groups instances into patterns, which is what gets cited in reports and
in `fact_store`.

---

## 2. The rails (measured 2026-12-18)

| Rail | How to run it | Cost | What it is |
|---|---|---|---|
| **Bonsai opencode agent (DEFAULT)** | `opencode run --agent bonsai "<brief>"` (model `bonsai-local/bonsai-27b`, `:8080`, reasoning xhigh) | $0, local | the default worker rail: lean context, fast, local-only (the only rail allowed to see real positions/proprietary logic) |
| **opencode free workers** | `opencode run --auto --agent supervisor --model <free-slug> "<brief>"` or `oc-team.sh "<brief>"` | $0, cloud | fallback for multi-file bursts; **never** send real positions/account/proprietary logic to a `*-free` slug |
| **Hermes main model** | this chat | the bill | coordinator: writes the brief + the acceptance gate, verifies independently, decides order, stamps nothing (owner stamps) |
| **Bonsai via Hermes `dispatch_bonsai.py`** | `agents/bonsai/dispatch_bonsai.py "<task>"` | $0, local | the *other* way to reach the same 27B — full Hermes wrapper, much heavier context (slower). Use only when you need Hermes' tool surface, not for routine leaf work |
| **Scripts (stages)** | `upload_session.py …` | — | compute/stamp/validate/render; deterministic |

**Rules of the rails**
- Bonsai opencode is the default because opencode is the lighter platform: a Hermes sub-agent
  injects a large context into a small pool (slower and it is the bill); the opencode bonsai
  agent loads only the brief (lean context by design in `opencode.json`).
- The worker never closes its own gate. **Hermes re-runs or reads back** the printed command.
- Live DB writes, golden re-baselines, and owner stamps are **Hermes-only**.
- A truncated run is suspect — check the run ended with the REVIEW/DONE marker, not just exit 0.

---

## 3. File structure (where things live)

| Path | Kind | Who writes |
|---|---|---|
| `miniend/trading_sessions/<date>/archive/<date>_NQ_day.md` | **report view** (the ONE archive file) | assemble stage (orchestrator sink) |
| `miniend/trading_sessions/<date>/sections/<date>_EU_*.md` | per-section working docs | assemble |
| `miniend/trading_sessions/<date>/trades_render.md` · `predictions_render.md` | working renders | render / wrap |
| `miniend/trading_sessions/session_template.md` | **report template** — FROZEN (P3.3), 8 sections | never regenerate by hand |
| `miniend/docs/rules/lesson-template.md` | **lesson template** (row schema + Markdown line) — to be created | main model |
| `miniend/rules/LESSONS-TABLE-v1.csv` → `perf.db.lessons` | lessons data (authored claims) | commit_lessons leaf |
| `miniend/rules/INSTANCE-TABLE-v1.csv` | T4 instance rows (CSV until stable) | measure_facets tool |
| `miniend/rules/MEASUREMENT-REGISTRY-v1.csv` | T3 facet registry | main model (P0) |
| `miniend/rules/CATALOGUE-3cat-v1.csv` | T1 rule cards, 58 rows, done | — |
| `miniend/rules/lessons-<date>.md` | lesson seed **narrative** — provenance only, **never parsed** | humans |
| `miniend/rules/plans/` | this plan set (PLAN.md, this file, drafts) | main model |
| `miniend/docs/rules/` | documentation about rules | docs |
| `miniend/docs/rules/editing/INDEX.md` | which script owns what | — |
| `miniend/docs/rules/report-format.md` | RPT-1…RPT-7 format law | — |
| `TradingTools v2/docs/preserved/BUILD_LOG.md` | build history | — |

**Separation invariant:** report = view (generated), lessons = data (rows), rule docs = docs.
Never merge them into one file. The report's §8 Lessons is a *filtered view* of the lessons table.

---

## 4. The pipeline (12 stages, fixed order — `stages/__init__.py::STAGE_ORDER`)

```
1 parse             Grid CSV → 29-key trade dicts (ctx.csv_paths)
2 load_predictions  fragments .md → ctx.predictions + ctx.observations (unified Status vocabulary)
3 normalize         canonical session_id (<date>_NQ), sort, contiguous trade_num 1..N
4 sweep             fingerprint delta (new/missing → HELD, never merges)
5 enrich            potential_ticks_2min, potential_pnl_2min, max_adverse_2min, exit_timing_quality
6 segment_predictions  trade_ids linkage on blocks (cap 3, 15-min expiry, 60s tolerance)
7 wrap_predictions  predictions_md text (blocks, linked tables, Facts, section-first Window)
8 commit            TEST db rows: trades, session_blocks, unclassified_blocks, metrics, daily_sessions
9 assemble          per-section docs + the ONE archive <date>_NQ_day.md
10 render           trades_md (11-col table + Total)
11 verify           5-check gate (contiguity, refs, labels, arithmetic, DB census) → PipelineError on fail
12 handoff          journal handoff doc from kind: handoff blocks (knowledge only, no records)
```

**One command (the only supported entry point):**
```bash
.venv/Scripts/python.exe "TradingTools v2/etl/trades_report/upload_session.py" \
  --date 2026-11-26 --fragments "TradingTools v2/tests/fixtures/fragments/2026-11-26"
# TEST target default. Live only with --target live --stamp (owner stamp) and a census match.
```
Gates already wired: `GOLDEN PASS` (stage SHA vs `golden_2026-11-26.json`), `verify` 5-check gate,
`--target live` refusal without `--stamp`. A stage that never mutates trade dicts does not
break the golden SHAs — that is the cheap slot for the loop's new tools.

**Producer side (fragments):** `TradingTools v2/scripts/live/scribe/scribe_pro.py` (Bonsai local,
official v2 home); `--raw` / `--inbox` / `--auto-grid`. See `miniend/docs/operations/scribe.md`.

---

## 5. The DB (perf.db) — tables that matter to the loop

| Table | Rows today | Key columns | Who writes | Role |
|---|---|---|---|---|
| `trades` | 524 / 16 sessions; 11-26 = 40, +3518.60 | `trade_num, session_id, entry_time(ISO), direction, ticks, pnl_usd, mae_usd, mfe_usd, duration_sec, exit_type, potential_*, max_adverse_2min, exit_timing_quality` | commit_trades | object facts. `mae/mfe` 40/40 on 11-26 |
| `session_blocks` | 17 (11-26) | `block_seq, kind, status, lock_start, window_section, window_label, prediction, user_read, locked_read, interpretation, outcome, trade_ids(JSON)` | commit → commit_blocks | claims (predictions + observations) |
| `rule_violations` | 616 / 24 rule_ids — **legacy only** (07-27…08-10); 0 for 11-26 | `trade_id, rule_id, severity, cost_usd, context` | commit_trades ← `trades.rules_violated` (free text, hand-tagged) | rule hits |
| `trade_patterns` | 282 / 18 names — legacy only | `trade_id, pattern_name` | commit_trades ← `pattern_tags` | pattern tags |
| `lessons` | **0** (DDL exists) | `session_id, kind, rule_ids, text, source_block_seq, payload, schema_version` | **nobody — first writer is this loop's `commit_lessons`** | authored claims (NOT per-trade) |
| `unclassified_blocks` | 6 (11-26) | stubs | commit_unclassified | non-blocks |
| `metrics`, `daily_sessions` | populated | rollups | commit_metrics | |

**Join key (measured):** `session_blocks.trade_ids` (JSON ints, e.g. `[1,2]`) ↔ `trades.trade_num`
within `session_id`. `session_blocks.lock_start` = `HH:MM`; `trades.entry_time` = ISO. **Never
invent a second id space.**

**Grain trap:** `perf.db.lessons` is authored claims (few per session). T4 instance rows are one
per trade (40 for 11-26) → keep T4 as `rules/INSTANCE-TABLE-v1.csv`; if it ever moves to DB it
gets its own `perf.db.instances` table, never shared with `lessons`.

---

## 6. The facet vocabulary (A/B/C) — names only

- **A TERRAIN** — A1 window (UTC clock vs named event), A2 tempo (last-5 same-dir count/range),
  A3 location (VWAP side, range pos, distance to level), A4 legs (HH/HL staircase).
- **B TAPE** — B1 agreement (P/OBV/MFI sign on 1m and 15s), B2 volume conviction (vs 10-bar avg,
  climax >2×), B3 exhaustion (MFI <30/>70 = condition only), B4 confirmation stage (mid-bar /
  closed / follow-through / chase ticks).
- **C TRADER** — C1 intent (follow/fade/scalp/wait/EXPERIMENT), C2 position (MAE, MFE, duration,
  exit_type), C3 self-state (patient/hope/need-recover/revenge/tilt — **manual**), C4 risk (stop
  ticks vs swing/ATR, target pre-set, size).
- **D measurements** — mae/mfe ratio, duration, exit_quality, direction-call rate.

Definitions and SQL live in `MEASUREMENT-REGISTRY-v1.csv` (to be created at P0) — **not here**.
A metric that is not a registry row is forbidden from any script or report.

---

## 7. Re-verification commands (run these before quoting a number)

```bash
PY="E:/1TradingApp/.venv/Scripts/python.exe"
# perf.db census
"$PY" - <<'EOF'
import sqlite3
c=sqlite3.connect(r"E:/1TradingApp/TradingTools v2/data/duckdb/perf.db")
for q in ["select count(*) from trades",
          "select count(*), round(sum(pnl_usd),2) from trades where session_id='2026-11-26_NQ'",
          "select count(*) from session_blocks where session_id='2026-11-26_NQ'",
          "select count(*) from lessons"]:
    print(q, c.execute(q).fetchone())
EOF
# replaydata tables
"$PY" -c "import duckdb; c=duckdb.connect(r'E:/1TradingApp/TradingTools v2/data/duckdb/replaydata.duckdb', read_only=True); print(c.execute('select count(*) from obv_mfi_1min').fetchone())"
# tests
"$PY" -m pytest "TradingTools v2/tests" -q
# golden stage order
"$PY" -c "import sys; sys.path.insert(0, r'E:/1TradingApp/TradingTools v2/etl/trades_report'); from stages import STAGE_ORDER; print(STAGE_ORDER)"
```

---

## 8. Standing conventions (do not re-open without a new measurement)

- UTC literal everywhere; no timezone conversion (RPT-1).
- `python3` is a WindowsApps stub; always use `E:/1TradingApp/.venv/Scripts/python.exe`.
- Trade questions answered only from `perf.db` / `replaydata.duckdb` / `historicaldata.duckdb`.
- The report view is generated — never hand-edit the archive day doc or a render.
- `session_blocks` has 17 rows for 11-26 (6 predictions + 11 observations); 13 of 40 trades are
  unlinked (`UNLINKED` is a first-class verdict, not a gap to hide).
- Rule violations exist only on legacy sessions (07-27…08-10) — 11-26 is 0; the detector is a
  build (P5), not a re-run.
