# Master build plan — old version → one place → CSV-to-DB pipeline (2026-12-10)

Status: PLAN ONLY. No code, data, or templates changed by this document.
Owner context: STATUS.md Part 2/4 + Notes.md Part 3 iteration 1 +
`scribe_v1/EXPANSION_PLAN.md` (Part 2 record, §§0–7).

**One-place principle:** canonical home is `TradingTools v2/` (resolved
2026-12-10). V1 stays as untouched archive until the v2 version proves out;
miniend originals are removed only at the final delete gate. Rules move
**last** (~4 files, §0.5).

## 0. Measured inventory (2026-12-10 census)

### 0.1 Report variations (all generations)

| Generation | Files | Count |
|---|---|---|
| Feedback / live era | `Feedback/2026-07-27_Session_Live{,_0815}.md`, `2026-07-28_NQ_Session{1,2}.md`, `2026-07-28_Session_Summary.md`, `2026-08-03_NQ_{EU,MID,US}.md`, `2026-08-07_NQ_Session1.md` | 9 |
| Index era (Trading sessons) | `2026-08-010_NQ_US.md` *(filename typo is real)*, `2026-08-10_NQ_{EU,MID}.md`, `2026-11-26.md` | 4 |
| Index itself | `Trading sessons/Trading_Index.md` | 1 |
| Templates/skeletons | `Feedback/(-2026-08-03_NQ_template.md`, `temp-2026-08-02_NQ_Session GenTemplate .md`, MID skeleton, `testing_trading-11_26/template_NQ_EU_session.md` | 4 |

Non-report docs in sessons (OpeningUS, event-list, classifier plan/status,
patterns file) were retired from live connections 2026-12-10 (Part 1) — they
stay in the V1 archive, they do not move.

### 0.2 Analysed data already extracted from the reports

- `testing_trading-11_26/WHAT_ACTUALLY_HAPPENED_measurements.md` — 24 deduped
  measurements from 100 bullets across the Feedback trio + MID template
- `testing_trading-11_26/FORMAT_FILTER_2026-08-10_vs_2026-11-26.md` — old-vs-new
  format verdict (imports: Risk plan, Scenario table, Rules checked, PARTIAL,
  capture rate, Rules-to-drill)
  - `Trading sessons/` event_data + findings in v2 copies (normalized JSON)
- v2 `scripts/sections/*/event_data` + `scripts/pipeline/*/findings` (copied)
- perf.db trade records (see 0.4)

### 0.3 Scripts (foundation chain, all in v2 already copied P1.1 DONE)

`etl/trades_report/`: `parse_grid_csv.py`, `csv_to_index_md.py` (39 KB, the
formatting prototype), `migrate_index_md.py`, `commit_trades.py`,
`review_trades.py`, `create_trades_schema.py`, `session_aggregator/display/
queries.py`. Plus `scribe_v1/scribe_pro.py` (+ bridge to retire),
`_raccoon_query.py` (to dissect, EXPANSION_PLAN §7.3), `session_startup.py`
(keep name, replace contents).

### 0.4 Databases

| DB | V1 | V2 copy |
|---|---|---|
| replaydata.duckdb (392M) | `TradingTools/data/` | `v2/data/duckdb/` (Dec 8) |
| historicaldata.duckdb (12M) | same | same |
| global_processed.duckdb (20M) | same | same |
| news_sentiment.duckdb (780K) | same, daily-updated | copy Dec 8 (stale — re-copy at bulk time) |
| perf.db (372K, Sep 6) | same | 432K Dec 8/9 — partial population (484 trades measured) |

### 0.5 Rules (LAST, ~4 files)

`TradingWorkflow/TradingRuleBook.md`, `TradingRuleBook-index.md`,
`OBV_MFI_RuleBook.md`, `trade-analysis.md` (feedback model, rules-adjacent).
Rules are under revision — nothing in this plan edits rule *content*.

### 0.6 V2 gate state (measured `_loop/loop_state.py --list`)

11/16 DONE (P0.1–P0.3, P1.1–P1.3, P2.1, P2.2, P2.4, P3.3, P4.1).
HOLD: **P2.3** corpus migration + **P3.1** fills census — both blocked on
issue #13, *your formal trade format*; **P3.2** evidence→DB (your hold);
**P3.4** render (needs P3.1); **P4.2** delete gate (rollback unproven +
~77-plan-gate coverage audit owed).

## 1. Define ONE format covering all variations (the key unlock)

