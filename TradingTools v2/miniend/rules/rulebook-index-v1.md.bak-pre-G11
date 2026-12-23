> **Gathered 2026-12-12 for rules re-organisation (gather step — verbatim, unorganised).**
> Full sources preserved at the paths below; nothing edited, nothing dropped.

> Source: `E:\1TradingApp\TradingTools\miniend\TradingWorkflow\TradingRuleBook-index.md (whole file)`
 ver # Trading Rule Book — Index

> **Purpose:** One-page quick reference. Find rules by ID, tag, or scenario.  
> Full rules: `TradingRuleBook.md` | Template: `TradingRuleBook-template.md`

---

## 📚 All Rules (Quick Table)

| ID | Title | Section | Tags |
|----|-------|---------|------|
| R-LIQ-01 | Support Zones | Liquidity & Structure | `#support` `#dom` `#liquidity` |
| R-LIQ-02 | Resistance Zones | Liquidity & Structure | `#resistance` `#dom` `#liquidity` |
| R-LIQ-03 | Liquidity Walls | Liquidity & Structure | `#dom` `#liquidity` |
| R-LIQ-04 | Market Regime | Liquidity & Structure | `#regime` `#direction` |
| R-LIQ-05 | Key Levels | Liquidity & Structure | `#support` `#resistance` `#daily-check` |
| R-LIQ-06 | Pre-London Session Behavior | Liquidity & Structure | `#pre-london` `#regime` `#session-structure` `#daily-check` |
| R-LIQ-07 | London Open Regime Change | Liquidity & Structure | `#london-open` `#regime-change` `#session-structure` `#daily-check` |
| R-ENTRY-01 | Bar Close Rule | Entry Quality | `#entry-quality` `#counter-trend` |
| R-ENTRY-02 | Trend Alignment | Entry Quality | `#entry-quality` `#direction` `#regime` |
| R-ENTRY-03 | One-Bar Rule | Entry Quality | `#entry-quality` `#counter-trend` |
| R-ENTRY-04 | Entry vs VWAP | Entry Quality | `#entry-quality` `#direction` `#daily-check` |
| R-ENTRY-05 | Entry vs Recent Range | Entry Quality | `#entry-quality` `#support` `#resistance` |
| R-ENTRY-06 | Exhaustion Print Recognition | Entry Quality | `#exhaustion` `#reversal` `#entry-quality` `#capitulation` |
| R-ENTRY-07 | Range Top/Bottom Discipline | Entry Quality | `#range` `#support` `#resistance` `#entry-quality` `#confirmation` |
| R-ENTRY-08 | Delta-Price Divergence Recognition | Entry Quality | `#delta-divergence` `#absorption` `#distribution` `#entry-quality` `#reversal` |
| R-ENTRY-09 | Fake Reversal Detection | Entry Quality | `#fake-reversal` `#reversal-detection` `#follow-through` `#delta-divergence` `#entry-quality` `#15sec-bars` |
| R-MGMT-01 | MAE/MFE Ratio | Trade Management | `#mae-mfe` `#direction` `#daily-check` |
| R-MGMT-02 | Scale-Out Quality | Trade Management | `#scale-out` `#manual-close` `#exit` |
| R-MGMT-03 | Duration vs P&L | Trade Management | `#duration` `#exit` `#daily-check` |
| R-MGMT-04 | Stop Placement | Trade Management | `#stop` `#entry-quality` `#risk` |
| R-MGMT-05 | Target Logic | Trade Management | `#target` `#scale-out` `#exit` |
|| R-MGMT-06 | Position Sizing for "Hope" Trades | Trade Management | `#position-sizing` `#hope-trade` `#risk` `#confirmation` |
|| R-MGMT-08 | Counter-Trend MAE>MFE Survival | Trade Management | `#mae-mfe` `#counter-trend` `#risk-management` `#survival` |
|| R-SESSION-01 | Digestion Zone Avoidance | Session Structure | `#session-structure` `#digestion` `#patience` `#daily-check` |
|| R-SESSION-02 | Structural Event Windows | Session Structure | `#session-structure` `#structural-events` `#12:00-utc` `#12:30-utc` `#daily-check` |
|| R-SESSION-03 | Transition Period Discipline | Session Structure | `#session-structure` `#transition-period` `#pre-structural` `#patience` |
|| R-ENTRY-10 | Post-Capitulation Stabilization Entry | Safe Trading | `#capitulation` `#reversal` `#stabilization` `#entry-quality` `#structural-events` `#safe-trading` |
|| R-MGMT-09 | Structural Event Fade Prohibition (Observation) | Safe Trading | `#observation` `#structural-events` `#risk-awareness` `#safe-trading` |
|| R-MISTAKE-01 | Counter-Trend Entry | Mistake Patterns | `#counter-trend` `#mae-mfe` `#revenge` |
| R-MISTAKE-02 | Revenge Trading | Mistake Patterns | `#revenge` `#tilt` |
| R-MISTAKE-03 | Manual Close Bleed | Mistake Patterns | `#manual-close` `#scale-out` |
| R-MISTAKE-04 | End-of-Session Tilt | Mistake Patterns | `#tilt` `#duration` |

