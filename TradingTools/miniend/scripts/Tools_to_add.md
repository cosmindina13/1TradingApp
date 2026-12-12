# Tools to add

Ideas backlog. Build during dev time.

---

## 3. Halfway-point reversal detector (second-half flip)

**Why:** measured on 21 NQ sessions (07:00–09:00) — splitting each event window at its midpoint, the second half **reverses or chops** after the first half 62–86% of the time (08:14–08:20 76% · 08:20–08:26 62% · 08:26–08:32 86%). 11-24 obeyed it (08:20–08:26 first +8.0 → second −50.8; 08:26–08:32 first −73.5 → second +2.8).

**What it does:**
- Input: date, window (default 07:00–09:00), instrument.
- For each event window, split at the midpoint bar; compute first-half and second-half net move.
- Flags "SECOND-HALF REVERSAL" when the halves disagree in direction (or the second is flat after a trending first).
- Outputs the historical reverse-or-chop rate per window + today's first/second-half moves.

**Data source:** `replaydata.duckdb` bars_1min. No new data.

**Acceptance:** `python <script> --date 20261124 --window 08:20-08:26` prints first/second-half moves + the 21-day reverse-or-chop rate.

**Priority:** high (turns the 11-24 reflection into a mechanical exit/flip trigger).

---

## 4. Pre-open volatility forecaster (volume → 7–9am range)

**Why:** pre-7am volume (05:00–06:59) predicts 7–9am volatility strongly (measured r=+0.86 vs 7–9am range, n=21 sessions). No need to wait for EU open — the meter is set before 07:00.

**What it does:**
- Input: date (default today), instrument (NQ).
- Reads `bars_1min` 05:00–06:59 → avg pre-7am volume.
- Classifies the day: calm (<3,000) / normal (3,000–8,000) / volatile (>8,000).
- Outputs expected 7–9am range band (21-session distribution: calm <80 / normal 80–150 / volatile >150 pts) + the day's percentile vs the sample.
- Optional: z-score vs `market_regime_baselines_30m` (06:00–07:00 mean ~4,300).

**Data source:** `replaydata.duckdb` bars_1min + market_regime_baselines_30m. No new data needed.

**Acceptance:** `python <script> --date 20261125` prints pre-7am avg vol, class, expected range band, percentile.

**Priority:** high (directly usable pre-open every session).

---

## 5. OBV/MFI divergence detector (accumulation / reversal early-warning)

**Why:** the 11-25 reversal was flagged 1–3 min early by the triad *MFI rising + OBV flat + price flat* = buyers accumulating (07:38–41). #12/#13 shorted into it and lost −$1,980. A detector would have said "don't short."

**What it does:**
- Input: date, window (default last 15 min), instrument.
- Reads `obv_mfi_1min` → flags minutes where MFI slope > 0 (rising) AND OBV slope ≈ 0 (flat) AND price range small (coiling).
- Outputs: "ACCUMULATION (long loading)" or "DISTRIBUTION (short loading)" + the historical forward move (from the 24 sessions).

**Data source:** `obv_mfi_1min` (already built). No new data.

**Acceptance:** `python <script> --date 20261125 --window 07:30-07:45` prints the divergence flag + forward-move stat.

**Priority:** high (leading signal, would have prevented the 11-25 give-back).

---
## 6. events to be looked at 
From  \09-10am_open\reports\09-10am.md
This event needs to be restructured, is been writen both connfusing and is missing key information from the event. 
## 3. Legs & Phase
### 3a. 09:15–10:00 structure (5-minute clock windows)


---

## 6. why 9:30am has not been investigated, oveten V type of event happens but nothing mentiones it.  




## 7. Tells you how strong the market was for the last N mins

From # 2026-11-26 NQ — EU Session (07:00–11:30 UTC) -> ## 🦝 Pre-Session -> - **Regime:** Trending (ADX 25.50).

Takes the first 20 bars_1min closes of the day (per the report's own bar count, that's ~05:00–05:20 UTC — hours before the 07:00 EU open)
Builds a simplified directional index from close-to-close changes over ~14 bars: DI+/DI− from up/down moves, then DX = |DI+ − DI−| ÷ (DI+ + DI−) × 100
Labels it "ADX" and classifies: >25 = Trending, 20–25 = Transition, <20 = Ranging 

 - Real source is  (session_startup.py:137–142)
 

## 8. 


## 9. 


## 10. 


<!-- add new ideas below this line -->