This is the “formal trade format” gates P2.3/P3.1 wait for. Build it as a
union, generation by generation — nothing any generation captured is lost:

| Source generation | Contributes to the one format |
|---|---|
| Feedback era | Per-trade Analysis questions, Raccoon Feedback verdicts, What-Actually-Happened measurements |
| Index era | Trade table rows, manual grades/notes/patterns preservation, session suffix derivation (EU/MID/US) |
| MID template | Pre-commit discipline: Risk plan, Rules checked, capture rate, Rules-to-drill, measurement tracker |
| 11-26 canonical | Pre-Session keepers (§7.1 T3), Prediction/Observation blocks, Session Summary |
| V2 P3.3 frozen | 8-section template + 32-rule namespace (already frozen — the one format must land *inside* it, not beside it) |

Edit origins only (EXPANSION_PLAN §7.1): T2 `trade-analysis.md` model first,
then T3 session template, then T1 scribe prompts. **Owner sign-off on this
format is the single decision that unblocks P2.3 + P3.1.**

## 2. Full pipeline CSV → DB (scripts involved, in order)

```
NinjaTrader Grid CSV (23 cols, MAE/MFE/ETD included)
  │ 1 csv_to_index_md.py       ONE parser (P0.2 DONE): UTC as-is (NO conversion), dicts in memory (no JSON leg)
  │ 2 _raccoon_query lib       dissected query fns: overnight/VWAP/levels, 15-sec enrichment,
  │                             exit-quality (extracted enrich_exit_quality from csv_to_index_md)
  │ 3 template builder         extracted formatting (format_trade_row etc.): ordering, rows,
  │                             subtotals, summary — the one format (§1)
  │ 4 scribe (per mode)        Bonsai fills creative slots only; script-verified facts pass through
  │ 5 migrate_index_md.py      filled session MD → reviewed_trades.json   [REVIEW GATE]
  │ 6 commit_trades.py         reviewed JSON → perf.db (--replace = idempotent per session)
  └ 7 evidence mirror (S3)     normalized JSON → v2 duckdb (P3.2, when owner lifts hold)
```

JSON survives only at step 5 (review gate, EXPANSION_PLAN Q4). The
`csv_to_index_md --commit` shortcut is deprecated (bypasses the gate).

## 3. Getting the data into the DB (nothing exists yet — it is not hard)

Method, in order, sample-first (owner rule: sample slice per script group
until the pipeline proves out, bulk at the end):

1. **Golden session:** 11-26 — the only session with CSV + hand-built report +
   expected totals all present. Run steps 1–6; verify trade count, per-trade
   P&L vs CSV, summary == `Cum. net profit` final row.
2. **Sample slice:** one session per generation (Feedback, Index-era, MID) —
   proves the one format really covers all variations; log every field that
   has nowhere to go (that log *is* the format-gap list).
3. **Bulk:** per-session `commit_trades --replace` over all sessions; reruns
   are safe by construction (replace, not append).
4. **Historical manual data:** `migrate_index_md` path carries manual
   grades/rules/patterns that exist only in MD — run it as part of bulk, not
   as a separate migration.
5. **Census reconciliation:** DB totals vs CSV/index totals per session;
   known open discrepancy to resolve here: v2 perf.db 484 trades /
   $22,497.56 / 15 sessions (measured) vs plan expectation 504 / $22,374.36 —
   the 20-trade gap (session 2026-08-03 in DB but not in index) gets a named
   explanation or a fix, in writing.
6. **DuckDB copies:** re-copy news_sentiment at bulk time (daily-updated in
   v1); bar DBs already in place. Evidence mirror (step 7 of §2) follows P3.2.

## 4. Master build order (where to start, and why this order)

