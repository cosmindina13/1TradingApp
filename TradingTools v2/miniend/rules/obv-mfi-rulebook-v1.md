> **Gathered 2026-12-12 for rules re-organisation (gather step — verbatim, unorganised).**
> Full sources preserved at the paths below; nothing edited, nothing dropped.

> Source: `E:\1TradingApp\TradingTools\miniend\TradingWorkflow\OBV_MFI_RuleBook.md (whole file)`
# OBV / MFI Rule Book — under test

> **Purpose:** a living rule list for reading **OBV** (On-Balance Volume) and **MFI**
> (Money-Flow Index) together with **price**. Every rule starts as a hypothesis and is
> tested against real 1-min/15-sec examples until it **HOLDS** (survives N examples) or
> **BREAKS** (a counterexample kills it).
>
> **Status legend:** `TESTING` (proposed, needs examples) · `HOLDS` (survived ≥3 clean
> examples) · `BROKEN` (counterexample found — keep for the lesson) · `RETIRED` (folded
> into the main rulebook).
>
> **How to add:** append the observation to *Examples*, then propose/adjust a rule. Do NOT
> delete a broken rule — the counterexample is the lesson.

---

## 0. What the two metrics are (one line each)

- **OBV** — cumulative signed volume: **+**bar volume when close > prior close, **−** when
  close < prior. It tracks whether volume is *accumulating* (rising OBV) or *distributing*
  (falling OBV). It **leads** price at turns.
- **MFI** — "volume-weighted RSI": typical price × volume, split into positive/negative
  money flow over 14 bars → 0–100. **<30 = oversold/exhaustion**, **>70 = overbought**,
  and — the useful part — **divergence vs price** flags absorption.

**Master principle (the only rule that is not under test):**
> **Trade the AGREEMENT of price + OBV + MFI. When they disagree, the move is not
> confirmed — don't add, and expect the laggard to give way.**

---

## 1. Rules under test

