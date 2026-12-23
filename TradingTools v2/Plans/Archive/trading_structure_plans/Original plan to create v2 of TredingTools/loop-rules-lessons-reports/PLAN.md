# Plan v2: Rules → Lessons → Report Signal Loop — *measured, gated, in v2's own house*

> **Status: COMPLETE 2026-12-19** — P0–P4 + P4b/P4c built and verified on 2026-11-26;
> the session is CLOSED (upload-ready, owner stamp pending). Operator guide:
> `miniend/docs/rules/RULES-LESSONS-OPERATOR.md`. Remaining peripherals moved to
> `miniend/trading_sessions/plans/NEXT-LOOP-PERIPHERALS-2026-12-20.md`.
>
> **Date:** 2026-12-18 (completed 2026-12-19) · **Owner:** Trash Panda Trader (miniend persona)
> **Rule of record:** every number below is a measurement command that was RUN, not a memory.
> Rewrite a number only by re-running its command.
> **Interpreter:** `E:/1TradingApp/.venv/Scripts/python.exe` (bare `python3` = WindowsApps stub → exit 126).
> **Data rule:** trade questions only from `perf.db` / `replaydata.duckdb` / `historicaldata.duckdb`.
> Never `Desktop\OldTradingData`, never `NinjaTrader Data`.

Superseded draft is kept as `PLAN-v1-draft.md` (do not delete; it is the audit trail of what
was *guessed* before measurement).

---

## 0. The correction table (what v1 got wrong — read this first)

| v1 said | Measured 2026-12-18 | Consequence for the build |
|---|---|---|
| "25 rows / 150-line signal sheet" | **17 blocks** in `predictions_render.md`: **6 predictions + 11 observations**. `perf.db.session_blocks` = **17** (same). `grep -o 'L[0-9]{3}'` in the render = **0 hits** | v1's `MatchedLessonIds` column would be **empty on every row**. Drop the join; lesson linkage is a *write* (T4 rows), not a read. |
| "40 trades" | ✓ 40 rows, sum **+$3518.60** exactly (`trades_render.md`). DB `trades` for `2026-11-26_NQ` also 40, +3518.60 | Source of truth is agreed; no reconciliation needed. |
| "everything links" | **27 of 40** trades unique-linked; **13 orphans** (6,18,19,20,21,33,34,35,36,37,38,39,40) appear in **no** block — segment_predictions caps claims at 3 | The signal sheet must carry an `UNLINKED` state, never silently drop. 13/40 = 32.5% uncovered is a *finding*, not a bug. |
| "scripts/extract_predictions_signals.py" | Does not exist; **no `miniend/scripts/` folder**. Report is *produced* by `etl/trades_report/upload_reports.py` → 12 stages → 10 sinks | New code = **a stage** or a **leaf inside `etl/trades_report/`**, with a test + golden gate. Never a second parser. |
| "MAE/MFE, OBV delta, MFI swing, vol stats" | **`trades` table HAS `mae_usd`, `mfe_usd`** (100% populated: 524/524) but `trades_render.md` shows only `MaxAdv2m`/`Pot2m`. OBV/MFI 15s is **not a column** (`NEXT_FEATURES_PLAN` §D Q-D3) | MAE/MFE is a **JOIN** (already in DB) → cheap. OBV/MFI is a **measurement stage** → Phase 3, not Phase 1. |
| "rule violations will be computed" | `perf.db.rule_violations` = **616 rows, 24 distinct rule_ids** — but **only in 2/16 sessions** (08-03 2 rows, 08-10 1 row; the 11-26/11-25/11-24 sessions have **0**) | The violation engine exists but was never run on the new sessions. v1 would have produced an empty join. **Step: run the existing detector on the rendered sessions.** |
| "lessons to be uploaded" | `perf.db.lessons` = **0 rows**, schema exists (`id, session_id, kind, rule_ids, text, source_block_seq, payload`) | `lessons` is the **target table** for T4. Schema already there → no migration. |
| "insert into fact_store {fact_id:136, origin:'derived', tags:…}" | `fact_store` add takes `{content, origin: said\|confirmed\|inferred, keywords, category}` — **no fact_id, no tags, no 'derived'** | Write the facts with the real signature, and only for findings that survive a gate. |

**Verdict: v1's *shape* was right, its *evidence* was invented.** v2 keeps A/B/C + the loop
idea and rebuilds every path on measured facts.

---

## 1. Goals (unchanged, now with a definition of done)

1. One rule template (A × B × C facet cube) covering ≥90% of the rules files.
2. Clear **markers** that find repeated mistakes: UTC window, location, event, and measured state.
3. Scripts that **measure** those markers from `perf.db`/`replaydata.duckdb` — deterministic, no vibes.
4. Expandable metric library: add a metric once in the registry, it becomes queryable everywhere.
5. Full loop **Rule → Lesson → Observation → Prediction → Report → DB → query**, each hop gated.
6. Findings land in `fact_store` (confirmed only) and in `perf.db.lessons`.

---

## 2. What ALREADY exists (so we build on it, not beside it)

| Layer | Artifact | Measured state |
|---|---|---|
| Rules index | `rules/CATALOGUE-3cat-v1.csv` | 58 rows (35 R-* + 10 OBV-MFI-* + 13 U*), columns `id,primary,trigger_facets,action,also_touches,status_source` |
| Lessons list | `rules/LESSONS-FEEDBACK-LIST-v1.md` | 112 items (L001–L112), prose, **not** in any DB |
| Coverage | `rules/COVERAGE-AUDIT-v1.md` | says T3 MEASUREMENT + T4 INSTANCE are the missing tables |
| Predictions | `perf.db.session_blocks` | **17 rows for 11-26** (`block_seq, kind, status, window_label, lock_start, prediction, user_read, locked_read, interpretation, outcome, trade_ids`) |
| Trades | `perf.db.trades` | 524 rows / 16 sessions; 11-26 = 40, +3518.60; `mae_usd`,`mfe_usd` **100% full** |
| Violations | `perf.db.rule_violations` | 616 rows, 24 rule_ids — **only 08-03, 08-10** sessions |
| Patterns | `perf.db.trade_patterns` | 282 rows, 18 pattern names (digestion-violation 63, revenge-cluster 48 …) — legacy, not 11-26 |
| Lessons table | `perf.db.lessons` | **0 rows** — schema ready (`kind, rule_ids, text, source_block_seq, payload`) |
| Pipeline | `upload_reports.py` 12 stages, golden-gated | `parse→load_predictions→normalize→sweep→enrich→segment_predictions→wrap_predictions→commit→assemble→render→verify→handoff` |
| Session doc | `trading_sessions/2026-11-26/…` | `archive/<date>_NQ_day.md` is **the ONE archive file**; plus 3 section files + 2 renders |
| Control | `TradingTools v2/_loop/loop_state.py --list` | 16 gates: **11 DONE, 5 HOLD** (all HOLDs are user-decision blocks) |
| Rules home | `docs/areas/rules-data.md` | exists, **empty** — the declared home for rule data |

