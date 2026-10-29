# REPLAY PREDICTION PROTOCOL — how we test a day we already know

**Created:** 2026-10-01
**Scope:** `TradingTools/miniend/scripts` and the sections under it.
**Purpose:** turn "we already have the answer" into a real test of whether our
reports can PREDICT, instead of just describe.

---

## 1. The problem this solves

Every report in this project was built with full hindsight. A scanner reads
17 sessions including the one being explained, then reports "07:02–07:05 spikes
13/17 days". That number is true and it is also **worthless as a prediction**,
because the day under test was one of the 13.

The only way to know whether a finding predicts anything is to stand at 07:00
with the clock locked, make a call, then let the clock run and score it.

This document is the protocol for doing that honestly.

---

## 2. The one rule

> **If the clock is not locked, the prediction is contaminated.**

Anything read after the prediction time is future data. A correct answer
obtained by peeking is not a correct answer.

---

## 3. Roles

| Who | Does |
|---|---|
| **User** | plays the trader. Declares the session date, walks the clock forward, states predictions and levels. |
| **Assistant** | plays the analyst. Answers ONLY from locked-clock data and existing reports. Never reveals what actually happened. |

The assistant's job is not to be right. It is to be **honest and traceable**:
every claim cites either a locked bar or a report section, and every claim is
scored afterwards.

---

## 4. Session setup

### 4.1 Pick the day

Any date in `replaydata.duckdb` works. Current last date: **2026-09-15**.

```bash
# confirm the day exists before starting
python scripts/07-09am_open/event_french_market_v4.py --date YYYY-MM-DD
```

### 4.2 Confirm the population

17 valid sessions, 2026-07-30 → 2026-09-15. Three dates are **excluded, not
missing**: 07-31, 08-05, 08-11 hold overnight rollover data, not an intraday
session.

### 4.3 Tools

```bash
V="E:/1TradingApp/.venv/Scripts/python.exe"
Q="E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts"

# LIVE — clock locked, no future data
"$V" "$Q/_raccoon_query.py" --date 2026-09-15 --from 07:00 --lock 07:15

# POST-SESSION — everything visible, used only AFTER scoring
"$V" "$Q/_raccoon_query.py" --date 2026-09-15 --from 07:00 --to 09:00
```

`_raccoon_query.py` flags: `--date --from --lock --to --levels --compact
--instrument --digestion --hourly --mid-setup`

**`--lock` is the whole protocol.** It filters bars to `bucket <= lock`. Use it
for every query before the prediction time.

---

## 5. The loop

### Step 1 — Lock

The user states the time. Example:

```text
"Let's start. It's 07:15."
```

### Step 2 — Read locked data only

```bash
"$V" "$Q/_raccoon_query.py" --date 2026-09-15 --from 07:00 --lock 07:15 --compact
```

### Step 3 — Answer, citing sources

Every claim carries one of:

```text
[LOCKED 07:00-07:15]   from the live bar read
[REPORT <section>]      from an already-generated report
[PRIOR n/N]             a cross-session rate, with its denominator
```

Never write "later today it does X". Never open an unlocked query.

### Step 4 — Predict

The assistant states, in this order:

1. **Direction** — up / down / no edge, with the confidence and the reason.
2. **Levels** — specific prices from the locked range, with the reason each
   level matters (VWAP, session high/low, round number, prior structure).
3. **Magnitude expectation** — ticks or points, and what would invalidate it.
4. **The report evidence** — which existing section supports this and how
   strongly (rate + denominator).
5. **What would falsify it.**

### Step 5 — Score before revealing

The user calls the next time. Unlock ONLY the bars up to the new time, reveal
what happened in the step just completed, and score the prediction:

| Verdict | Meaning |
|---|---|
| **CORRECT** | direction and level both as predicted |
| **PARTIAL** | direction right, level wrong (or vice versa) |
| **WRONG** | direction opposed |
| **IRRELEVANT** | the call did not apply to what happened |
| **NO CALL** | nothing was predicted; recorded as a gap, not a win |

**Every prediction gets scored.** A prediction that is never scored does not
count, and neither does an unscored correct guess.

---

## 6. Verifying the reports themselves

Separately from prediction, the same day verifies the tooling.

### 6.1 After the session, compare against the frozen answers

```bash
cd E:/1TradingApp/TradingTools/miniend/scripts/07-09am_open

# the frozen baseline reference
"$V" event_french_market_v4.py --date 2026-09-15
```

Cross-check every field the report claims about that day:

| Field | Report says | Verify against |
|---|---|---|
| `phase` / `confidence` | — | locked read at the matching time |
| `peak_utc` | — | bars |
| `buildup_ticks` | — | bars |
| sell bar + drop | — | bars |
| resistance tag | — | 15s bars |
| spike counts / minutes | — | `findings/07-09am_scan.json` |

