# NT SCREEN READ CALIBRATION — 2026-09-17

Written 2026-10-08, after the first live capture of this session. Every rule
here came from a **misread**, not from theory.

---

## 1. THE FIVE READOUTS ON THE RIGHT STRIP

| readout | meaning | anchor a call? |
|---|---|---|
| **black box** | **CURRENT MARKET PRICE** | ✅ **yes — this one only** |
| blue box | **VWMA estimated price** — the volume-weighted MA line value | ❌ **never** |
| green box | target / take-profit (user adjusts live) | ❌ a plan, not a fact |
| red box | stop loss (user adjusts live) | ❌ a plan, not a fact |
| yellow box | entry, set once at trade open | ❌ a plan, not a fact |

**The blue line on the candle pane is the VWMA indicator.** Its value box is
the blue box on the right strip. Neither is a price.

---

## 2. THE MISREAD THAT TAUGHT THIS

The capture at `20261008_173902_UTC_raw.png` was reported as:

> "Two blue price markers on the right axis read `29558.75` and `29384.75`"

**Wrong.** The truth:

- `29384.75` — **black box, current market price. Read CORRECT.**
- the other marker — **the blue VWMA box, which should have read `29399.41`.**

The reported value was ~170pt from the truth, and the analysis built a
directional story ("price markers moved with playback") on top of a number
that was never a price.

**Why it happened:** the blue box sits directly above the black box, renders
in a similar weight, and *looks* like a second price readout. The eye groups
it with the black box before any checking happens.

**The rule:** a value's meaning comes from **what draws it**, not from where it
sits or how it looks. VWMA is a moving average of price — it is *derived from*
price, never a price level of its own.

---

## 3. THE PLAYBACK PANEL — the authoritative clock

The floating panel is the highest-value element on the screen. It **states**
the time instead of letting it be inferred from axis spacing.

```
Playback          9/17/2026 7:11:26 AM
● Market Replay                 Historical
Start  09/17/2026      End  09/18/2006
[▶] ————————○————  1x
```

| field | use |
|---|---|
| date + clock | **the session lock.** Read verbatim. |
| `Historical` | confirms this is a replay, not live data |
| speed `1x` | playback is real-time-equivalent; no rate adjustment needed |

**Timezone: UTC, literal, always.** The user stated this directly. No
conversion is ever performed. Every clock in every document in this session is
UTC as written.

**Axis labels are NOT a clock.** The bottom axis is spaced (30-min or 2-min
steps depending on zoom) and says nothing about where the rightmost bar sits.
Inferring time from axis labels is the guessing this calibration exists to
remove.

---

## 4. CAPTURE FACTS

| | |
|---|---|
| window | `Chart - NQ DEC26`, matched on the `chart` prefix — NT titles contain no "NinjaTrader" substring |
| hwnd | 133274 |
| rect | (317, 9, 2222×1272) native |
| capture | `vision/capture_nt.py` — screen-surface `ImageGrab`, **not** `PrintWindow` (NT8 is WPF + DirectComposition; `PrintWindow` misses the bars) |
| timeframe | **30 Second** (user-selected, for entry timing) |
| panes | price + VWMA overlay → volume up/down → MACD(12,26,9) → oscillator |

**The chart must be the topmost uncovered window** before every capture. A
screen-surface grab bakes in whatever is composited on top.

---

## 5. TIME RESOLUTION — do not guess it

**Price alone is insufficient.** Measured: anchoring on `29384.75` against
09-15 returned **38 candidate minutes** across three separate clusters
(05:26–06:58, 07:00–07:25, 11:51–11:53). One price revisits levels all session.

**Resolution by available anchor:**

| anchor | resolution | use |
|---|---|---|
| axis labels only | ±15 min | ❌ worthless |
| price alone | 38 candidates | ❌ insufficient |
| price + leg shape | ±2 min | ✅ acceptable |
| **playback panel text** | **exact** | ✅ **preferred** |

`scripts/nt_live_read.py` implements the price-anchoring fallback against
`replaydata.duckdb`. It is the backup path, not the primary one.

---

## 6. STANDING RULES FOR THIS SESSION

1. **Times are UTC, literal.** Never convert.
2. **Current price comes from the black box or the ATM panel.** Never the blue
   VWMA box. If they disagree, say so — do not silently pick one.
3. **The playback panel is the clock.** Read the date/time verbatim.
4. **Never resolve time from axis labels.**
5. **Chart must be topmost** before every capture.
6. **Verify the render** — read the PNG and quote what is visible. A number
   that cannot be sourced from the black box or the panel does not get stated.