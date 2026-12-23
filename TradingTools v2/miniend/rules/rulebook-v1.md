> **Gathered 2026-12-12 for rules re-organisation (gather step — verbatim, unorganised).**
> Full sources preserved at the paths below; nothing edited, nothing dropped.

> Source: `E:\1TradingApp\TradingTools\miniend\TradingWorkflow\TradingRuleBook.md (whole file)`
---
toc:
  sections: [R-LIQ, R-ENTRY, R-MGMT, R-MISTAKE, R-SESSION, Safe-Trading]
  rules_count: 28
last_audited: 2026-09-02
---

# Trading Rule Book

> **Purpose:** A single source of truth for trading rules — structured, measurable, and referenceable during trade analysis.
> Each rule follows the template in `TradingRuleBook-template.md`.  
> Quick reference: see `TradingRuleBook-index.md`.

---

## Section 1: Liquidity & Structure

### R-LIQ-01 🔺 Support Zones

**Concept:** Support is a price floor — a level where buy orders (bids) cluster heavily. When price drops toward that zone, buyers step in and absorb selling pressure.

**Status:** ACTIVE
**Precedence:** -
**Origin:** `TradingRuleBook.md` — `miniend/rules/rulebook-v1.md` section heading (record source; per-rule origin date UNKNOWN — no per-rule origin stamp exists in the source)
**Lifecycle:** UNKNOWN (backfilled — no lifecycle state recorded in the source)
**Owner:** UNKNOWN (backfilled — source names no per-rule owner; no author field exists in `TradingRuleBook.md`)
**Vintage:** UNKNOWN (backfilled — no per-rule vintage/date exists; only file-level stamps `created 2026-07-28` / `last_audited 2026-09-02`)
**redirect_to:** -
**Trigger Conditions:**
- Large bid liquidity visible on your DOM (green clusters).
- Price often bounces upward when it touches that zone.
- Indicates demand strength — traders see value there.
- If broken, it often flips into new resistance (buyers become trapped and sell).

**Visual (Heatmap/DOM):** Support zones appear as bright green horizontal bands near the bottom of the price ladder on your heatmap — thick liquidity that price struggles to penetrate. On the DOM, large green bid stacks sit at or just below the current price level.

**Data Parameters (reference only — query_intent, not executable until verified):**
```text
SELECT ts, low as level FROM bars WHERE low < LAG(low, 2) AND low < LEAD(low, 2) ORDER BY ts DESC LIMIT 3;
```
Check entry price vs nearest support level — if entry is within 1 ATR of support, the zone is relevant.

**Analysis Integration:** When a trade loses money, check if the entry was above a known support zone with no bounce confirmation. If price broke through support and continued down, the trade was structurally flawed from entry. Cost: typically -$300 to -$600 per violation.

**What to Do Differently:** Wait for price to test support and bounce (1-min bar close in your favor) before entering. If support is broken, flip your bias — don't try to catch a falling knife.

**Tags:** `#support` `#dom` `#liquidity` `#daily-check`

**Cross-references:** R-LIQ-02 (Resistance — the flip side), R-ENTRY-01 (Bar Close Rule), R-ENTRY-02 (Trend Alignment)

---

### R-LIQ-02 🔴 Resistance Zones

**Concept:** Resistance is a price ceiling — a level where sell orders (asks) stack up. When price rises toward that zone, sellers unload contracts and cap the move.

**Status:** ACTIVE
**Precedence:** -
**Origin:** `TradingRuleBook.md` — `miniend/rules/rulebook-v1.md` section heading (record source; per-rule origin date UNKNOWN — no per-rule origin stamp exists in the source)
**Lifecycle:** UNKNOWN (backfilled — no lifecycle state recorded in the source)
**Owner:** UNKNOWN (backfilled — source names no per-rule owner; no author field exists in `TradingRuleBook.md`)
**Vintage:** UNKNOWN (backfilled — no per-rule vintage/date exists; only file-level stamps `created 2026-07-28` / `last_audited 2026-09-02`)
**redirect_to:** -
**Trigger Conditions:**
- Large ask liquidity (red clusters).
- Price tends to stall or reverse downward.
- Indicates supply strength — traders think price is too high.
- If broken, it often becomes new support (sellers flip to buyers).

**Visual (Heatmap/DOM):** Resistance zones show as bright red or orange bands above current price on your DOM Surface — heavy sell liquidity. On the heatmap, thick red horizontal walls appear at or just above the current price level.

**Data Parameters (reference only — query_intent, not executable until verified):**
```text
SELECT ts, high as level FROM bars WHERE high > LAG(high, 2) AND high > LEAD(high, 2) ORDER BY ts DESC LIMIT 3;
```
Check entry price vs nearest resistance — if entry is within 1 ATR of resistance, the zone is relevant.

**Analysis Integration:** When a trade loses money, check if the entry was below a known resistance zone with no rejection confirmation. If price broke through resistance and continued up, the trade was structurally flawed. Cost: typically -$300 to -$500 per violation.

**What to Do Differently:** Wait for price to test resistance and get rejected (1-min bar close against you) before entering in the opposite direction. If resistance is broken, flip your bias — don't fight a breakout.

**Tags:** `#resistance` `#dom` `#liquidity` `#daily-check`

**Cross-references:** R-LIQ-01 (Support — the flip side), R-ENTRY-01 (Bar Close Rule), R-ENTRY-02 (Trend Alignment)

---

### R-LIQ-03 🧱 Liquidity Walls

**Concept:** Liquidity walls are thick horizontal bands of resting buy or sell orders on the heatmap — not just support/resistance levels, but actual order book depth that price must consume before continuing.

**Status:** ACTIVE
**Precedence:** -
**Origin:** `TradingRuleBook.md` — `miniend/rules/rulebook-v1.md` section heading (record source; per-rule origin date UNKNOWN — no per-rule origin stamp exists in the source)
**Lifecycle:** UNKNOWN (backfilled — no lifecycle state recorded in the source)
**Owner:** UNKNOWN (backfilled — source names no per-rule owner; no author field exists in `TradingRuleBook.md`)
**Vintage:** UNKNOWN (backfilled — no per-rule vintage/date exists; only file-level stamps `created 2026-07-28` / `last_audited 2026-09-02`)
**redirect_to:** -
**Trigger Conditions:**
- Visible as bright green (bid) or bright red (ask) bands on the heatmap.
- Price slows, stalls, or reverses when it encounters a wall.
- Thicker walls take longer to consume; thinner walls get blown through quickly.
- Walls that survive 2+ tests are stronger; walls consumed on first touch are weaker.

**Visual (Heatmap/DOM):** On the heatmap, a liquidity wall appears as a dense horizontal band 5-20 ticks wide. Green walls below price = support. Red walls above price = resistance. The thickness of the band correlates with the volume of resting orders.

**Data Parameters (reference only — query_intent, not executable until verified):**

**Analysis Integration:** When a trade goes against you, check if you entered right before a known liquidity wall. If price hit a wall and reversed, your stop got run. Cost: typically -$400 to -$800 per violation when the wall is strong.

**What to Do Differently:** Identify major liquidity walls before entering. Enter on the side of the wall (buy near green walls, sell near red walls). Avoid entering right before a thick wall in the direction of your trade.

**Tags:** `#dom` `#liquidity` `#support` `#resistance`

**Cross-references:** R-LIQ-01, R-LIQ-02, R-ENTRY-05 (Entry vs Recent Range)

---

### R-LIQ-04 📊 Market Regime

**Concept:** The market is either trending (making consistent higher highs/lows or lower highs/lows), ranging (bouncing between support and resistance), or in transition (direction unclear). Your strategy must match the regime.

**Status:** ACTIVE
**Precedence:** -
**Origin:** `TradingRuleBook.md` — `miniend/rules/rulebook-v1.md` section heading (record source; per-rule origin date UNKNOWN — no per-rule origin stamp exists in the source)
**Lifecycle:** UNKNOWN (backfilled — no lifecycle state recorded in the source)
**Owner:** UNKNOWN (backfilled — source names no per-rule owner; no author field exists in `TradingRuleBook.md`)
**Vintage:** UNKNOWN (backfilled — no per-rule vintage/date exists; only file-level stamps `created 2026-07-28` / `last_audited 2026-09-02`)
**redirect_to:** -
**Trigger Conditions:**
- **Trending:** Price makes consistent higher highs/lows (uptrend) or lower highs/lows (downtrend). Volume expands on trend legs, delta shows sustained directional flow. CVD trends consistently.
- **Ranging:** Price bounces between support and resistance without a clear direction. Volume balanced, delta chops around zero, CVD flat (±50). Range defined by clear liquidity walls.
- **Transition:** Direction unclear, price consolidates before breaking out. Volume declining from prior trend, delta mixed, CVD flattening. Range compressing.

**Visual (Heatmap/DOM):** In a trending regime, the heatmap shows directional flow — liquidity consumed on one side. In a ranging regime, the heatmap shows balanced walls on both sides. In transition, walls are thin and easily consumed in both directions.

**Data Parameters (reference only — query_intent, not executable until verified):**
```text
-- Trending: 3+ consecutive higher highs/lows (1-min bars)
-- Volume on trend legs > 1.5x avg, delta consistent sign
-- CVD trending (slope > 0.5 or < -0.5 over 10 bars)

-- Ranging: Price between clear support/resistance
-- Volume < avg, delta chops ±200, CVD flat (ABS(cvd) < 50)
-- Range > 15 ticks, < 40 ticks

-- Transition: Prior trend structure broken
-- Volume declining, delta mixed, CVD flattening
-- Range compressing > 30% from trend range
```

Also check: price vs VWAP (above = bullish bias, below = bearish), and overnight range position.

**Analysis Integration:** When a trade loses money, check if the trade direction aligned with the regime. Counter-trend trades in a strong trending regime are the most expensive mistakes. Cost: -$500 to -$1,200 per violation in a strong trend.

**What to Do Differently:** In trending regimes, only take trades in the direction of the trend. In ranging regimes, fade support/resistance. In transition, stay out or take very small positions until a breakout confirms direction.

**Tags:** `#regime` `#direction` `#daily-check`

**Cross-references:** R-ENTRY-02 (Trend Alignment), R-LIQ-01, R-LIQ-02

---

### R-LIQ-05 🎯 Key Levels

**Concept:** Key levels are price points that have acted as support, resistance, or magnets in the past — overnight high/low, yesterday's high/low, VWAP, and round numbers. Price tends to react when it approaches these levels.

**Status:** ACTIVE
**Precedence:** -
**Origin:** `TradingRuleBook.md` — `miniend/rules/rulebook-v1.md` section heading (record source; per-rule origin date UNKNOWN — no per-rule origin stamp exists in the source)
**Lifecycle:** UNKNOWN (backfilled — no lifecycle state recorded in the source)
**Owner:** UNKNOWN (backfilled — source names no per-rule owner; no author field exists in `TradingRuleBook.md`)
**Vintage:** UNKNOWN (backfilled — no per-rule vintage/date exists; only file-level stamps `created 2026-07-28` / `last_audited 2026-09-02`)
**redirect_to:** -
**Trigger Conditions:**
- **Overnight high/low:** Most recent session's extreme — fresh, untested by current market participants.
- **Yesterday's high/low:** Previous day's extreme — tested by current participants.
- **VWAP:** Volume-weighted average price — acts as a magnet throughout the day.
- **Round numbers:** 29000, 29100, 29200 — psychological levels where orders cluster.

