# FUTURE_UPDATES — what we knowingly left open

**Created:** 2026-09-29 · at the 12–1pm checkpoint
**Purpose:** everything we are *aware* is unfinished, in one place, so it is
not rediscovered later and mistaken for new work.

> **This file is a register, not a to-do list with owners.** Nothing here is
> a bug. Each entry says *why* it is open, what it would cost, and what would
> settle it. If an entry is resolved, move it to "Resolved" at the bottom
> with the date — do not delete it, because the reason it was deferred is
> the reason the next person should not re-litigate it.

---

## 1. THE BIG ONE — we are moving to the live market

**Status:** the reason most of this file exists.

The 12–1pm section is built, tested (104 tests), and running on 17/20
sessions. The user's decision, 2026-09-29:

- **no more historical tuning** — the remaining decisions are made on real
  market data;
- **1–2:30pm is NOT next.** The existing sections get tested live first,
  otherwise the app grows faster than our understanding of it;
- the report *template* is the main remaining work: accurate **and**
  readable, because the market does not wait for us to debate data.

**What this changes about everything below:** several entries were only worth
resolving with more sessions. Live testing is the cheapest way to get them.
Do not re-open a threshold debate while the live template is unproven.

---

## 2. Awkwardly one-sided, both honest

### 2.1 `CLOSE_DELAY` answered 1/17 — n=1, not a finding

Your "1–2 minute delay" question, measured the falsifiable way (from the
first **structural break** in the leg's direction, not from the biggest bar,
which would find a delay every day by tautology) came back **1/17 sessions,
median 12 bars**.

That is not a null result — it is one observation. Likely the close window
is too short or the bar too coarse to contain a structural break.
**Settle it by:** widening the close window on live data, or accepting that
12:45 has no separate structural onset. Do **not** re-measure from the
biggest bar to make it look answered.