What does **not** exist: T3 registry, T4 rows, `lessons` rows, a loop controller for this section,
any script named `extract_predictions_signals` / `build_signal_cards` / `pattern_report`.

---

## 3. The three tables that make the loop (this replaces v1 §3–§4)

### 3.1 T1 — RULE CARD (already done, keep)
`CATALOGUE-3cat-v1.csv` is T1. Every rule = one row: `id | primary | trigger_facets | action | also_touches | status_source`.
**Do not restate it in code.** Scripts read this CSV.

### 3.2 T3 — MEASUREMENT REGISTRY (new, the most important file in the plan)
`rules/MEASUREMENT-REGISTRY-v1.csv` — one row per *observable facet*, not per rule.

```
facet,definition,sql_or_formula,source_table,resolution,status
A1.window,"UTC clock vs named event (07 pre-London, 08 London, 09 Euro, 09:19/09:50, 12:00, 12:30, 13:30)",
  "CASE WHEN time BETWEEN '07:00' AND '09:00' THEN '7-9am' … END",bars_1min/derived,1m,OPEN
A2.tempo,"last-5 bars same-dir count + avg range ticks; chop<30t alternating, trend>30t 3+",
  "count(*) FILTER (WHERE dir=…) OVER rows 4 PRECEDING",bars_1min,1m,OPEN
A3.location,"distance in ticks to key level, VWAP side, range pos %",…,bars_1min + levels,1m,OPEN
A4.legs,"HH/HL vs LH/LL staircase, 3+ same-dir closes, range expansion",…,bars_1min,1m,OPEN
B1.agreement,"sign of Price/OBV/MFI/Delta on 1m and 15s → agree|diverge(code)",
  "SIGN(delta obv) × SIGN(delta mfi) …",obv_mfi_1min,1m,OPEN
B2.volume,"last bar vol vs 10-bar avg (x), climax >2x, U1 cell",…,bars_1min,1m,OPEN
B3.exhaustion,"MFI <30/>70 = condition only; climax print; loading tell (MFI↑ OBV→ P→)",…,obv_mfi_1min,1m,OPEN
B4.stage,"mid-bar|closed|1-2 follow-through|3-bar stabilized|chase distance ticks",…,bars_1min,1m,OPEN
C1.intent,"follow|fade|scalp|wait|EXPERIMENT(pre-tagged)",from user_read text / hand tag,manual,per block,OPEN
C2.position,"flat|in-trade(MAE,MFE,duration)|after T1|stops same dir 0..3",
  "mae_usd, mfe_usd, duration_sec, exit_type",trades (+ trades_extra),per trade,SOURCED
C3.self,"patient|hope|need-recover|revenge|tilt — honest tick",manual from block text,manual,per block,OPEN
C4.risk,"stop ticks vs swing/ATR, target set pre-entry, size",trades.stop/notes + block risk_plan,per trade,OPEN
D.mae_mfe_ratio,"mae_usd/mfe_usd per trade",SELECT mae_usd/mfe_usd FROM trades,trades,per trade,SOURCED
D.duration,"exit_time-entry_time seconds",julianday diff,trades,per trade,SOURCED
D.exit_quality,"the 4 enrichment fields",potential_ticks_2min … exit_timing_quality,trades,per trade,SOURCED
D.direction_call_rate,"% bars after block matching the block's read direction",…,bars_1min + block dir,1m,OPEN
```

**Rules for this file**
- One row per observable. `status`: `SOURCED` (already a column, cheap), `OPEN` (needs a query), `BLOCKED` (needs owner decision).
- No metric may appear in a script or report unless its `facet` is a row here. **Add row first, then code.**
- It is additive: a new metric = one new CSV row + one query. That is the "expand the library" requirement.

### 3.3 T4 — INSTANCE ROW (new, one per dated event)
`rules/INSTANCE-TABLE-v1.csv` → later `perf.db.lessons` (schema already exists).

```
instance_id,date,block_seq,trade_id,time_utc,A1,A2,A3,A4,B1,B2,B3,B4,C1,C2,C3,C4,
action,outcome,pnl_usd,mae_usd,mfe_usd,rule_ids_fired,verdict,source
2026-11-26#7,2026-11-26,,7,07:58:48,…,,…,long_failed,-330.16,440,355,R-ENTRY-02|R-MGMT-04,VIOLATED,trades_render
```

- **One row per trade** where measurable (40 rows for 11-26), plus **one row per prediction block** (17) for the C-facets that only exist in prose.
- Facet filter codes are `=`, `?` for unknown — never blank, never guessed.
- `verdict`: `VIOLATED` / `COMPLIED` / `CLEAN` / `UNKNOWN`. This is what makes repeat-counting possible.
- Seeded from: the 20 dated trade bullets in `lessons-2026-11-26.md`, EX-1/EX-2, legacy prediction tables, and the 40 11-26 trades.

---

## 4. How the parts connect — the actual data flow

```
 rules/ (T1 catalogue)  ──┐
 rules/ (T3 registry)   ──┼──►  measure stage  ──►  T4 rows  ──►  perf.db.lessons / rule_violations
 trading_sessions/<d>/  ──┘         (SQL only)        │
   predictions_render.md ──(17 blocks already in session_blocks)──┘
                                                        ▼
                                              pattern query (GROUP BY facets)
                                                        ▼
                                    reports/ + fact_store (confirmed only)
```

- **Read side:** every hop reads a table, never a markdown regex. The render is *output*, not input.
- **Write side:** the only new writes are `perf.db.lessons` rows, T3/T4 CSVs, and (later) `fact_store` facts.
- **Idempotence:** re-running the measure stage on the same day must produce byte-identical T4 rows (CI-able).

---

## 5. Where the code goes (v1's file list was fiction — this is the real one)