**Round numbers — on-demand only (decision 2026-12-10):** A round-number grid (nearest 100s around a reference price, ±100/±200) is **not opening/pre-session information** and must not be carried through a report as standing key levels. It is derived at the moment of a decision, from the *current* price, and considered only then. Expiry — whichever comes first: (1) price travels through the level by a significant margin (market routinely goes well past these numbers), or (2) max ~2h from when the grid was computed. After expiry the grid is irrelevant: discard it, and re-derive from current price only if a decision at that moment needs it. Round numbers alone are a psychological/order-cluster hypothesis, not tested support/resistance — the rejection/bounce confirmation requirement above still applies.

**Visual (Heatmap/DOM):** Key levels appear as areas of concentrated liquidity on the heatmap. Round numbers often show thicker walls than non-round levels. VWAP shows as a dynamic level that shifts throughout the day.

**Data Parameters (reference only — query_intent, not executable until verified):**
```text
-- Overnight high/low
SELECT MAX(high) as high, MIN(low) as low FROM bars WHERE date < today ORDER BY date DESC LIMIT 1;

-- VWAP from first 30 min
SELECT SUM(price * volume) / SUM(volume) as vwap FROM bars WHERE time <= '09:30';
```
Check entry price vs all key levels — if entry is within 1 ATR of a key level, the level is relevant.

**Analysis Integration:** When a trade loses money, check if the entry was near a key level without confirmation. If price hit a key level and reversed, the trade was poorly timed. Cost: typically -$200 to -$500 per violation.

**What to Do Differently:** Before entering, check all key levels. Wait for price to test a key level and show rejection/bounce confirmation before entering. If price breaks through a key level, don't try to fade it — follow through.

**Tags:** `#support` `#resistance` `#daily-check` `#entry-quality`

**Cross-references:** R-LIQ-01, R-LIQ-02, R-ENTRY-01, R-ENTRY-04

---

## Section 2: Entry Quality

### R-ENTRY-01 ⏱️ Bar Close Rule

**Concept:** Feel the urge to enter counter-trend? Wait for the 1-min bar to close. Close in your direction → go. Against → skip. Never enter mid-bar on a counter-trend setup.

**Status:** ACTIVE
**Precedence:** -
**Origin:** `TradingRuleBook.md` — `miniend/rules/rulebook-v1.md` section heading (record source; per-rule origin date UNKNOWN — no per-rule origin stamp exists in the source)
**Lifecycle:** UNKNOWN (backfilled — no lifecycle state recorded in the source)
**Owner:** UNKNOWN (backfilled — source names no per-rule owner; no author field exists in `TradingRuleBook.md`)
**Vintage:** UNKNOWN (backfilled — no per-rule vintage/date exists; only file-level stamps `created 2026-07-28` / `last_audited 2026-09-02`)
**redirect_to:** -
**Trigger Conditions:**
- Entry urge comes during a bar that's moving against your intended direction.
- Price is at or near a key level (support/resistance) but hasn't confirmed a bounce/rejection.
- The bar is still forming — you can't see the full picture yet.
- Entering before close means you're gambling on the bar's final direction.

**Visual (Heatmap/DOM):** On the 1-min chart, you see a bar forming that's pushing against a key level. The heatmap shows liquidity at that level, but the bar hasn't closed yet — you're watching it develop in real-time.

**Data Parameters (reference only — query_intent, not executable until verified):**

**Analysis Integration:** When a trade loses money, check if the entry was before the bar close. Counter-trend entries before bar close have a MAE/MFE ratio < 0.5 — price moves against you immediately. Cost: -$400 to -$700 per violation.

**What to Do Differently:** Always wait for the 1-min bar to close before entering a counter-trend setup. If the bar closes against you, skip the trade. If it closes in your favor, enter on the next bar's open.

**Tags:** `#entry-quality` `#counter-trend` `#bar-close`

**Cross-references:** R-ENTRY-02 (Trend Alignment), R-MISTAKE-01 (Counter-Trend Entry)

---

### R-ENTRY-02 📈 Trend Alignment

**Concept:** Winners follow the trend, losers fight it. Before entering, identify the dominant price movement — higher highs/lows (uptrend), lower highs/lows (downtrend), or no clear direction (ranging). Only enter in the direction of the trend.

**Status:** ACTIVE
**Precedence:** -
**Origin:** `TradingRuleBook.md` — `miniend/rules/rulebook-v1.md` section heading (record source; per-rule origin date UNKNOWN — no per-rule origin stamp exists in the source)
**Lifecycle:** UNKNOWN (backfilled — no lifecycle state recorded in the source)
**Owner:** UNKNOWN (backfilled — source names no per-rule owner; no author field exists in `TradingRuleBook.md`)
**Vintage:** UNKNOWN (backfilled — no per-rule vintage/date exists; only file-level stamps `created 2026-07-28` / `last_audited 2026-09-02`)
**redirect_to:** -
**Trigger Conditions:**
- **Uptrend:** Higher highs and higher lows — each bounce holds above the prior low.
- **Downtrend:** Lower highs and lower lows — each rally fails below the prior high.
- **Ranging:** No clear higher highs/lows or lower highs/lows — price bounces between support and resistance.
- Trend alignment means your entry direction matches the dominant price movement.

**Visual (Heatmap/DOM):** In an uptrend, the heatmap shows liquidity consumed on the ask side (buying pressure). In a downtrend, liquidity is consumed on the bid side (selling pressure). The DOM shows more aggressive orders in the trend direction.

**Data Parameters (reference only — query_intent, not executable until verified):**
```text
-- Entry vs recent high: (entry - max(high_last_5_bars)) / ATR
-- If entry is near or above recent highs in a downtrend, it's misaligned
```
Also check: price vs VWAP (above = bullish bias, below = bearish).

**Analysis Integration:** When a trade loses money, check if the entry direction aligned with the trend. MAE >> MFE is the signature of a counter-trend entry. Cost: -$500 to -$1,200 per violation in a strong trend.

**What to Do Differently:** Before entering, identify the trend using 1-min bars. Only take longs in an uptrend, shorts in a downtrend. In a ranging market, fade support/resistance. If unsure, stay out.

**Tags:** `#entry-quality` `#direction` `#regime` `#counter-trend`

**Cross-references:** R-LIQ-04 (Market Regime), R-ENTRY-01 (Bar Close Rule), R-MISTAKE-01 (Counter-Trend Entry)

---

### R-ENTRY-03 🛑 One-Bar Rule

**Concept:** Don't fade a 3+ bar move without a bar closing against the trend first. If price has moved 3+ bars in one direction, it has momentum — respect it. Wait for a bar to close against the trend before entering against it.

**Status:** ACTIVE
**Precedence:** -
**Origin:** `TradingRuleBook.md` — `miniend/rules/rulebook-v1.md` section heading (record source; per-rule origin date UNKNOWN — no per-rule origin stamp exists in the source)
**Lifecycle:** UNKNOWN (backfilled — no lifecycle state recorded in the source)
**Owner:** UNKNOWN (backfilled — source names no per-rule owner; no author field exists in `TradingRuleBook.md`)
**Vintage:** UNKNOWN (backfilled — no per-rule vintage/date exists; only file-level stamps `created 2026-07-28` / `last_audited 2026-09-02`)
**redirect_to:** -
**Trigger Conditions:**
- Price has moved 3+ consecutive 1-min bars in one direction (3+ higher closes for uptrend, 3+ lower closes for downtrend).
- The move has momentum — each bar closes further in the trend direction.
- Entering against this move without a reversal bar is gambling.
- A reversal bar (close against the trend) is required before considering a counter-trend entry.

**Visual (Heatmap/DOM):** On the 1-min chart, you see 3+ bars in a row moving in one direction. The heatmap shows consistent liquidity consumption in that direction. No reversal bar has formed yet.

**Data Parameters (reference only — query_intent, not executable until verified):**

**Analysis Integration:** When a trade loses money, check if it was entered against a 3+ bar move without a reversal bar. These trades have the worst MAE/MFE ratios — often 0.1 to 0.3. Cost: -$600 to -$1,000 per violation.

**What to Do Differently:** Count the bars. If 3+ bars have moved in one direction, wait for a bar to close against the trend before entering. If no reversal bar forms, stay out — let the trend continue without you.

**Tags:** `#entry-quality` `#counter-trend` `#bar-close`

**Cross-references:** R-ENTRY-01 (Bar Close Rule), R-ENTRY-02 (Trend Alignment), R-MISTAKE-01 (Counter-Trend Entry)

---

### R-ENTRY-04 📍 Entry vs VWAP

**Concept:** VWAP is the volume-weighted average price — the market's consensus fair value. Entering above VWAP with a short bias (or below VWAP with a long bias) means you're fighting the volume-weighted consensus. Align your entry side with VWAP.

**Status:** ACTIVE
**Precedence:** -
**Origin:** `TradingRuleBook.md` — `miniend/rules/rulebook-v1.md` section heading (record source; per-rule origin date UNKNOWN — no per-rule origin stamp exists in the source)
**Lifecycle:** UNKNOWN (backfilled — no lifecycle state recorded in the source)
**Owner:** UNKNOWN (backfilled — source names no per-rule owner; no author field exists in `TradingRuleBook.md`)
**Vintage:** UNKNOWN (backfilled — no per-rule vintage/date exists; only file-level stamps `created 2026-07-28` / `last_audited 2026-09-02`)
**redirect_to:** -
**Trigger Conditions:**
- Price above VWAP = bullish bias — longs are favored, shorts are fighting the tape.
- Price below VWAP = bearish bias — shorts are favored, longs are fighting the tape.
- Price at VWAP = neutral — either direction is acceptable with confirmation.
- The further from VWAP, the stronger the bias.

**Visual (Heatmap/DOM):** On the chart, VWAP appears as a dynamic line that shifts throughout the day. Price above VWAP shows buying pressure on the heatmap. Price below VWAP shows selling pressure.

**Data Parameters (reference only — query_intent, not executable until verified):**
```text
-- VWAP from first 30 min
SELECT SUM(price * volume) / SUM(volume) as vwap FROM bars WHERE time <= '09:30';
-- Entry vs VWAP: (entry - VWAP) / ATR
-- Above VWAP + long = aligned. Below VWAP + short = aligned.
```
Check entry price vs VWAP — if entry is on the wrong side of VWAP by more than 1 ATR, the trade is misaligned.

**Analysis Integration:** When a trade loses money, check if the entry was on the wrong side of VWAP. Entries against VWAP have a MAE/MFE ratio < 0.8 — price moves against you more than in your favor. Cost: -$300 to -$600 per violation.

**What to Do Differently:** Before entering, check price vs VWAP. If price is above VWAP, favor longs. If below, favor shorts. If price is at VWAP, wait for a bounce/rejection confirmation. Never enter significantly against VWAP without strong confirmation.

**Tags:** `#entry-quality` `#direction` `#daily-check`

**Cross-references:** R-ENTRY-02 (Trend Alignment), R-LIQ-05 (Key Levels), R-LIQ-04 (Market Regime)

---

### R-ENTRY-05 📏 Entry vs Recent Range

**Concept:** Your entry should be at a logical point relative to recent price action — not in the middle of a range with no context. Hunt 20-30 tick swings, not 40+ tick moves. Capture 10-15 ticks, not the whole move.