### 2.2 Containment is not yet day-relative ⚠️
>
> **Resolved 2026-11-11.** `renderers/render_events.py` §6 now publishes a second table
> (±10/20/30% of each session's own 12:00–13:00 range) beside the absolute ±2/5/10pt one. The
> absolute table is kept, not replaced — rule 5. `reports/*.json` is unchanged: this is a
> presentation of the same measurement, not a new one.

`CONTAINMENT` uses an **absolute** band (±2/5/10 pt). A 5pt band is loose on
a 30pt afternoon and tight on a 250pt one, so the escape counts are not
comparable across sessions. The report says this in its own Known Limits.

**Settle it by:** expressing the band as a share of each session's own
12–1pm range, then re-running the ladder. `band_frac_of_window_range` is
already computed and is the hook. The "undecided / flux" reading needs this
before any chart comparison is meaningful.

### 2.3 Success is 1/17 — the number is real, the definition is new

`REVERSAL_SUCCESS` (returned + side-held ≥15 min) reads **1/17**. The hold
semantics changed only this session — a rally used to be counted backwards
because the recovery side came from the touch bar instead of the leg. The
2/17 → 1/17 move was that fix, not a market change.

**Settle it by:** live sessions. If real days also sit near 1/17, the honest
conclusion is *"a clean section-wide recovery that holds is rare"*, which is
a legitimate finding, not a detector failure.

---

## 3. Structural findings that are DONE but want confirmation

### 3.1 12:30 is not where the turn is — and we cannot prove it is not

Two turn definitions both read **0/17** near 12:30, in opposite directions
(section extreme → 12:41–12:59; first leg's end → 12:04–12:20). The gate was
**dropped** as a structural artifact.

The half-range trigger is the clock-free one and lands a median **+7 min**
from 12:30; the two definitions agree on only **2/17** sessions.

**Settle it by:** your eye against the live chart. This is the single place
where measurement cannot decide and only trading-floor observation can. **Not
to be re-litigated with more historical sessions** — that is exactly what
produced two wrong answers already.

### 3.2 The 40% conclusion rule conflates pauses with conclusions

At your 40%, **49/56** major moves read "concluded" but only **7/56** were
reversed by an actual opposing major move. The other 42 are a wick eating
40% of a leg. 40% is the bottom of `COUNTER_LEG_LADDER` (0.40/0.50/0.60/0.75),
so it lands exactly where a counter-leg is still a *pause*.

Working default is **60%** (41/56 adverse, 15/56 still being given back at
13:00). The ladder is published; the choice is yours and is not settled.

> **Chosen 2026-11-11:** the working default is **60%** (`CONSUMED_PCT = 60.0`
> in `pipelines/run_major_moves.py`). The ladder 40/50/60/67/80 is still published in
> full — rule 5 — with 40% labelled as the user's original value, not the default.
> At 60%: **41/56** concluded by any adverse move, **7/56** by an actual opposing major
> move, **15/56** still being given back at 13:00. The 40% reading (49/56) stays in the
> report for comparison; it is no longer the working rule.
**Settle it by:** live sessions, watching whether a "concluded" move at 40%
actually reversed.

### 3.3 The hour is choppier than a simple V

Median **9 extra swings** beyond the simple V (max 12), and the coin-flip
figures (10/17 first bar up, 9/17 with the preceding direction) are exactly
what chance looks like at n=17. Both are published with denominators and
**not interpreted**.

**Settle it by:** whether the churn signature that appears in 11–12am and now
12–1pm is one property of the session rather than two coincidences. That is a
cross-section question, and it belongs to the report template work.

---

## 4. Engineering debt, deliberate and known

| # | Item | Why it is open | Cost to fix |
|---|---|---|---|
| 4.1 | **Report template** | The user's stated main remaining work: accurate *and* readable, for live use | high — a design pass, not a bug |
| 4.2 | **09–10am names its inventory `docs/INVENTORY.md`, not `EVENT_INVENTORY.md`** | The file holds the same kind of content (150 lines, as-of 2026-11-07) under the older name; `10-11am`, `11–12am` and `12–1pm` now all use `EVENT_INVENTORY.md`. **Settle it by** a `git mv` **inside 09–10am** plus its inbound links — not this section's to do, and not a reason to duplicate the file here | low — one rename + one link, in another section |
| 4.3 | ~~12–1pm has no `FEATURE_MATRIX.md`~~ | **Resolved 2026-11-11** — `docs/FEATURE_MATRIX.md` exists (capability matrix, borrow list, borrowed-filter traps, Related). The row is kept only so 4.4–4.7 keep their numbers; the outcome is recorded in **Resolved** | — |
| 4.4 | Section runners lack a shared result contract | `scripts/docs/RESULT_CONTRACT.md` exists; the new section runners predate enforcement | medium |
| 4.5 | `PENDING` list in `run_reports.py` is hardcoded | Grows with every new section; should read a manifest | low |
| 4.6 | `analyse()` early-returns without `structures` | Guarded in every caller, but the shared API is inconsistent | low — add the key on the early-return path |
| 4.7 | `E7_SECTION_WIPE` and the 40% rule are not in `shared/consumption.py` | The 40% rule lives in the 12–1pm major-moves runner. A later section will want it | medium — promote once used twice |

**Nothing above blocks live trading.** 4.1 is the one the user actually wants
next.

---

## 5. 1–2:30pm — registered, not built

**Deliberately last** (user, 2026-09-29): *"if this section is seamlessly
integrated with the rest we will take a break and go into production… we have
1-2:30pm left but we will spend some time testing our already sections before
adding new sections otherwise we might lose scope of the app."*

So the order is: **test 09–10 → 10–11 → 11–12 → 12–1 live**, *then* build
1–2:30.

What already exists and will be inherited:

- `shared/returns.py` — return-to-origin, containment, minute census. Built
  for 12–1pm, clock-free, reusable.
- `shared/smc_events.py` — legs, BOX/V, retrace, direction, ladder count.
- `shared/consumption.py` — the Event 7 engine, for outcome grading.
- `orchestrator/run_reports.py` — add **one line** to `RUNNERS` and a
  `PENDING` entry is removed. No new orchestrator.

What to expect to rebuild: nothing. Only clock windows are section-specific.
That is the point of the `shared/` split, and it is the seamlessness test.

**Do not start 1–2:30 before the live template is proven.**

---

## 6. The live-testing checklist, when we go to production

Not build work — the order of operations for the first live sessions.

1. Run `orchestrator/run_reports.py --list`, confirm every section is `ok`.
2. `--all --date <today>` — one command, every report, and a failure in one
   section does not hide the rest.
3. **Chart-check the direction first.** If a report's direction disagrees with
   the chart, the leg detection is wrong — not the threshold. This is the
   11–12am rule and it has not expired.
4. Missing movements are a **grain** problem, not a threshold problem. Do not
   fix it by loosening a gate.
5. Score every live call. Undocumented predictions do not count.
6. Record what the report got *wrong*, not only what it got right. A template
   that reads well and is quietly wrong is worse than an ugly accurate one.

---

## Resolved

| Date | Entry | Outcome |
|---|---|---|
| 2026-09-29 | 12:30 ±5 min gate | **Dropped.** Both definitions were window-edge artifacts reading 0/17 in opposite directions. Replaced by two reported distributions |
| 2026-09-29 | "held for 15 min" | **Re-defined.** Level hold (price parks) vs side hold (the reversal holds). The first read 0/17 by construction |
| 2026-09-29 | Recovery side from the touch bar | **Fixed.** A rally through 99.5 was counted backwards. Now derived from the leg |
| 2026-09-29 | 40% conclusion rule | **Wired**, published as a ladder 40/50/60/67/80, with two readings (adverse vs by-a-major-move) never mixed |
| 2026-09-29 | Section orchestrator | **Built** — `orchestrator/run_reports.py`, `--list` / `--section` / `--all` |
| 2026-11-11 | 4.2 (10–11am half) | **Resolved.** `10-11am_open/docs/EVENT_INVENTORY.md` exists; the entry was narrowed to the 09–10am filename mismatch, which is that section's rename to make |
| 2026-11-11 | 4.3 12–1pm `FEATURE_MATRIX.md` | **Built.** `docs/FEATURE_MATRIX.md` — capability matrix, borrow list, borrowed-filter traps, Related |
| 2026-11-11 | `KNOWN_ISSUES.md` at the section root | **Moved** to `docs/KNOWN_ISSUES.md` (sibling parity with 10–11am / 11–12am). Every relative path inside it rebased one level; the 11–12am archive path is now `../../11-12am_open/reports/archive/…` |
| 2026-11-11 | 3.2 40% vs 60% conclusion rule | **Chosen: 60%.** `CONSUMED_PCT = 60.0`; ladder still published 40/50/60/67/80 with 40% kept as the user's original value for comparison |
