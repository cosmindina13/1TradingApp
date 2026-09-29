# Vision Parameters — Calibration & Hallucination Rules

> **Audience:** anyone tuning the prompt or interpreting the JSON output.
> Keep this file **short and current**. If it grows beyond two screens,
> something's wrong.

---

## 🦝 At a Glance

- **Model:** Qwen2.5-VL-7B-Instruct, Q6_K quantization (6.25 GB), served by
  `llama-server` at `http://127.0.0.1:18080`. mmproj at f16. **Q8_0 is a
  backup only** — same reads, ~5× slower.
- **Per-call config:** `max_tokens=2000`, `temperature=0.0`. Single-shot
  on the **full native image** (no chunking, no downscaling).
- **Prompt lives in** `screenshot_and_audit.AUDIT_PROMPT`. Edit there.

---

## 📋 Prompt Contract (output JSON)

The model must return **strict JSON** with these keys (verbatim from
`AUDIT_PROMPT`):

```
timeframe_str         string  — exact text from toolbar (e.g. "15 Second")
instrument            string  — e.g. "NQ SEP26"
chart_type            string|null  — candlestick/bar/line/heikin-ashi.
                                     NEVER an indicator name.
indicator_labels      array<string>  — every indicator visible in toolbar
candle_count_visible  int|null  — rough candle count
blue_entry_arrows     int|null  — count of small BLUE arrows near candles
pink_close_arrows     int|null  — count of small PINK/MAGENTA arrows
entry_texts           array<string>  — VERBATIM blue-arrow text
close_texts           array<string>  — VERBATIM pink-arrow text
panes_top_to_bottom   array<string>  — indicator panes, top-to-bottom
rsi_yellow_box_value  string|null  — RSI reading (e.g. "70.19")
black_box             string|null  — current price (BLACK box)
yellow_box            string|null  — entry price (YELLOW box)
red_box               string|null  — stop loss (RED box)
green_box             string|null  — target (GREEN box). null if absent.
white_market_values   array<string>  — floating WHITE numbers every 30 ticks
missing_boxes         array<string>  — colored boxes NOT on the chart
first_time_label      string|null  — leftmost time-axis label
last_time_label       string|null  — rightmost time-axis label
approx_bar_count      int|null  — total bars in the visible window
timezone_marker       string  — "UTC", "local", or "unclear"
uncertain             string  — plain English: what couldn't be read
```

Rules baked into the prompt:
- Two colored boxes with the **same** price value → hallucination, re-check.
- Illegible → `null` + explain in `uncertain`.
- Never invent prices outside the visible chart range.

---

## ⚠️ Known Hallucinations (Calibrated 2026-09-05)

These are the **only** known-unreliable fields. Trust everything else
unless the live run says otherwise.

### ⚠️ PARTIALLY RELIABLE — DB cross-check before fully trusting

| Field | When it's trustworthy | When it's hallucinated |
|---|---|---|
| `black_box`, `yellow_box`, `red_box`, `green_box` | When the price is **inside ±1% of the `white_market_values` range** AND not listed in `missing_boxes` in the same response. The user confirmed 2026-09-05 that `green_box: "29961.75"` on a 29930-ish chart was a **real read**, not a hallucination. | When the price is wildly outside range (e.g. `yellow_box: "62.01"` on a 29930 chart) **OR** listed in `missing_boxes` simultaneously (self-contradiction). Reject as hallucination. |

**Critical rule (updated 2026-09-05):** A `*_box` value can be true
even when `missing_boxes` also lists that color — the model is
internally inconsistent. Trust the `*_box` value if it's in-range; the
`missing_boxes` array is unreliable on its own.

**What each box means in the user's workflow:**
- 🟢 **green_box** = TARGET price (where the user takes profit)
- 🔴 **red_box** = STOP LOSS (where the user cuts the trade)
- 🟡 **yellow_box** = ENTRY price (where the user got in)
- ⚫ **black_box** = CURRENT price

The user **adjusts green and red dynamically during the trade** based
on psychology — greed pushes the target up, fear pulls it down (or
pulls the stop up to lock in less). So a "missing" green_box doesn't
necessarily mean absent; the user may just not have placed a target
yet for this trade.

### ❌ UNRELIABLE — ignore these

| Field | Failure mode | Mitigation |
|---|---|---|
| `missing_boxes` | Self-contradicts the `*_box` reads — lists boxes as missing while reading values for them in the same response. | Treat the box **presence** as "see the box if it appears in `*_box`" — ignore `missing_boxes` if any `*_box` is non-null. |
| `candle_count_visible`, `approx_bar_count` | Wildly inconsistent across runs (returned 30, then 20 on same chart; 46, then 15 on another). | Ignore entirely. |

### ✅ RELIABLE — trust these

| Field | Notes |
|---|---|
| `white_market_values` | Consistently returns evenly-spaced numbers matching the 30-tick NQ spacing (e.g. `["29940.00", "29938.25", "29934.43", "29931.75"]`). This is the **authoritative read** when box prices look fishy. |
| `panes_top_to_bottom` | Always returns the full ordered list with params (`"MACD (12,26,9)"`, `"RSI (14,3)"`, etc). |
| `rsi_yellow_box_value` | Cleanest read in the pipeline when present. Returned `"70.19"` matching the source. Sanity check: must be in `[0, 100]`. |
| `entry_texts`, `close_texts` | Reliable **format** (`"Entry + 1 @ 29931.75"`). Treat verbatim strings as truth. |
| `timezone_marker` | Returns `"local"` correctly when NT shows ET. The model can't disambiguate the timezone from text alone — that's fine, the user knows NT shows local. |

### ⚠️ SPECIAL-CASE — model can't tell, downstream must

- **Time-axis labels.** NT shows local time (ET during US summer). The
  model reads labels as-is and returns them in `first_time_label` /
  `last_time_label`. Apply the UTC offset downstream — do NOT ask the
  model to do it.

---

## 🧪 Cross-Field Sanity Checks

Run these against the audit JSON **before** trusting it. None require a
re-run.

1. **`white_market_values` are evenly spaced.** NQ prints every 30 ticks
   (~15 points). Adjacent values should differ by ~15 points. If one
   breaks the pattern, drop it.
2. **`rsi_yellow_box_value` ∈ [0, 100].** Outside that range → wrong.
3. **All `*_box` prices within ±1% of the `white_market_values` range.**
   Outside → hallucinated, drop.
4. **Arrow text format** = exactly `"Entry <n> @ <price>"` or
   `"Close <n> @ <price>"`. Anything else (e.g. `"1 Sell SLM"`) → misread.
5. **`panes_top_to_bottom` order is fixed for the chart layout.** If a
   re-run returns a different order, the model is confused or the
   capture is corrupt.

---

## 🦝 Changelog

- **2026-09-05 (this rewrite):** Trimmed. The previous version documented
  the abandoned 5-section crop pipeline (per-section prompts, target
  dims, cross-section rules) — all deleted. Single-shot native is the
  only path. This doc now covers the AUDIT_PROMPT contract + the
  known-hallucination list from the 2026-09-05 calibration run.