**Status:** ACTIVE
**Precedence:** -
**Origin:** `TradingRuleBook.md` — `miniend/rules/rulebook-v1.md` section heading (record source; per-rule origin date UNKNOWN — no per-rule origin stamp exists in the source)
**Lifecycle:** UNKNOWN (backfilled — no lifecycle state recorded in the source)
**Owner:** UNKNOWN (backfilled — source names no per-rule owner; no author field exists in `TradingRuleBook.md`)
**Vintage:** UNKNOWN (backfilled — no per-rule vintage/date exists; only file-level stamps `created 2026-07-28` / `last_audited 2026-09-02`)
**redirect_to:** -
**Trigger Conditions:**
- Good entries are near recent swing points (support/resistance), not in the middle of a range.
- Good entries have a clear stop placement (below swing low for longs, above swing high for shorts).
- Good entries have a realistic target (10-15 ticks, not 40+).
- Bad entries are in the middle of a range with no clear stop or target.

**Visual (Heatmap/DOM):** On the 1-min chart, good entries are near the edges of the recent range (near support for longs, near resistance for shorts). The heatmap shows liquidity at those edges. Bad entries are in the middle of the range where there's no liquidity edge.

**Data Parameters (reference only — query_intent, not executable until verified):**
```text
-- Entry vs recent high: (entry - max(high_last_5_bars)) / ATR
-- Entry vs recent low: (entry - min(low_last_5_bars)) / ATR
-- If entry is in the middle of the range (> 0.5 ATR from both edges), it's poorly placed
```
Check: entry distance from nearest swing point, stop distance, target distance.

**Analysis Integration:** When a trade loses money, check if the entry was in the middle of a range. These trades have poor risk/reward — the stop is too far, the target is too far, and there's no edge. Cost: -$200 to -$500 per violation.

**What to Do Differently:** Wait for entries near swing points. Place stops below/above the swing. Set realistic targets (10-15 ticks). If you can't find a logical entry point, stay out.

**Tags:** `#entry-quality` `#support` `#resistance`

**Cross-references:** R-LIQ-01, R-LIQ-02, R-LIQ-05, R-MGMT-04 (Stop Placement)

---

## Section 3: Trade Management

### R-MGMT-01 📉 MAE/MFE Ratio

**Concept:** MAE (Maximum Adverse Excursion) is how far price moved against you. MFE (Maximum Favorable Excursion) is how far it moved in your favor. The ratio MFE/MAE tells you if you're fighting the market (< 1.0) or riding it (> 1.0).

**Status:** ACTIVE
**Precedence:** -
**Origin:** `TradingRuleBook.md` — `miniend/rules/rulebook-v1.md` section heading (record source; per-rule origin date UNKNOWN — no per-rule origin stamp exists in the source)
**Lifecycle:** UNKNOWN (backfilled — no lifecycle state recorded in the source)
**Owner:** UNKNOWN (backfilled — source names no per-rule owner; no author field exists in `TradingRuleBook.md`)
**Vintage:** UNKNOWN (backfilled — no per-rule vintage/date exists; only file-level stamps `created 2026-07-28` / `last_audited 2026-09-02`)
**redirect_to:** -
**Trigger Conditions:**
- **MAE >> MFE (ratio < 1.0):** Fighting the market — price moves against you more than in your favor.
- **MAE ≈ MFE (ratio ≈ 1.0):** Coin flip — no edge in either direction.
- **MAE << MFE (ratio > 1.0):** Riding the trend — price moves in your favor more than against.
- **MAE = 0, MFE = 0:** Price never moved — trade was closed immediately at entry.

**Visual (Heatmap/DOM):** On the heatmap, a trade with high MAE shows price penetrating deep into the opposite liquidity zone before reversing. A trade with high MFE shows price flowing smoothly through favorable liquidity.

**Data Parameters (reference only — query_intent, not executable until verified):**
```text
-- MAE/MFE ratio: MFE / MAE
-- < 1.0 = fighting the market, > 1.0 = riding the trend
-- Direction bias: avg_mae > avg_mfe for a direction = structural problem
```
Query (reference only — unbound, not executable): `SELECT avg(mae), avg(mfe), avg(mfe)/avg(mae) as ratio FROM trades WHERE direction = 'Long'`.

**Analysis Integration:** Run this on every post-session debrief BEFORE looking at individual trades. If avg_mae > avg_mfe for a direction, there's a structural problem — price moves against you more than it ever moves in your favor. Cost: -$500 to -$1,500 per session if ignored.

**What to Do Differently:** If MAE >> MFE, stop taking trades in that direction. Identify why price moves against you — likely a trend alignment or entry quality issue. Fix the entry, not the exit.

**Tags:** `#mae-mfe` `#direction` `#daily-check`

**Cross-references:** R-ENTRY-02 (Trend Alignment), R-MISTAKE-01 (Counter-Trend Entry), R-MGMT-03 (Duration vs P&L)

---

### R-MGMT-02 📤 Scale-Out Quality

**Concept:** Good scale-outs are graduated exits as price moves favorably — each partial has a defined target. Bad scale-outs leave the remaining size to drift after the first partial at target.

**Status:** ACTIVE
**Precedence:** -
**Origin:** `TradingRuleBook.md` — `miniend/rules/rulebook-v1.md` section heading (record source; per-rule origin date UNKNOWN — no per-rule origin stamp exists in the source)
**Lifecycle:** UNKNOWN (backfilled — no lifecycle state recorded in the source)
**Owner:** UNKNOWN (backfilled — source names no per-rule owner; no author field exists in `TradingRuleBook.md`)
**Vintage:** UNKNOWN (backfilled — no per-rule vintage/date exists; only file-level stamps `created 2026-07-28` / `last_audited 2026-09-02`)
**redirect_to:** -
**Trigger Conditions:**
- **Good:** Graduated exits as price moves favorably. Each partial has a defined target. Total beats what a single exit would yield.
- **Bad:** First partial at target, rest left to drift. No plan for the remaining size. Last partial near break-even or worse.

**Visual (Heatmap/DOM):** On the chart, good scale-outs show price hitting target levels in sequence — Target1, Target2, Target3. Bad scale-outs show price hitting Target1, then drifting back to break-even or worse.

**Data Parameters (reference only — query_intent, not executable until verified):**
```text
-- Exit Type Distribution (JSON: type, count, pnl, pct)
-- Look for "Close" exits with negative P&L (manual close bleed)
-- Look for partial exits at target vs. drift-back exits
```
Query (reference only — unbound, not executable): `SELECT exit_type, count, avg(pnl) FROM trades GROUP BY exit_type`.

**Analysis Integration:** When a trade loses money, check if the exit was a manual close ("Close") instead of a stop or target. Manual closes bleed more than stops — the trader waits too long hoping for a reversal. Cost: -$500 to -$1,000 per session.

**What to Do Differently:** Set bracket orders (stop + target) and let them work. Don't manually close losing trades. If you must close early, close at the stop level — don't wait for further deterioration.

**Tags:** `#scale-out` `#manual-close` `#exit`

**Cross-references:** R-MISTAKE-03 (Manual Close Bleed), R-MGMT-04 (Stop Placement), R-MGMT-05 (Target Logic)

---

### R-MGMT-03 ⏳ Duration vs P&L

**Concept:** How long you hold a trade signals whether your thesis was valid. Short holds (< 10 sec) are pure scalps. Medium holds (10 sec - 2 min) are momentum trades. Long holds (2-10 min) are short swings. Very long holds (> 10 min) are position trades.

**Status:** ACTIVE
**Precedence:** -
**Origin:** `TradingRuleBook.md` — `miniend/rules/rulebook-v1.md` section heading (record source; per-rule origin date UNKNOWN — no per-rule origin stamp exists in the source)
**Lifecycle:** UNKNOWN (backfilled — no lifecycle state recorded in the source)
**Owner:** UNKNOWN (backfilled — source names no per-rule owner; no author field exists in `TradingRuleBook.md`)
**Vintage:** UNKNOWN (backfilled — no per-rule vintage/date exists; only file-level stamps `created 2026-07-28` / `last_audited 2026-09-02`)
**redirect_to:** -
**Trigger Conditions:**
- **< 10 sec:** Pure scalp — check if commission noise > edge.
- **10 sec - 2 min:** Momentum trade — typical for most sessions.
- **2 - 10 min:** Short swing — check for runners left too long.
- **> 10 min:** Position trade — check if the thesis was valid.
- If short holds lose but longer holds win (or vice versa), that's a clear adjustment signal.

**Visual (Heatmap/DOM):** On the chart, short holds show quick in-and-out trades. Long holds show trades that span multiple bars and time regions. The heatmap shows whether the trade captured the intended move or got caught in a reversal.

**Data Parameters (reference only — query_intent, not executable until verified):**
```text
-- ETD (Time in Force): entry_time to exit_time in seconds
-- Check: avg(etd) by direction, avg(etd) by win/loss
-- If short holds lose but long holds win, reduce hold time
-- If long holds lose but short holds win, increase hold time
```
Query (reference only — unbound, not executable): `SELECT avg(etd) as avg_duration, avg(profit) as avg_pnl FROM trades GROUP BY CASE WHEN efd < 60 THEN 'short' ELSE 'long' END`.

**Analysis Integration:** When a trade loses money, check if the duration was appropriate for the setup. If short holds consistently lose, the entry is poor. If long holds consistently lose, the thesis was invalid. Cost: -$200 to -$400 per session if ignored.

**What to Do Differently:** Match your hold time to your setup. For 20-30 tick swings, hold 10 sec - 2 min. For larger moves, hold 2-10 min. If your hold time doesn't match your edge, adjust — don't hold too long hoping for a reversal.

**Tags:** `#duration` `#exit` `#daily-check`

**Cross-references:** R-MGMT-01 (MAE/MFE Ratio), R-MGMT-04 (Stop Placement), R-MGMT-05 (Target Logic)

---

### R-MGMT-04 🛑 Stop Placement

**Concept:** Your stop should be at a logical level — below a swing low (for longs) or above a swing high (for shorts), or ATR-based. A stop too tight gets run by normal volatility. A stop too wide gives back too much profit.

**Status:** ACTIVE
**Precedence:** -
**Origin:** `TradingRuleBook.md` — `miniend/rules/rulebook-v1.md` section heading (record source; per-rule origin date UNKNOWN — no per-rule origin stamp exists in the source)
**Lifecycle:** UNKNOWN (backfilled — no lifecycle state recorded in the source)
**Owner:** UNKNOWN (backfilled — source names no per-rule owner; no author field exists in `TradingRuleBook.md`)
**Vintage:** UNKNOWN (backfilled — no per-rule vintage/date exists; only file-level stamps `created 2026-07-28` / `last_audited 2026-09-02`)
**redirect_to:** -
**Trigger Conditions:**
- **Good stops:** Below swing low (longs) or above swing high (shorts). 1-2 ATR from entry. Logical level that, if broken, means the thesis is wrong.
- **Bad stops:** Too tight (run by noise), too wide (gives back too much), or at random levels with no technical basis.
- **Stop placement** should account for volatility — wider in high vol, tighter in low vol.

**Visual (Heatmap/DOM):** On the chart, good stops are below recent swing lows where liquidity is thin. Bad stops are in the middle of a range where price can easily run them. The heatmap shows whether the stop is in a high-liquidity zone (likely to be run) or low-liquidity zone (safer).

**Data Parameters (reference only — query_intent, not executable until verified):**
```text
-- Stop distance: |entry - stop| in ticks
-- Stop vs swing: |stop - swing_low| in ticks (should be near swing)
-- Stop vs ATR: |entry - stop| / ATR (should be 1-2)
```
Query: check if stop was within 1 ATR of entry and near a swing point.

