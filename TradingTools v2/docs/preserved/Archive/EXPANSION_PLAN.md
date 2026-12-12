# Scribe expansion plan — Part 2/4 (planning, 2026-12-10)

Status: PLAN (Part 2/4 complete, 2026-12-10). No code changed. Canonical-home
decision resolved (§4.1); §§4.2–4.4 open. Next: Part 3 (§7).

## 0. How scribe_v1 works today (measured, not assumed)

`scribe_pro.py` (16.7 KB, plus 2 `.bak` files) — one module, four modes:

| Mode | Path | Who does what |
|---|---|---|
| `--raw "<prediction>"` | `raw_brief()` :203 | Bonsai queries locked bars (`_raccoon_query`), formats prediction from `scribe_pro_prompt.md` templates, files it |
| `--inbox <md>` | `brief()` :242 | Hermes' verified deductions are filed verbatim-ish; Bonsai transcribes |
| `--auto-grid` | `auto_grid()` :114 | Python dedupes CSV rows by trade number; stages only new rows; Bonsai formats table rows |
| `--probe/--start-only` | `probe()` :46, `ensure_server()` :66 | Server health/fingerprint (`b12178-03ec60072`), 68K q4_0 profile |

Plus fragment staging (`fragment_dir/path/directive` :79–97, added Dec 8) and the
legacy v0 JSON bridge `scribe_bridge.py` (README: reference/debug only, PRO does
not use it). Guarantees enforced in Python: dedupe, `--lock` no-future-bars,
one-file write, `--dry-run` brief inspection, byte-stable templates. Known gaps
are already listed in `LIMITATIONS.md` items 1–6 (date filter is prose, dedupe
key = trade number, state dotfiles beside module, **no DB integration by
design**, prompt-level tool budget, manual review cadence).

Raw input (measured): NinjaTrader Grid CSV, 23 columns incl. `MAE`, `MFE`,
`ETD` already computed by NT; rows arrive reverse-chronological with shared
exits (11-26 sample: trades 14/13/12 all exit 10:17:52).

## 1. The “finally some quality” chain today

All in `TradingTools/etl/trades_report/`, all small, all Aug–Sep 2026:

```
parse_grid_csv.py      Grid CSV -> enriched JSON (LEGACY: applies a -1h 'BST->UTC' shift — WRONG, see trap; csv_to_index_md is the one parser and keeps UTC as-is)
csv_to_index_md.py     (39 KB) CSV -> enrich_exit_quality -> merge into Trading_Index.md
                       fingerprint-matched, preserves manual grades/notes/patterns
                       --commit shortcut also writes DB
migrate_index_md.py    Trading_Index.md -> JSON (incl. manual grades/rules) -> enrich
commit_trades.py       reviewed JSON -> perf.db (trades, violations, patterns, sessions)
review_trades.py       (exists, unmentioned) -> reviewed_trades.json = the review gate
```

JSON appears **twice** with two schemas (parse output, migrate output).
In v2 this chain is already partially absorbed: P0.2 DONE (“one CSV parser
only: csv_to_index_md”), P1.1 DONE (keepers copied). Copies now live under
`TradingTools v2/etl/trades_report/` and `TradingTools v2/scripts/`.

## 2. Answers to the planning questions

### Q1. Is this a good idea? — Yes.
11-26 was hand-built and burned paid-model tokens keeping tables ordered
(owner statement). v1 already proves the division of labour: measured turn
savings (`OPERATING.md` §0), Python-owned guarantees, Bonsai transcription.
Formatting/ordering/arithmetic is exactly the deterministic work scripts must
own; free text is what Bonsai is for. Risk is bounded: new pipeline builds
**beside** live scribe, v1 modes stay untouched until replacement is proven.

### Q2. Restructure scribe? — Yes, but break along existing seams, later.
The module is small (~290 lines) and already separable by function:
probe/server, brief builders (`raw_brief`, `brief`, `auto_grid`), fragment
staging, dispatch (in `main`), templates (external `.md`). Split into modules
per mode behind an unchanged CLI facade (`--raw/--inbox/--auto-grid/--probe`
signatures identical) so the live-trading workflow cannot tell the difference.
Retire `scribe_bridge.py` v0 in the same pass (unused by PRO).

