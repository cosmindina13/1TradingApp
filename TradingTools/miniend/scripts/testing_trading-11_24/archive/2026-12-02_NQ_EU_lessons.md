# 11-24 EU session — what happened & what to carry forward

Session: NQ 11-24, EU open (playback). 21 trades, 06:52–08:01 UTC. Final: **−$448.36**.
Win rate 66.7% (14W/7L) — but avg loss (−$394) ≈ 2.4× avg win (+$165). A winning day ruined by one spiral.

## What happened
- **Cluster A 06:52–07:03 (+$224):** #1 short, #2 long — both on the 06:58/07:02 windows. Report-supported.
- **Cluster B 07:07–07:18 (−$1,800):** #3–7. The "double dip in the wrong direction." This is the whole loss.
- **Clusters C–F (+$1,352):** 07:19–08:01, landing on the 07:20/07:30/07:47/08:00 windows. The reports worked.

## The failure — not the read, the recovery reflex
First wrong read (market went down, not up) was survivable. The account died on **needing to win it back**:
#3 long into a high-vol drop → #4 double-open → #5/#7 kept longing after 3 stops. The 3rd dip was visible on all 3 chart layers; the recovery reflex overrode it.

## Signs that WERE there (07:06–07:13, from the DB)
| Time | Close | OBV | MFI |
|---|---|---|---|
| 07:03 | 26,939 | 163,594 (peak) | 60.8 |
| 07:06 | 26,923.5 | 106,947 | 41.2 |
| 07:11 | 26,902.25 | 60,647 | 35.3 |
| 07:13 | 26,878.25 | 29,935 | 29.6 |
- 07:08 high 26,945 = **lower high** (vs 07:03 26,949.5) → up-leg over.
- Staircase of lower lows 26,915→26,906→26,900→26,886→26,875 = **downtrend, not chop**.
- OBV bleeding + MFI sliding 60→30 = **distribution** (conviction selling), not exhaustion.
- 07:07–07:18 = **dead zone** (07:00=chance p=1.000, next anchor 08:00) → no edge.

## Your interpretations — recorded as YOURS (not erased)
These are your reads, kept verbatim intent, tagged by whether the data settled them:

| Your interpretation | Status |
|---|---|
| **Zig-zag formation = chop impression** | **SUBJECTIVE / NOT disproven as a pattern.** Legs do alternate (shared_legs detects them). What bit you in cluster B was reading the zig-zag as *directionless* while the sequence was a lower-high/lower-low staircase. The formation is real; the "chop" label is the subjective part — unproven either way as a standalone read. |
| Market trailing upwards (pre-07:00) | Supported into 07:03 (higher highs to 26,949.5), then ended at the 07:08 lower high. |
| Scalpers exhausted → recovery (07:04–07:07) | **Disproven by data** — OBV peaked 07:03 then bled to 29,935; MFI 60→30 = distribution, not exhaustion. |
| First 2 min up = double signal, continue up | **Disproven** — the bounce was a lower high (26,945 < 26,949.5). |
| Drop in price + high volume = recovery | **Disproven / backwards** — high-vol drop = conviction (continuation). |

**Rule of record:** a subjective read (like zig-zag) stays on the table until a *measurement* contradicts it. Don't let a disproven read (high-vol=recovery) survive, and don't over-correct a merely-unproven one (zig-zag) into "wrong."

## Corrected rules (the master table)
| Price | Volume | Meaning | Action |
|---|---|---|---|
| ↓ | HIGH | conviction selling | **don't fade** (continuation) |
| ↓ | LOW | exhaustion | fade / recovery likely |
| ↑ | HIGH | real buying | hold / trail |
| ↑ | LOW | weak / short-cover | **get out** |

Plus:
1. **Between report windows = flat is a position.**
2. **First stop = accept the flip. Never average down.** Two stops same direction = stop that direction.
3. **Lower high + lower low = trend, not chop.**
4. **3 layers agree (dots + SMC + price) = act, don't hope.**
5. **"Need to recover" = size to zero and re-read.**
6. **Direction has no edge (smc §B 8D/9U)** — a directional trade needs a volume trigger, not a hunch.

## Resources (all available; use them)
- `replaydata.duckdb` bars_1min/15sec — O/H/L/C + volume.
- **`obv_mfi_1min` (NEW)** — per-minute OBV + MFI(14); `TradingTools/etl/build_obv_mfi.py`.
- Charttools spike chart — box event + dots + SMC.
- 7-9am reports — recurrence windows, §3 chance, §5 give-back.
- `trade-analysis.md` — volume/exhaustion/no-averaging rules.

## Docs in this folder
- `2026-12-02_NQ_EU.md` — session log (predictions #1/#2 + summary).
- `2026-12-02_NQ_EU_trade_analysis.md` — cluster-by-cluster preventability.
- `2026-12-02_NQ_EU_signs_missed.md` — the tape + signs + resources.
- `11-24_trading.md` / `_critique.md` — original plan + main-model critique.
- `bonsai_*` — Bonsai's independent critique + comparison.
- `NinjaTrader Grid 2026-12-03 01-26 AM.csv` — all 21 fills.