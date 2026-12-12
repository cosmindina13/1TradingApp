# UPDATE 5.5 PLAN — small report changes -> script patterns (2026-12-11, PLAN ONLY, no builds)
## Source: Notes.md Update 5.5 (lines 83-179). Rule (user): plan form first, detail
## questions answered by owner before any script is built. Each item: known/measured
## detail -> proposed stage home -> acceptance -> OPEN Qs for owner.

## A. Pre-Session keepers (start_session stage, SKELETON Step 5)
KEEP: overnight range, price at startup, VWAP at open, key levels, sentiment.
DROP (confirmed, register #7): Regime/ADX, round numbers, Bars verified.
- A1 Overnight range: `query_overnight_hl` exists (register #6). S5 boundary owed:
  overnight_pre_0700 vs prev_day_full split measured 953pt diff — definition must be picked.
  Q-A1: overnight window = ? (18:00 prev -> 07:00? prev session close -> 07:00?)
- A2 Price at startup: first-bar/latest query exists in query lib. Q-A2: first 15s/1min
  bar of the session day, or last bar before 07:00? (EU base; MID/US variants at Step 10.)
- A3 VWAP at open: `query_vwap_at` exists. Q-A3: anchor 07:00 UTC (London) assumed — confirm.
- A4 Key levels: DEFINITION OPEN (R11). No round numbers (deleted). Candidates: prior-day
  H/L, overnight H/L, session high/low-so-far. Feeds WAH #2/#3 and analysis resistance
  distance. Q-A4: which levels qualify + touch tolerance for test-count?
- A5 Sentiment (MEASURED 2026-12-11): `news_sentiment.duckdb` = one EAV table
  `sentiment_daily(date,platform,symbol,metric,value,raw_json,ingested_at)`, 453 rows,
  fresh to 2026-12-10. Canonical-looking set: platform=derived, symbol=QQQ, metrics
  ai_norm/crowd/divergence/news (e.g. 2026-12-10: 0.9/0.4545/0.8954/0.0046); danelfin
  QQQ aiscore is 5 (x/10 scale). Coverage is sparse (derived metrics ~10 dates, not daily).
  Proposed: lookup stage; missing/stale date -> HELD line, never invented (Step 5).
  Q-A5: which platform/metric(s) render as the one Sentiment line, and in what scale?

## B. Session Phase Schedule (presession fragment, B)
MEASURED: `scripts/sections/1-230pm_open/event_data/` is a DIR with `manifest.json
{schema,sessions,generated_at_utc,modules}` + normalized/, normalized_15s/, reports/.
Other sections' event_data was NOT under scripts/sections/ in the glob (pipeline/ tree
seen in test_tree_frozen notes) — exact per-section locations are R6 mapping at build. Extractor: read all
section manifests, filter major/custom events, time <= 14:30 UTC, dedupe, emit rows.
Q-B1: where does major/custom flag live (manifest `modules`?) — inspect at build (R6).
Q-B2: confirm 14:30 cutoff applies all session types (EU/MID/US).

## C. Carried-forward rules (LESSONS zone, provisional until Step 9)
Owner rule: documented + saved to DB, NOT passed day-to-day as text; part of Lessons.
Proposed: start stage emits a pointer only (`carried: <prev-date> lessons #ids`), no
rule text copied into the new day folder (isolation rule). Full columns at Step 9 freeze.
Q-C1: pointer source = yesterday's lessons fragment only, or any DB lesson with
owner-set carry flag?

## D. Predictions (fragment header + scribe template, Steps 7-9)
- Status vocab (owner): ⏸ OBSERVING / ✅ CONFIRMED / ❌ WRONG (+ PARTIAL/PENDING exist
  in Step 8 scoring plan). Q-D1: final enum + allowed transitions (can OBSERVING expire
  un-scored at day end?).
- Prediction length: upgrade <=10 -> <=15 words. Script validator in scribe brief +
  end-prep verify (word count >15 -> HELD, not silent trim).
- Entry rationale `support 26,300/26,200;` — REMOVED as templated field (inaccurate).
  Q-D2: field deleted entirely, or kept as free text with no level format enforced?
- Scenario A/B/C: scaffold labels only (script); content is owner/Bonsai creative.
- MFI/OBV 15s: MEASURED `bars_15sec` has NO mfi/obv columns; it has close/volume/delta/cvd
  (26 cols). So indicator must be computed from 15s bars, then averaged over the 1-2 min
  Lock window. Difficulty 4/10 (MASTER §7). Q-D3: indicator per-15s-bar then mean of
  window, or indicator on aggregated 1-2min bars? Q-D4: window = the Lock, or trailing
  1-2min at lock end?

## E. Observations — timed + N/A multi-trade (scribe fragments, Step 7/8)
- Timed template fields stand: Source, Lock, Window, User's read, Locked read,
  Interpretation. Window fallback = main section windows (07-09,09-10,10-11,11-12,
  12-1,1-230 dirs) when time is uncertain.
- N/A multi-trade: Lock must read e.g. `07:07-07:13 (6 trades)`; per-trade detail goes
  in Locked read. Script-derivable: lock range + trade count from attached trade_ids.
- Never-empty Window/Lock/Source: end-prep validator rejects the fragment to HELD
  (Step 8 acceptance already requires this). Q-E1: Source vocabulary = ? (live/user,
  inbox, auto-grid, scribe --raw?). Q-E2: fallback Window table for gaps (pre-07:00,
  after 14:30, exact boundaries)?

## F. Analysis measurements — WHEN do scripts run? (trigger decision)
Example: `07:24 bar pushed to 27792 (resistance) but Delta = -1016`.
MEASURED: `delta` is real per-15s-bar data (2026-11-26: 3,382 bars, 1,269 distinct
delta values, range -2236..1684) — so a Delta number is computable; the open detail is
aggregation. Q-F1: Delta = sum over the Lock window? the entry bar? trailing N bars?
Proposed HYBRID (matches S7 §8 order): DURING = locked reads only (query lib, no future
bars — live coaching); END-PREP stage 2 = full measurement pack (needs completed
trades). Q-F2: confirm hybrid, or pure end-of-day batch?

## G. What Actually Happened -> measurement pack (NEW stage after enrich)
MEASURED (WHAT_ACTUALLY_HAPPENED_measurements.md): 26 blocks / 100 bullets -> 24 deduped
measurements; suggested flat per-trade row = items 1-3, 6-14, 16-22 (deterministic;
entry-context items use ONLY bars <= entry — no future leak). Items 4 (trigger
categories) and 18 (pushback behaviour) need written definitions BEFORE scripting.
Items 23-24 are session aggregates over the per-trade rows. Already-in-CSV: MAE/MFE/ETD
(#12/#13/#15) + enrich fields (#19/#20 partial). New calc: #1 entry offset, #2 distance
to level (needs A4), #7/#9 volume windows, #8/#11 move+speed, #14 MAE>MFE flag,
#16 time-to-MAE, #17 path order, #21 hold/chop flags, #22 re-entry linking (needs
overlap+same-stop logic). Difficulty: core 4/10, full prose 8/10.
Q-G1: accept flat-row stage (numbers now, prose later by Bonsai)? Q-G2: definitions for
#4 trigger categories and #18 pushback threshold — owner or Hermes draft for approval?

## H. Right / Improve, Roast, Lessons (end-prep stages 3-4, creative slots)
Script supplies FLAGS with trade refs (MAE>MFE trades 6-7; held-chop >threshold trade 8;
bought-high needs A4 levels+threshold); Bonsai/Hermes writes the wording. Rule IDs in
flags wait for rules revision (Step 12) — flags ship without taxonomy. Lessons Learned:
script clusters repeat flags (counts+examples), extraction is creative. Lessons
Improved-on: region-targeted repeat-rule counters (needs region taxonomy + Step 9 DB).
Q-H1: region = Window/section (07-09 etc.)? Q-H2: chop-hold and time-stop thresholds
(minutes/pts) to freeze when G/H build?
Roast/feedback verdict: creative only, facts script-supplied — no script, by design.

## Proposed build order once Qs are answered (slow, one stage at a time)
1. A1/A2/A3 + A5 lookup (presession numbers; A4 after Q-A4)
2. G core flat-row pack (feeds H flags) — definitions Q-G2 first
3. F hybrid lock + Delta aggregation Q-F1 -> enrich-adjacent `measure_lock` stage
4. E validators + D validators (scribe Step 7)
5. D MFI/OBV stage (after Q-D3/Q-D4)
6. B schedule extractor (R6 detail at build)
7. A4 key-levels recipe (blocks G#2/#3 + H bought-high flag only)
8. C/H counters after Step 9 freeze / Step 12 rules
