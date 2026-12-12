# Automated Rule Violation Detection — Feasibility Plan

> **Purpose:** Determine which TradingRuleBook rules can be automatically detected from market data, and which require human judgment.
> **Status:** Analysis phase — review before implementation.
> **Created:** 2026-08-06
> **Last Updated:** 2026-08-06

---

## 🎯 Goal

Build an automated system that:
1. Reads trades from `perf.db` (or enriched CSV)
2. Queries market data from `replaydata.duckdb` (15-sec / 1-min bars)
3. Outputs detected rule violations per trade with confidence scores
4. Flags trades needing human review

---

## 📊 Rule Feasibility Matrix

### ✅ FULLY AUTOMATABLE (High Confidence)
*Can be detected with 100% accuracy from existing data*

| Rule | Detection Logic | Data Required | Complexity |
|------|----------------|---------------|------------|
| **R-MISTAKE-03** Manual Close Bleed | `exit_type == 'Close' AND pnl_usd < 0` | trades table only | Trivial |
| **R-MISTAKE-02** Revenge Trading | 3+ same-dir losses, < 5 min apart | trades table (times, direction, pnl) | Low |
| **R-MISTAKE-04** End-of-Session Tilt | Trades after 20:30 ET with negative P&L | trades table (entry_time, pnl) | Low |
| **R-MGMT-02** Scale-Out Quality | `exit_type == 'Close' AND pnl < 0` (manual close bleed) | trades table | Low |
| **R-MGMT-05** Target Logic | Target1 hit rate < 80%, target distance > 15 ticks | trades table (exit_type, entry/exit prices) | Low |
| **R-SESSION-01** Digestion Zone | Volume drop >40%, range compression >50%, CVD flat (±50) | 1-min bars (volume, high, low, cvd) | Medium |
| **R-SESSION-02** Structural Events | Volume > 3x avg at 08:00/09:00/12:00/12:30/13:30 | 1-min bars (volume, delta) | Medium |
| **R-SESSION-03** Transition Period | Volume < 10K, CVD flat (±50), 30-60 min before structural | 1-min bars (volume, cvd) | Medium |

---

### ⚠️ PARTIALLY AUTOMATABLE (Medium Confidence)
*Can be detected but need thresholds/heuristics; may have false positives*

| Rule | Detection Logic | Data Required | Complexity | Caveats |
|------|----------------|---------------|------------|---------|
| **R-ENTRY-01** Bar Close Rule | `entry_time < bar_close_time` AND counter-trend | 1-min bars (open/close times), trade direction | Medium | Need to define "counter-trend" precisely |
| **R-ENTRY-03** One-Bar Rule | 3+ consecutive bars same direction, no reversal bar | 1-min bars (close > open / close < open) | Medium | Need to define "reversal bar" |
| **R-ENTRY-04** Entry vs VWAP | Entry > 1 ATR wrong side of VWAP | VWAP (from bars), ATR, entry price | Medium | VWAP calculation method matters |
| **R-ENTRY-05** Entry vs Recent Range | Entry in middle of range (>0.5 ATR from edges) | 1-min bars (recent high/low), ATR | Medium | "Recent" window size (5 bars?) |
| **R-MGMT-01** MAE/MFE Ratio | `avg_mfe / avg_mae < 1.0` per direction | trades table (mae_usd, mfe_usd) | Low | Session-level, not per-trade |
| **R-MGMT-03** Duration vs P&L | Short holds lose, long holds win (or vice versa) | trades table (duration_sec, pnl_usd) | Low | Statistical, needs sample size |
| **R-MGMT-04** Stop Placement | Stop not at swing point / >2 ATR | Need stop price (not in current schema!) | High | **Missing stop price data** |
| **R-MGMT-06** Hope Trade Sizing | Full size on unconfirmed entry | Need position size + confirmation flags | High | Need "confirmation" definition |

---

### ❌ HARD / IMPRACTICAL TO AUTOMATE (Low Confidence)
*Require subjective judgment, context, or data not available*

| Rule | Why Hard | Missing Data / Issues |
|------|----------|----------------------|
| **R-LIQ-01** Support Zones | "Large bid liquidity visible on DOM" — heatmap/DOM data not in DuckDB | No DOM/heatmap data in replay DB |
| **R-LIQ-02** Resistance Zones | Same as above — requires order book depth | No DOM/heatmap data |
| **R-LIQ-03** Liquidity Walls | "Thick horizontal bands on heatmap" — visual pattern | No heatmap data |
| **R-LIQ-04** Market Regime | "Trending/ranging/transition" — multi-factor, subjective | Possible with ADX/volume/delta but thresholds are art |
| **R-LIQ-05** Key Levels | Overnight high/low, VWAP, round numbers — context-dependent | Doable but "relevance" is judgment |
| **R-LIQ-06** Pre-London Behavior | Volume 3-5K, false breakouts — regime classification | Doable with volume thresholds |
| **R-LIQ-07** London Open Regime Change | Volume spike 3-5x, delta directional — regime change | Doable with volume/delta thresholds |
| **R-ENTRY-02** Trend Alignment | "Winners follow trend" — trend definition is subjective | 1-min bars can detect HH/HL but "trend" is fuzzy |
| **R-ENTRY-06** Exhaustion Print | Volume > 2x avg, delta > 2x avg at session extreme | Doable with 1-min bars |
| **R-ENTRY-07** Range Top/Bottom | 3+ tests of resistance/support with delta confirmation | Doable but "confirmation" is subjective |
| **R-ENTRY-08** Delta-Price Divergence | Price up + delta neg (absorption) — needs high-res delta | 15-sec bars have delta; doable |
| **R-ENTRY-09** Fake Reversal | Single counter bar vs 2+ bars with divergence — follow-through | 15-sec bars; doable but complex |
| **R-MISTAKE-01** Counter-Trend Entry | MAE >> MFE — signature pattern | trades table (mae/mfe) — doable per trade |