| New thing | Home | Why |
|---|---|---|
| `measure_facets` stage | `etl/trades_report/stages/measure_facets.py` (after `enrich`, before `commit`) | It is a stage in the existing 12-stage machine; gets `ctx`, `golden`, `verify` for free |
| T3 registry | `rules/MEASUREMENT-REGISTRY-v1.csv` | data file, versioned, read by the stage |
| T4 instance table | `rules/INSTANCE-TABLE-v1.csv` → `perf.db.lessons` | the declared rules-data home (`docs/areas/rules-data.md`) |
| Facet query CLI | `TradingTools v2/scripts/core/facet_query.py` (or a `tools/` leaf) | one command, read-only, prints a table |
| Pattern report | a new section render part, **not** a new report | `reports/` is OUTPUT ONLY; pattern prose goes in a section file |
| Tests | `TradingTools v2/tests/test_measure_facets_stage.py` | every stage in this repo has a test file; measured: 12 test files exist |

**Hard gate for every new stage (non-negotiable):** a `test_*.py` that fails before the code exists,
and a golden comparison against `golden_2026-11-26.json`. An ungated CSV is the one thing that
can silently rot and poison the loop.

---

## 6. The loop controller — does one exist? **No. We add one, in v2's own shape.**

Measured: `TradingTools v2/_loop/loop_state.py` controls the **16 build gates**. It has
nothing to say about this loop; `learn` is not a gate. The loop has no stop button, no
"what's next" pointer, no board.

**Proposal — the smallest thing that is actually v2-shaped:**

1. **`_loop/loop_state.json` + `loop_state.py --list` stays the board.** Add a `LOOP-*` block
   of gates (LOOP-1 … LOOP-6) beside the 16 build gates, same JSON shape, same `--list` /
   `--next` / `--blocked` interface. One board for the whole tree, zero new tooling.
2. **The registry CSV *is* the loop's schema.** `loop_state.py --next` reads it: an `OPEN`
   facet = a TODO row. Closing a facet = flipping `status` to `SOURCED`.
3. **`scripts/core/facet_query.py` is the loop's verb.** One command:
   `facet_query.py --facet A2.tempo --session 2026-11-26` → table; `--group-by` → pattern count.
   This satisfies "an easy way to run a command and find all the possible similar scenarios".
4. **No new daemon, no new scheduler.** A hermetic read-only CLI + the existing board.
   Adding a cron would be over-engineering; the deliverable is a query, not a service.

If you want one literal "control panel" file later, it is `_loop/loop_state.py --list` (already a
CLI) plus `rules/CATALOGUE-3cat-v1.md` as the human view. That is the whole control surface.

---

## 7. The documented pipeline — from Grid CSV to DB (measured 2026-12-18)

**Is it documented? YES — three layers, all CURRENT, all cross-referenced:**

| Layer | Doc | What it pins |
|---|---|---|
| The map | `miniend/docs/INDEX.md` | areas + tasks + status |
| The run commands | `miniend/docs/operations/pipeline.md` (stages + sinks), `upload-session.md` (one command, TEST vs LIVE rules, verify census), `scribe.md` (producer side) | exact CLI, exact flags, exact expected output lines |
| Per-stage law | `miniend/docs/rules/editing/INDEX.md` + 15 per-script docs | for each script: adds / edits / persists / knobs / never-does |
| Format law | `miniend/docs/rules/report-format.md` RPT-1…RPT-7 | identity, sources of truth, render columns, wrapper schema, roles |
| History | `TradingTools v2/docs/preserved/BUILD_LOG.md` + `active_EDITING_SCRIPTS_LOOP.md` + `STEP9_SESSION_STORAGE_PLAN.md` | why each decision exists |

### 7.1 The one-command path (the ONLY supported entry point)

```bash
.venv/Scripts/python.exe "TradingTools v2/etl/trades_report/upload_session.py" \
  --date 2026-11-26 --fragments "TradingTools v2/tests/fixtures/fragments/2026-11-26"
# default = TEST target (test_perf.db copy + renders + archive). Live only with --target live --stamp.
```

### 7.2 The 12 stages, in the order the code runs them (`stages/__init__.py::STAGE_ORDER`)

| # | Stage | Input | Produces | Writes |
|---|---|---|---|---|
| 1 | `parse` | Grid CSV files (`ctx.csv_paths`) | 29-key trade dicts | — |
| 2 | `load_predictions` | fragment `.md` files (`ctx.fragment_paths`) | `ctx.predictions` + `ctx.observations` dicts (unified Status vocabulary) | — |
| 3 | `normalize` | trades | canonical `session_id` (`2026-11-26_NQ`), sort, contiguous `trade_num` 1..N | — |
| 4 | `sweep` | trades | fingerprint delta (new/missing → HELD, never merges) | — |
| 5 | `enrich` | trades + DuckDB **read-only** | 4 fields: `potential_ticks_2min`, `potential_pnl_2min`, `max_adverse_2min`, `exit_timing_quality` | — |
| 6 | `segment_predictions` | blocks + trades | `trade_ids` linkage on blocks (cap 3, 15-min expiry, 60s tolerance) | — |
| 7 | `wrap_predictions` | blocks | `predictions_md` text (blocks, linked tables, Facts, section-first Window) | — |
| 8 | `commit` | trades + blocks | TEST db rows: `trades`, `session_blocks`, `unclassified_blocks`, `metrics`, `daily_sessions` via `commit_trades` leaf | `<out>/test_perf.db` |
| 9 | `assemble` | ctx blocks | per-section docs + the ONE archive `<date>_NQ_day.md` | — |
| 10 | `render` | trades | `trades_md` (11-col table + Total) | — |
| 11 | `verify` | all | 5-check gate (contiguity, refs, labels, arithmetic, DB census) → `PipelineError` on fail | — |
| 12 | `handoff` | `kind: handoff` blocks | journal handoff doc (knowledge only, no records) | `processed/journal/<date>/` |

**Sinks written by the orchestrator after the stages:** `trading_sessions/<date>/trades_render.md`,
`predictions_render.md`, `sections/<date>_EU_*.md`, `archive/<date>_NQ_day.md`,
`processed/journal/<date>/handoff.md` (only if handoff blocks exist).

**Gates that already exist and that any new stage inherits:** `GOLDEN PASS` (stage SHA compare to
`golden_2026-11-26.json`; `--through commit` has no render sha), the `verify` 5-check gate
(arithmetic + refs + labels + census), and the `--target live --stamp` refusal without stamp.
Adding a stage = adding it to `STAGE_ORDER` + `REGISTRY`, a `test_*.py`, and (only if trade dicts
change) a golden re-baseline. A pure render/measure stage that does **not** mutate trade dicts
does not break the golden SHAs — that is the cheap slot to build in.

### 7.3 The DB tables that close the loop (all in `perf.db`)

