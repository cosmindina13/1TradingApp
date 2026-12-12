# NEXT FEATURES PLAN — everything left after the S7 split (2026-12-12, BUILD_LOG 52)
Single home for all remaining work formerly in `scribe_v1/Plans to expand` (UPDATE_5_5_PLAN,
LOOP candidate queue, S7 still-open definitions) plus pending proofs and housekeeping.
Start recipe: `loop_state --list` → `TradingTools v2/miniend/docs/INDEX.md` → BUILD_LOG last
entry (TradingTools v2/docs/preserved/BUILD_LOG.md) → REPORT_RULEBOOK (miniend/docs/rules/report-format.md) RPT-4.
Build order (owner reorder only, recorded here): A leaves → G core → F measure_lock → E/D validators → D MFI/OBV → B schedule → A4 key-levels → C/H counters.

## A. Pre-session keepers (start_session stage) — NEEDS OWNER ANSWERS FIRST
KEEP: overnight range, price at startup, VWAP at open, key levels, sentiment. DROP (confirmed): Regime/ADX, round numbers, Bars verified.
- A1 Overnight range (`query_overnight_hl` exists): Q-A1 overnight window = ? (18:00 prev -> 07:00? prev close -> 07:00?) — measured split 953pt.
- A2 Price at startup (first-bar query exists): Q-A2 first 15s/1min bar of session day, or last bar before 07:00?
- A3 VWAP at open (`query_vwap_at` exists): Q-A3 anchor 07:00 UTC assumed — confirm.
- A4 Key levels DEFINITION OPEN: Q-A4 which levels qualify (prior-day H/L, overnight H/L, session hi/lo-so-far) + touch tolerance? Blocks G#2/#3 distance-to-level and H bought-high flag.
- A5 Sentiment (measured: news_sentiment.duckdb sentiment_daily EAV, sparse ~10 dates): Q-A5 which platform/metric(s) render as the one Sentiment line, what scale? Missing/stale date -> HELD, never invented.
DB homes ready: sessions.presession_text bundle column now; daily_sessions presession cols (overnight/VWAP/price) NULL until producers land.

## B. Session phase schedule extractor
Read section event_data manifests, filter major/custom events <=14:30 UTC, dedupe, emit rows. Q-B1 where flag lives (manifest modules?) inspect at build. Q-B2 confirm 14:30 cutoff all session types.

## C. Carried-forward rules / lessons
Owner rule: saved to DB, NOT passed day-to-day as text; start stage emits pointer only (`carried: <prev-date> lessons #ids`). Q-C1 pointer source = yesterday's lessons only, or any DB lesson with carry flag? Lessons producer itself not built (STEP9 D5); lessons table + lessons_text bundle ready.

## D. Predictions: validators + MFI/OBV
- Validators (scribe Step 7): word count >15 -> HELD (not silent trim); Q-D1 final status enum transitions (can PENDING expire un-scored at day end?); Q-D2 Entry rationale field deleted or kept free-text?
- MFI/OBV 15s: bars_15sec has no mfi/obv cols — compute from 15s bars. Q-D3 per-15s-bar then mean of Lock window, or indicator on aggregated 1-2min bars? Q-D4 window = Lock or trailing 1-2min at lock end? Deferred owner call: OBV/MFI inline in blocks vs separate file.

## E. Observation validators
Never-empty Window/Lock/Source (end-prep validator -> HELD). Q-E1 Source vocabulary (live/user, inbox, auto-grid, scribe --raw)? Q-E2 fallback Window table for gaps (pre-07:00, after 14:30, boundaries)? Note: wrap already guarantees section-first Window for clock blocks; token blocks exempt (verify check 3 documents this).

## F. measure_lock / Delta aggregation
Delta is real per-15s-bar data (2026-11-26: 3,382 bars). Q-F1 Delta = sum over Lock window / entry bar / trailing N? Q-F2 hybrid (locked reads during + end-prep pack) confirmed?

## G. What-Actually-Happened measurement pack (stage after enrich)
24 deduped measurements; flat per-trade row = items 1-3, 6-14, 16-22 deterministic (entry-context items bars<=entry only). Q-G1 accept flat-row stage? Q-G2 definitions for #4 trigger categories + #18 pushback threshold (owner or Hermes draft). Needs A4 for #2/#3.

## H. Flags / counters / lessons wording
Script supplies FLAGS with trade refs (MAE>MFE, held-chop, bought-high needs A4+threshold); Bonsai/Hermes writes wording; rule IDs wait for rules revision. Q-H1 region = Window/section? Q-H2 chop-hold and time-stop thresholds to freeze. Roast/feedback verdict: creative only, by design.

## Deferred owner calls (from LOOP, unchanged)
OBV/MFI placement (inline vs separate file) · Outcome auto-score semantics · deeper observation design · tools-considered/Source replacement · git commit stamp (scoped paths per BUILD_LOG 31).

## Proofs pending (run when data/server available)
- Scribe live probe + filing test in v2 — DONE 2026-12-12 (BUILD_LOG 53): server started (repo dispatch_bonsai thinking profile), probe PASS `fingerprint=b12178-03ec60072 (correct fork)`, `--raw` filing landed at `journal/<date>/<lock>_prediction.md` with locked tape read, v2 loader consumed it (LOAD predictions=1). Caveat stands: 2 hardcoded v1 cd lines in scribe_pro (housekeeping below).
- Backlog-loop proof (S7-G5) — DONE 2026-12-12 (BUILD_LOG 53): second session 2026-11-25 run end-to-end TEST-target from overlapping Dec-export CSVs (`data/raw/sessions-12_04`): 115 raw rows → 57 unique trades (+$5,335.88), 31 other-date HELD, SWEEP/VERIFY PASS, archive day doc + metrics written. Fragment-less run (no scribe fragments exist for 11-25). Not promoted live (no stamp/review for that date).

## Housekeeping owned here
- Repoint scribe_pro 2 hardcoded v1 cd lines (query-ai-scripts) to v2 scripts/live/query-ai before v1 tree retirement
- Scribe LIMITATIONS #3 (state relocation), #5 (harness quoting enforcement), #6 (auto count derivation) still open; #1/#2/#4 handled downstream in v2
- HOLD gates stay owned by loop_state (TradingTools v2/_loop): P2.3, P3.1, P3.2, P3.4, P4.2 — this plan does not supersede them
- S7 promotion paperwork DONE at split (S7_FINAL + reference + MANIFEST amendment); folder-level git snapshot convention unchanged