**Analysis Integration:** When a trade loses money, check if the stop was at a logical level. Stops in high-liquidity zones get run more often. Cost: -$300 to -$600 per violation when stops are poorly placed.

**What to Do Differently:** Place stops below swing lows (longs) or above swing highs (shorts). Use 1-2 ATR for stop distance. Avoid placing stops in the middle of a range or near obvious liquidity walls.

**Tags:** `#stop` `#entry-quality` `#risk`

**Cross-references:** R-ENTRY-05 (Entry vs Recent Range), R-MGMT-05 (Target Logic), R-MGMT-02 (Scale-Out Quality)

---

### R-MGMT-05 🎯 Target Logic

**Concept:** Your target should be realistic given the volatility and structure. Capture 10-15 ticks per trade, not the whole move. Set graduated targets (Target1, Target2, Target3) and scale out as price moves favorably.

**Status:** ACTIVE
**Precedence:** -
**Origin:** `TradingRuleBook.md` — `miniend/rules/rulebook-v1.md` section heading (record source; per-rule origin date UNKNOWN — no per-rule origin stamp exists in the source)
**Lifecycle:** UNKNOWN (backfilled — no lifecycle state recorded in the source)
**Owner:** UNKNOWN (backfilled — source names no per-rule owner; no author field exists in `TradingRuleBook.md`)
**Vintage:** UNKNOWN (backfilled — no per-rule vintage/date exists; only file-level stamps `created 2026-07-28` / `last_audited 2026-09-02`)
**redirect_to:** -
**Trigger Conditions:**
- **Good targets:** 10-15 ticks from entry. Near recent swing highs/lows or key levels. Graduated (multiple targets).
- **Bad targets:** Too ambitious (40+ ticks). No structure (random round number). Single target with no scale-out.
- **Target logic** should account for volatility — wider targets in high vol, tighter in low vol.

**Visual (Heatmap/DOM):** On the chart, good targets are near recent swing points or key levels where liquidity is visible. Bad targets are in the middle of nowhere with no structure. The heatmap shows whether the target is in a high-liquidity zone (likely to be hit) or low-liquidity zone (unlikely to be reached).

**Data Parameters (reference only — query_intent, not executable until verified):**
```text
-- Target distance: |target - entry| in ticks (should be 10-15)
-- Target vs structure: |target - swing_high| in ticks (should be near swing)
-- Target hit rate: count(exit_type = 'Target1') / total_trades (should be > 80%)
```
Query: check if target1 hit rate is > 80% and target distance is 10-15 ticks.

**Analysis Integration:** When a trade loses money, check if the target was realistic. Targets too far away mean the trade was held too long hoping for a big move. Cost: -$200 to -$400 per violation when targets are unrealistic.

**What to Do Differently:** Set Target1 at 10-15 ticks. Set Target2 at 20-25 ticks. Set Target3 at 30-40 ticks. Scale out at each target. If Target1 hit rate is < 80%, your targets are too aggressive.

**Tags:** `#target` `#scale-out` `#exit`

**Cross-references:** R-MGMT-02 (Scale-Out Quality), R-MGMT-04 (Stop Placement), R-ENTRY-05 (Entry vs Recent Range)

---

## Section 4: Mistake Patterns

### R-MISTAKE-01 🔻 Counter-Trend Entry

**Concept:** Entering against the dominant price movement. The signature is MAE >> MFE — price moves against you more than it ever moves in your favor. This is the most expensive mistake pattern.

**Status:** ACTIVE
**Precedence:** -
**Origin:** `TradingRuleBook.md` — `miniend/rules/rulebook-v1.md` section heading (record source; per-rule origin date UNKNOWN — no per-rule origin stamp exists in the source)
**Lifecycle:** UNKNOWN (backfilled — no lifecycle state recorded in the source)
**Owner:** UNKNOWN (backfilled — source names no per-rule owner; no author field exists in `TradingRuleBook.md`)
**Vintage:** UNKNOWN (backfilled — no per-rule vintage/date exists; only file-level stamps `created 2026-07-28` / `last_audited 2026-09-02`)
**redirect_to:** -
**Trigger Conditions:**
- **Signature:** Entering against the dominant price movement.
- **Detection:** MAE >> MFE, entry far from recent extreme.
- **Cost:** Large, consistent losses in one direction. -$500 to -$1,200 per violation.
- **Fix:** Wait for bar close confirmation, use 1-bar rule.

**Visual (Heatmap/DOM):** On the heatmap, counter-trend entries show price immediately penetrating deep into the opposite liquidity zone. The entry is at the edge of a range with no bounce confirmation.

**Data Parameters (reference only — query_intent, not executable until verified):**
```text
-- MAE/MFE ratio: MFE / MAE < 1.0 = fighting the market
-- Entry vs recent high: (entry - max(high_last_5_bars)) / ATR
-- If entry is far from recent extreme AND MAE/MFE < 1.0, it's counter-trend
```
Query (reference only — unbound, not executable): `SELECT avg(mae), avg(mfe), avg(mfe)/avg(mae) as ratio FROM trades WHERE direction = 'Long' AND ratio < 1.0`.

**Analysis Integration:** This is the raccoon's #1 roast target. "You bought LONG into a downtrend — the data shows MAE >> MFE. 🦝" Check every losing trade for this pattern. If 3+ consecutive trades in the same direction lose, it's revenge trading on top of counter-trend entries.

**What to Do Differently:** Check trend alignment (R-ENTRY-02) before every entry. Wait for bar close (R-ENTRY-01). Don't fade a 3+ bar move without a reversal bar (R-ENTRY-03). If price is moving against you immediately, exit — don't hope for a reversal.

**Tags:** `#counter-trend` `#mae-mfe` `#revenge`

**Cross-references:** R-ENTRY-01, R-ENTRY-02, R-ENTRY-03, R-MGMT-01, R-MISTAKE-02

---

### R-MISTAKE-02 🔁 Revenge Trading

**Concept:** Multiple entries in the same direction after a loss. The trader tries to "get even" by doubling down or re-entering in the same direction, hoping the market will reverse. This is not trading — it's a raccoon running into the same trash can 3 times.

**Status:** ACTIVE
**Precedence:** -
**Origin:** `TradingRuleBook.md` — `miniend/rules/rulebook-v1.md` section heading (record source; per-rule origin date UNKNOWN — no per-rule origin stamp exists in the source)
**Lifecycle:** UNKNOWN (backfilled — no lifecycle state recorded in the source)
**Owner:** UNKNOWN (backfilled — source names no per-rule owner; no author field exists in `TradingRuleBook.md`)
**Vintage:** UNKNOWN (backfilled — no per-rule vintage/date exists; only file-level stamps `created 2026-07-28` / `last_audited 2026-09-02`)
**redirect_to:** -
**Trigger Conditions:**
- **Signature:** Multiple entries in same direction after a loss.
- **Detection:** Consecutive losses, same direction, escalating size.
- **Cost:** -$1,000+ per cluster. -$3,000+ if all 3+ trades lose.
- **Fix:** 60-second keyboard break after each loss, max 3 consecutive losses.

**Visual (Heatmap/DOM):** On the chart, revenge trades show up as rapid-fire entries in the same direction, often at worse prices. The heatmap shows the trader chasing liquidity in the wrong direction.

**Data Parameters (reference only — query_intent, not executable until verified):**
```text
-- Consecutive same-direction losses: count trades where direction = prev_direction AND profit < 0
-- Time between trades: if < 5 min, likely revenge trading
-- Revenge trade detection: trades entered < 5 min after a loss
```
Query: check for 3+ consecutive same-direction losses with < 5 min between entries.

**Analysis Integration:** "Three consecutive [DIRECTION] losses? That's not trading, that's a raccoon running into the same trash can 3 times. Total cost: $[TOTAL]. The 60-second keyboard break exists for a reason. ✨" Check every losing cluster for this pattern.

**What to Do Differently:** After every loss, take a 60-second keyboard break. No exceptions. If you have 3 consecutive losses in the same direction, end the session. Don't try to get even — the market doesn't care about your P&L.

**Tags:** `#revenge` `#tilt` `#mistake`

**Cross-references:** R-MISTAKE-01 (Counter-Trend Entry), R-MGMT-01 (MAE/MFE Ratio), trading-reference.md (Hard Rule 4)

---

### R-MISTAKE-03 🧼 Manual Close Bleed

**Concept:** Closing losing trades manually instead of letting your stop execute. The trader waits too long hoping for a reversal, then closes at a worse price than the stop would have. This bleeds more money than letting the bracket work.

**Status:** ACTIVE
**Precedence:** -
**Origin:** `TradingRuleBook.md` — `miniend/rules/rulebook-v1.md` section heading (record source; per-rule origin date UNKNOWN — no per-rule origin stamp exists in the source)
**Lifecycle:** UNKNOWN (backfilled — no lifecycle state recorded in the source)
**Owner:** UNKNOWN (backfilled — source names no per-rule owner; no author field exists in `TradingRuleBook.md`)
**Vintage:** UNKNOWN (backfilled — no per-rule vintage/date exists; only file-level stamps `created 2026-07-28` / `last_audited 2026-09-02`)
**redirect_to:** -
**Trigger Conditions:**
- **Signature:** Closing losing trades manually instead of letting stop execute.
- **Detection:** "Close" exits with negative P&L.
- **Cost:** -$500 to -$1,000 per session. -$50 to -$100 per trade in unnecessary bleed.
- **Fix:** Let brackets work, no manual closes.

**Visual (Heatmap/DOM):** On the chart, manual close bleed shows the trade going against you, the stop level being approached, then the trader closing manually at a worse price. The heatmap shows the trader exiting in a high-liquidity zone instead of at the stop level.

**Data Parameters (reference only — query_intent, not executable until verified):**
```text
-- Exit Type Distribution (JSON: type, count, pnl, pct)
-- Look for "Close" exits with negative P&L
-- Manual close bleed: avg(pnl) for exit_type = 'Close' should be near 0, not negative
```
Query (reference only — unbound, not executable): `SELECT exit_type, count, avg(pnl) FROM trades WHERE exit_type = 'Close' AND pnl < 0`.

**Analysis Integration:** "You closed [COUNT] losers manually instead of letting your stop execute. Cost: $[AMOUNT]. That's $[PER_TRADE] per trade in unnecessary bleed. Let the bracket work, you feral trash panda. ✨" Check every session for this pattern.

**What to Do Differently:** Set bracket orders (stop + target) and let them work. Never manually close a losing trade. If you must exit early, exit at the stop level — don't wait for further deterioration. Your stop is there for a reason.

**Tags:** `#manual-close` `#scale-out` `#mistake`

**Cross-references:** R-MGMT-02 (Scale-Out Quality), R-MGMT-04 (Stop Placement), trading-reference.md (Risk Rule 3)

---

### R-MISTAKE-04 🌙 End-of-Session Tilt

**Concept:** Poor trades after 20:30 ET. The session is winding down, liquidity is thin, and the trader is tired. Scavenging when the dumpsters are empty — this is raccoon behavior, not trading.

**Status:** ACTIVE
**Precedence:** -
**Origin:** `TradingRuleBook.md` — `miniend/rules/rulebook-v1.md` section heading (record source; per-rule origin date UNKNOWN — no per-rule origin stamp exists in the source)
**Lifecycle:** UNKNOWN (backfilled — no lifecycle state recorded in the source)
**Owner:** UNKNOWN (backfilled — source names no per-rule owner; no author field exists in `TradingRuleBook.md`)
**Vintage:** UNKNOWN (backfilled — no per-rule vintage/date exists; only file-level stamps `created 2026-07-28` / `last_audited 2026-09-02`)
**redirect_to:** -
**Trigger Conditions:**
- **Signature:** Poor trades after 20:30 ET.
- **Detection:** Trades 40+ minutes after 20:30, especially if session is positive.
- **Cost:** -$800 from winning position. -$200 to -$400 per late trade.
- **Fix:** Close platform after 20:30 if P&L is positive.