### Q3. Scripts edit data maximally, Bonsai creative only? — Yes, that is the design.
- Script-owned: CSV parse (UTC as-is, no conversion), dedupe (keyed `(Entry time, Entry price)`
  per LIMITATIONS #2, fixing the trade-number weakness), date filter in Python
  (LIMITATIONS #1), chronological ordering, table rows, subtotals, session
  summary P&L check vs `Cum. net profit`, MAE/MFE/ETD ratios from CSV fields,
  exit-quality enrichment from 15-sec bars (existing `enrich_exit_quality`).
- Bonsai-owned (creative slots only): description, prediction text, verdict,
  lesson, pattern tags — filled into byte-stable templates, exactly as
  `scribe_pro_prompt.md` works today.
- Hermes/main-owned: deductions, bias/target/risk judgement (unchanged hard rule).

### Q4. JSON before DB — necessary or archaic? — Both, split it.
- **Archaic:** JSON as mid-chain transport. `parse_grid_csv` JSON output and
  `migrate_index_md` JSON feed the same DB through two schemas; the MD->JSON
  hop exists only because Trading_Index.md became the de-facto source of truth.
  Remove JSON from the CSV->template leg: scripts pass dicts in memory.
- **Necessary:** ONE JSON review artifact immediately before `commit_trades.py`
  (`reviewed_trades.json`). That is the trust boundary LIMITATIONS #4 defends:
  Bonsai-filled grades/rules are reviewed before they reach perf.db, and
  `commit_trades.py --replace` stays a deliberate human/Hermes act.
- Deprecate `csv_to_index_md.py --commit` (bypasses review). Keep `--dry-run`.

### Q5. Break scribe first or introduce scripts first? — Scripts first.
1. Extract formatting functions from `csv_to_index_md.py` (`format_trade_row`,
   `write_index_md`, fingerprint/merge) into a template builder; prove it by
   regenerating the 11-26 trade tables from its Grid CSV and diffing against
   the hand-built report (verification ladder: trade numbers unique, summary
   P&L == CSV `Cum. net profit`).
2. Wire `auto_grid()` to stage **pre-formatted rows** (script-built) instead of
   raw CSV rows; Bonsai inserts + annotates.
3. Only then split `scribe_pro.py` into modules along the new stage boundaries.
Breaking scribe first buys nothing user-visible and risks the live workflow.

### Q6. Delegation model? — Main/script activates; Bonsai annotates. Hybrid by mode.
- `--auto-grid` / `--inbox`: deterministic scripts run **before** dispatch,
  Python-side (as dedupe/lock already do). Bonsai receives the built template +
  text to fill; 3-tool-call budget preserved. Bonsai choosing scripts ad hoc is
  non-deterministic, spends its context on mechanics, and re-opens tool-drift
  risk (LIMITATIONS #5) for zero gain.
- `--raw`: unchanged — Bonsai's locked-bar query (`_raccoon_query`) via terminal
  tools *is* perception, not mechanics; that stays Bonsai-side by design.

Step/error accounting (owner challenge, 2026-12-10): a Python-side script run is
one subprocess inside `scribe_pro.py` (~0.1–2 s, zero model turns) before the
unchanged Bonsai dispatch. The same script run Bonsai-side costs one full 27B
turn per invocation inside its 3-tool-call budget, plus a turn per error/retry
interpretation — and a mid-chain failure can leave a partial filing, which the
Python-side path cannot (fail fast, no dispatch, rerun is free). Rule: scripts
whose *output text* Bonsai must read creatively stay Bonsai-side (`--raw`);
scripts whose output is a *file/template* Bonsai only fills run Python-side.

## 3. Proposed target chain

```
Grid CSV ──parse_grid_csv (one parser, in-memory dicts)──┐
15-sec bars ──enrich_exit_quality───────────────────────┤
                                                         ▼
                              template builder (extracted from csv_to_index_md)
                              ordering, rows, subtotals, summary ══╗
                                                                       ▼
                              session MD template ──► scribe (module per mode)
                              Bonsai fills creative slots only ──────┘
                                                                       ▼
                              migrate_index_md (filled MD -> reviewed JSON)  [review gate]
                                                                       ▼
                              commit_trades.py ──► perf.db
```

## 4. Open decisions (§6 for owner)

1. **Canonical home — RESOLVED 2026-12-10:** build new scripts directly in
   `TradingTools v2/` (etl/trades_report + scripts). Nothing new is built in
   miniend to be thrown away; miniend originals remain as V1 archive and are
   removed only once the v2 version proves out.
2. Trading_Index.md fate: generated template (this plan) vs human-edited index.
   If generated, manual grades live in the filled session MD + reviewed JSON.
3. `windows/` vs `pipeline/` duplication (v2 issue #12) — untouched by this plan;
   template builder must not care which tree it reads.
4. LIMITATIONS #1/#2/#3 fixes ride along with the auto-grid rewrite (Python date
   filter, `(Entry time, Entry price)` dedupe key, state files to `.scribe/`).

## 5. Acceptance for the eventual build (not now)

- Template builder regenerates 11-26 tables from its CSV; diff clean on trade
  rows + summary P&L.
- `--auto-grid --dry-run` shows pre-formatted rows; repeat run is a free no-op.
- `--probe` fingerprint unchanged; `py_compile` clean; one-line-per-trade grep.

## 6. Phased build sequence (after Part 3 inventory)

| Phase | Work | Acceptance |
|---|---|---|
| A | Extract formatting from `csv_to_index_md.py` into template builder (in v2) | Regenerates 11-26 tables; P&L diff clean |
| B | Wire `--auto-grid` to stage pre-formatted rows; Python date filter + `(Entry time, Entry price)` dedupe (LIMITATIONS #1/#2) | `--dry-run` shows built rows; repeat = free no-op |
| C | Split `scribe_pro.py` per mode behind unchanged CLI; retire `scribe_bridge.py` (Q2) | All 4 modes behave identically; fingerprint unchanged |
| D | Single-parser chain: JSON out of the CSV leg, one reviewed JSON before commit; deprecate `csv_to_index_md --commit` (Q4) | Reviewed artifact = only JSON in chain |
| E | Remove miniend originals once v2 proven (owner rule, §4.1) | v2 end-to-end run reproduces 11-26 session |

## 7. Part 3 iteration 1 — templates (chase origins) + automation inventory

Source: `miniend/scripts/Notes.md` lines 74–190 (owner first pass, half-considered).
Rule for every template change: **edit the origin once**, never the generated
instances — reports regenerate from origins, so instance edits come back.

### 7.1 The 3 templates and their origins

| # | Template | Origin(s) to edit | Changes wanted (Notes) |
|---|---|---|---|
| T1 | Scribe block templates (observation / prediction / trade / lesson) | `scribe_v1/scribe_pro_prompt.md` — single origin, read at `scribe_pro.py:205,243` (+ v2 copies) | Prediction ≤10 → ≤15 words; remove rationale support-level filler (26,300/26,200 type); Observation: Window falls back to main sections (7–9am, 9–10am…), Lock written as range `07:07–07:13 (6 trades)`; add multi-trade feedback variant for N/A-time observations; Window/Lock/Source never empty (enforce in brief builder, not prose) |
| T2 | Trade feedback model | `TradingWorkflow/trade-analysis.md` (16 KB) — Session Logging Protocol + Analysis Levels; the model old Feedback reports were generated from | New model *is* the foundation (Notes:77): per-trade Analysis + Raccoon Feedback sections redefined here, then report template (T3) consumes it |
| T3 | Session report (11-26 format) | `scripts/testing_trading-11_26/template_NQ_EU_session.md` (+ v2 pipeline copies) for structure; `session_startup.py` (to be replaced) for Pre-Session block; MID skeleton `2026-08-10_NQ_MID.md` is the older sibling — do not resurrect from it | Pre-Session keepers only (overnight range, startup price, VWAP open, key levels, stored sentiment); drop Regime/Round numbers/Bars verified (already removed from generator today); Phase Schedule from section events ≤14:30 UTC; carried-forward rules → DB + Lessons Learned, not day-to-day pass-along |

V2 also carries `SECTION_TEMPLATE.md`, `default template of questions.md`, and
`SCRIBE_FRAGMENT_PATCH.md` — same rule applies when their turn comes; the 3
above are the ones this iteration touches.

### 7.2 Automation inventory (candidate datasets)

Difficulty: E=easy (data already computed/stored), M=medium (new calc from
existing bars), H=hard (needs new data or definitions). Trigger: **B**atch at
report assembly (template-build time, Python-side per Q6) vs **S**cribe-import
(data-triggered). Recommendation: Batch for all measurements — scribe triggers
stay perception-only (`--raw`), consistent with §2/Q6 cost accounting.

| Dataset | Source data | Script | Diff. | Trigger |
|---|---|---|---|---|
| Overnight range, startup price, VWAP@open | `query_overnight_hl`, latest bar, `query_vwap_at` in `_raccoon_query.py` | dissect query fns into library (§7.3) | E | B |
| Sentiment (stored) | `news_sentiment.duckdb` daily rows | read-only lookup | E | B |
| Key levels (targeted, not round-number filler) | swing H/L from bars | new level finder; DB-checkable | M | B |
| Phase Schedule ≤14:30, major+custom events only | section event definitions in `scripts/sections/*/event_data` | schedule extractor | E–M | B |
| Carried-forward rules → DB | doctrine store (new/perf.db) | rules writer + Lessons reader | M (schema decision) | B |
| MAE / MFE / ETD per trade (+ ratios) | already in Grid CSV columns | pass-through + derived ratios | E | B |
| What-Actually-Happened core (path order, pushback, time-to-MAE, hold-in-chop…) | 15-sec bars around entry/exit | measurement pack per `WHAT_ACTUALLY_HAPPENED_measurements.md` (24 deduped; scriptable core ~15) | M | B |
| Bar Delta / push-to-resistance measurements (Notes:144) | bars (delta derivation TBD — depth cols are constant per S6 audit) | delta calc definition needed first | H | B |
| MFI/OBV 15s, averaged 1–2 min (Notes:123) | 15-sec bars via `query_bars_raw` | indicator calc in dissected query lib | M | B (also `--raw` perception) |
| Repeat-rule flags (MAE>MFE list, held-chop, chased-at-high) | trade rows + measurements above | flag generator feeding What-to-Improve | M | B |
| What You Did Right / verdicts / patterns | creative | Bonsai slots (owner: not definable yet — defer definitions) | — | Scribe |
| Lessons Improved-on (region-targeted repeat rules) | rules DB × section/region | counter by region; rules under revision — no rule edits yet | M | B |

### 7.3 `_raccoon_query.py` dissection (this stage)

Today: CLI printing bar tables (`query_bars`, `query_bars_raw(+extra_cols)`,
`query_hourly`, `query_vwap_at`, `query_latest_vwap`, `query_overnight_hl`,
`query_yesterday_hl`, `query_peak_vol`, `query_hourly_vol`, `run_bar_table`,
`run_digestion_check`, `run_hourly_check`, `run_mid_setup`) over one DuckDB
connection. Dissect into a query library: same functions return rows/dicts
instead of printing; CLI becomes a thin wrapper (scribe `--raw` keeps working);
measurement scripts (§7.2) import the library. Keep `_raccoon_query.py` name/
CLI during transition — scribe_pro depends on it (owner decision, Part 1).

### 7.4 Open questions for owner

1. Delta definition (Notes:144): which delta — cumulative volume delta from
   15-sec bars, or depth imbalance? Data may not contain true delta; define
   before any script is promised.
2. Key-levels definition: swing-based only, or also prior-day H/L + overnight
   extremes (already queried)? No round-number levels (owner rule today).
3. Carried-forward rules DB: new table where — perf.db or a doctrine file the
   rules-revision work owns? Do not build schema until rules revision lands.
4. T2→T3 order: rewrite `trade-analysis.md` model first, then propagate into
   the 11-26 template? (Recommended: yes — T2 is the foundation per Notes:77.)