| Phase | Work | Why here / gate |
|---|---|---|
| **0. Gathering audit** | Checklist every §0 asset → present in v2 or explicitly waived; copy only what is missing. Deliverable: signed inventory, no code | You cannot build on assets you have not located; P1.1 copied keepers but nobody audited *completeness* against report variations |
| **1. One format** | §1 union format; edit T2→T3→T1 origins; owner sign-off | Unblocks HOLD gates P2.3/P3.1 (issue #13); everything downstream formats into this |
| **2. Query lib + template builder** | Dissect `_raccoon_query.py` (§7.3); extract formatting from `csv_to_index_md.py`; prove on 11-26 golden diff | Formats must exist before pipeline can run sample-first; golden session is the cheapest possible proof |
| **3. Pipeline proof** | §2 steps 1–6 end-to-end on golden + one-per-generation samples (§3.1–3.2) | Smallest end-to-end slice; failures here are cheap and fully observable |
| **4. Bulk DB ingestion** | §3.3–3.5: bulk commit, MD-carried manual data, census reconciliation | Only after proof; idempotent `--replace` makes bulk safe to repeat |
| **5. Scribe expansion** | EXPANSION_PLAN phases A–E: auto-grid pre-formatted rows, module split, bridge retirement | Scribe manages scripts only once a script chain exists to manage (§2/Q5 of Part 2) |
| **6. Rules last** | §0.5 four files → v2; region-targeted repeat-rule counters; doctrine DB when rules revision lands (§7.4 Q3) | Owner rule: rules under revision; moving them early freezes a moving target |
| **7. Render + delete gate** | P3.4 day-file render; P4.2 delete only after rollback proof + ~77-gate coverage audit | Deleting V1 is irreversible-ish; audit first (gate's own hold note) |

## 5. First three concrete steps (start here)

1. **Phase 0 checklist** from §0 tables — mark each asset present/waived in
   v2. Output: one signed inventory list. (Half an hour of grepping/listing,
   no building.)
2. **Format union draft** — one table: every section/field in every
   generation → its slot in the one format (template in §1 is the skeleton).
   Your sign-off on that table = issue #13 resolved.
3. **Golden-session proof script run** — existing scripts, manually sequenced,
   on 11-26 CSV only. Proves §2 chain before any new code is written.

## 6. Open decisions consolidated

1. One-format sign-off (§1) — blocks P2.3/P3.1. **The** decision.
2. Delta definition (EXPANSION_PLAN §7.4 Q1) — may land in “needs data” pile.
3. Key-levels definition (§7.4 Q2) — swing/prior-day only, no round numbers.
4. Rules doctrine DB home (§7.4 Q3) — defer to rules revision (Phase 6).
5. Trading_Index.md fate — generated template vs human-edited index
   (default in this plan: generated; manual fields live in filled MD + DB).
6. 484 vs 504 trade census gap (§3.5) — explain or fix at bulk time.

## 7. Scriptability estimates by segment (1–10)

Scale: **1** = data already computed/stored, script only copies/formats ·
**2–3** = existing queries/functions + light glue ·
**4–5** = new calculation or format/schema decision ·
**6–7** = definition not settled yet; script can do the mechanical part only ·
**8–9** = semantic judgement; script can supply facts/flags, a model/human writes meaning ·
**10** = will never work as a pure script (creative content/judgement itself).

Important distinction: almost every segment is scriptable *structurally*
(collect → compute → order → fill template → write DB). The 8–10 scores mean
the *content judgement* inside the segment is not scriptable — not that the
segment cannot be managed by the pipeline.

| Segment | Score | Why |
|---|---:|---|
| Pre-Session: overnight range / startup price / VWAP@open | **2** | Functions already exist in `_raccoon_query.py` (`query_overnight_hl`, `query_vwap_at`, latest bar) |
| Pre-Session: stored sentiment | **1** | Already computed daily in `news_sentiment.duckdb`; read-only lookup |
| Pre-Session: key levels | **6** | Swing/prior-day levels are computable (3), but *which* levels are “key” is a definition/judgement choice (7) |
| Session Phase Schedule (section events ≤14:30) | **3** | Extract from existing section/event definitions; only filtering by major/custom + time matters |
| Carried-forward rules → DB + Lessons | **6** | Moving text is a 2; a maintained doctrine DB with semantics is a schema/governance decision, deferred with rules revision |
| Prediction/Observation *scaffold* (status, ≤15 words, Window fallback, Lock range, never-empty fields) | **2–3** | Template + brief-builder validation; Window/Lock/Source enforcement is code, not hope |
| Prediction *content* (rationale, scenario quality) | **9** | Market judgement/prediction quality — script can scaffold and fact-check, never replace |
| Multi-trade observation grouping (N/A-time feedback) | **6** | Grouping by Lock window is mechanical; deciding the group boundary/meaning is not fully |
| Trade table rows, ordering, subtotals, session summary | **1–2** | CSV is the source; ordering + arithmetic is exactly what scripts are for (11-26 pain point) |
| MAE / MFE / ETD + simple ratios | **1** | Already columns in the Grid CSV |
| What-Actually-Happened scriptable core (~15 of 24 measurements) | **4** | Computable from 15-sec bars, but each needs a frozen threshold/definition (pushback, time-to-MAE, hold-in-chop…) |
| Full What-Actually-Happened prose | **8** | Selecting what mattered in *this* trade is interpretation |
| Resistance distance / push amount | **3** | Price arithmetic vs a defined level |
| True bar/trade Delta | **9** | Likely missing data (depth cols audit constant); definition + data source must exist first — script cannot invent it |
| MFI/OBV (15s, averaged 1–2 min) | **4** | Bars exist; work is formula aggregation + alignment to the Lock window |
| Repeat-pattern **flags** (MAE>MFE list, held-chop, chased-at-high…) | **5** | Scriptable once thresholds freeze; threshold choice is the hard part |
| What You Did Right / What to Improve (final wording) | **8** | Flags are scriptable; evaluative summary is judgement |
| Lessons Learned | **7** | Script can cluster repeat violations with counts/examples; extracting the lesson is model/human work |
| Lessons Improved-on (region-targeted repeat rules) | **6** | Counting violations by region is DB work; region taxonomy + rules-under-revision block automation |
| Raccoon Feedback / roast / verdict (content) | **9–10** | Voice + judgement. Script supplies facts/grades; the roast itself will never be a script |
| `_raccoon_query.py` dissection into a query library | **4** | Refactor existing functions return-rows-not-print + thin CLI; scribe compatibility is the constraint |
| Template builder (extracted `csv_to_index_md` formatting) | **4** | Extraction is easy; covering *all* format generations’ edge cases is the work |
| One-format union implementation | **5** | Mostly mapping/coverage work + owner sign-off; code itself is not deep |
| Pipeline orchestration CSV→DB (all steps §2) | **4** | Scripts mostly exist; glue, idempotency (`--replace`), error surfacing |
| Bulk DB ingestion + census reconciliation | **4–5** | Existing migrate/commit path; the 484-vs-504 gap and MD-only manual fields are the unknowns |
| Scribe as script manager/dispatcher | **5** | Existing modes + dry-run/probe patterns; 7 if it must *decide* contextually which scripts to run |

**Overall:** a script *system* managing all segments structurally = **5/10**.
A single script *replacing* the judgement/content in all segments = **9/10**
(10 for roast/prediction-content). The bottleneck is not coding difficulty —
it is unfrozen definitions (Delta, key levels, WAH thresholds, rule taxonomy).
Freeze those definitions and the overall drops to **3–4/10**; leave them vague
and every segment drifts to 7–8 regardless of code quality.


--------------

Scale: 1 = existing data/functions, script mostly copies or formats; 10 = pure script will not credibly do the judgement/content.

Easiest segments
Stored sentiment: 1/10 — already calculated daily; script only reads it.
MAE/MFE/ETD and ratios: 1/10 — already columns in the Grid CSV.
Pre-Session overnight range, startup price, VWAP: 2/10 — existing _raccoon_query.py functions mostly do this.
Trade rows, ordering, subtotals, session summary: 2/10 — deterministic formatting/arithmetic.
Prediction/Observation scaffolding: 2–3/10 — status, word limit, Window fallback, Lock range and non-empty-field validation can all be enforced in code.
Session Phase Schedule: 3/10
Resistance distance/push amount: 3/10
Medium difficulty
What-Actually-Happened scriptable core: 4/10
MFI/OBV 15-second, averaged over 1–2 minutes: 4/10
Dissecting _raccoon_query.py into a library: 4/10
Template builder extracted from csv_to_index_md.py: 4/10
CSV→DB pipeline orchestration: 4/10
One-format union: 5/10
Repeat-pattern flags: 5/10
Scribe as script dispatcher: 5/10 — 7/10 if it must contextually decide which scripts to run.
Key levels: 6/10 — calculating levels is easy; deciding which levels are “key” is not.
Carried-forward rules into DB/Lessons: 6/10
Multi-trade observation grouping: 6/10
Region-targeted repeated-rule counters: 6/10
Hard or not suitable for a pure script
Lessons Learned extraction: 7/10 — script can cluster violations and counts; extracting the lesson remains model/human work.
Full What-Actually-Happened prose: 8/10
“What You Did Right / What to Improve” final wording: 8/10
Prediction rationale/scenario quality: 9/10
True Delta: 9/10 — mainly a missing-data/definition problem, not a coding problem.
Raccoon Feedback/roast/verdict content: 9–10/10 — script can prepare grades and facts, but the judgement and voice are not scriptable.