**Visual (Heatmap/DOM):** On the chart, late-session trades show up in the thin liquidity zone after 20:30. The heatmap shows sparse liquidity — every trade moves the market significantly. The trader is chasing small moves in a dead market.

**Data Parameters (reference only — query_intent, not executable until verified):**
```text
-- Trades after 20:30 ET: filter entry_time > '20:30:00'
-- Check: total_pnl for late trades, count of late trades
-- If session P&L is positive but late trades are negative, it's tilt
```
Query (reference only — unbound, not executable): `SELECT count, sum(pnl) FROM trades WHERE entry_time > '20:30:00'`.

**Analysis Integration:** "Trades after 20:30 ET? That's not trading, that's raccoon behavior — scavenging when the dumpsters are empty. Cost: $[AMOUNT] from a winning position. Close the platform. ✨" Check every session for this pattern.

**What to Do Differently:** After 20:30 ET, if session P&L is positive, close the platform. Don't trade in thin liquidity — every trade moves the market and the edge disappears. If P&L is negative, you're already tilted — close anyway.

**Tags:** `#tilt` `#mistake` `#duration`

**Cross-references:** R-MGMT-03 (Duration vs P&L), trading-reference.md (Risk Rule 2), trading-reference.md (Risk Rule 8)

---

### R-LIQ-06 🌅 Pre-London Session Behavior

**Concept:** The 30-60 minutes before London open (07:00-08:00 UTC) has distinct characteristics — range-bound, lower volume (3-5K vs 15K+ at open), and frequent false breakouts as overnight positions are squared. This is NOT London open volume.

**Status:** ACTIVE
**Precedence:** -
**Origin:** `TradingRuleBook.md` — `miniend/rules/rulebook-v1.md` section heading (record source; per-rule origin date UNKNOWN — no per-rule origin stamp exists in the source)
**Lifecycle:** UNKNOWN (backfilled — no lifecycle state recorded in the source)
**Owner:** UNKNOWN (backfilled — source names no per-rule owner; no author field exists in `TradingRuleBook.md`)
**Vintage:** UNKNOWN (backfilled — no per-rule vintage/date exists; only file-level stamps `created 2026-07-28` / `last_audited 2026-09-02`)
**redirect_to:** -
**Trigger Conditions:**
- **Volume:** 3-5K per 1-min bar (vs 15K+ at 08:00 London open)
- **Range:** Tight, often 20-30 ticks between support/resistance
- **Delta:** Mixed, no sustained directional flow
- **Behavior:** False breakouts at range extremes, exhaustion prints at lows/highs
- **Time window:** ~07:00-08:00 UTC (pre-London)

**Visual (Heatmap/DOM):** On the heatmap, pre-London shows balanced green/red walls on both sides of price. No thick directional consumption. Volume bars are short. At 08:00, volume spikes 3-5x and directional delta appears.

**Data Parameters (reference only — query_intent, not executable until verified):**
```text
-- Pre-London volume check
SELECT AVG(volume) as avg_vol FROM bars_1min 
WHERE instrument = 'NQ' AND time >= '07:00' AND time < '08:00';
-- Compare to 08:00 volume
SELECT volume FROM bars_1min WHERE instrument = 'NQ' AND time = '08:00';
```
Pre-London avg vol typically 3-5K. London open 15K+.

**Analysis Integration:** When a trade loses money in pre-London, check if it assumed London-volume behavior (trend continuation, sustained delta). Pre-London trades should be range-fades with tight stops, not trend-following. Cost: -$300 to -$800 per violation.

**What to Do Differently:** In pre-London (07:00-08:00 UTC), trade range-bound: fade resistance, buy support. Stops tight (5-8 ticks). Targets 10-15 ticks. Do NOT chase breakouts — they fail. Wait for 08:00 volume confirmation for trend trades.

**Tags:** `#pre-london` `#regime` `#session-structure` `#daily-check`

**Cross-references:** R-LIQ-04 (Market Regime), R-ENTRY-05 (Entry vs Recent Range), R-MGMT-04 (Stop Placement)

---

### R-LIQ-07 🇬🇧 London Open Regime Change

**Concept:** At 08:00 UTC (London open), volume spikes 3-5x (15K+ vs 3-5K pre-London) and directional delta often emerges. This is a REGIME CHANGE — not a continuation of pre-London action. The first 5-15 minutes often print the session's true direction.

**Status:** ACTIVE
**Precedence:** -
**Origin:** `TradingRuleBook.md` — `miniend/rules/rulebook-v1.md` section heading (record source; per-rule origin date UNKNOWN — no per-rule origin stamp exists in the source)
**Lifecycle:** UNKNOWN (backfilled — no lifecycle state recorded in the source)
**Owner:** UNKNOWN (backfilled — source names no per-rule owner; no author field exists in `TradingRuleBook.md`)
**Vintage:** UNKNOWN (backfilled — no per-rule vintage/date exists; only file-level stamps `created 2026-07-28` / `last_audited 2026-09-02`)
**redirect_to:** -
**Trigger Conditions:**
- **Volume:** 15K+ at 08:00 (vs 3-5K pre-London)
- **Delta:** Sustained directional flow often appears
- **Range expansion:** First 5-15 min often sets session high/low
- **Behavior:** Pre-London range often breaks; exhaustion lows/highs get tested then reversed
- **Time window:** 08:00-08:15 UTC critical

**Visual (Heatmap/DOM):** At 08:00, heatmap shows thick directional consumption — one side of the book gets eaten. Volume bars spike. Pre-London walls get consumed.

**Data Parameters (reference only — query_intent, not executable until verified):**
```text
-- London open volume spike
SELECT volume, delta FROM bars_1min 
WHERE instrument = 'NQ' AND time = '08:00';
-- Compare to pre-London avg
SELECT AVG(volume) FROM bars_1min WHERE instrument = 'NQ' AND time >= '07:00' AND time < '08:00';
```
London open volume typically 3-5x pre-London average.

**Analysis Integration:** When a trade loses money at 08:00+, check if it was positioned for pre-London behavior (range-bound) but London brought trend. Or vice versa — positioned for trend but London chopped. Cost: -$400 to -$1,000 per violation.

**What to Do Differently:** At 08:00, RESET your bias. Don't carry pre-London positions blindly. Wait for 08:00-08:05 volume/delta to confirm direction. If pre-London exhaustion printed (e.g., +1,490 delta at low), London often reverses from there. Trade the NEW regime, not the old one.

**Tags:** `#london-open` `#regime-change` `#session-structure` `#daily-check`

**Cross-references:** R-LIQ-04 (Market Regime), R-LIQ-06 (Pre-London Session), R-ENTRY-02 (Trend Alignment)

---

### R-ENTRY-06 🎯 Exhaustion Print Recognition

**Concept:** An exhaustion print is a high-volume, high-delta bar at a session extreme that signals capitulation — the last aggressive participants getting flushed. It's a REVERSAL SIGNAL, not a continuation signal. Key: volume > 2x avg, delta > 2x avg, at session low (for longs) or high (for shorts).

**Status:** ACTIVE
**Precedence:** -
**Origin:** `TradingRuleBook.md` — `miniend/rules/rulebook-v1.md` section heading (record source; per-rule origin date UNKNOWN — no per-rule origin stamp exists in the source)
**Lifecycle:** UNKNOWN (backfilled — no lifecycle state recorded in the source)
**Owner:** UNKNOWN (backfilled — source names no per-rule owner; no author field exists in `TradingRuleBook.md`)
**Vintage:** UNKNOWN (backfilled — no per-rule vintage/date exists; only file-level stamps `created 2026-07-28` / `last_audited 2026-09-02`)
**redirect_to:** -
**Trigger Conditions:**
- **Volume:** > 2x recent 10-bar average
- **Delta:** > 2x recent 10-bar average magnitude, OPPOSITE to recent trend
- **Location:** At session low (buying exhaustion) or session high (selling exhaustion)
- **Follow-through:** Next 1-3 bars show absorption (opposite delta, price holds)
- **NOT:** A continuation bar (high vol + delta in trend direction)

**Visual (Heatmap/DOM):** On the heatmap, exhaustion shows as a thick wall being consumed rapidly at the extreme. Price spikes to the level, massive delta prints, then price stabilizes. The wall disappears (consumed).

**Data Parameters (reference only — query_intent, not executable until verified):**
```text
-- Exhaustion detection at session low
SELECT bucket, volume, delta, low FROM bars_1min 
WHERE instrument = 'NQ' AND low = (SELECT MIN(low) FROM bars_1min WHERE date = today)
AND volume > 2 * (SELECT AVG(volume) FROM bars_1min WHERE date = today AND bucket < current_bucket LIMIT 10)
AND delta > 2 * (SELECT AVG(ABS(delta)) FROM bars_1min WHERE date = today AND bucket < current_bucket LIMIT 10);
```

**Analysis Integration:** When a trade loses money buying a dip, check if an exhaustion print occurred WHILE in the trade (not before entry). The 07:45 +1,490 delta at 28688.25 was exhaustion — it happened 7 min after entry. Cost: -$500 to -$1,200 if ignored.

**What to Do Differently:** If you're in a drawdown and an exhaustion print occurs at your stop level — that's the signal to ADD or hold, not stop out. If you're flat, exhaustion print = high-probability entry. Wait for absorption confirmation (next 1-2 bars).

**Tags:** `#exhaustion` `#reversal` `#entry-quality` `#capitulation`

**Cross-references:** R-ENTRY-01 (Bar Close Rule), R-ENTRY-05 (Entry vs Recent Range), R-MGMT-04 (Stop Placement), R-MISTAKE-01 (Counter-Trend Entry)

---

### R-ENTRY-07 📍 Range Top/Bottom Discipline

**Concept:** Buying at range top (resistance) or selling at range bottom (support) without confirmation is a structural error. Range top = resistance zone with multiple rejections. Range bottom = support zone with multiple holds. Confirmation = bar close in your direction + positive delta on the bounce.

**Status:** ACTIVE
**Precedence:** -
**Origin:** `TradingRuleBook.md` — `miniend/rules/rulebook-v1.md` section heading (record source; per-rule origin date UNKNOWN — no per-rule origin stamp exists in the source)
**Lifecycle:** UNKNOWN (backfilled — no lifecycle state recorded in the source)
**Owner:** UNKNOWN (backfilled — source names no per-rule owner; no author field exists in `TradingRuleBook.md`)
**Vintage:** UNKNOWN (backfilled — no per-rule vintage/date exists; only file-level stamps `created 2026-07-28` / `last_audited 2026-09-02`)
**redirect_to:** -
**Trigger Conditions:**
- **Range top:** 3+ tests of resistance, all rejected with negative delta on rallies
- **Range bottom:** 3+ tests of support, all held with positive delta on bounces
- **No confirmation:** Entering mid-range or at extreme without bar close + delta confirmation
- **Confirmation:** 1-min bar closes in your direction, delta supports the move

**Visual (Heatmap/DOM):** At range top, heatmap shows thick red wall (asks). Price touches, delta negative, price drops. At range bottom, thick green wall (bids). Price touches, delta positive, price bounces.

