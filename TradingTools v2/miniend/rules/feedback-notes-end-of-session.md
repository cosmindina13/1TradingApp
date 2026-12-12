> **Gathered 2026-12-12 for rules re-organisation (gather step — verbatim, unorganised).**
> Full sources preserved at the paths below; nothing edited, nothing dropped.

> Source: `E:\1TradingApp\TradingTools\miniend\scripts\Notes.md lines 194-251 (## Session Summary (Updated) + Raccoon Feedback + Lessons + closing sections)`
## 📦 Session Summary (Updated)

| Metric | Value |
|---|---|
| **Trades committed** | 3 |
| **P&L** | **+$56.96** |
| **Win rate** | 67% (2/3) |
| **Predictions recorded** | 2 |
| **Predictions scored** | 1 (Partial) |
| **Avg capture rate** | 48% (MFE captured / MFE available) |


### 🦝 Raccoon Feedback — Full Session Review

**ROAST:**
### Lessons Learned
### Lessons Improved on  - we should add a section for rules that i keep breaking. but rules are under revision so dont improve on it just yet. the issue is that the same rules will me mentioned all the time, so they  need to be more targetted for that region. 


### 🔍 Analysis

**07:24 bar pushed to 27792 (resistance) but Delta = -1016**, that implies something has calculated those measurments, we should add them as well. can we do it with a script ? and how we would do it write report and run the numbers with a script at the end or can we do it on a trigger like the way E:\1TradingApp\TradingTools\miniend\scripts\scribe_v1 imports data, make some of that data trigger the scripts for our calculations? 

**What Actually Happened**
- Entered near session low (27764) on pullback
- Quick 15-tick pop to 27780
- Stop1 hit at target — clean scalp
- MAE minimal (only 0.75 ticks against)
- Price went to 27805 (MFE +15 ticks) but pulled back
The **What Actually Happened** shounds intresting but again, if we can do it with a script insted of manualy
E:\1TradingApp\TradingTools\miniend\scripts\testing_trading-11_26\WHAT_ACTUALLY_HAPPENED_measurements.md should have most of the possibilies, excluding the violations, how many can be placed in a scipt that does that automatically? and with what difficulty? 


--- Also good, but i dont know how to define them ... yet:
**What You Did Right:**
✅ Trade 1: Bought pullback, quick scalp, honored stop
✅ Trade 5: Trend follow pullback, clean
✅ Trade 12: **Bought London open low (27901), held to 27926** — best trade
✅ Recognized range-bound context initially

**What to Improve:**
⚠️ Trades 2-4: Pre-London breakout chases at resistance (R-ENTRY-07, R-ENTRY-01, R-MISTAKE-02)
⚠️ Trades 6-7: Micro scalps with MAE > MFE (fighting tape)
⚠️ Trade 8: Held chop 4+ min — time stop violation
⚠️ Trade 9: Bought Pre-London high (5 min to London)
⚠️ Trade 10: Bought London open high (27929) — chased
⚠️ **Pattern:** Buying highs in ranging markets (Pre-London & London open)


## 📅 Session Phase Schedule (UTC)

Is using dated info. should use the events in the scripts/sections, only major and events customed build should be mentioned . should contain events only up to 2:30 (when USA opens)

## 📜 Carried-forward rules (from 11-25 — DOCTRINES ONLY)

should be documented and saved in the db but not passed around from day to day. but it should be part of ### Lessons Learned