| Table | State today | Who writes | Loop hop |
|---|---|---|---|
| `trades` | 524 rows / 16 sessions; 11-26 = 40, +3518.60; `mae_usd`,`mfe_usd`,`duration_sec` 40/40 | `commit_trades` (via stage `commit`) | the OBJECT facts of the loop |
| `session_blocks` | 17 rows for 11-26 (`kind, status, lock_start, window_section, prediction, outcome, trade_ids` JSON) | `commit` → `commit_blocks` | the CLAIMS (predictions + observations) |
| `rule_violations` | 616 rows / 24 rule_ids — **legacy only (07-27 … 08-10)**; 0 for 11-26 | `commit_trades` ← `trades.rules_violated` | the RULE hit |
| `trade_patterns` | 282 rows / 18 names — legacy only | `commit_trades` ← `pattern_tags` | the PATTERN tag |
| `lessons` | **0 rows**; DDL exists (`session_id, kind, rule_ids, text, source_block_seq, payload`) | **nobody — no writer exists** | the NARRATIVE + T4 instance |
| `unclassified_blocks` | 6 stubs for 11-26 | `commit` → `commit_unclassified` | non-blocks |
| `metrics`, `daily_sessions` | populated by `commit` | `commit_metrics` | rollups |

### 7.4 The to-DB path for the loop: where rules/lessons join the pipeline

**Join key (measured, not invented):** `session_blocks.trade_ids` (JSON ints, e.g. `[1,2]`) ↔
`trades.trade_num` within `session_id`; `session_blocks.lock_start` (`HH:MM`) + `window_section`
are the claim's clock; `trades.entry_time` is ISO (`2026-11-26T06:57:18`). No new key is needed —
**do not invent a separate id space**.

**Order (fixed, and it is the existing order, not a new one):**

```
Grid CSV ──parse──► trades ──normalize──►──enrich──►──segment──►──commit──► perf.db.trades
fragments ──load_predictions──► blocks ────────────────────────────►──commit──► perf.db.session_blocks
                                                                              │
                    ┌───────────────── NEW, after the tracer (read-only) ──────┘
                    ▼
   measure_facets (NEW stage 13 or post-run tool) ── reads perf.db + replaydata.duckdb
                    │    applies MEASUREMENT-REGISTRY-v1.csv SQL per facet
                    ▼
   T4 instance rows ──► perf.db.lessons (session_id, source_block_seq, payload JSON,
                         rule_ids from CATALOGUE-3cat-v1.csv)  ← the FIRST REAL lessons writer
                    │
                    ▼
   facet_query / pattern GROUP BY ──► report prose + fact_store
```

**Hard placement rules (why this order and not another):**
- **Do NOT put a facet stage before `commit`.** `measure_facets` needs the committed
  `trades`+`session_blocks` rows (and the same session_id join). Building it *before* commit
  forces it to work off in-memory dicts and would break the golden SHAs on trade dicts.
- **Do NOT add a new parser or a second id space.** `parse` and `load_predictions` are the only
  ingestion points; everything else reads dicts or DB rows.
- **`lessons` gets a writer only in this loop** (`commit_lessons` leaf + `measure_facets` /
  `t4_write`). That is the one missing DB hop today and it is the loop's actual deliverable.
- **A new stage that only reads + writes `lessons`/CSV never touches trade dicts** → golden SHAs
  stay valid, `verify` stays green. That is why the loop can be built without touching the 5 HOLD gates.

### 7.5 Who manages what — main model vs subagent vs script vs owner

**Rule of roles already in law (RPT-7, owner 2026-12-11 — reuse it, do not invent a new one):**

| Actor | Does | Never does |
|---|---|---|
| **Main model (Hermes)** | passes user words verbatim; verifies every artifact independently; decides the order of work; reads the room | never writes numbers/verdicts into the DB, never "infers" a facet value |
| **opencode free worker** (`run --agent <name> --model <free-slug>`) | builds a **leaf or one stage** from a self-contained brief; runs its own test | never touches the live DB, never edits the golden baseline without evidence |
| **Bonsai 27B (local, $0)** | transcription and creative slots: prose wording, proposed links/verdicts | never computes or stamps a number, never decides a status |
| **Scripts (the stages)** | stamp, validate, compute, HELD, render, census | never invent verdict meaning (RPT-4: "scripts verify numbers, never write its meaning") |
| **Owner (you)** | stamps breaking format changes, the `--target live --stamp`, the open rulings (`R-MISTAKE-04` ET/UTC) | not expected to retype per-trade data (auto-attach + one confirm per prediction) |

**Per-deliverable ownership for THIS loop:**

| Deliverable | Owner | Rail | Why |
|---|---|---|---|
| `MEASUREMENT-REGISTRY-v1.csv` (T3) | **main model** (+ you stamp) | Hermes directly (small, semantic, must be right) | it is a one-hour judgement call, not code; a subagent would paraphrase definitions |
| `facet_query.py` | **one opencode worker** | `oc-team.sh "<brief>"` / `run --agent` free slug | mechanical leaf, one file, testable — the exact case for a free worker |
| `measure_facets` stage + `test_measure_facets_stage.py` | **one opencode worker** (stage + test in ONE brief) | same | it is a leaf inside a proven contract; the brief must name the test and the golden |
| B1/B2/B3 SQL from `obv_mfi_1min` | **one opencode worker** (read-only SQL in a scratch script), **main model verifies** against a hand-checked 5-bar fixture | same | mechanical, but the definition is a razor edge — verification stays with main model |
| T4 rows + `commit_lessons` leaf | **main model writes the row schema + one worker implements the leaf** | split | schema is judgement, the INSERT is mechanical |
| Provenance/verdict wording | **Bonsai** (or main model) | local, free | creative slot by law |
| Final "the plan worked" claim | **main model** (never a child) | — | a child's "verified" is a self-report, not evidence |

**Sequencing rule (the harness we already use):** *main model designs → worker builds → main
model independently verifies from the printed command output → only then is the gate closed.*
One brief per worker. Never two workers on the same file. Never a worker on the live DB.
The worker is free; **the main model is the bill** — so the brief must carry the acceptance
command and the worker must print its output.

---

## 8. Phases (each with a gate — a phase is done only when its gate passes)

> **Scope for the build (owner, 2026-12-19): 2026-11-26 ONLY.** If the loop works on
> 11-26 the rest is an adjustment later. Every gate below is run on `session_id =
> '2026-11-26_NQ'` (40 trades, +$3,518.60, 17 blocks). Do not widen to 11-24/11-25 in
> this build.



