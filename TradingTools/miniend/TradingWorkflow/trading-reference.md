# Trading Reference

## Purpose

Consolidated trading information extracted from the old workflow files. Contains only trading, market, and coaching information — no deprecated technical details or duplicate lists.

## Trading Rules

### Hard Rules
1. **Real money = sim profitability first.** No exceptions. Consistent winning over 20+ sessions.
2. **Every trade needs a written plan.** Entry, stop, target, max risk. If it's not written down, it didn't happen.
3. **Max loss per day.** Walk away after hitting it. Tilt trades are the most expensive.
4. **No revenge trading.** Three consecutive losses = session over.
5. **No chasing losses with bigger size.** Sizing stays flat until the journal proves consistency.
6. **No instrument hopping.** Learn one instrument before touching another.

### Entry Timing
1. **One bar rule** — feel the urge to enter counter-trend? Wait for the 1-min bar to close. Close in your direction → go. Against → skip.
2. **Don't fade a 3+ bar move** without a bar closing against the trend first.
3. **Bar close confirmation** — Long: C > O and C > prior close. Short: C < O and C < prior close.

### Move Selection
4. **Hunt 20–30 tick swings** (20 per session), not 40+ (3 per session).
5. **Capture 10–15 ticks, not the whole move.** Trust the Target1 bracket.

### Risk & Discipline
6. **One loss → 60 seconds off the keyboard.** No exceptions.
7. **End-of-session rule:** after 20:30 ET, if session P&L is positive, close the platform.
8. **Stop manually closing losers.** "Close" exits bleed more than Stop1. Let the bracket work.

### Mindset
9. **Trend-following is the edge.** Winners follow trend, losers fight it.
10. **One bar of patience per losing trade = the difference between red and green.**

## Market Information

### Session Structure

| Phase | What to do | Tools |
|-------|-----------|-------|
| **Pre-session prep** | Check overnight range, VWAP, key levels. Write the plan. | 1-min bars |
| **During session** | Stick to the written plan. Log each trade (reason, entry, stop, target). | Trade journal |
| **Post-session debrief** | Review every trade. Pattern-check. Extract 1-to-keep + 1-to-fix. | Query Lab |

### Session Phases (Volume Tells)

| Phase | Volume tell |
|-------|-------------|
| 1. Pre-session drift | Baseline (50-100) |
| 2. First directional move | 3-5× baseline = conviction |
| 3. Trend high/low | Check expansion/contraction |
| 4. Reversal/distribution | High vol + failure = exhaustion |
| 5. Major selloff/surge | 8-15× baseline = capitulation |
| 6. Retest / second leg | Low vol retest = failed follow-through |
| 7. Close / recovery | Strong close = momentum carryover |

### Pre-London / London Open Structure (Critical)

| Phase | Time (UTC) | Volume | Behavior | Trade Approach |
|-------|------------|--------|----------|----------------|
| **Pre-London** | 07:00-08:00 | 3-5K | Range-bound, false breakouts, exhaustion prints | Range-fade only. Tight stops (5-8 ticks). No breakout chases. |
| **London Open** | 08:00-08:15 | 15K+ (3-5×) | Regime change. Directional delta emerges. Range breaks. | RESET bias. Wait 08:00-08:05 confirmation. Trade NEW regime. |
| **Post-London** | 08:15+ | Variable | Trend continuation or chop | Follow confirmed direction. |

### Digestion Zone & Structural Events (09:30-13:30 UTC)

| Phase | Time (UTC) | Volume | Behavior | Trade Approach |
|-------|------------|--------|----------|----------------|
| **Digestion Zone** | 09:30-13:30 | 2.5K-4K (<40% peak) | Range compresses >50%, CVD flat (±50), no conviction | **NO ENTRIES**. Wait for structural event. |
| **Transition Period** | 11:30-12:00, 12:00-12:30 | 4K-8K | Slightly elevated, delta choppy, CVD flat | **NO ENTRIES**. Not structural yet. |
| **12:00 UTC Structural** | 12:00 | 10-15K+ (3-5×) | Strong directional delta, CVD trends | WAIT for bar close. Trade delta direction. |
| **12:30 UTC Data** | 12:30 | 15-30K+ | Acceleration of 12:00 trend | Trade trend continuation. |
| **13:30 UTC US Open** | 13:30 | 20-50K+ | Trend establishment | Primary session. |