**A report field that does not match the bars is a bug in the report**, and it
is found this way or not at all. That is the whole reason for doing a session
we already know the answer to.

### 6.2 The per-day raw rows

`reports/report_start_of_hour.md` §6 *Per-day raw rows* carries a row per anchor per
session. For the tested date, each row should be reproducible from the bars.
Spot-check at least one anchor per hour.

> **Removed 2026-10-10.** `reports/sections/` was a pure projection of these reports (verified: 0 unique lines across 21 sections); it is gone, along with `render_pending_sections.py`. Promote content into `reports/07-09am.html` directly.

### 6.3 Promoting a section into the HTML

There is no longer a numbered worklist. If a section of any report is not yet
in `reports/07-09am.html`, promote it there directly — and first confirm its
claim reproduces from the bars.

## 7. What counts as a new pattern

The user supplies the filters and identifiers. The assistant's job is to say
which existing ones fire, and propose genuinely new ones only when a
**specific** observation motivates them.

### 7.1 The bar for proposing a filter

A proposal must state:

```text
OBSERVATION   what was seen, on which day, in which window
COUNTER       how many times this appeared before, and how often
NULL          what chance predicts
EDGE          why this is not already explained by an existing filter
NEW FIELDS    the exact bars/columns needed (must exist in the fat snapshot)
```

A proposal without a counter and a null model is a coincidence with a name.

### 7.2 Known traps — never propose these as findings

| Trap | Why |
|---|---|
| Round-hour spikes (07:00, 08:00, 09:00, 12:00, 13:00) at 17/17 | trailing baseline straddles a data boundary; the denominator collapses |
| A trailing-baseline "perfect" rate | structural, not market |
| Direction from a structure break alone | BULL agrees 47.1% — chance; BEAR is inverted |
| Consumption as a direction signal | says how much survived, not which way |
| n=17 recurrence claims | descriptive only; the project's bar is n≥30 |
| A filter tuned until one minute wins | that is manufacturing the hotspot |

### 7.3 Redundant — do not rebuild

| Already exists | Where |
|---|---|
| start-of-hour measurement | `shared/start_of_hour.py` |
| volume-spike recurrence | `shared/spike_recurrence.py` |
| consumption / give-back | `shared/consumption.py` |
| SMC legs, boxes, ladders | `shared/smc_events.py` |
| zigzag leg segmentation | `shared/zigzag.py` |
| session population | `shared/population.py` |

If a proposal needs one of these, the answer is to import it.

---

## 8. Data discipline

- **Answer only from** `E:/1TradingApp/TradingTools/data/` — `replaydata.duckdb`,
  `historicaldata.duckdb`, `perf.db`.
- **Never** `Desktop/OldTradingData` or any NinjaTrader `Data` folder. Those
  are old, mislabeled and off-limits.
- No `perf.db` row for a date ⇒ no trading session that day.
- **All times UTC.** A time the user states is UTC as written. Do not convert.

---

## 9. Session record

Keep one Markdown file per tested session, in the session folder, named for the
date:

```text
TradingWorkflow/Trading sessons/YYYY-MM-DD_NQ_prediction_test.md
```

It must contain:

1. Date, instrument, start and end clock times.
2. Every prediction, in order, with the verdict it received.
3. The scoreboard: counts per verdict.
4. Any report field that failed verification, with the file and line.
5. Every new filter proposed, with its observation, counter and null model.
6. What to change in the tools as a result.

A prediction that is not written down was not made.

---

## 10. After the session — the loop that makes this compound

```text
predict  ->  score  ->  verify reports  ->  propose filters
    ^                                              |
    +---------------  rebuild  <-  test  <----------+
```

1. Run the session under this protocol.
2. Score every prediction.
3. Fix any report field that did not match the bars.
4. Add any new filter as a **test**, not a rule: publish its counter and null
   first, across all 17 sessions.
5. A filter that survives n≥30 becomes a rule. One that does not stays a note.
6. Repeat on a different date.

**The discipline that makes it worth doing:** never promote a pattern because
it worked on the day we tested. Promote it only when it survives on days we
did not test, with the denominator attached.

---

## 11. Quick reference

```bash
V="E:/1TradingApp/.venv/Scripts/python.exe"
Q="E:/1TradingApp/TradingTools/miniend/TradingWorkflow/Trading sessons/query-ai-scripts"
S="E:/1TradingApp/TradingTools/miniend/scripts"

# locked live read (use this before every prediction)
"$V" "$Q/_raccoon_query.py" --date YYYY-MM-DD --from HH:MM --lock HH:MM --compact

# per-session event tool
"$V" "$S/07-09am_open/event_french_market_v4.py" --date YYYY-MM-DD

# what the section generates
ls "$S/07-09am_open/reports/"

# what is not yet in the HTML
grep -c "" "$S/07-09am_open/reports/07-09am_spike_measurements.md"

# section health
cd "$S/07-09am_open" && "$V" run_section.py --check
```