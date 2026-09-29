# Trade Analysis Framework

## 🦝 Session Logging Protocol

**Before every trading session, create a new `.md` file in `Trading sessons/` folder.**

### Naming Convention
```
YYYY-MM-DD_INSTRUMENT_SessionN.md
```
Example: `2026-07-28_NQ_Session1.md`

### File Structure
Each session file must have 3 sections:
1. **Prediction** — Your trade plan, market read, and entry rationale (written BEFORE the trade)
2. **Raccoon Feedback** — Data-driven analysis and roast (written at entry time)
3. **Result** — Actual outcome (filled in AFTER the trade closes)

### Workflow
1. Open a new session → create the `.md` file with Prediction + Feedback sections
2. Execute the trade
3. After exit → fill in the Result section
4. Repeat for each trade in the session

---

## Purpose

Systematic approach to analyzing individual trades and trade clusters. Focuses on understanding what led to each trade's final result.

## Analysis Levels

### Level 1: Individual Trade
**When:** After every session, review 1-2 worst trades

**Questions to answer:**
1. **Entry quality:** Was the entry at a good price relative to recent action?
2. **Direction alignment:** Was the trade direction aligned with the market regime?
3. **Stop placement:** Was the stop at a logical level (swing low/high, ATR-based)?
4. **Target logic:** Was the target realistic given volatility?
5. **Timing:** Did the trade have enough time to play out?
6. **Emotional state:** What was the trader feeling at entry?

**Data to check:**
- Entry price vs recent high/low (1-min bars)
- MAE/MFE (how far price moved against/in favor)
- ETD (how long the trade lasted)
- Exit reason (stop, target, manual close)
- Market regime at entry time

### Level 2: Trade Cluster
**When:** When 2+ consecutive trades go wrong

**Questions to answer:**
1. **Pattern:** Are the trades all the same direction?
2. **Timing:** Are they clustered in time (revenge trading)?
3. **Escalation:** Did losses get bigger?
4. **Common factor:** Same setup, same time of day, same market condition?

**Data to check:**
- Direction of each trade in the cluster
- Time between trades
- Profit progression (getting worse?)
- Market condition during the cluster

### Level 3: Session-Level
**When:** End of each session

**Questions to answer:**
1. **Direction bias:** Which direction was more profitable?
2. **Regime alignment:** Did trades align with the market regime?
3. **Mistake frequency:** How many common mistakes occurred?
4. **Pattern emergence:** What patterns appeared?

## Trade Analysis Template

```markdown
# Trade N — [Direction] [Instrument] @ [Price]

## Basic Info
- Entry: [price] at [time]
- Exit: [price] at [time]
- Duration: [seconds]
- Profit: $[amount]

## Market Context
- Regime: [trending/ranging/transition]
- Price vs VWAP: [above/below] by [X] ticks
- Recent range: [high] - [low]
- Key level: [support/resistance at X]

## Analysis
- Entry quality: [good/poor] — [reasoning]
- Direction alignment: [aligned/misaligned] — [reasoning]
- MAE: $[amount] ([X] ticks)
- MFE: $[amount] ([X] ticks)
- MAE/MFE ratio: [X] — [signal]

## 🎯 Prediction Scorecard
| # | Prediction (≤ 10 words) | Type | Outcome | P&L Impact | Worst? |
|---|-------------------------|------|---------|------------|--------|
| 1 | Price breaks 29100 resistance | Direction | ❌ Wrong | -$125 | ☐ |
| 2 | Volume confirms breakout | Confirmation | ❌ Wrong | -$125 | ☐ |
| 3 | 15-min hold for target | Time | ✅ Right | +$0 | ☐ |
| 4 | Delta stays positive | Microstructure | ❌ Wrong | -$125 | ☑ |

**Outcome:** ✅ Right / ❌ Wrong / ⚠️ Partial  
**Type:** Direction / Confirmation / Level / Time / Microstructure / Volatility  
**Worst?:** Check the single most costly wrong prediction (☑ = yes)

## What Went Wrong (if losing)
1. [Factor 1]
2. [Factor 2]
3. [Factor 3]

## What to Do Differently
1. [Action 1]
2. [Action 2]
```

## Feedback Parameters for Analysis

