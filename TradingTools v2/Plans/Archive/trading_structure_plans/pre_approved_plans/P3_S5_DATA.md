# P3-S5 — TEMPLATES+SCRIPTS data shape (Phase 3)

## 1. Actual template/script shapes found (per file: sections, fields, line counts)

Scripts actually at `TradingWorkflow/Trading sessons/query-ai-scripts/`; old templates at `TradingWorkflow/Feedback/`.

| File | Lines | Sections / fields seen |
|---|---:|---|
| `(-2026-08-03_NQ_template.md` | 147 | Pre-Commit Callout; TEMPORARY Rules (tracker: `Rule ID`…`Promotion criteria`); Predictions (`Time`,`EU window`,`Status`,`Prediction (≤10 words)`,rationale,`Key levels`,Scenario A/B/C,`Risk plan`,`Score`); Trades (`P&L`,`Grade`,`MAE`,`MFE`,`Entry/Exit`,`Duration`,rules followed/violated,`Exit timing quality`); MID trades; Summary |
| `temp-2026-08-02_NQ_Session GenTemplate .md` | 131 | Prediction (rationale,`Key levels` incl. Yesterday H/L,`VWAP`,`Risk plan`); Raccoon Feedback (`Pre-Session Data Check`); Result (`Entry`,`Exit`,`Duration`,`P&L`,`Exit reason`,`MAE`,`MFE`,`ETD`,violated); Scorecard; Trade Group; Summary table |
| `template_11_25_session.md` | 60 | 4 docs: Session log (Prediction:`Status`,`Prediction`,rationale,`Key levels` incl.`POSITION`,`Stop`,`Target`,Scenario,`Outcome (RESOLVED)`), summary row; Trade analysis (cluster table); Signs missed (`Time`,`Close`,`Vol`,`OBV`,`MFI`,`Read`); Lessons; Standing rules 1–6 |
| `template_NQ_EU_session.md` | 166 | Filled 08-10: Predictions #1–2, Trades, Summary (twice) |
| `template_NQ_EU_patterns.md` | 367 | Phases A–D; ~25-field schema `SESSION`…`STATUS` (`:33-59`); 5 heuristics; Events #001/#003; 14-day aggregates; bug table; 09:00 profile |
| `11-24_trading_prep_9_10am.md` | 24 | Numbered prose plan; no schema fields |
| `2026-11-25_NQ_EU.md` | 167 | Filled: Predictions #1–4; Trades (`#`,`Pos`,`Entry→Exit`,`Time`,`Exit`,`Ticks`,`Net`); Summary |
| `_raccoon_query.py` | 404 | Args `--date --from --lock --to --instrument --levels --compact --digestion --hourly --mid-setup`; `bars_1min` queries (bars,hourly,VWAP,overnight/yesterday H/L,vol); 4 modes |
| `session_startup.py` | 277 | Args `--date --instrument --replay-db --daily-checks-dir`; overnight range, first-bar VWAP, simplified ADX/regime, round-number S/R; writes markdown + dashboard |
| `chunk_writer.py` | 223 | `split_at_safe_boundaries`,`write_chunks`,`reassemble`; `--target --content --from-file --reassemble --chunk-dir --keep-chunks` |
| `benchmark_subagent.py` | 138 | 2 localhost `MODELS`; fixed `ORIENTATION_PROMPT`; `nvidia-smi`; writes `benchmark_results.json` |

## 2. Field-level disposition (KEEP / MERGE / DB-ONLY / DROP)

- KEEP: prediction core (`Time`/`Window`,`Status`,`Prediction (≤10 words)`,rationale,Scenario A/B/C,`Stop`/`Target`/`Max loss`,rules by R-ID,`Score`/`Outcome`); trade core (entry/exit,dir,`Ticks`,`P&L`/`Net`,`Exit reason`,`MAE`,`MFE`,`Duration`); summary metrics; lessons.
- MERGE: overnight/Yesterday H/L+`VWAP`+S/R (all templates + both scripts) → one pre-session block from query. Trade `Group` (`temp-…:88`) + cluster table (`template_11_25_session.md:34`) → one grouping. `ETD` → `Duration`. Rule tracker (`(-2026-…:16-36`) → rule record, not session.
- DB-ONLY: bars OHLCV/vol/delta, `VWAP`, overnight/yesterday H/L, S/R, hourly OHLC, digestion ratios, OBV/MFI tape, pattern `PHASE_*` values, aggregates/09:00 profile — recompute on demand.
- DROP: Standing-rules copies; Raccoon prose (`Soft Paw Moment`,`ROAST`); duplicated Pre-Commit callout; scanner bug/algorithm prose in pattern log; `chunk_writer.py`/`benchmark_subagent.py` as live tools.

## 3. Slop / too verbose / repeated content (file + line)

