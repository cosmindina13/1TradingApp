# LOOP FIRST BUILD — P0 + P1 exact slice (ready to execute)

> Status: **BUILD COMPLETE 2026-12-19** — P0, P1, P2, P3, P4, P4b (lesson sheets v2),
> P4c (EOD + upload pair) all DONE and verified on 2026-11-26. Session CLOSED,
> upload-ready (owner stamp pending). This file stays as the build record; the live
> operator guide is `miniend/docs/rules/RULES-LESSONS-OPERATOR.md`.
> Remaining peripherals: `miniend/trading_sessions/plans/NEXT-LOOP-PERIPHERALS-2026-12-20.md`.
> Do not improvise around it: every path and gate below is measured.

## P0 — the two planning artefacts (Hermes, no worker)

### P0.1 `miniend/rules/MEASUREMENT-REGISTRY-v1.csv` — **DONE 2026-12-19** (18 rows, 6 SOURCED, `A1.late` SOURCED 00:30 UTC)
Columns: `facet,definition,sql_or_formula,source_table,resolution,status,note`

Rows (16, as drafted in PLAN.md §3.2):
A1.window, A2.tempo, A3.location, A4.legs, B1.agreement, B2.volume, B3.exhaustion, B4.stage,
C1.intent, C2.position, C3.self, C4.risk, D.mae_mfe_ratio, D.duration, D.exit_quality,
D.direction_call_rate.

- `status` ∈ `SOURCED` (column exists today) | `OPEN` (needs a query) | `BLOCKED` (owner ruling).
- `SOURCED` today: `C2.position`, `D.mae_mfe_ratio`, `D.duration`, `D.exit_quality` — all four are
  **columns in `trades`** (`mae_usd`, `mfe_usd`, `duration_sec`, `exit_timing_quality` +
  `potential_*`, `max_adverse_2min`), measured 40/40 non-null for 2026-11-26.
- `A1.late` = `BLOCKED` until D1 is stamped (do not write 00:30 UTC into it as fact).
- Acceptance: the CSV parses; every `facet` is unique; no `SOURCED` row has an empty
  `sql_or_formula`.

### P0.2 `miniend/docs/rules/lesson-template.md` — **DONE 2026-12-19** (row schema, Markdown line, kind ladder, 11-26 example)
- The lesson row schema (PLAN.md §9) + the single Markdown line it renders to.
- `kind` accepts only: `observation | feedback | lesson_candidate | lesson | rule`
  (`lesson` sub-kinds: `learned | improved-on | drill-next`).
- Empty `kind` or a free-text kind = invalid (the script rejects it).
- Acceptance: the file exists, names the `kind` ladder, and the row example matches the schema.

## P1 — `facet_query.py` (Bonsai opencode — one leaf, read-only)

- Path: `TradingTools v2/scripts/core/facet_query.py` (the free slot; no golden risk).
- Scope: read `perf.db` read-only; `--facet <name>` prints a table; `--session <date>` filter;
  `--group-by <facet>` prints counts. Only the four `SOURCED` facets are required for P1.
- Must NOT: write any file, touch `trades`, or import the tracer.
- Acceptance (the brief carries these literally):

```bash
PY="E:/1TradingApp/.venv/Scripts/python.exe"
"$PY" "TradingTools v2/scripts/core/facet_query.py" --facet D.mae_mfe_ratio --session 2026-11-26 | wc -l   # 40 rows
"$PY" "TradingTools v2/scripts/core/facet_query.py" --facet D.mae_mfe_ratio --session 2026-11-26 | tail -1   # sum(pnl)=3518.60
```

## What happens after P1
P2 `measure_facets` (Clocked facets A1/A2/A3 read from `bars_1min`) — a post-run read-only tool
(PLAN.md §12.3, awaiting D3). Then P3 B1–B4 from `obv_mfi_1min`, P4 `commit_lessons` + T4 rows,
P5 violation detector, P6 fact_store + loop_state gates.

## STATUS — P4c (2026-12-19, owner-stamp pending)

P4b DONE · P4c DONE · session 2026-11-26 = CLOSED (upload-ready, owner stamp pending)