| Phase | Build | Owner (rail) | Gate (must pass) |
|---|---|---|---|
| **P0** | This document + `PLAN-v1-draft.md` archived; `MEASUREMENT-REGISTRY-v1.csv` seeded (17 rows, 6 SOURCED) | main model | registry parses, every `facet` unique, no `SOURCED` row without a SQL |
| **P1** | `facet_query.py` for the `SOURCED` rows only | worker (free) → verified by main model | query on 2026-11-26 returns 40 rows; sum(pnl)=3518.60; `mae_usd` non-null on 40/40 |
| **P2** | `measure_facets` stage for `OPEN` rows that are clock-based (A1, A2, A3) | worker + main model | `test_measure_facets_stage.py` green; `verify` still passes; 2 runs byte-identical |
| **P3** | B1/B2/B3/B4 from `replaydata.duckdb` (`obv_mfi_1min`, 22,984 rows) | worker SQL → main-model fixture check | facet values match a hand-checked 5-bar fixture; no invented values |
| **P4** | `commit_lessons` leaf + T4 instance rows for 11-26 (40 trades + 17 blocks) → `perf.db.lessons` | schema: main model; leaf: worker | `lessons` count = 57; every row has `verdict`; re-run byte-identical; `verify` still green |
| **P5** | Run the **new** violation detector on 11-26/11-25/11-24; fill `rule_violations` | worker + main model | ≥1 violation row for 11-26, or a documented reason it is CLEAN |
| **P6** | `fact_store` findings (`confirmed` only); `loop_state` LOOP-* gates closed | main model | every stored fact has a query that reproduces it |

---

## 9. File structure — what lives where (separate, always)

**Rule of separation (adopted):** the REPORT is a **view** (generated, 8 frozen sections);
lessons are **DATA** (rows, written once, read by many). Never one file.

| Item | Home | Kind | Notes |
|---|---|---|---|
| Report (view) | `trading_sessions/<date>/archive/<date>_NQ_day.md` | generated | **the ONE archive file**; template already frozen (`session_template.md`) |
| Per-section working docs | `trading_sessions/<date>/sections/<date>_EU_*.md` | generated | assemble stage |
| Working renders | `trading_sessions/<date>/trades_render.md`, `predictions_render.md` | generated | render / wrap |
| **Report template** | `trading_sessions/session_template.md` | FROZEN (P3.3) | **do NOT add a second one** — 8 sections exist; 5 print HELD by design |
| **Lesson template (row schema + its 1 Markdown line)** | `miniend/docs/rules/lesson-template.md` | **NEW — freezable now, no code** | the ONE template that was missing |
| Lessons data (machine rows) | `miniend/rules/LESSONS-TABLE-v1.csv` → `perf.db.lessons` | data | `kind` ladder from TEMPLATES.md only; 25-col row in `payload` JSON |
| Lesson seed narrative (provenance only) | `miniend/rules/lessons-<date>.md` (already 3 files) | narrative | **never parsed by a script**; diary, not a table |
| Rule cards (T1) | `miniend/rules/CATALOGUE-3cat-v1.csv` | data | 58 rows, done |
| Measurement registry (T3) | `miniend/rules/MEASUREMENT-REGISTRY-v1.csv` | data | to build (P0) |
| Instance rows (T4) | `miniend/rules/INSTANCE-TABLE-v1.csv` | data | **CSV only for now** — see trap below |
| Rule docs | `miniend/docs/rules/` | documentation | not data |
| Data rules | `miniend/rules/` | data | not documentation |

**The `lessons` vs `instances` trap (decided here):** `perf.db.lessons` is the **narrative**
table (`kind, rule_ids, text, source_block_seq, payload`) — a handful of authored claims per
session. T4 instance rows are a different grain (**one per trade, 40 for 11-26**). Pouring both
into one table yields 57 pseudo-lessons. So: `lessons` = authored claims; **T4 stays a CSV**
(`INSTANCE-TABLE-v1.csv`) until the pattern query is stable, then gets its own table
(`perf.db.instances`, same DDL pattern) — never a shared table.

**The lesson row template (freeze this, then the Markdown line renders from it):**

```
lesson_id, date, block_seq, trade_ref[], cluster, kind, rule_ids[], lesson_text,
A1..A4, B1..B4, C1..C4, outcome, verdict, recurrence_count, escalation_state, source
L-2026-11-26-01, 2026-11-26, 7, [3], FLIP-REFUSAL, lesson_candidate, [R-ENTRY-02,R-MGMT-04],
"Reason text (<=1 sentence)", …, MAE>MFE, VIOLATED, 1, open, trades_render+#7
```

`kind` accepts **only** the existing ladder: `observation → feedback → lesson_candidate
(OPEN, tally 1+) → lesson (learned | improved-on | drill-next) → rule (moves LAST)`.
Promotion is a gate, never automatic.

---

## 10. Pipeline map — who does what (Hermes vs free worker vs Bonsai vs owner)

**Measured rails (2026-12-18):**

| Rail | What it is | Trust boundary (measured) |
|---|---|---|
| **Bonsai 27B** — `agents/bonsai/dispatch_bonsai.py` (local, $0, `:8080`) | a FULL Hermes agent on a local model with all tools; brief = CONTRACT v4 | ✅ read-only measurement, single-file edits with each edit quoted line-by-line, additive writes, running a gate + pasting raw output, honest BLOCKED; ⛔ deletions, multi-file refactors in one brief, deciding *what* to change, judging success. `max_iterations 13` → a truncated run returns a partial report **not** success. `--workload bulk` (reasoning off) for mechanical filing; `--workload thinking` for reasoning. |
| **opencode free worker** — `oc-team.sh` / `opencode run --agent supervisor --model <free-slug>` | supervisor spawns its own workers; task brief → REVIEW | ✅ multi-file project work, stages/leaves; ⛔ live DB writes, golden re-baseline without evidence |
| **Main model (Hermes)** | coordinator | designs, verifies every artifact independently, decides order, never lets a child's PASS be the claim |
| **Owner** | stamps | breaking format changes, `--target live --stamp`, the open rulings |
| **Scripts (stages)** | compute/stamp/validate/render | mechanically determinist — no judgement |

**Delegation decision (owner 2026-12-18): the Bonsai opencode agent is the DEFAULT worker rail.**
Bonsai 27B (local, $0, `:8080`) is a capable model and is trusted; **opencode is the lighter
platform** — a Hermes sub-agent injects a large context into a small pool (slower, and it is
the bill), whereas an opencode `bonsai` run loads only the brief it is given (lean context by
design in `opencode.json`). No rail is wrong; **opencode-bonsai is the faster one** for the
same work. So: **Hermes writes the brief + the acceptance gate and verifies; the Bonsai
opencode agent does the work**; opencode free `supervisor`/`dex` workers are the fallback for
multi-file bursts. `delegate_task` (Hermes sub-agents) is not the rail for project work.
Bonsai never closes its own gate — same as every worker.