**Data Parameters (reference only — query_intent, not executable until verified):**
```text
-- Range top detection: 3+ tests of same high zone
SELECT COUNT(*) FROM bars_1min 
WHERE high BETWEEN resistance_zone - 2 AND resistance_zone + 2
AND delta < 0;
-- Range bottom: 3+ tests of same low zone with positive delta on bounce
```

**Analysis Integration:** When a trade loses money at range extreme, check: was there confirmation? 07:38 long at 28703.75 = range top (28715-28717 tested 4x), zero positive delta on rallies. Cost: -$500 to -$1,500 per violation.

**What to Do Differently:** At range top: ONLY short with confirmation (bar close down + negative delta). At range bottom: ONLY long with confirmation (bar close up + positive delta). Mid-range: stay out or scalp small. Never "hope" for a breakout at range extreme.

**Tags:** `#range` `#support` `#resistance` `#entry-quality` `#confirmation`

**Cross-references:** R-LIQ-01 (Support Zones), R-LIQ-02 (Resistance Zones), R-ENTRY-01 (Bar Close Rule), R-ENTRY-05 (Entry vs Recent Range)

---

### R-ENTRY-08 🔄 Delta-Price Divergence Recognition

**Concept:** Price moving opposite to delta signals absorption (price up + negative delta) or distribution (price down + positive delta). This is a REVERSAL/CONTINUATION signal, not a trend signal. Entering in the direction of price when delta diverges is a structural entry error.

**Status:** ACTIVE
**Precedence:** -
**Origin:** `TradingRuleBook.md` — `miniend/rules/rulebook-v1.md` section heading (record source; per-rule origin date UNKNOWN — no per-rule origin stamp exists in the source)
**Lifecycle:** UNKNOWN (backfilled — no lifecycle state recorded in the source)
**Owner:** UNKNOWN (backfilled — source names no per-rule owner; no author field exists in `TradingRuleBook.md`)
**Vintage:** UNKNOWN (backfilled — no per-rule vintage/date exists; only file-level stamps `created 2026-07-28` / `last_audited 2026-09-02`)
**redirect_to:** -
**Trigger Conditions:**
- **Absorption:** Price rises, delta negative (sellers hitting bid aggressively, large passive buyers absorbing) → often precedes reversal down
- **Distribution:** Price falls, delta positive (buyers lifting offer aggressively, large passive sellers absorbing) → often precedes reversal up
- **Key:** High volume + delta opposite to price direction = passive side absorbing aggressive side
- **NOT a trend signal:** Do not enter in the direction of price move when delta diverges

**Visual (Heatmap/DOM):** Heatmap: price moves into liquidity wall, delta shows aggressive orders hitting wall, wall holds. DOM: large passive orders on one side, aggressive orders hitting them. Price ticks in the direction of the passive side's absorption.

**Data Parameters (reference only — query_intent, not executable until verified):**
```text
-- Absorption: price up, delta negative (sellers aggressive, buyers absorbing)
SELECT bucket, close, delta, volume FROM bars_1min
WHERE close > open AND delta < -1 * (SELECT AVG(ABS(delta)) FROM bars_1min WHERE date = today AND bucket < current_bucket LIMIT 10)
AND volume > 1.5 * (SELECT AVG(volume) FROM bars_1min WHERE date = today AND bucket < current_bucket LIMIT 10);

-- Distribution: price down, delta positive (buyers aggressive, sellers absorbing)
SELECT bucket, close, delta, volume FROM bars_1min
WHERE close < open AND delta > 1 * (SELECT AVG(ABS(delta)) FROM bars_1min WHERE date = today AND bucket < current_bucket LIMIT 10)
AND volume > 1.5 * (SELECT AVG(volume) FROM bars_1min WHERE date = today AND bucket < current_bucket LIMIT 10);
```

**Analysis Integration:** Trade 13 (2026-07-28 08:52): Price 27,924→27,956 (+32 ticks), delta -490, volume 11,772. **Absorption = distribution trap.** Shorted into bounce at 27,952 = wrong side. Trade worked (+$439) but process was wrong — entered in direction of price while delta signaled absorption. Cost of bad process: reinforced wrong behavior.

**What to Do Differently:** When price moves opposite to delta at key level: **WAIT.** Do not enter in direction of price move. Wait for delta to align with price OR for absorption to fail (price reverses with delta confirmation). If already in trade and divergence appears: tighten stop or exit.

**Tags:** `#delta-divergence` `#absorption` `#distribution` `#entry-quality` `#reversal`

**Cross-references:** R-ENTRY-02 (Trend Alignment), R-ENTRY-04 (Entry vs VWAP), R-ENTRY-06 (Exhaustion Print Recognition), R-ENTRY-07 (Range Top/Bottom Discipline)

---

### R-ENTRY-09 🎭 Fake Reversal Detection

**Concept:** A single counter-trend bar in a strong trend is often a fake reversal — a liquidity rebalance, not a trend change. Real reversals require follow-through: 2+ bars in the new direction with volume and delta confirmation. Entering on a single counter bar without follow-through is a structural entry error.

**Status:** ACTIVE
**Precedence:** -
**Origin:** `TradingRuleBook.md` — `miniend/rules/rulebook-v1.md` section heading (record source; per-rule origin date UNKNOWN — no per-rule origin stamp exists in the source)
**Lifecycle:** UNKNOWN (backfilled — no lifecycle state recorded in the source)
**Owner:** UNKNOWN (backfilled — source names no per-rule owner; no author field exists in `TradingRuleBook.md`)
**Vintage:** UNKNOWN (backfilled — no per-rule vintage/date exists; only file-level stamps `created 2026-07-28` / `last_audited 2026-09-02`)
**redirect_to:** -
**Trigger Conditions:**
- **Fake Reversal:** Single bar against trend, delta aligned with bar (not divergent), volume < 50% of trend bars, no follow-through in next 1-2 bars
- **Real Reversal:** 2+ consecutive bars against trend, delta divergent (absorption/distribution), volume ≥ trend bars, follow-through confirmed
- **Key differentiator:** Follow-through + delta divergence + volume. One bar = noise. Two+ bars with divergence = signal.

**Visual (Heatmap/DOM):** Heatmap: trend shows consistent directional consumption. Fake reversal = single bar touching opposite wall, wall holds, trend resumes. Real reversal = wall consumed, consumption shifts to other side.

**Data Parameters (reference only — query_intent, not executable until verified):**
```text
-- Fake reversal detection in uptrend (single red bar, then green resumes)
SELECT b1.bucket, b1.close, b1.delta, b1.volume, b2.close, b2.delta, b2.volume
FROM bars_15sec b1
JOIN bars_15sec b2 ON b2.bucket = b1.bucket + INTERVAL '15 seconds'
WHERE b1.close < b1.open  -- red bar
  AND b2.close > b2.open  -- next bar green
  AND b1.delta < 0        -- delta aligned with bar (not absorption)
  AND b1.volume < 0.5 * (SELECT AVG(volume) FROM bars_15sec WHERE date = today AND bucket < b1.bucket LIMIT 10)
  AND b2.volume > b1.volume;  -- follow-through volume

-- Real reversal detection (2+ bars against trend + delta divergence)
SELECT b1.bucket, b1.close, b1.delta, b1.volume, b2.close, b2.delta, b2.volume
FROM bars_15sec b1
JOIN bars_15sec b2 ON b2.bucket = b1.bucket + INTERVAL '15 seconds'
WHERE b1.close < b1.open  -- red bar
  AND b2.close < b2.open  -- second red bar
  AND b1.delta > 0        -- delta DIVERGENT (distribution)
  AND b2.delta > 0
  AND b1.volume > (SELECT AVG(volume) FROM bars_15sec WHERE date = today AND bucket < b1.bucket LIMIT 10);
```

**Analysis Integration:** 
- 08:40:15 (2026-07-28): Single red bar in uptrend, delta +325 (distribution), volume 1,813. **Real reversal** — follow-through confirmed, trend flipped down.
- 08:52:00: Single red bar in uptrend, delta -227 (aligned), volume 3,145. **Fake reversal** — next bar green with absorption (-103 delta), trend resumed up.
- 09:08:00: Red bar in downtrend, delta -290 (aligned), volume 3,024. **Fake reversal** — chop continued, trend resumed down.

