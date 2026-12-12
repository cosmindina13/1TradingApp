# Signs missed & resources available — 11-24 Cluster B (07:07–07:18)

The −$1,800 spiral. What the tape actually said, and what you had in hand to read it.

## The tape (bars_1min, 11-24, from replaydata.duckdb)
| Time | Open | High | Low | Close | Volume |
|---|---|---|---|---|---|
| 07:06 | 26,923.5 | 26,929.0 | **26,915.0** | 26,923.5 | **20,713** |
| 07:07 | 26,924.75 | 26,935.0 | 26,921.75 | 26,933.0 | 14,961 |
| 07:08 | 26,934.25 | **26,945.0** ← lower high | 26,926.25 | 26,931.75 | 14,450 |
| 07:09 | 26,931.5 | 26,934.0 | 26,915.0 | 26,919.75 | 14,916 |
| 07:10 | 26,918.25 | 26,920.25 | **26,906.25** | 26,917.25 | 12,454 |
| 07:11 | 26,915.75 | 26,918.5 | **26,900.5** | 26,902.25 | **19,441** |
| 07:12 | 26,903.75 | 26,905.75 | **26,886.5** | 26,893.25 | 13,869 |
| 07:13 | 26,894.25 | 26,901.75 | **26,875.25** | 26,878.25 | 16,843 |

## The signs that WERE there (and were not acted on)
1. **07:06 = high-volume give-back (20.7K, ~1.6×).** Conviction selling, not a pause. → `trade-analysis.md` L182: don't fade.
2. **07:08 high 26,945 = a LOWER HIGH** vs 07:03's 26,949.5. First lower high = the up-leg is over. This was the "recovery" that trapped the longs (#3 entry 26,933.25 at 07:07:52 — right into it).
3. **Staircase of lower lows:** 26,915 → 26,906 → 26,900.5 → 26,886.5 → 26,875. That is a **downtrend**, not "chop." The zig-zag read as chop because each leg was small; the *sequence* was directional.
4. **07:11 = high-volume break of 26,900 (19.4K).** The confluence floor (06:50 low) failed with force. → direction change confirmed.
5. **Charttools: the 3rd dip was visible on ALL charts** (spike dots + SMC structure agree, median 1.0 min apart — #148). Three independent layers said "down."
6. **Reports: 07:07–07:18 is the DEAD ZONE.** §3: 07:00 = chance (p=1.000); next anchor 08:00. No window between 07:06 and 07:20. → no edge = no trade.

## The resources you had to predict it
| Resource | What it gave you | Where |
|---|---|---|
| **replaydata.duckdb** (bars_1min/15sec) | exact O/H/L/C + volume — the lower-high/lower-low staircase | `TradingTools/data/replaydata.duckdb` |
| **obv_mfi_1min** (NEW) | per-minute OBV + MFI(14) — OBV slope = distribution, MFI<50 = selling | `TradingTools/etl/build_obv_mfi.py` → table `obv_mfi_1min` |
| **Charttools spike chart** | box event + spike dots + SMC structure (3rd dip) | `charttools/pages/spike_chart.html` |
| **7-9am reports** | recurrence windows (07:06, 07:20), §3 chance, §5 give-back | `07-09am_open/reports/*` |
| **trade-analysis.md** | volume-divergence / exhaustion / no-averaging rules | `TradingWorkflow/trade-analysis.md` |
| **15-sec chart** | the zig-zag = lower highs + lower lows (not chop) | NinjaTrader |

## The real failure — not the read, the recovery reflex
Your words: *"blinded by the need to recover."* The first wrong read (market went **down** instead of up) was recoverable — #1/#2 proved you could call direction. The account died on the **reflex to win it back**: #3 long into a high-vol drop, #4 double-open, #5/#7 kept longing after 3 stops. Each was a fresh chance to accept the flip and go flat/short. The 3rd dip on all charts was the last exit; the need to recover overrode it.

## Prevention rules (drill these)
1. **Between report windows = flat is a position.** No window 07:06–07:20 → no trade.
2. **High-vol drop against you = don't fade.** Wait for a low-vol base + reclaim.
3. **First stop = accept the flip.** Never add to a loser (R-MGMT-02). Two stops in the same direction = stop trading that direction.
4. **Lower high + lower low = trend, not chop.** Two of each = stop calling it "chop."
5. **3 layers agree (dots + SMC + price) = act, don't hope.** The 3rd dip was the sign.
6. **"Need to recover" is the enemy.** When you feel it, size to zero and re-read the tape.