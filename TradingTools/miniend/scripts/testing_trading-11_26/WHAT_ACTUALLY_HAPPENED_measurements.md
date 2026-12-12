# What Actually Happened — measurement hunt (old reports)

**Scope searched (all reports mentioned in this hunt):**
- `TradingWorkflow/Feedback/2026-07-28_NQ_Session1.md` — 5 blocks (lines 78, 136, 188, 255, 307)
- `TradingWorkflow/Feedback/2026-07-28_NQ_Session2.md` — 11 blocks (171…694)
- `TradingWorkflow/Feedback/2026-08-07_NQ_Session1.md` — 9 blocks (74…278)
- `Trading sessons/2026-08-10_NQ_MID.md` — 1 template block (104–109)
- `Trading sessons/2026-08-10_NQ_EU.md` — **0** exact blocks (only "What happened…" summary narratives)
- `testing_trading-11_26/2026-11-26_NQ_EU.md` (NEW) — **0** blocks

**Extraction:** 26 blocks, 100 bullets. Literal dedupe (numbers/times normalized): 99 unique — the only exact repeat is “Quick N-pt scalp in N seconds” ×2. Below, those 100 narrative bullets are abstracted into **24 deduped measurements** (+3 non-scriptable context items). Recurrence counts are keyword hits over the 100 bullets (denominator shown), so overlapping concepts can both count a bullet.

Block anatomy (canonical example `2026-07-28_NQ_Session1.md:78–83`): entry timing/context → event volume spike → first-minute price move → exit/target timing → bold verdict. MID template states the same skeleton as slots: Setup context / Entry rationale / What price did / MAE-MFE relationship / Exit reasoning (`2026-08-10_NQ_MID.md:104–109`), plus adjacent `Exit timing quality: [early/just_right/late/neutral]` (:111).

## A. Entry context & location (all computable from bars up to entry — no future bars)

| # | Measurement (deduped) | Definition / inputs | Example | Recurrence |
|---|---|---|---|---|
| 1 | Entry offset to session event | entry_time − event_time (London open 07:00 UTC, etc.), signed minutes | “Entered early at 06:51 during pre-London drift” S1-0728:79 | — |
| 2 | Entry location vs structure | distance (pts) from entry to session high/low-so-far, range top/bottom, named resistance | “Shorted near session high (28,721)” S1-0728:256; “right at resistance (27,792)” S1-0807:95; “bought at session high (27,930)” S1-0807:279 | 10/100 |
| 3 | Test count at the level | # of prior touches of that level within tolerance before entry | “3rd test of range top” S1-0807:95–96 | 1/100 |
| 4 | Entry trigger path | categorical from bars immediately before entry: first red minute/pullback, pullback-in-uptrend, breakdown continuation, failed bounce, range-top fade | “right after the 07:07 red minute (first pullback)” S1-0728:189; “pullback during uptrend” S1-0807:203 | — |
| 5 | Planned-vs-actual lead/lag | execution time − planned/idea time (min) | “idea at 07:17 — executed earlier at 07:11” S1-0728:258; “vol spike DOWN at 07:25, entered 07:20” S1-0728:311 | 2/100 |
| 6 | Market state at entry | entry-bar / trailing volume + range state: dead market, chop, trend continuation, counter-trend pullback, end-of-session | “dead market (895 vol)” S2-0728:172; “tiny scalp in choppy uptrend” S1-0807:222 | 10/100 |

## B. Immediate reaction after entry / event

| # | Measurement | Definition / inputs | Example | Recurrence |
|---|---|---|---|---|
| 7 | Volume in first minute after event/entry | Σ volume, 1-min (or 15-sec) bars in [t, t+60s) | “massive volume spike (16k+ first minute)” S1-0728:80; mgmt: 16,255 at 07:00 (S1-0728:101) | 6/100 (vol overall) |
| 8 | Price move in first minute | pts from first to last price in that minute, with from→to prices | “ripped +22 pts in first minute (28,693 → 28,715)” S1-0728:81 | — |
| 9 | Entry-bar volume | volume of the bar containing entry | “dead market (895 vol)” S2-0728:172 | 6/100 |
| 10 | Move captured | pts/ticks & $ entry→exit (or entry→extreme), incl. grind-to-price form | “caught the 10-pt grind down to 28,703” S1-0728:309; “clean 21-tick move to 27,863” S1-0807:204 | 26/100 (pts/tick move) |
| 11 | Move speed & duration-to-move | pts/sec or pts/min; seconds/minutes until captured move completes | “ripped UP +28.75 pts in 56 seconds” S2-0728:490; “+9 pts in ~3 min” S2-0728:173; “8 pt move in 1.5 min” S2-0728:646 | 10/100 |

## C. Path / excursion measurements — the scriptable core