| ID | Rule (hypothesis) | Status | Evidence |
|---|---|---|---|
| **OBV-MFI-01** | **Absorption divergence:** price + OBV **fall** while MFI **holds/rises** → selling is NOT confirmed by money flow → **don't add to the short; a bounce is likely.** | `TESTING` | 11-24 09:13→09:14: price −34.5, OBV −25,538, MFI 42.1→43.4 (MFI up). Bounce followed 09:15–09:18. |
| **OBV-MFI-02** | **Confirmation:** price + OBV + MFI **all rise together** → buying is real → **hold longs / exit shorts.** | `TESTING` | 11-24 09:17:30→09:18: all three up into the 26,605 high. |
| **OBV-MFI-03** | **OBV leads the turn:** OBV turns up **before** price → accumulation has begun → **early-recovery tell, not yet an entry.** | `TESTING` | 11-24 09:14→09:15: OBV +20,096 while price only +12.8; price continued to 09:18. |
| **OBV-MFI-04** | **MFI extreme = exhaustion:** MFI < 30 with price making a low → **exhaustion, not continuation** → fade the low (with OBV confirmation). | `TESTING` | 11-24 09:09–09:11 MFI 29.9–30.1 = the 26,519 low; price bounced +86 pts. |
| **OBV-MFI-05** | **Held OBV + falling price = distribution:** OBV flat while price falls → **smart money is not selling** → the drop is weak → fade. | `TESTING` | (needs example) |
| **OBV-MFI-06** | **MFI < 30 is NOT a buy by itself** — it is a *condition*, not a trigger. Wait for OBV up + price reclaim. | `TESTING` | 11-24: MFI < 30 at 09:09–09:11 but price kept sliding to 09:11 before OBV turned. |
| **OBV-MFI-07** | **Reversal loading:** 2+ resistance candles + 1 negative candle (15-sec) + **delta turning negative** at a high → distribution → **short the reversal** (don't wait for a full OBV roll). | `TESTING` | 11-25 08:01–08:07: 3 candles stalled at 25,817.5, delta −1,964/−3,005/−2,393 → −64 pts to 25,737.0. |
| **OBV-MFI-08** | **High MFI is a CONDITION, never a SHORT TRIGGER — especially on a bullish day.** MFI >70 can stay pinned 70–80 for the whole trend; bullish-day areas expected to be bullish are MORE bullish, not due for a reset. A short needs price rejection + OBV turning down (agreement), not an MFI number. | `TESTING` | 11-26 08:44–08:57: MFI 75.9 at 08:44, price 26,235.25; short 08:45:07 @26,233.50 lost −$585.16 as price ran to 26,308.75 (+73 ticks) by 08:57 with MFI still 70–77. Mirror of OBV-MFI-06. |
| **OBV-MFI-09** | **Chop filter — MFI oscillation without OBV/price agreement is NOISE; ignore it.** Only trade when all three move in the same direction. Two kinds of disagreement: (a) MFI falls while price+OBV rise = absorption (rule 01), scalpers sold into bids — don't short; (b) MFI+price rise but OBV stays flat/falls = no volume backing — don't chase. | `TESTING` | 11-26 15sec 08:19:15→08:21:00: MFI 55.09→36.60 (−18.5) but price +11.5 ticks and OBV −14,178→−9,258 (up) — absorption; then 08:21:00→08:21:45 all three up (real); then 08:24:00→08:24:45 all three down (first confirmed drop). Same session — needs another date before graduating. |
| **OBV-MFI-10** | **When price AND MFI jump together, check OBV on the SAME resolution before calling it unconfirmed.** A 1-min OBV can look flat while a 15-sec OBV explodes. Also: the first MFI(14) value after warm-up on 15-sec is a window-priming artifact, not a signal. | `TESTING` | 11-26 15sec 08:29:15→08:29:30: price +13.75 ticks, MFI None→59.52 (window filled), OBV −14,178→+7,947 (**+21,125 in one bar**) — full confirmation, not divergence. 08:29→08:39 price +75 ticks / OBV +74,256 / MFI 59→93.6 all up; 08:39:15→08:40:45 all three down (confirmed reversal BEFORE the 08:44 reset call). |

> Rules 01–04 are the first cut from the 11-24 09:14–18 example. 05–06 are placeholders
> to test next. **Nothing here is a `HOLDS` yet** — the bar is 3 clean examples.

---

## 2. Examples log

### EX-1 — 11-24 09:11–09:18 (the :12–18 recovery)
- **Setup:** 09:00 open dumped 52 pts; 09:09–09:11 MFI pinned ~30 (exhaustion), price
  made 26,519.2 low.
- **Sequence:** 09:13→09:14 price −34.5 / OBV −25,538 / **MFI 42.1→43.4** (divergence);
  09:14→09:17 price +44.5 / OBV +55,305 / MFI 43.4→49.7; 09:17:30+ all three up.
- **Outcome:** +86 pts recovery to 26,605.2 by 09:18.
- **Rules touched:** 01 (held), 02 (held), 03 (held), 04 (held), 06 (held — MFI<30 was not
  a buy; OBV turn was the tell).
- **Lesson:** the biggest recovery of the hour was **not in the docs** — the report only
  references the post-:30 / post-:50 give-back.

### EX-2 — 11-25 08:01–08:07 (the reversal after the up-open)
- **Setup:** 08:00 opened UP +18.8 pts on 59K vol (3.5×); 08:01 high 25,817.5.
- **Tell:** 2 resistance candles + 1 negative (15-sec) → price stalled at the peak; **delta turned negative** (08:02 −1,964, 08:03 −3,005, 08:05 −2,393) = distribution loading.
- **Outcome:** shorted 08:02:21 @ 25,807.75 and 08:05:53 @ 25,783.50, both Target1 → +$594.84 each; price fell to 25,737.0 by 08:07 (~118-pt mountain).
- **Rules touched:** 05 (flat OBV + price at resistance = distribution) held; new 07 (3 resistance candles + negative delta = reversal loading) proposed.
- **Lesson:** the 3-candle + negative-delta tell was the biggest influence and it worked. Spike index down-signal is NOT reliable (said down at 07:00–07:05 too, didn't pay off).

---

## 3. Open questions to test

1. Does **OBV lead MFI** at every turn, or only at some? (test across the 7–9 and 9–10 sections)
2. Is **MFI < 30** ever a *continuation* signal (price keeps falling)? (11-24 says no so far)
3. On **15-sec bars**, does the divergence resolve faster than on 1-min? (your 09:15:30/09:17:30 read)
4. Does the **:12–18 recovery** recur on other days, or was 11-24 special? (scan the other 20 sessions)

---

*Created 2026-12-04 from the 11-24 09:00–10:00 session. Update on every OBV/MFI mention;
move a rule to `HOLDS` only after 3 clean examples, to `BROKEN` on one counterexample.*