### Entry Quality
- **Entry vs recent high:** (entry - max(high_last_5_bars)) / ATR
- **Entry vs VWAP:** (entry - VWAP) / ATR
- **Entry vs overnight range:** Where entry falls in overnight high/low

### Trade Quality
- **MAE/MFE ratio:** MFE / MAE — < 1.0 = fighting the market
- **Time in loss:** Percentage of trade spent in negative territory
- **Exit vs optimal:** How close exit was to best price during trade

### Pattern Detection
- **Same-direction streaks:** Consecutive trades in same direction
- **Revenge clusters:** 3+ losses in same direction
- **Duration patterns:** Short holds losing, long holds winning (or vice versa)

## Integration with Queries

### Useful queries for trade analysis:
1. `consecutive_losing_trades.py` — shows individual trades in losing streaks
2. `last_2h_trades.py` — shows trade details with time_spent_open
3. `consecutive_mistakes.py` — shows streak summaries

### New queries to build:
1. `trade_entry_quality.py` — entry vs recent high, VWAP, ATR
2. `trade_pattern_detection.py` — detect counter-trend entries, revenge clusters
3. `session_regime_analysis.py` — market regime + trade alignment

## Rule Book Cross-References

This analysis framework maps to the following rules in `TradingRuleBook.md`:

| Analysis Level | Rule IDs |
|---|---|
| Individual Trade — Entry quality | R-ENTRY-01, R-ENTRY-02, R-ENTRY-03, R-ENTRY-04, R-ENTRY-05, R-ENTRY-06, R-ENTRY-07, R-ENTRY-08, R-ENTRY-09, R-ENTRY-10 |
| Individual Trade — MAE/MFE | R-MGMT-01, R-MGMT-08 |
| Individual Trade — Exit | R-MGMT-02, R-MGMT-03 |
| Trade Cluster — Pattern | R-MISTAKE-01, R-MISTAKE-02 |
| Session-Level — Mistakes | R-MISTAKE-02, R-MISTAKE-03, R-MISTAKE-04 |
| Session-Level — Structure | R-SESSION-01, R-SESSION-02, R-SESSION-03 |
| Safe Trading | R-ENTRY-10, R-MGMT-09 (observation) |

Quick reference: `TradingRuleBook-index.md`

## Key Principle

**Start with the data, not the story.** Let the numbers tell you what happened, then form a hypothesis about why. Always verify with the daily feedback and market context.

---

## 🎯 Real-Time Trade Management (While In a Trade)

**Purpose:** Actionable framework for managing an open position — reading the tape for best exit / least painful exit. No timestamps, only price/volume behavior.

### The Exit Decision Matrix