| # | Measurement | Definition / inputs | Example | Recurrence |
|---|---|---|---|---|
| 12 | MAE (pts and $) | max adverse excursion entry→exit, from intra-trade bars | “MAE 14.375 pts” S2-0728:492; “0.25 pts” S1-0728:191 | 19/100 mention MAE |
| 13 | MFE (pts and $) + price/time reached | max favorable excursion and when/where it printed | “MFE +15 ticks” at 27,805 S1-0807:97; “MFE was +14.75 ticks but stop hit first” S1-0807:161 | 9/100 mention MFE |
| 14 | MAE/MFE relationship & ratio | MAE vs MFE comparison; MAE>MFE flag; MAE vs target size | “MAE > MFE (fighting the market)” S1-0807:130; “MAE > target initially (1 pt vs 1.5 pts)” S2-0728:387 | 13/100 |
| 15 | ETD — time to max favorable | seconds from entry to MFE print (field in adjacent Trade Details) | “ETD: 75.16s (time to max favorable)” S1-0728:76 | — (in Trade Details, cited by path bullets) |
| 16 | Time-to-MAE / immediately-against flag | first-bar(s) adverse move ≥ threshold before any favorable progress | “Immediately went against you (-4 pts MAE)” S2-0728:229, 437, 696 | 3/100 explicit |
| 17 | Path order (sequence) | timestamp order of: first touch of target, first touch of stop, MFE print, MAE print, reversal after MFE | “MFE +14.75 but stop hit first” S1-0807:161; “MFE +15 ticks but pulled back” S1-0807:97; “then reversed hard” S1-0807:128 | 3/100 explicit “then…” |
| 18 | First-pushback behaviour | did a pushback occur before target? exit at first pushback, or held through impulse? (needs a pushback definition, e.g. first opposing bar close ≥N ticks) | “held through the entire momentum leg” S1-0728:82; “Timed exit at first sign of pushback” S2-0728:174 | 11/100 (pushback/pullback/bounce wording) |
| 19 | Exit vs favorable extreme | ticks/pts between exit price and intra-trade extreme (capture distance) | (stated in adjacent mgmt: “-6.25 ticks from high” S1-0728:95) | — |
| 20 | Exit type & timing | target (Stop1/Target1/bracket), stop, manual close (price+time), scratch (stop at entry); exited before volume faded | “manual close at 27,805.50 — took profit before reversal” S1-0807:98; “Stop1 hit at target — clean scalp” S1-0807:77; “stop hit at entry — scratch” S1-0807:261 | 9/100 target/stop; 4/100 manual close |
| 21 | Hold duration & chop-hold | total duration; minutes held in chop before resolution; time-stop breach flag (>2–3 min) | “Held 4+ minutes in chop” S1-0807:262; “Choppy 3 min, MAE 4.375 before target hit” S2-0728:594 | 10/100 duration wording |

## D. Sequence / bookkeeping across trades

| # | Measurement | Definition / inputs | Example | Recurrence |
|---|---|---|---|---|
| 22 | Re-entry / stacking / shared stop | trade linked to prior trade (re-entry after exit, added position, same stop price & overlapping window → joint stop-out) | “Added second position… same stop as Trade 3 — both stopped together” S1-0807:158–160; “Re-entered… chasing” S2-0728:228 | 4/100 |
| 23 | Repeat-pattern counters | running count of same flag this session (MAE>MFE again, micro-scalps, fighting-the-tape streak) | “MAE > MFE again” S1-0807:242; “pattern of fighting tape emerging” S1-0807:243 | — |
| 24 | Violated rule IDs per trade | rule tags attached to the trade (input data, not derivable from bars alone) | “Violated: R-ENTRY-07, R-MGMT-03” S1-0807:99, 131, 162, 281 | 4/100 |

## Adjacent Trade Details fields (the data the bullets interpret, deduped)
Entry price@time, Exit price@time, Duration (min + sec), P&L in pts ≈ $ gross − $5.16 commission, Exit reason, MAE $/pts, MFE $/pts, ETD sec — canonical block `2026-07-28_NQ_Session1.md:69–76`, repeated with variations in all 25 Feedback trades. All scriptable from trades + intra-trade bars; already known from the prior filter (NEW lacks ETD/commission split/per-trade cards).

## Non-scriptable from bars alone (keep as text tags, don't script)
- **Derived verdict labels** — “Excellent entry timing”, “near-perfect entry”, “clean scalp”, “completely wrong direction”, “small winner in chop”: thresholded judgments over items above (MAE size, captured move, exit type). Scriptable *only after thresholds are defined* (e.g. MAE ≤1 pt = near-perfect per S1-0728:191, 310).
- **Plan-origin references** — “the 1-min reset entry the user asked about” S1-0728:193; “wait for big buyer then short scalp” S1-0728:258. Provenance text, needs the plan/observation log as input.
- **Delta-at-entry context** — “negative delta” warning S1-0807:96: scriptable *iff* replaydata delta/book columns are used (they exist in replay bars); not derivable from OHLCV alone.

## Related but separate: DATA CHECK blocks
One per Feedback file (S1-0728:351, S2-0728:766, S1-0807:380): `Prediction | Reality | Verdict` session-review table. Already judged DROP-OBSOLETE in the format filter (NEW Status/Outcome + Scenario A/B/C subsumes it); listed here only so the hunt is complete.

## Suggested script shape (future)
Per trade, from trades (entry/exit/time/reason) + `bars_15sec`/`bars_1min` between them: emit items 1–3, 6–14, 16–22 as one flat row (all deterministic, no future bars: entry-context items use only bars ≤ entry). Items 4, 18 need written definitions first (trigger categories; pushback threshold). Items 23–24 are session-level aggregations over the per-trade rows. This replaces the 3–6-line narrative block with ~20 numeric fields — the same information, computable on every report including NEW, which currently has none of these blocks.