---

## 🔍 Scenario Cheat Sheet

### "This trade lost money — what rules should I check?"

**Step 1 — Run the direction bias diagnostic first:**
- `R-MGMT-01` (MAE/MFE Ratio) — Is avg_mae > avg_mfe for this direction?
- `R-ENTRY-02` (Trend Alignment) — Did the entry fight the trend?

**Step 2 — Check entry quality:**
- `R-ENTRY-01` (Bar Close Rule) — Was the entry before bar close?
- `R-ENTRY-03` (One-Bar Rule) — Was it against a 3+ bar move without reversal?
- `R-ENTRY-04` (Entry vs VWAP) — Was the entry on the wrong side of VWAP?
- `R-ENTRY-05` (Entry vs Recent Range) — Was the entry in the middle of a range?

**Step 3 — Check management:**
- `R-MGMT-02` (Scale-Out Quality) — Was it a manual close?
- `R-MGMT-03` (Duration vs P&L) — Was the hold time appropriate?
- `R-MGMT-04` (Stop Placement) — Was the stop at a logical level?
- `R-MGMT-05` (Target Logic) — Was the target realistic?

**Step 4 — Check for mistake patterns:**
- `R-MISTAKE-01` (Counter-Trend Entry) — MAE >> MFE?
- `R-MISTAKE-02` (Revenge Trading) — Consecutive same-direction losses?
- `R-MISTAKE-03` (Manual Close Bleed) — "Close" exit with negative P&L?
- `R-MISTAKE-04` (End-of-Session Tilt) — After 20:30 ET?

---

### "Pre-session prep — what should I check?"

- `R-LIQ-04` (Market Regime) — Trending, ranging, or transition?
- `R-LIQ-05` (Key Levels) — Overnight high/low, yesterday's high/low, VWAP, round numbers
- `R-LIQ-01` (Support Zones) — Where are the bid clusters?
- `R-LIQ-02` (Resistance Zones) — Where are the ask clusters?
- `R-LIQ-03` (Liquidity Walls) — Where are the thick walls?

---

### "Post-session debrief — what should I review?"

- `R-MGMT-01` (MAE/MFE Ratio) — Run BEFORE looking at individual trades
- `R-MGMT-02` (Scale-Out Quality) — Check exit type distribution
- `R-MGMT-03` (Duration vs P&L) — Short holds lose but long holds win?
- `R-MISTAKE-02` (Revenge Trading) — 3+ consecutive same-direction losses?
- `R-MISTAKE-03` (Manual Close Bleed) — "Close" exits with negative P&L?
- `R-MISTAKE-04` (End-of-Session Tilt) — Trades after 20:30 ET?

---

### "How do I use this during analysis?"

**Format:** Reference rules by ID, not by vague descriptions.

```
❌ "You fought the trend"
✅ "Rule R-ENTRY-02 violated — LONG into downtrend. MAE: $620 vs MFE: $0."

❌ "You closed manually"
✅ "Rule R-MISTAKE-03 violated — 'Close' exit at -$350. Stop was at -$200."

❌ "You revenge traded"
✅ "Rule R-MISTAKE-02 violated — 3 consecutive SHORT losses. Total: -$1,030."
```

---

## 🏷️ Tag Index