| Market Signal | What It Means | Action |
|---------------|---------------|--------|
| **Volume dries up** (current bar vol < 50% of prior 3-bar avg) | No conviction, market makers only | **Tighten stop to breakeven + 1 tick** or exit |
| **Price stalls at level** (3+ bars, < 4 tick range, vol fading) | Absorption / no follow-through | **Exit on next bar break against you** |
| **Volume spikes AGAINST you** (vol > 2x avg, price moves against) | New participants entering opposite side | **Exit immediately — don't hope** |
| **Volume spikes FOR you** (vol > 2x avg, price moves your way) | Momentum confirmation | **Trail stop to prior bar low/high** |
| **Delta/CVD divergence** (price makes new extreme, delta doesn't) | Exhaustion | **Exit on next bar close** |
| **Fast move > 2x ATR in < 3 min** | Overextension / climax | **Take partial, trail rest tight** |
| **Pullback holds VWAP / EMA / prior swing** | Healthy continuation | **Hold, trail stop to structure** |
| **Pullback breaks VWAP / EMA / prior swing with volume** | Trend change | **Exit — bias flipped** |

### The "First Pushback" Rule

**When price moves in your favor, then pulls back — that's your exit signal.**

1. **Identify the impulse leg** — fast move with volume in your direction
2. **Wait for the pullback** — 1-3 bars against you, lower volume
3. **If pullback holds** (price stabilizes, vol drops) → **trail stop to pullback low/high**
4. **If pullback breaks with volume** → **exit immediately**

> **Why:** The first pullback after an impulse is where scalpers exit and new participants enter. If they enter against you, the move is done.

### Volume-Price Exit Checklist (Mental, Every Bar)

While in a trade, ask **every bar close**:

- [ ] **Volume:** Higher / lower / same vs prior 3 bars?
- [ ] **Delta:** Aggressive buyers / sellers / balanced?
- [ ] **Range:** Expanding / contracting?
- [ ] **Close position:** Near high (bullish) / near low (bearish) / middle (indecision)?
- [ ] **Level test:** Are we at a prior swing high/low, VWAP, overnight H/L?

**If 3+ bars show: lower volume + contracting range + closes against you → EXIT.**

### Stop Management Protocol

| Phase | Stop Placement |
|-------|----------------|
| **Entry** | Logical structure (swing low/high + 1-2 ticks) OR 1.5x ATR |
| **After 1st favorable bar** | Move to breakeven + commission |
| **After impulse leg complete** | Trail to prior bar low/high (1-bar trail) |
| **At target zone** | Trail to 1-min EMA or VWAP |
| **If chop > 5 min** | Exit — time stop hit |

> **Never widen a stop.** Only tighten or trail.

### Reading the Tape for "Least Painful Exit"

**When the trade isn't working but hasn't hit stop:**

| Signal | Exit Quality | How to Execute |
|--------|--------------|----------------|
| **Price grinds sideways 5+ min, vol fading** | Good — minimal slippage | Market order on next bar |
| **Slow bleed against you, each bar lower high** | Fair — some slippage | Limit at prior bar low/high |
| **Sudden vol spike against you** | Poor — max slippage | **Market order NOW** (don't limit) |
| **Price at your entry, vol dead** | Best — scratch | Limit at entry (scratch) |

### Bias Flip Recognition (While In Trade)

**You're long. When do you flip to short bias?**

1. **Structure break:** Price breaks prior swing low WITH volume > 1.5x avg
2. **VWAP reclaim fails:** Price tests VWAP from above, rejects with volume
3. **Delta shift:** CVD rolls over, makes lower high while price makes higher high
4. **Time:** > 10 min in chop, no follow-through either way

**Action:** Exit long. **Do not immediately short.** Wait for confirmation (pullback + volume spike down).

---

## 📋 Pre-Trade Checklist (Before Every Entry)

**Write this down or say it aloud:**

- [ ] **Direction:** Long / Short — why? (trend, range, reversal, breakout)
- [ ] **Entry trigger:** What specific price action confirms? (break + retest, vol spike, etc.)
- [ ] **Stop:** Where? Logical level + buffer. Dollar risk = $[X]
- [ ] **Target:** Where? Next structure / measured move / ATR multiple. R:R = [X]:1
- [ ] **Time limit:** Max hold = [X] min. If not working by then → exit
- [ ] **Session context:** London open / NY open / lunch / close? Volume expected?
- [ ] **Mental state:** Calm / tilted / revenge / FOMO? If not calm → **don't enter**

---

## 🔍 Post-Trade Exit Analysis (For Review)

**After every trade, answer:**

1. **Was the exit planned or reactive?**
2. **Did I exit at first pushback or hold for "more"?**
3. **What did volume/delta do at my exit?**
4. **Could I have trailed 1-bar and caught more?**
5. **Did I scratch when I should have? Or hold when I should have scratched?**
6. **What would "least painful exit" have looked like?**

**Track this metric:** `Exit Quality Score = (Actual Exit - Worst Price) / (Best Price - Worst Price)`
- 1.0 = perfect exit at high/low
- 0.5 = middle of range
- 0.0 = worst possible exit

**Target: > 0.6 average over 20 trades.**

---

## 🦝 Raccoon Coaching Rules (Quick Reference)

| Situation | Raccoon Says |
|-----------|--------------|
| In trade, vol dies, price chops | "Exit. The trash truck left." |
| In trade, pullback holds, vol drops | "Trail stop. Hoard the shiny." |
| In trade, vol spikes against you | "RUN. Don't be the raccoon in the headlights." |
| Up 3 winners, considering 4th | "Session protection mode. Eat a bagel." |
| Down 2 losses, want revenge | "60-second keyboard break. Stare at a wall." |
| Manual closing losers | "Let the bracket work. You're not smarter than your stop." |
| End of session, up money | "Close platform. The dumpster is empty." |
| Buying range top, no confirmation | "You're not a breakout trader. You're a raccoon at the buffet." |
| Pre-London, chasing breakout | "London hasn't opened. The dumpster is still locked." |
| Exhaustion print in drawdown | "That's the signal. The trash truck just dumped gold." |
| Hope trade, full size | "Hope is not a strategy. Size it like you know it's a guess." |

---

## 📚 Session Pattern Library (From 2026-07-27)

### Pattern 1: Pre-London Range Top Buy (07:38)
**Setup:** Price at range top (28715-28717 tested 4x), zero positive delta on rallies, 20 min to London open
**Entry:** Long 28703.75 (hope trade for 8am rally)
**Result:** -20.25 ticks, stop hit at 07:50 flush
**Rules Violated:** R-ENTRY-07, R-LIQ-06, R-MGMT-06
**Lesson:** Never buy range top without confirmation. Pre-London = range-fade only.

### Pattern 2: Exhaustion Print in Drawdown (07:45)
**Signal:** +1,490 delta at 28688.25 (5,046 vol) — session low
**Context:** Long from 07:38 at -18 ticks
**Action Taken:** Stop hit at 07:50 second flush (28683.50)
**Correct Action:** Hold or add — exhaustion = reversal signal
**Rules Violated:** R-ENTRY-06, R-MGMT-06
**Lesson:** Exhaustion print at your stop level = signal to hold/add, not exit.

### Pattern 3: London Open Regime Change (08:00)
**Signal:** 15,951 vol, +1,599 delta at 08:00
**Context:** Pre-London range 28680-28701
**Result:** Explosive move to 28714 (+25 ticks from 07:53)
**Lesson:** 08:00 is REGIME CHANGE. Pre-London positions/bias must be reset.

### Pattern 4: Digestion Zone Trap (09:30-11:35)
**Setup:** Volume drops >40% from 09:00 peak (14,560 → 2.5K-4K). Range compresses >50% (28t → 5-10t). CVD flat (±50).
**Behavior:** Price chops in 5-10 tick range. No directional conviction. 21 trades attempted, $3 net after commission.
**Rules Violated:** R-SESSION-01 (21 violations), R-MISTAKE-02 (3 revenge clusters), R-MGMT-04 (wide stops in tight range)
**Lesson:** Digestion zone = NO EDGE. 21 trades to make $3 = raccoon chasing wrappers in empty dumpster. Walk away.

### Pattern 5: 12:00 UTC Structural Selloff (12:00-12:30)
**Signal:** 12:00 bar — Volume 11,973 (4x digestion), Delta -1,363 (strong sell), CVD dropping.
**Follow-through:** 12:01-12:30 sustained selling, 95-tick crush to 28653.
**Violation:** Trades #39-40 went LONG at 12:02-12:03 into the selloff. Cost: -$290.
**Recovery:** Trades #41-52 SHORT from 12:22 = +$918.
**Rules Violated:** R-SESSION-02 (missed structural signal), R-ENTRY-02 (LONG into downtrend)
**Lesson:** 12:00 UTC = STRUCTURAL EVENT. WAIT for bar close. Delta = direction. Trade the delta, not your hope.

### Pattern 6: 12:30 UTC Economic Data Acceleration (12:30+)
**Signal:** 12:30 bar — Volume 15,841, Delta -1,145. Acceleration of 12:00 trend.
**Behavior:** Trend continuation with high volume. 12:30-13:11 = clean SHORT trend.
**Result:** 12 trades, +$918, 83% win rate.
**Rules Followed:** R-SESSION-02, R-ENTRY-02, R-MGMT-05
**Lesson:** 12:30 = CONFIRMATION of 12:00 direction. If you missed 12:00, 12:30 is your second chance. Trade the trend.

---

## 🔗 Cross-References to Other Docs

| Doc | What It Contains | Reference Here |
|-----|------------------|----------------|
| `market-feedback.md` | Daily check template, regime detection, volume analysis | Pre-session data check parameters |
| `trading-reference.md` | Hard rules, entry timing, session phases, coaching philosophy | Quick rules reference |
| `TradingRuleBook.md` | Full 28 rules with SQL, analysis integration | Rule details & data parameters |
| `TradingRuleBook-index.md` | One-page quick reference, scenario cheat sheets | Rule lookup by ID/tag/scenario |

---

*Updated: 2026-08-06*  
*Part of the TradingRuleBook series — template, rules, index, and analysis framework.* ✨