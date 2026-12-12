# Trade analysis vs reports — 11-24 EU session (first hour)

Source: `NinjaTrader Grid 2026-12-03 01-26 AM.csv` (21 trades, 06:52–08:01 UTC).
Reports: `07-09am_open/reports/*` (17 historical sessions). No 11-24 outcome used to *judge* — only to score preventability after the fact.

## Headline
| Metric | Value |
|---|---|
| Trades | 21 |
| Win rate | **66.7%** (14W / 7L) |
| Avg win | **+$165.20** |
| Avg loss | **−$394.45** |
| **Net** | **−$448.36** |

**The day was a winner ruined by one 11-minute spiral.** Win rate is fine; the *size* of losses is the whole problem (avg loss ≈ 2.4× avg win).

## Where the money went (by entry-time cluster)
| Cluster | n | Net | W/L |
|---|---|---|---|
| A 06:52–07:03 | 2 | **+224.68** | 2/2 |
| **B 07:07–07:18** | 5 | **−1,800.80** | **1/5** |
| C 07:19–07:29 | 6 | +484.04 | 5/6 |
| D 07:32–07:40 | 3 | −220.48 | 2/3 |
| E 07:45–07:56 | 4 | +589.36 | 3/4 |
| F 07:58–08:01 | 1 | +274.84 | 1/1 |

Every cluster except B is net positive (**+1,352.44**). Cluster B alone is **−1,800.80** — more than the entire day's loss.

## Cluster B — the damage, trade by trade
| # | Pos | Entry→Exit | Time | Exit | P&L |
|---|---|---|---|---|---|
| 3 | Long | 26,933.25 → 26,902.50 | 07:07:52 | Stop1 | **−620.16** |
| 4 | Long | 26,915.75 → 26,902.50 | 07:10:52 | Stop1 | −270.16 |
| 5 | Long | 26,903.50 → 26,883.25 | 07:11:52 | Close | −410.16 |
| 6 | Short | 26,883.50 → 26,877.75 | 07:13:43 | Close | +109.84 |
| 7 | Long | 26,883.75 → 26,853.50 | 07:15:23 | Stop1 | **−610.16** |

## How preventable? (against the reports)
1. **Wrong zone entirely.** 07:07–07:18 sits in the **dead gap** between the 07:06 and 07:20 recurrence windows. `report_start_of_hour.md` §3: **07:00 = chance (p=1.000)**; the next real anchor is **08:00**. The reports give **no edge** here → every trade in B is a coin flip. **Preventable by not trading the chop.**
2. **Faded a high-volume give-back.** The DB shows the 07:06 drop on **~20.7K vol (1.5–1.8×)** = conviction selling (`trade-analysis.md` L182: don't fade). Trade #3 went **long at 26,933.25** straight into that. **Preventable.**
3. **Double-open / averaged down.** #4 added to #3's losing long; #5 and #7 kept longing after 3 straight stops. That's the "not accepting direction change" spiral — your own lesson. **Preventable by no-averaging (R-MGMT-02).**
4. **The wins prove the reports work.** Clusters C/E/F (the +1,352) land on the **07:20 / 07:30 / 07:47 / 08:00** windows — exactly where the reports say the signal is.

## Verdict
- **~$1,800 of the loss was preventable** — not by better entries, but by **not trading 07:07–07:18 at all** and **not adding to losers.**
- The reports didn't fail you; you traded the one zone they explicitly call chance, and you fought the volume.
- **Rule to drill:** when price is between report windows and volume is elevated against you → **flat is a position.** Accept the direction flip on the *first* stop, not the fourth.