| Tag | Rules |
|-----|-------|
| `#support` | R-LIQ-01, R-LIQ-03, R-LIQ-05, R-ENTRY-05, R-ENTRY-07 |
| `#resistance` | R-LIQ-02, R-LIQ-03, R-LIQ-05, R-ENTRY-05, R-ENTRY-07 |
| `#dom` | R-LIQ-01, R-LIQ-02, R-LIQ-03 |
| `#liquidity` | R-LIQ-01, R-LIQ-02, R-LIQ-03 |
| `#regime` | R-LIQ-04, R-ENTRY-02, R-LIQ-06, R-LIQ-07 |
| `#direction` | R-LIQ-04, R-ENTRY-02, R-ENTRY-04, R-MGMT-01 |
| `#entry-quality` | R-ENTRY-01, R-ENTRY-02, R-ENTRY-03, R-ENTRY-04, R-ENTRY-05, R-ENTRY-06, R-ENTRY-07, R-ENTRY-08, R-ENTRY-09, R-ENTRY-10, R-MGMT-04, R-MGMT-06 |
| `#counter-trend` | R-ENTRY-01, R-ENTRY-02, R-ENTRY-03, R-MGMT-08, R-MISTAKE-01 |
| `#bar-close` | R-ENTRY-01, R-ENTRY-03 |
| `#daily-check` | R-LIQ-05, R-LIQ-04, R-LIQ-06, R-LIQ-07, R-ENTRY-04, R-ENTRY-06, R-ENTRY-07, R-ENTRY-10, R-MGMT-01, R-MGMT-03, R-MGMT-06, R-MGMT-08, R-SESSION-01, R-SESSION-02, R-SESSION-03 |
| `#mae-mfe` | R-MGMT-01, R-MGMT-08, R-MISTAKE-01 |
| `#risk-management` | R-MGMT-08 |
| `#survival` | R-MGMT-08 |
| `#safe-trading` | R-ENTRY-10, R-MGMT-09 |
| `#observation` | R-MGMT-09 |
| `#risk-awareness` | R-MGMT-09 |
| `#stabilization` | R-ENTRY-10 |
| `#scale-out` | R-MGMT-02, R-MGMT-05, R-MISTAKE-03 |
| `#manual-close` | R-MGMT-02, R-MISTAKE-03 |
| `#exit` | R-MGMT-02, R-MGMT-03, R-MGMT-05 |
| `#duration` | R-MGMT-03, R-MISTAKE-04 |
| `#stop` | R-MGMT-04 |
| `#target` | R-MGMT-05 |
| `#risk` | R-MGMT-04, R-MGMT-06 |
| `#revenge` | R-MISTAKE-01, R-MISTAKE-02 |
| `#tilt` | R-MISTAKE-02, R-MISTAKE-04 |
| `#mistake` | R-MISTAKE-02, R-MISTAKE-03, R-MISTAKE-04 |
| `#pre-london` | R-LIQ-06 |
| `#london-open` | R-LIQ-07 |
| `#session-structure` | R-LIQ-06, R-LIQ-07, R-SESSION-01, R-SESSION-02, R-SESSION-03 |
| `#regime-change` | R-LIQ-07 |
| `#exhaustion` | R-ENTRY-06 |
| `#reversal` | R-ENTRY-06, R-ENTRY-10 |
| `#capitulation` | R-ENTRY-06, R-ENTRY-10 |
| `#range` | R-ENTRY-07 |
| `#confirmation` | R-ENTRY-07, R-MGMT-06 |
| `#hope-trade` | R-MGMT-06 |
| `#position-sizing` | R-MGMT-06 |

---

## 🔗 Cross-References to Existing Docs

| Existing Doc | Primary Focus | Relevant Rules |
|---|---|---|
| `market-feedback.md` | Daily check template, regime detection, volume analysis | R-LIQ-04, R-LIQ-05, R-LIQ-06, R-LIQ-07, R-ENTRY-06, R-ENTRY-07, R-ENTRY-10, R-MGMT-01, R-MGMT-06, R-MGMT-08 |
| `trade-analysis.md` | **Analysis framework, real-time trade management, session patterns** | R-ENTRY-01 through R-ENTRY-10, R-MGMT-01 through R-MGMT-08, R-MISTAKE-01 through R-MISTAKE-04, R-SESSION-01 through R-SESSION-03 |
| `trading-reference.md` | Hard rules, entry timing, session phases, coaching philosophy | R-ENTRY-01, R-ENTRY-03, R-ENTRY-05, R-MGMT-02, R-MGMT-05, R-MISTAKE-02 through R-MISTAKE-04, R-LIQ-06, R-LIQ-07 |

---

*Index created: 2026-07-28*  
*Updated: 2026-09-02 — added R-MGMT-08 (permanent), R-ENTRY-10, R-MGMT-09 (observation)*  
*Part of the TradingRuleBook series — template, rules, and index.* ✨