### 10.1 Build pipeline (who executes each step, in order)

| # | Step | Executor | Gate the step must print |
|---|---|---|---|
| 0 | `MEASUREMENT-REGISTRY-v1.csv` (T3) + `lesson-template.md` | **Hermes** (semantic judgement; too small to delegate) | registry parses; every facet unique; no `SOURCED` without SQL |
| 1 | baseline `pytest "TradingTools v2/tests" -q` | Bonsai opencode (`--agent bonsai`) | exit 0, raw output pasted |
| 2 | `facet_query.py` (leaf, read-only) | **Bonsai opencode** single-file brief (CONTRACT v4: quote anchors, scope one file) | 40 rows for 11-26; sum(pnl)=3518.60; `mae_usd` 40/40 non-null |
| 3 | `measure_facets` stage + `test_measure_facets_stage.py` | **Bonsai opencode** (stage + test, one brief); free `supervisor` as fallback | test exit 0; `verify` still PASS; 2 runs byte-identical |
| 4 | B1/B2/B3 SQL from `obv_mfi_1min` | **Bonsai opencode** read-only query script | values match hand-checked 5-bar fixture; no invented numbers |
| 5 | `commit_lessons` leaf (schema by Hermes, INSERT by worker) | Hermes schema → **Bonsai opencode** leaf | `lessons` count = 57; verdict on every row; re-run byte-identical |
| 6 | violation detector for 11-26/11-25/11-24 | **Bonsai opencode** + Hermes verifies | ≥1 violation row, or documented CLEAN reason |
| 7 | `fact_store` findings + `loop_state` LOOP-* gates | **Hermes** (only confirmed facts) | every fact has a reproducing query |
| — | **any** live DB write | **Hermes** (only via `--target live --stamp`, owner stamp) | census match printed |
| — | **any** golden re-baseline | **Hermes** (owner evidence) | recorded in BUILD_LOG |
| — | prose / verdict wording | **Bonsai opencode** (creative slot, $0) | owner confirms |

**The brief rules that make a free worker safe (from BONSAI_OPERATIONS §6–7, measured):**
quote every old→new edit; name the lines that must survive; never ask it to predict grep counts;
make the syntax/test command a literal command in the brief; ask for the boundary echo after a
deletion; degrade to `BLOCKED` on boundary mismatch. A truncated `max_iterations` run is
**suspect** — re-run or verify from disk, never treat as done.

### 10.2 Data loop map (from Grid CSV to query — who owns each box)

```
 [OWNER] Grid CSV export + scribe fragments
    │
    ▼
 [SCRIPT] parse ──► trades dicts ──► normalize ──► enrich (DuckDB ro) ──► segment_predictions
    │                                                                         │
 [SCRIPT] load_predictions ──► blocks (ses.blocks) ──► wrap_predictions ──────┤
    │                                                                         ▼
 [SCRIPT] commit ──► perf.db: trades · session_blocks · rule_violations · metrics · daily_sessions
    │                          (TEST copy; LIVE only with owner --stamp)
    ▼
 [HERMES] runs the tracer, reads the census, verifies GOLDEN PASS + verify stage
    │
    ▼
 [BONSAI/worker] measure_facets (reads committed rows + replaydata.duckdb, applies T3 registry)
    │
    ▼
 [FREE WORKER] commit_lessons ──► perf.db.lessons  (authored claims)   ┐
 [HERMES]      T4 rows ──────────► rules/INSTANCE-TABLE-v1.csv (CSV)   ┘  two grains, never one table
    │
    ▼
 [BONSAI] facet_query / GROUP BY ──► pattern counts
    │
    ▼
 [BONSAI local] prose wording + verdicts ──► [HERMES] report render ──► fact_store (confirmed only)
```

**Ownership by layer (one line, for the future):**

| Layer | Owner | Never |
|---|---|---|
| Numbers (trades, blocks, facets, costs) | **scripts only** | a model typing a number |
| Rules & definitions (T1 cards, T3 registry) | **Hermes**, owner stamps | a worker paraphrasing a definition |
| Leaves / stages / SQL | **Bonsai or opencode free worker**, Hermes verifies | a worker closing its own gate |
| Prose / verdict wording | **Bonsai local** | a script inventing meaning (RPT-4) |
| Live DB write / golden re-baseline | **Hermes only** + owner stamp | any subagent |
| Report format changes | **owner stamp** (errata process) | ad-hoc model edit |

---

## 10.3 The loop is the report loop, repeated for rules/lessons (owner, 2026-12-19)

The report half ALREADY runs this cycle: **owner gives a proposal/observation → main model
runs the scripts → main model sends that context to Bonsai → Bonsai fills the report parts
(templates it already owns: `scribe_pro_prompt.md` lesson/observation/prediction templates)
and runs any script left unrun or unclear → Hermes verifies the printed output.**
This plan follows the SAME loop for the rules/lessons half, one step further:

| Step | Report half (already built) | Rules/lessons half (this plan) |
|---|---|---|
| Owner proposes/observes | prediction / observation / note | lesson bullet in `lessons-2026-11-26.md` |
| Main model runs the scripts | 12-stage tracer → `perf.db` rows + renders | `facet_query.py`, `measure_facets`, `commit_lessons` → `perf.db.lessons` + T4 CSV |
| Main model → Bonsai context | scribe brief (inbox + locked read) | the facet worksheet (T3 registry + measured values) |
| Bonsai fills | block template, links/verdicts, `scribe_pro_prompt.md` | the lesson template rows (T4 line per trade/block), verdicts |
| Bonsai runs remaining scripts | `_raccoon_query.py` when the inbox lacks a number | `facet_query.py` / `measure_facets` when a value is missing |
| Hermes verifies | golden PASS + census | grep gate + row count + byte-identical re-run |

**Already in place from the report half (reuse, do not rebuild):** `scribe_pro_prompt.md`
lesson template (kind `learned` / `improved-on` / `drill-next`), `TEMPLATES.md` rung ladder
`observation → feedback → lesson_candidate → lesson → rule`, `report-format.md` RPT-7 role
map (main model passes verbatim + judges, Bonsai fills creative slots, scripts stamp numbers,
owner stamps), and the frozen `session_template.md` §8 Lessons is a filtered view.

## 10.4 Coverage of a full trading session — the 3 data types and what still needs a plan