**What to Do Differently:** On a single counter-trend bar: **WAIT.** Do not enter. Require 2+ bars with delta divergence + volume confirmation. If in a trade and fake reversal appears: hold (it's noise). If real reversal appears: exit or reverse.

**Tags:** `#fake-reversal` `#reversal-detection` `#follow-through` `#delta-divergence` `#entry-quality` `#15sec-bars`

**Cross-references:** R-ENTRY-02 (Trend Alignment), R-ENTRY-08 (Delta-Price Divergence), R-ENTRY-01 (Bar Close Rule), R-ENTRY-03 (One-Bar Rule)

---

### R-MGMT-06 📏 Position Sizing for "Hope" Trades

**Concept:** A "hope trade" is an entry without confirmation — buying resistance hoping for breakout, selling support hoping for breakdown, or entering early for a scheduled event (London open, news). These trades MUST use reduced size (50% or less) because the probability of immediate drawdown is high.

**Status:** ACTIVE
**Precedence:** -
**Origin:** `TradingRuleBook.md` — `miniend/rules/rulebook-v1.md` section heading (record source; per-rule origin date UNKNOWN — no per-rule origin stamp exists in the source)
**Lifecycle:** UNKNOWN (backfilled — no lifecycle state recorded in the source)
**Owner:** UNKNOWN (backfilled — source names no per-rule owner; no author field exists in `TradingRuleBook.md`)
**Vintage:** UNKNOWN (backfilled — no per-rule vintage/date exists; only file-level stamps `created 2026-07-28` / `last_audited 2026-09-02`)
**redirect_to:** -
**Trigger Conditions:**
- **Hope trade signals:** No bar close confirmation, no delta confirmation, entering for "event" (London open, news), buying resistance/selling support
- **Normal trade:** Confirmation present (bar close + delta + structure)
- **Hope trade sizing:** 50% normal size or less
- **Normal trade sizing:** Full size per risk rules

**Visual (Heatmap/DOM):** Hope trades show entry in the middle of a liquidity wall or at extreme with no absorption. Normal trades show entry at wall with absorption visible.

**Data Parameters (reference only — query_intent, not executable until verified):**
```text
-- Hope trade detection: entry without confirmation
-- No bar close in direction, no delta support, at range extreme
-- Check: entry_time vs bar_close_time, entry_delta vs recent_avg_delta
```

**Analysis Integration:** 07:38 long was a hope trade (bought range top for 8am rally). Full size = 18-tick drawdown = ±$400. Half size = ±$200. Cost difference: $200 per hope trade.

**What to Do Differently:** Before every entry, ask: "Is this a hope trade?" If yes (no confirmation, event-driven, range extreme), cut size to 50% or skip. If no (confirmation present), full size. Track hope trade win rate separately — it should be < 40%.

**Tags:** `#position-sizing` `#hope-trade` `#risk` `#confirmation`

**Cross-references:** R-ENTRY-01 (Bar Close Rule), R-ENTRY-05 (Entry vs Recent Range), R-ENTRY-07 (Range Top/Bottom Discipline), R-MGMT-04 (Stop Placement)

---

### R-MGMT-08 🍎 Counter-Trend MAE>MFE Survival

**Concept:** When a counter-trend entry produces MAE > MFE (price moves against you more than in your favor), the trade has no structural edge. Survival is luck, not skill — the eventual win depends on an external reversal that may not recur. If MAE/MFE ≥ 1.0 on a counter-trend entry, exit on the first structural break — don't wait for "luck."

**Status:** ACTIVE
**Precedence:** -
**Origin:** `TradingRuleBook.md` — `miniend/rules/rulebook-v1.md` section heading (record source; per-rule origin date UNKNOWN — no per-rule origin stamp exists in the source)
**Lifecycle:** UNKNOWN (backfilled — no lifecycle state recorded in the source)
**Owner:** UNKNOWN (backfilled — source names no per-rule owner; no author field exists in `TradingRuleBook.md`)
**Vintage:** UNKNOWN (backfilled — no per-rule vintage/date exists; only file-level stamps `created 2026-07-28` / `last_audited 2026-09-02`)
**redirect_to:** -
**Trigger Conditions:**
- **Trigger:** Entry against a fresh directional move (counter-trend)
- **Signature:** MAE exceeds MFE for the trade's life (MAE/MFE ≥ 1.0)
- **Survival cause:** External reversal, dead-cat bounce, or capitulation — NOT trade edge
- **Risk:** Repeat it and one of those reversals won't come
- **Time window:** Any — but most common during structural events and post-capitulation chaos

**Data Parameters (reference only — query_intent, not executable until verified):**
```text
|-- Counter-trend MAE>MFE detection
SELECT trade_num, direction, entry_price, mae_usd, mfe_usd,
       mae_usd/mfe_usd as ratio, exit_type, notes
FROM trades
WHERE mae_usd > mfe_usd
  AND ((direction = 'Long' AND entry_price > (SELECT AVG(high) FROM bars_1min WHERE date = session_date))
    OR (direction = 'Short' AND entry_price < (SELECT AVG(low) FROM bars_1min WHERE date = session_date)));
```

**Analysis Integration:** Trades 3 and 5 (2026-08-03 EU): Both counter-trend, both MAE>MFE, both survived only via external reversal. Trade 3: MAE $495 vs MFE $160 (3.1×), survived via 08:17 capitulation. Trade 5: MAE $300 vs MFE $210 (1.4×), survived via dead-cat bounce. Cost of repeating: one missed reversal = stop-out. **This rule is permanent — promoted from temp R-MGMT-08 on 2026-09-02.**

**What to Do Differently:** If MAE exceeds MFE on a counter-trend entry, exit on the first structural break (prior swing low/high with volume). Don't hope for a reversal — the reversal is a gift, not an expectation. If MAE/MFE < 0.5, the trade has conviction and can be held. If MAE/MFE ≥ 1.0, the trade is structurally wrong — exit, don't hope.

**Tags:** `#mae-mfe` `#counter-trend` `#risk-management` `#survival` `#daily-check`

**Cross-references:** R-MGMT-01 (MAE/MFE Ratio), R-MISTAKE-01 (Counter-Trend Entry), R-ENTRY-02 (Trend Alignment), R-ENTRY-03 (One-Bar Rule), R-ENTRY-10 (Post-Capitulation Stabilization Entry)

---

## Section 5: Session Structure

### R-SESSION-01 🕐 Digestion Zone Avoidance

**Concept:** After a structural volume event (London open 08:00 UTC, Euro open 09:00 UTC, US open 13:30 UTC), volume often drops >40% from peak and range compresses >50% as the market digests the move. CVD flattens (±50). This is a "digestion zone" — no directional conviction, no trend follow-through. Trading in digestion zones leads to chop losses.

**Status:** ACTIVE
**Precedence:** -
**Origin:** `TradingRuleBook.md` — `miniend/rules/rulebook-v1.md` section heading (record source; per-rule origin date UNKNOWN — no per-rule origin stamp exists in the source)
**Lifecycle:** UNKNOWN (backfilled — no lifecycle state recorded in the source)
**Owner:** UNKNOWN (backfilled — source names no per-rule owner; no author field exists in `TradingRuleBook.md`)
**Vintage:** UNKNOWN (backfilled — no per-rule vintage/date exists; only file-level stamps `created 2026-07-28` / `last_audited 2026-09-02`)
**redirect_to:** -
**Trigger Conditions:**
- **Volume drop:** >40% from structural event peak (e.g., 09:00 14,560 → 09:15 5,037 = 65% drop)
- **Range compression:** >50% from event range (e.g., 09:00 28t → 09:15 9t = 68% drop)
- **CVD flat:** ±50 cumulative volume delta (no net buying/selling pressure)
- **Time window:** Post-event digestion until next structural event (typically 09:30-13:30 UTC)

**Visual (Heatmap/DOM):** Volume bars shrink dramatically. Heatmap shows balanced green/red with no thick directional consumption. Price chops in tight range. DOM shows thin liquidity on both sides.

**Data Parameters (reference only — query_intent, not executable until verified):**
```text
-- Volume drop from event peak
SELECT 
  (1.0 - volume / (SELECT MAX(volume) FROM bars_1min WHERE date = today AND time >= event_time AND time < event_time + '30 min')) * 100 as pct_drop
FROM bars_1min WHERE instrument = 'NQ' AND time = current_time;

-- Range compression
SELECT 
  (1.0 - (high - low) / (SELECT MAX(high - low) FROM bars_1min WHERE date = today AND time >= event_time AND time < event_time + '30 min')) * 100 as pct_compress
FROM bars_1min WHERE instrument = 'NQ' AND time = current_time;

-- CVD flat check
SELECT cvd FROM bars_1min WHERE instrument = 'NQ' AND time = current_time;
-- If ABS(cvd) < 50, CVD is flat
```

**Analysis Integration:** In this session (2026-07-27), every trade in digestion (09:28, 09:35, 09:37 shorts into grind-up) lost money. Every non-trade in digestion (08:46, 09:13) avoided losses. Cost of violations: -$1,170 in 14 minutes. Full session: 21 digestion trades = $3 net after commission.

**What to Do Differently:** When volume drops >40% from event peak AND range compresses >50% AND CVD flat (±50) → NO NEW ENTRIES. Wait for next structural volume event (US open 13:30 UTC, scheduled news, or breakout + volume expansion >2x recent avg). If already in a trade, trail stop tight or exit.

**Tags:** `#session-structure` `#digestion` `#patience` `#daily-check`

**Cross-references:** R-LIQ-04 (Market Regime), R-LIQ-06 (Pre-London Session), R-LIQ-07 (London Open Regime Change), R-ENTRY-02 (Trend Alignment), R-MISTAKE-02 (Revenge Trading)

---

### R-SESSION-02 🕐 Structural Event Windows

**Concept:** Specific UTC times act as structural volume events that break digestion zones and establish directional trends. These are predictable, recurring windows where institutional volume enters the market. Trading is ONLY allowed during these windows (or immediately after with confirmation) when in digestion zone.

**Status:** ACTIVE
**Precedence:** -
**Origin:** `TradingRuleBook.md` — `miniend/rules/rulebook-v1.md` section heading (record source; per-rule origin date UNKNOWN — no per-rule origin stamp exists in the source)
**Lifecycle:** UNKNOWN (backfilled — no lifecycle state recorded in the source)
**Owner:** UNKNOWN (backfilled — source names no per-rule owner; no author field exists in `TradingRuleBook.md`)
**Vintage:** UNKNOWN (backfilled — no per-rule vintage/date exists; only file-level stamps `created 2026-07-28` / `last_audited 2026-09-02`)
**redirect_to:** -
**Structural Event Windows (NQ):**

| Time (UTC) | Event | Typical Volume | Delta Signal | Tradeable? |
|------------|-------|----------------|--------------|------------|
| **08:00** | London Open | 15K+ (3-5x) | Directional | YES — wait 08:00-08:05 confirmation |
| **09:00** | Euro Cash Open | 10-15K | Often directional | YES — wait 09:00-09:05 confirmation |
| **12:00** | US Pre-market / 08:00 ET | 10-15K | Strong directional | YES — wait 12:00 bar close |
| **12:30** | 08:30 ET Economic Data | 15-30K+ | Very strong | YES — wait 12:30 bar close |
| **13:30** | US Cash Open | 20-50K+ | Trend establishment | YES — primary session |

**Trigger Conditions:**
- Volume spikes 3-10x digestion baseline (2.5K-4K → 10K-50K+)
- Delta shows sustained directional flow (not chop)
- CVD begins trending (not flat)
- Range expands significantly
- **These are the ONLY times to trade during 09:30-13:30 UTC digestion window**

**Visual (Heatmap/DOM):** Volume bars spike dramatically. Heatmap shows thick directional consumption on one side. DOM shows aggressive orders hitting bids/lifting offers. Liquidity walls get consumed rapidly.

**Data Parameters (reference only — query_intent, not executable until verified):**
```text
-- Structural event detection
SELECT time, volume, delta, cvd FROM bars_1min 
WHERE instrument = 'NQ' 
AND time IN ('08:00', '09:00', '12:00', '12:30', '13:30')
AND volume > (SELECT 3 * AVG(volume) FROM bars_1min WHERE date = today AND time < current_time);

-- Confirmation: wait for bar close, check delta direction
-- If delta > 0 at 12:00 → bias LONG. If delta < 0 → bias SHORT.
```

**Analysis Integration:** In 2026-07-27 session:
- 12:00 UTC: Volume 11,973, Delta -1,363 → SHORT bias. **Violated: went LONG (#39, #40) = -$290**
- 12:30 UTC: Volume 15,841, Delta -1,145 → SHORT bias. **Followed: SHORT #41-52 = +$918**
- 13:30 UTC: Next session

**What to Do Differently:** 
1. **KNOW the structural times.** Mark 08:00, 09:00, 12:00, 12:30, 13:30 UTC on chart.
2. **During digestion (09:30-13:30): NO ENTRIES unless at structural time.**
3. **At structural time: WAIT for bar close.** Check volume > 3x avg AND delta directional. THEN trade the delta direction.
4. **If you miss the structural bar:** Wait for pullback + volume confirmation. Don't chase.

**Tags:** `#session-structure` `#structural-events` `#12:00-utc` `#12:30-utc` `#daily-check`

**Cross-references:** R-SESSION-01 (Digestion Zone Avoidance), R-LIQ-07 (London Open Regime Change), R-ENTRY-02 (Trend Alignment), R-ENTRY-01 (Bar Close Rule)

---

### R-SESSION-03 🕐 Transition Period Discipline

**Concept:** The period immediately before a structural event (e.g., 11:30-12:00 UTC before 12:00 event) is a "transition period" — volume may tick up slightly, range may expand slightly, but CVD remains flat and no directional conviction exists. This is NOT the structural event. Trading in transition = gambling.

**Status:** ACTIVE
**Precedence:** -
**Origin:** `TradingRuleBook.md` — `miniend/rules/rulebook-v1.md` section heading (record source; per-rule origin date UNKNOWN — no per-rule origin stamp exists in the source)
**Lifecycle:** UNKNOWN (backfilled — no lifecycle state recorded in the source)
**Owner:** UNKNOWN (backfilled — source names no per-rule owner; no author field exists in `TradingRuleBook.md`)
**Vintage:** UNKNOWN (backfilled — no per-rule vintage/date exists; only file-level stamps `created 2026-07-28` / `last_audited 2026-09-02`)
**redirect_to:** -
**Trigger Conditions:**
- **Time window:** ~30-60 min before structural event (e.g., 11:30-12:00, 12:00-12:30)
- **Volume:** Slightly elevated (4K-8K) but NOT structural (>10K)
- **Delta:** Choppy, no sustained direction
- **CVD:** Flat (±50)
- **Range:** Slightly wider than digestion (8-15 ticks) but not trending

**Visual (Heatmap/DOM):** Volume bars slightly taller than digestion but no spike. Heatmap shows balanced green/red. Price may make small range expansion but reverses quickly.

**Data Parameters (reference only — query_intent, not executable until verified):**
```text
-- Transition period check
SELECT time, volume, delta, cvd, (high - low) as range FROM bars_1min
WHERE instrument = 'NQ' 
AND time BETWEEN '11:30' AND '12:00'  -- or 12:00-12:30, etc.
AND volume < 10000  -- NOT structural volume
AND ABS(cvd) < 50;  -- CVD flat
```

**Analysis Integration:** In 2026-07-27 session:
- 11:39-11:58 UTC (Trades #36-38): Volume 3K-5K, delta choppy, CVD flat. **3 trades, +$99** — lucky, not edge.
- These were "pre-12:00 positioning" but had no structural confirmation.

**What to Do Differently:** 
- **Transition period = NO ENTRIES.** Same as digestion zone.
- If you have a position from earlier, manage it (trail stop or exit).
- Wait for the STRUCTURAL BAR (12:00, 12:30) to close with volume + delta confirmation.
- The 30 min before structural event is the most dangerous — looks tradeable but isn't.

**Tags:** `#session-structure` `#transition-period` `#pre-structural` `#patience`

**Cross-references:** R-SESSION-01 (Digestion Zone Avoidance), R-SESSION-02 (Structural Event Windows), R-MISTAKE-02 (Revenge Trading)

---

## Section 6: Safe Trading

> **Purpose:** Rules in this section govern entries that are structurally sound but occur in high-noise, high-volatility environments (post-capitulation, structural event aftermath). They are NOT prohibitions — they are **conditional allowances** with explicit sizing and timing constraints. The US market note: these rules exist because erratic conditions in the US session (hours of volatility without stable structure) would unfairly penalize a trader for taking a valid setup. The rule provides a safe harbor — follow the conditions and the trade is valid; ignore them and it's a violation.

### R-ENTRY-10 🔄 Post-Capitulation Stabilization Entry

**Concept:** After a capitulation event (high-volume extreme move ≥ 40 ticks), wait for price to stabilize — volume contracting, higher lows forming, absorption confirmed — then enter in the direction of the reversal. This is a high-probability reversal entry, distinct from trend continuation (R-ENTRY-02) and exhaustion fade (R-ENTRY-06).

**Status:** ACTIVE
**Precedence:** -
**Origin:** `TradingRuleBook.md` — `miniend/rules/rulebook-v1.md` section heading (record source; per-rule origin date UNKNOWN — no per-rule origin stamp exists in the source)
**Lifecycle:** UNKNOWN (backfilled — no lifecycle state recorded in the source)
**Owner:** UNKNOWN (backfilled — source names no per-rule owner; no author field exists in `TradingRuleBook.md`)
**Vintage:** UNKNOWN (backfilled — no per-rule vintage/date exists; only file-level stamps `created 2026-07-28` / `last_audited 2026-09-02`)
**redirect_to:** -
**Trigger Conditions:**
- **Capitulation trigger:** Volume > 2x recent avg, move ≥ 40 ticks, at session extreme
- **Stabilization phase:** 1-3 bars of contracting volume, price chops tight, higher lows (for longs) or lower highs (for shorts) form
- **Entry trigger:** First bar with confirmed absorption + close in reversal direction
- **NOT:** Entering on the capitulation bar itself (Trade 5 error) or before stabilization (R-ENTRY-03 violation)
- **Time window:** Any — but most reliable after London Open (08:00-08:30) and US Open (13:30-14:00) structural events
- **US market note:** In the US session, capitulation events are common but stabilization may take longer (hours, not minutes). This rule provides a safe harbor — if the stabilization conditions are met, the entry is valid regardless of how long the market has been erratic.

**Data Parameters (reference only — query_intent, not executable until verified):**
```text
|-- Capitulation detection
SELECT bucket, volume, (high - low) as range, delta
FROM bars_1min
WHERE instrument = 'NQ'
  AND volume > 2 * (SELECT AVG(volume) FROM bars_1min WHERE date = today AND bucket < current_bucket LIMIT 10)
  AND (high - low) >= 40
  AND low = (SELECT MIN(low) FROM bars_1min WHERE date = today AND bucket <= current_bucket);

|-- Stabilization confirmation (next 1-3 bars)
SELECT bucket, volume, close, delta
FROM bars_1min
WHERE instrument = 'NQ'
  AND bucket > (SELECT MAX(bucket) FROM bars_1min WHERE ... capitulation ...)
  AND bucket <= (SELECT MAX(bucket) FROM bars_1min WHERE ... capitulation ...) + INTERVAL '3 minutes'
ORDER BY bucket;
```

**Analysis Integration:** Trade 4 (2026-08-03 EU): 08:17 capitulation (50.50 ticks, 19,658 vol) → 08:18-08:20 stabilization (dead-cat bounce, failing at lower highs) → entry at 28577.25 on 08:02 bar close confirmation → Target1 hit at 28599.25, captured $434.84 (97% of MFE). MAE only $65. Contrast with Trade 5: entered at 08:21 during dead-cat bounce BEFORE stabilization confirmed → MAE $300, only recovered via luck (R-MGMT-08 violation).

**What to Do Differently:** After a capitulation: (1) WAIT — do not enter on the capitulation bar. (2) Watch for stabilization — contracting volume, price holding the extreme, higher lows/lower highs. (3) Enter on the FIRST bar with close in reversal direction + delta confirmation. (4) Stop below/above the capitulation extreme. Target: prior swing or 15-20 ticks. If stabilization doesn't form within 5 minutes, the capitulation is part of a larger trend — stand aside.

**Tags:** `#capitulation` `#reversal` `#stabilization` `#entry-quality` `#structural-events` `#safe-trading` `#daily-check`

**Cross-references:** R-ENTRY-06 (Exhaustion Print Recognition), R-ENTRY-02 (Trend Alignment), R-ENTRY-03 (One-Bar Rule), R-ENTRY-09 (Fake Reversal Detection), R-MGMT-08 (Counter-trend MAE>MFE Survival), R-LIQ-07 (London Open Regime Change), R-SESSION-02 (Structural Event Windows)

---

### 📝 R-MGMT-09 — Structural Event Fade Prohibition (Observation)

> **⚠️ NOT A PENALIZABLE RULE — OBSERVATION ONLY**
>
> **What it is:** A heuristic warning that entering a fade against a known structural event (London Open 08:00, Euro Cash 09:00, US Pre-market 12:00, Economic Data 12:30, US Cash Open 13:30) carries elevated risk. The market is in a regime-change window — volume is spiking, delta is directional, and fading the initial move is structurally dangerous.
>
> **Evidence:** Trade 3 (2026-08-03 EU) — shorted into London Open, MAE $495, survived only via external reversal. Trade 5 — long into post-capitulation chaos, MAE $300. Both were fades of structural events.
>
> **How to use it:** When considering a fade entry near a structural event window, this observation flags the increased risk. It does NOT prohibit the trade — if another validated pattern (R-ENTRY-06 exhaustion, R-ENTRY-10 stabilization) provides a confirmed entry signal, the trade is valid. The observation simply ensures you're aware of the elevated risk before committing.
>
> **US market note:** In the US session, structural events are more frequent and the market is erratic for hours after. This observation is even more relevant — it reminds you that fading a structural move in the US session is high-risk, but if your setup has confirmation, it's still valid.
>
> **Tags:** `#observation` `#structural-events` `#risk-awareness` `#safe-trading`

---

## 📚 Appendix: Rule Summary Table

| ID | Title | Section | Tags |
|----|-------|---------|------|
| R-LIQ-01 | Support Zones | Liquidity & Structure | `#support` `#dom` `#liquidity` |
| R-LIQ-02 | Resistance Zones | Liquidity & Structure | `#resistance` `#dom` `#liquidity` |
| R-LIQ-03 | Liquidity Walls | Liquidity & Structure | `#dom` `#liquidity` |
| R-LIQ-04 | Market Regime | Liquidity & Structure | `#regime` `#direction` |
| R-LIQ-05 | Key Levels | Liquidity & Structure | `#support` `#resistance` `#daily-check` |
| R-ENTRY-01 | Bar Close Rule | Entry Quality | `#entry-quality` `#counter-trend` |
| R-ENTRY-02 | Trend Alignment | Entry Quality | `#entry-quality` `#direction` `#regime` |
| R-ENTRY-03 | One-Bar Rule | Entry Quality | `#entry-quality` `#counter-trend` |
| R-ENTRY-04 | Entry vs VWAP | Entry Quality | `#entry-quality` `#direction` `#daily-check` |
| R-ENTRY-05 | Entry vs Recent Range | Entry Quality | `#entry-quality` `#support` `#resistance` |
|| R-MGMT-01 | MAE/MFE Ratio | Trade Management | `#mae-mfe` `#direction` `#daily-check` |
|| R-MGMT-02 | Scale-Out Quality | Trade Management | `#scale-out` `#manual-close` `#exit` |
|| R-MGMT-03 | Duration vs P&L | Trade Management | `#duration` `#exit` `#daily-check` |
|| R-MGMT-04 | Stop Placement | Trade Management | `#stop` `#entry-quality` `#risk` |
|| R-MGMT-05 | Target Logic | Trade Management | `#target` `#scale-out` `#exit` |
|| R-MGMT-06 | Position Sizing for "Hope" Trades | Trade Management | `#position-sizing` `#hope-trade` `#risk` `#confirmation` |
|| R-MGMT-08 | Counter-Trend MAE>MFE Survival | Trade Management | `#mae-mfe` `#counter-trend` `#risk-management` `#survival` |
|| R-SESSION-01 | Digestion Zone Avoidance | Session Structure | `#session-structure` `#digestion` `#patience` `#daily-check` |
|| R-SESSION-02 | Structural Event Windows | Session Structure | `#session-structure` `#structural-events` `#12:00-utc` `#12:30-utc` `#daily-check` |
|| R-SESSION-03 | Transition Period Discipline | Session Structure | `#session-structure` `#transition-period` `#pre-structural` `#patience` |
|| R-ENTRY-10 | Post-Capitulation Stabilization Entry | Safe Trading | `#capitulation` `#reversal` `#stabilization` `#entry-quality` `#structural-events` `#safe-trading` |
|| R-MGMT-09 | Structural Event Fade Prohibition (Observation) | Safe Trading | `#observation` `#structural-events` `#risk-awareness` `#safe-trading` |
|| R-MISTAKE-01 | Counter-Trend Entry | Mistake Patterns | `#counter-trend` `#mae-mfe` `#revenge` |
|| R-MISTAKE-02 | Revenge Trading | Mistake Patterns | `#revenge` `#tilt` `#mistake` |
|| R-MISTAKE-03 | Manual Close Bleed | Mistake Patterns | `#manual-close` `#scale-out` `#mistake` |
|| R-MISTAKE-04 | End-of-Session Tilt | Mistake Patterns | `#tilt` `#mistake` `#duration` |

---

*Rule Book created: 2026-07-28*  
*Template: `TradingRuleBook-template.md` | Index: `TradingRuleBook-index.md`*  
*When analyzing trades, reference rules by ID: "Rule R-DIR-01 violated" — not "you fought the trend."* ✨
