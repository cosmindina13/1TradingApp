# 11-25 EU session — template (follow the 11_24 structure)

> Copy this skeleton into `2026-11-25_NQ_EU.md` and fill as the session runs.
> Same four docs the 11_24 session produced: **session log → trade analysis → signs missed → lessons.**
> OBV/MFI = internal metric, query `obv_mfi_1min` on demand only (not in the hover yet).

---

## 1. Session log — `2026-11-25_NQ_EU.md`

### Predictions (one block per trade, outcome blank until resolved)
```
### Prediction #N — HH:MM UTC (window)
Status: ⏳ PENDING
Prediction (≤10 words): "..."
Entry rationale: (user's read)
Key levels (from chart / DB):
  - POSITION: LONG/SHORT @ ____
  - Current price: ____  (open P&L ____)
  - Stop (red) ____ · Target (green) ____
Scenario: A / B / C
Outcome (RESOLVED): entry→exit, ticks, net $____, source Grid ____
```

### Session summary
| Metric | Value |
|---|---|
| Trades / Net P&L / Win rate / Avg win-loss | |

---

## 2. Trade analysis — `2026-11-25_NQ_EU_trade_analysis.md`
Cluster trades by entry time; net per cluster; flag the damage cluster.
| Cluster | n | Net | W/L | Report-supported? |
|---|---|---|---|---|

---

## 3. Signs missed — `2026-11-25_NQ_EU_signs_missed.md`
The tape (bars_1min O/H/L/C/vol) + OBV/MFI (on demand) + lower-high/lower-low + volume-vs-price.
| Time | Close | Vol | OBV | MFI | Read |
|---|---|---|---|---|---|

---

## 4. Lessons — `2026-11-25_NQ_EU_lessons.md`
- What happened (clusters).
- The failure (if any) — read vs recovery reflex.
- **Your interpretations (recorded as YOURS)** — tag each: disproven-by-data / supported / subjective-unproven. Don't erase subjective reads (e.g. zig-zag) until a measurement contradicts them.
- Corrected rules (master volume table).
- Resources used.

---

## Standing rules (from 11_24 — do not re-learn)
1. Between report windows = **flat is a position**.
2. **First stop = accept the flip. Never average down.**
3. **Lower high + lower low = trend, not chop.**
4. **3 layers agree (dots + SMC + price) = act.**
5. **"Need to recover" = size to zero, re-read.**
6. Master table: ↓+HIGH vol = don't fade · ↓+LOW = fade · ↑+HIGH = hold · ↑+LOW = get out.