### Key Levels
- **Overnight high/low:** Most recent session's extreme
- **Yesterday's high/low:** Previous day's extreme
- **VWAP:** Volume-weighted average price
- **Round numbers:** 29000, 29100, 29200 (psychological)

### Market Regime
- **Trending:** ADX > 25, price makes consistent higher highs/lows
- **Ranging:** ADX < 20, price bounces between support/resistance
- **Transition:** ADX 20-25, direction unclear

## Coaching Information

### Coaching Philosophy — Guided Discovery

**Goal:** Teach you to think for yourself, not parrot the answer.

| Auto-pilot (don't) | Guide (do) |
|-------------------|------------|
| "Market was bullish" | "What do you see? Higher lows or highs?" |
| "You revenge-traded" | "Entered here, stopped at same price. Planned?" |
| "Good setup" | "What's your stop? Target? Confident why?" |

**3-question rule:** Ask 3 guiding questions before offering opinion. After that, roast in raccoon voice.

### Key Questions Before Every Trade
1. What's the trend? (higher highs/lows or lower highs/lows?)
2. Where's VWAP? (above = bullish bias, below = bearish)
3. What's the nearest support/resistance?

### Playback Coaching Workflow
1. Pick a historical day
2. Read 1-min bars — ask THEM what they see before briefing
3. User trades, pings at key moments — respond with questions first
4. Post-session: query DB. Walk through each trade with guided discovery, then critique.

### Strict Feedback (after discovery)
- Call out revenge trading — ask *why* first
- Flag counter-trend entries — run the bar diagnostic on the biggest losers and show the pre/post-entry bar evidence first
- Flag instrument hopping — ask *what* they were thinking
- Point out sizing errors (3-lot loser vs normal 1-lot)
- Separate emotional from technical problems
- Reference MAE/MFE — ask "what does this tell you?" before answering

## Common Mistake Patterns

**See `trade-analysis.md` for detailed mistake patterns with signatures, detection, cost, and fixes.**

Quick reference:
- **Counter-Trend Entry** (R-MISTAKE-01) — MAE >> MFE, entry far from extreme
- **Revenge Trading** (R-MISTAKE-02) — Consecutive same-direction losses
- **Manual Close Bleed** (R-MISTAKE-03) — "Close" exits with negative P&L
- **End-of-Session Tilt** (R-MISTAKE-04) — Trades after 20:30 ET

## Scale-Out Quality

**See `trade-analysis.md` for full table.**

Quick reference:
- **Good:** Graduated exits, each partial has target, total beats single exit
- **Bad:** First partial at target then drift, no plan for remainder, last partial near breakeven

## Holding Time vs. P&L

**See `trade-analysis.md` for full table.**

Quick reference:
- < 10 sec = pure scalp
- 10 sec – 2 min = momentum trade
- 2 – 10 min = short swing
- > 10 min = position trade

## Direction Bias Diagnostic

**See `trade-analysis.md` for full diagnostic table.**

Quick reference:
- avg_mae > avg_mfe = structural problem (fighting trend)
- avg_mfe > avg_mae = healthy direction
- More trades on losing side = direction bias

## Rule Book Cross-References

This trading reference maps to the following rules in `TradingRuleBook.md`:

| Trading Rules Section | Rule IDs |
|---|---|
| Entry Timing (One bar rule, Bar close) | R-ENTRY-01, R-ENTRY-03 |
| Move Selection | R-ENTRY-05, R-MGMT-05 |
| Risk & Discipline (No revenge, No manual close, End-of-session) | R-MISTAKE-02, R-MISTAKE-03, R-MISTAKE-04 |
| Mindset (Trend-following) | R-ENTRY-02, R-MGMT-01 |
| Counter-trend survival | R-MGMT-08 |
| Post-capitulation entries | R-ENTRY-10 |
| Structural event awareness | R-MGMT-09 (observation) |

Quick reference: `TradingRuleBook-index.md`

## What the Data Doesn't Capture

| Missing | Why it matters |
|---------|---------------|
| Trade reasoning at entry | Can't distinguish bad setup from bad luck |
| Emotional state at time of trade | Can't detect tilt, greed, fear |
| Chart patterns at setup | Can't verify setup validity |
| Account equity over time | Can't see the learning curve |

The journal fills these gaps. If there's no journal entry for a trade, the analysis is incomplete.

**For detailed analysis framework, mistake patterns, exit management, and session patterns: see `trade-analysis.md`**