The loop above is the *session cycle*. Mapped to the three data types (the owner's model):

| # | Data type | Template | Where it lives / goes | Status of the plan |
|---|---|---|---|---|
| 1 | **REPORT** | `miniend/trading_sessions/session_template.md` (frozen, 8 sections) | `trading_sessions/<date>/archive/<date>_NQ_day.md` + 3 renders | **DONE** — built, verified, documented; only needs §8 Lessons to read the lessons table (a filtered view, not new template work) |
| 2 | **LESSONS** | `miniend/docs/rules/lesson-template.md` (P0.2, 2026-12-19) + live block template `scribe_pro_prompt.md §lesson` | `miniend/rules/LESSONS-TABLE-v1.csv` → `perf.db.lessons` | **this plan's focus** — schema done; `commit_lessons` leaf + T4 rows = P4 |
| 3 | **RULES** | `miniend/rules/CATALOGUE-3cat-v1.csv` (T1, 58 rows, done) | `miniend/rules/` only — **NOT uploaded to the DB today** | **GAP: no load path exists.** No `perf.db.rules` table, no `upload_rules` step, no DDL. The owner said rules stay a file for now (format is old); **if** they are ever loaded it is a new table + one CSV→DB leaf, never a merge into `lessons` (the grain trap). |

### The 8-step cycle, each step with its actor and its script

```
1. owner gives a proposal / observation          → main model (session transcript)
2. main model runs the scripts                   → tracer stages, facet_query, measure_facets
3. main model sends that context to Bonsai       → the facet worksheet + block text (brief)
4. Bonsai fills the report parts + runs any      → scribe_pro_prompt.md templates; leftover
   script left unrun / unclear                      script = facet_query / _raccoon_query
5. owner sends the CSV of trades + proposal /    → upload_session.py (parse → ... → verify)
   conclusion for those trades
6. main model runs scripts + sends the           → the same as 2–3, now for the lessons half:
   deduction to Bonsai                              measure_facets → T4 rows
7. Bonsai updates report / rules / lesson        → lesson-template.md row + verdict
   depending on the feedback
8. repeat until the session is complete, then    → commit_lessons → perf.db.lessons;
   scripts conclude all files and upload to DB      upload_session --target live --stamp (owner)
```

**What is NOT yet clear / not yet planned (honest gaps, 2026-12-19):**
1. **RULES → DB: no plan at all.** There is no table, no DDL, no upload step. The owner said
   rules keep their file format for now; this plan doesn't cover loading them and shouldn't
   pretend to. If it's ever wanted: one new `perf.db.rules` table + one CSV→DB leaf, gated
   like `commit_lessons`.
2. **Feedback → Bonsai "update the lesson" is a WRITE to an existing row.** The report half
   never edits an existing row (blocks append, fragments append). For lessons the loop needs
   a `commit_lessons` with replace-by-`lesson_id` (idempotent), not append-only. Not yet
   written down as a requirement — added here.
3. **`perf.db.lessons` schema vs the lesson row:** DB columns are
   `session_id, kind, rule_ids, text, source_block_seq, payload, schema_version` — the
   25-col row lives in `payload` JSON; `rule_ids` is a text list. The `commit_lessons`
   brief must map row → these columns (no new columns, no migration).
4. **"Conclude the files" step** = the existing 12-stage tracer + `commit` + `verify`; the
   only new bits are `measure_facets` and `commit_lessons`. No new orchestrator.
5. **Rule violations for 11-26**: P5 (build a detector run) — 0 rows today, not a re-run.

## 11. Are we ready to build? — YES (P0 done 2026-12-19; D1–D3 stamped)

**Prerequisites (all cheap, none blocking P0):**
1. `R-MISTAKE-04` ET/UTC ruling (else that facet stays `BLOCKED`).
2. Promotion bar ruling (default 3 clean instances / TEMP 2 sessions — confirm or override).
3. `measure_facets` placement: post-run tool first, stage 13 later (recommended).

**Stamped by the owner 2026-12-19: D1 = UTC conversion applied; D2 = 3 clean instances across
dates (TEMP rules keep 2 sessions); D3 = `measure_facets` is a post-run read-only tool first,
stage 13 only if it ever has to be golden-guarded.** The three items above are closed; the
build is unblocked (see `LOOP-DECISIONS.md`).

**Worker rule (the same one the report half already runs on):** the main model runs the
scripts and produces the context; Bonsai fills the creative/interpretive slots from that
context and runs any script left unrun or unclear. Every step above has its gate printed in
the same table for that reason — the brief and the acceptance gate exist before dispatch.

**Also decided:** the report template is frozen and stays; add only the lesson template.


---

## 12. Debated issues — proposal + recommendation (owner stamps the final word)

Each item: the debate → **recommendation** → why → what it costs if wrong.

### 12.1 `R-MISTAKE-04` ">20:30 ET" vs UTC-literal — **RECOMMEND: treat it as 00:30 UTC (literal conversion, flagged), not a silent edit**
- The rule text is an ET wall-clock time written in a v1-era document; the project runs UTC-literal everywhere (RPT-1).
- **Proposal:** keep the rule text **verbatim** in `CATALOGUE-3cat-v1.csv`, and in the T3 registry give the facet two aligned values:
  `A1.late` = `clock >= 00:30 UTC` (that is 20:30 ET) **and** the source string `">20:30 ET"` recorded as the original.
  Flag the facet `BLOCKED` in the registry until the owner stamps ONE of: (a) 00:30 UTC is the intended reading, (b) the rule is retired as v1-only, (c) rewrite the rule text to a UTC time you choose.
- Why not just convert silently: the project's own convention forbids silent conversion (`COVERAGE-AUDIT` + RPT-1). Why not freeze forever: the rule is testable today and the loop cannot close `A1` without a number.
- **My recommendation: (a) 00:30 UTC**, recorded in the registry with a `note = "et_literal_20:30_et"`. If wrong, one row flips; nothing else changes.

### 12.2 Promotion bar (3 clean instances vs 2 sessions) — **RECOMMEND: one bar, 3 clean instances; TEMP rules keep 2 sessions**
- Two bars exist because OBV rules were written with a 3-example bar and TEMP rules with a 2-session bar; the catalogue already says "pick one".
- **Proposal:** `lessons.kind = 'lesson'` requires **3 clean instances** (`verdict = COMPLIED` or an explicit `CLEAN` measurement) across **dates** — a "clean instance" is an instance row in T4, not a session. TEMP rules keep 2 sessions until they are rewritten.
- Why: a bar that differs per rule family is untestable by a query; 3 instances across dates is what the templates already call "graduated". Cost if wrong: one number in the registry.

### 12.3 `measure_facets` — **RECOMMEND: post-run tool first, stage 13 later (not in `STAGE_ORDER` for now)**
- The tracer's golden SHAs hash **trade dicts**; a stage that only reads committed rows and writes `lessons`/CSV does not need to be in the golden path.
- **Proposal:** `scripts/core/measure_facets.py` (or `etl/trades_report/measure_facets.py`) is a standalone read-only tool. Add it to `STAGE_ORDER` only if the golden gate must guard it (i.e. if it ever writes into trade dicts — it must not).
- Why: building it into the stage order before it is settled risks breaking the one gate that protects the pipeline; the tool reads committed rows so it cannot be wrong about the data it sees. Cost if wrong: promote it to stage 13 = one registry line + one test.

### 12.4 Who runs the loop each day — **RECOMMEND: the Bonsai opencode agent (free, local) runs it; Hermes verifies the printed output**
- This is the owner's direction and the rail facts support it: Bonsai is already an opencode worker (`opencode.json` `agents.bonsai`, `model: bonsai-local/bonsai-27b`, `:8080`, reasoning xhigh) and opencode is the lighter platform (Hermes injects a lot of context into a small pool → slower).
- **Proposal:** daily loop = **one `opencode run --agent bonsai`** (or `--agent supervisor` with Bonsai as primary) that runs the tracer command, reads the census, and prints the gate lines. Hermes reads the printed lines and does the read-back; **live DB writes and golden re-baselines stay Hermes-only + owner stamp**.
- Why: Bonsai loads only the brief it is given (lean context by design in `opencode.json`), so the same work is faster and costs $0. The guard is the same as everywhere: the brief names the acceptance command, the worker prints raw output, Hermes can re-run it independently. Cost if wrong: the loop falls back to Hermes directly — one command, no code changes.

### 12.5 Remaining standing answers (unchanged, now stamped as recommendations)
- **Round-number levels**: optional A3 per LIQ-05 (on-demand only). No build.
- **U9/U14/U15**: stay `OPEN` facets. Cells exist, actions unproven.
- **Owner stamp for live**: unchanged — `--target live --stamp` only, census must match.

**Status (2026-12-19): D1, D2 and D3 are stamped by the owner — see `LOOP-DECISIONS.md`.
P0–P6 are unblocked.**

---

## 13. Answers to the standing questions (so v2 has no dangling loops)

- **Promotion bar**: keep both bars **until** a measurement decides. Default `3 clean instances`
  (the stricter one); TEMP's 2-session bar applies only to TEMP rules. Record the ruling in the
  registry's `status` column, not in prose.
- **R-MISTAKE-04 ">20:30 ET"**: CLOSED 2026-12-19 — the owner ordered UTC-only: the threshold is
  now `00:30 UTC` in the rule text, the ET string is deleted (no conversion record kept).
- **Round-number levels**: optional A3 per LIQ-05 (on-demand only). No build.
- **U9/U14/U15**: stay `OPEN` facets. Cells exist, actions unproven.

---

## 14. Risks & mitigations

| Risk | Mitigation |
|---|---|
| Markdown regex parsing drifts from the render | never parse markdown for numbers; only `perf.db` + DuckDB. The one exception is reading block text for C-facets, and that is a manual/hand tag. |
| 13/40 unlinked trades quietly disappear | `UNLINKED` is a first-class verdict; the pattern query reports the denominator (27/40 = 67.5% linked). |
| A metric changes definition | registry row is versioned; finding carries `valid_from`; a changed threshold = new row `A2.tempo@v2`, old kept. |
| New stage breaks the golden gate | every stage runs the existing golden; `verify` stage is the 5-check gate and stops the run on failure. |
| Another agent reads v1's 25-row claim as true | v1 archived as `PLAN-v1-draft.md`, this file is the only live plan. |

---

## 14.1 Open gaps and how this plan closes them (2026-12-19)

| # | Gap | Status | Closure |
|---|---|---|---|
| 1 | RULES → DB | **by design: rules stay files** (3 files, old format) — no `perf.db.rules`, no `upload_rules` | nothing to close; recorded so nobody adds it later without a decision |
| 2 | `commit_lessons` edits an existing row (step 7 = update, not append) | requirement added | idempotent replace-by-`lesson_id` in `commit_lessons` (not append) |
| 3 | row → DB column map | documented §10.4 #3 | 25-col row in `payload` JSON; `rule_ids` text; `source_block_seq` int; `schema_version` 1 |
| 4 | `facet_query.py` early write should use 6 SOURCED facets; `A1.late` = 00:30 UTC | fixed | registry row `A1.late` SOURCED; gate re-run to confirm |
| 5 | 11-26 only | stamped D10 | all gates filter `session_id='2026-11-26_NQ'` |
| 6 | P5 violation detector (0 rows for 11-26) | still OPEN, P5 | build a detector run — not a re-run (kept out of P1–P4) |
| 7 | `measure_facets` OPEN facets whose formula is under-specified (A3 levels, B4 stage) | open | value `?`, never a guess; documented in the facet `status` |

**Remaining uncertainty after P1–P4 (honest):** the loop will work for 11-26 with `lessons`
populated for authored claims and T4 CSV as the per-trade grain; what is still *unproven* is
(a) the P5 violation detector's precision (its rows drive `verdict`), (b) the A2/A3/B4 facets
whose definitions need a hand-checked fixture, and (c) live `--target live --stamp` promotion
(owner stamp, not a build). None of those blocks the prototype: after P1–P4 the 11-26 report +
lessons row + T4 CSV + `lessons` table writer all exist, and the next session repeats the loop
with no new code.

## 15. Immediate next step

**2026-12-19: P0 done, P1–P4 dispatched to the opencode team (supervisor).** P0 artefacts on disk:
`MEASUREMENT-REGISTRY-v1.csv` (17 rows, 6 SOURCED) + `docs/rules/lesson-template.md`.
P1 = `scripts/core/facet_query.py`; P2 = `scripts/core/measure_facets.py`;
P3 = B1–B4 from `obv_mfi_1min`; P4 = `T4 CSV` + `commit_lessons`.
```bash
E:/1TradingApp/.venv/Scripts/python.exe -m pytest "TradingTools v2/tests" -q   # 3 pre-existing
# failures in tests/test_foundation.py (not ours) — the baseline is documented, not green
```

After P0: run `facet_query` for the `SOURCED` rows and check the 40-row / +3518.60 gate.

---

*End of PLAN v2. v1 is kept beside it as `PLAN-v1-draft.md`.*