- `(-2026-08-03_NQ_template.md:7` + `:40` — Pre-Commit Callout pasted twice.
- `template_NQ_EU_session.md:98` Trades + `:104` Summary repeated at `:131`/`:140` ("Updated"), not edited in place.
- `template_NQ_EU_patterns.md:308` + `:326` — duplicate `#### Bar-Size Recommendation` headings; `:194` + `:364` identical ADD-NEW-EVENTS comments.
- `template_NQ_EU_patterns.md:133`–`:360` — ~230 lines DB-derivable aggregates/profile/bugs (`:157`)/algorithm (`:168`) inside pattern log.
- `_raccoon_query.py:71` vs `:85` — `query_bars`/`query_bars_raw` near-duplicate f-string queries; `:46` hardcoded `--levels 28621,28600`; `:334` hardcoded dates `2026-07-27/28/29`; `:315` hardcoded `11:20-11:36`.
- `session_startup.py:77-79` — `prev_session_high/low` copied from overnight; `:222` dashboard re-renders fields already written at `:162`.
- `temp-2026-08-02_NQ_Session GenTemplate .md:47` Soft Paw + `:117` ROAST — no-field commentary.
- `template_11_25_session.md:55-61` — six Standing rules copied, not cited by R-ID.

## 4. Old→new mapping (template/script block -> target)

| Old block | Target |
|---|---|
| Prediction/Trade/Summary (all templates) | One session record: predictions[], trades[], summary, lessons[] |
| Key levels + Pre-Session Data Check (`temp-…:31-37`) | Pre-session block from DB query |
| `_raccoon_query.py` queries | Query module for pre-session block; bound SQL, parameterized `--levels`/`--mid-setup` |
| `session_startup.py` `query_market_data` | Same generator; keep one markdown render, drop dashboard |
| Signs-missed tape (`template_11_25_session.md:41`) | DB-ONLY on-demand query |
| Pattern schema+heuristics (`template_NQ_EU_patterns.md:30-77`) | Pattern-event record schema |
| Event entries/aggregates/profile (`:81-360`) | DB-ONLY recompute at requested granularity |
| `chunk_writer.py`, `benchmark_subagent.py` | DROP; one-line TOOL-ISSUES note |

## 5. Data-quality issues (dupes, missing fields, dead scripts)

- Dupe: `template_NQ_EU_session.md` = `Trading sessons/2026-08-10_NQ_EU.md`, md5 `dc7778c76240dd23168e510385dbd8ca` (verified) — filled report named template.
- Stale snapshot: `template_NQ_EU_session.md:100` "No trades" + `:108` committed `0`, vs `:135-136` trades listed + `:144` committed `3`.
- Schema drift: schema `template_NQ_EU_patterns.md:33-59`; Event #001 adds `RESISTANCE_ZONE` etc. (`:106-108`) + `PHASE_C_PCT_OF_BUILDUP` (`:113`); Event #003 adds `RESOLUTION`/`PHASE_D_NOTES` (`:207`,`:217`), omits most schema fields.
- Denominators shift: `template_NQ_EU_patterns.md:142-147` mixes 14/12-day bases; bugs flagged `:144`,`:147`,`:161-164`.
- Field regression: `template_11_25_session.md:22` one `Outcome` line — no `MAE`/`MFE`/`Duration`/`Exit reason` (present `(-2026-…:98-102`, `temp-…:57-64`).
- `11-24_trading_prep_9_10am.md:8-17` — no `Status`/`Stop`/`Target`/`Outcome`; `:19-24` blank.
- `session_startup.py:104-131` simplified 14-bar ADX → regime `:136-144`, not cross-session comparable; `_raccoon_query.py:73-96` f-string SQL.
- Typo filename: `Trading sessons/2026-08-010_NQ_US.md`.
- Dead scripts: `chunk_writer.py:5` workaround for one free model's ~8KB drop (`:26-28`); `benchmark_subagent.py:5-14` localhost-only, `:20-24` hardcoded paths. Grep: no callers outside themselves/`TOOL-ISSUES.md`.

## 6. How we validate (line counts, overlap)

- Re-run `wc -l` per §1 file; table must match before building.
- Coverage matrix: every §1 field exactly once in §2.
- Overlap: `grep -c` key headings/fields (`VWAP`,`MAE`,`Session Summary`); `md5sum` duplicates before declaring them.
- Spot re-derive 2–3 DB-ONLY values (overnight H/L, one `PHASE_*` ratio) from `bars_1min`, diff vs text.
- Re-check this file with `wc -w`/`wc -l` at finish.

## 7. What must be MEASURED before building

- Recompute aggregates (`template_NQ_EU_patterns.md:133-149`,`:229-360`): confirm 14-vs-12 denominators, bug metrics, 15-sec availability per date.
- Grep repo-wide for `_raccoon_query.py`/`session_startup.py` call sites; confirm output dir `session_startup.py:31`.
- Missing-field rates per template shape/field (`MAE`/`MFE`,`Score`,`Outcome`).
- Units: ticks vs $ vs pts for `MAE`/`MFE`/`Ticks` (`temp-…:62-64` vs `template_11_25_session.md:22`) — freeze one per field.
- Confirm `vwap`/`delta` columns at queried granularities (`_raccoon_query.py:108`,`:122`,`:337`) for claimed dates.

## 8. One risk

If 15-sec/OBV-MFI/VWAP-at-time source data is missing for some dates, prose copies are the only record — dropping DB-ONLY texts before §7 measurement makes those values unreproducible.