---

## 📋 Implementation Priority

### Phase 1: Quick Wins (Week 1)
*Trivial to implement, high value*

1. **R-MISTAKE-03** Manual Close Bleed
2. **R-MISTAKE-02** Revenge Trading  
3. **R-MISTAKE-04** End-of-Session Tilt
4. **R-MGMT-02** Scale-Out Quality (manual close bleed)
5. **R-MGMT-05** Target Logic (hit rate, distance)

### Phase 2: Medium Effort (Week 1-2)
*Need 1-min bar queries, clear thresholds*

6. **R-SESSION-01** Digestion Zone
7. **R-SESSION-02** Structural Events
8. **R-SESSION-03** Transition Period
9. **R-ENTRY-03** One-Bar Rule (3+ bars same direction)
10. **R-ENTRY-04** Entry vs VWAP
11. **R-ENTRY-05** Entry vs Recent Range
12. **R-MGMT-01** MAE/MFE Ratio (session-level)
13. **R-MGMT-03** Duration vs P&L

### Phase 3: Complex but Doable (Week 2-3)
*Need 15-sec bars, careful threshold tuning*

14. **R-ENTRY-01** Bar Close Rule (needs "counter-trend" definition)
15. **R-ENTRY-06** Exhaustion Print
16. **R-ENTRY-08** Delta-Price Divergence (15-sec bars)
17. **R-ENTRY-09** Fake Reversal (15-sec bars, follow-through)
18. **R-MISTAKE-01** Counter-Trend Entry (per-trade MAE/MFE)

### Phase 4: Requires New Data / Schema Changes
*Cannot implement without additional data*

19. **R-MGMT-04** Stop Placement — **Need stop_price column in trades table**
20. **R-MGMT-06** Hope Trade Sizing — **Need position_size + confirmation flags**

### Phase 5: Not Feasible Without DOM/Heatmap Data
*Fundamentally require order book visualization data*

21. **R-LIQ-01/02/03** Support/Resistance/Liquidity Walls
22. **R-LIQ-04/05/06/07** Market Regime & Session Structure (partially doable with bars)
23. **R-ENTRY-02** Trend Alignment (subjective trend definition)
24. **R-ENTRY-07** Range Top/Bottom (subjective confirmation)

---

## 🏗 Proposed Architecture

```
auto_detect_violations.py
├── Input: session_id (or --all)
├── Load trades from perf.db
├── For each trade:
│   ├── Query relevant bars from replaydata.duckdb
│   ├── Run detector functions (Phase 1 → 3)
│   ├── Collect violations with confidence (0.0-1.0)
│   └── Flag for human review if confidence < 0.7
├── Output: violations.json (normalized for rule_violations table)
└── Optional: Update trades.grade based on violation count
```

### Detector Function Signature
```python
def detect_r_mistake_03(trade, bars_1min=None) -> Optional[Violation]:
    """Returns Violation object or None"""
    if trade['exit_type'] == 'Close' and trade['pnl_usd'] < 0:
        return Violation(
            rule_id='R-MISTAKE-03',
            severity='major',
            cost_usd=abs(trade['pnl_usd']),
            confidence=1.0,
            context={'exit_type': 'Close', 'pnl': trade['pnl_usd']}
        )
    return None
```

---

## 📁 Files to Create

| File | Purpose |
|------|---------|
| `TradingTools/etl/trades_report/auto_detect_violations.py` | Main detection script |
| `TradingTools/etl/trades_report/detectors/` | Package with one module per rule |
| `TradingTools/etl/trades_report/detectors/__init__.py` | Registry of all detectors |
| `TradingTools/etl/trades_report/detectors/base.py` | Base detector class + Violation dataclass |
| `TradingTools/etl/trades_report/config.yaml` | Thresholds for all detectors |

---

## ✅ Next Steps

1. **Review this matrix** — agree on Phase 1-3 scope
2. **Add `stop_price` to trades table** — enables R-MGMT-04
3. **Create `auto_detect_violations.py`** with Phase 1 detectors
4. **Test on existing 81 trades** in perf.db
5. **Compare auto-detected vs manual violations** from Trading_Index.md
6. **Tune thresholds** until >90% recall on critical rules

---

## 📝 Notes

- **Current perf.db has 81 trades** across 3 sessions (2026-07-27, 2026-07-27_0815, 2026-07-28)
- **Trading_Index.md has manual grades/rules** for comparison/validation
- **replaydata.duckdb has 15-sec and 1-min bars** for 2026-07-27 and 2026-08-04
- **Missing data:** stop_price, position_size, DOM/heatmap data
- **Time zones:** All times in UTC (NinjaTrader CSV is BST, needs conversion)

---

*Plan created: 2026-08-06*  
*Focus: Automated rule violation detection feasibility* ✨