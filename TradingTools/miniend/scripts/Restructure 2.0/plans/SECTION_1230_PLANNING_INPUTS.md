# 1-2:30pm section — planning inputs, disagreements, and pre-write checklist

**Status: analysis only. Nothing built.**

**Purpose:** answer "competing ideas or implementation methods?" for the 1-2:30pm section, and
list what must be decided before a final plan is written. Sibling documents:
`PHASE1b_FLATTEN_FIRST_PLAN.md`, `PHASE1_IMPLEMENTATION_PLAN.md`, and the canonical
`TradingTools/miniend/scripts/docs/SECTION_BLUEPRINT.md` (the port contract).

---

## 1. Competing ideas vs implementation methods — the split

**One genuine idea-level disagreement. Four implementation disagreements. Everything else is
agreement on the destination.**

### The idea-level fork: *what is this section for?*

| position | who | argument |
|---|---|---|
| **Ship the container** | A, C, E | "90/90 bars on all 17 dates — coverage is proven, so any failure is a code failure, and code failures are cheap." Build the section; fill chapters later. |
| **Define the question first** | B (implied), and the blueprint | "Every section owns one QUESTION." A container with no question produces a report with 8 empty chapters. |

**Nobody states the 1-2:30pm question.** All five proposals treat data coverage as readiness. The
blueprint's own rule — *section = one question* — means this is the actual blocker, not the code.

**07-09am is the cautionary precedent:** 742 spikes, and exactly **one** clean signal survived
scrutiny (07:02–07:05, 13/17). Coverage was never the constraint there either.

### The implementation disagreements (real, and each has a cost)

| # | axis | positions | cost if wrong |
|---|---|---|---|
| 1 | **Build first vs layer first** | A/C/E: build now · B: layer first ("a section built today inherits both diseases") | B's premise **falsified by measurement** — no blueprint was ever followed (5 sections, 5 shapes), so there is nothing to inherit. But B is right that the section should be a *consumer*, not a JSON producer. |
| 2 | **Directory name** | `1-2:30pm` (A, C) · `1-2-30pm_open` (B) · `13-1430_open` (E) | **On Windows a colon is illegal in a directory name.** A and C's names cannot be created. Also inconsistent with the existing convention `07-09am_open`, `12-1pm_open` (no seconds). |
| 3 | **The window edge** | half-open `[780,870)` vs closed `[780,870]` | **Settled by two independent derivations** (below) — 90 bars vs 91. |
| 4 | **Report shape** | A: model on `12-1pm` · blueprint: 8 chapters + outcomes companion · B: manifest + one-date event report, "do not build the overlay until the one-date report is reviewed" | B's staged approach is cheapest; blueprint's 8 chapters is the documented contract. **Reconcilable: one-date report first, then expand to 8 chapters.** |
| 5 | **15-second resolution** | A: 1-min only · 09-10am precedent: 15s overlay for opening/London chapters | **`bars_15sec` covers 13:00–14:30 completely: 360 bars/date × 17 dates.** Available on day one; nobody planned for it. |

---

## 2. The window edge — proven twice, by two methods

**Method 1 (mine, SQL time literals):**

| window | dates with exactly 90 bars |
|---|---|
| `[13:00, 14:30)` | **17/17** |
| `[13:00, 14:30]` | **0/17** |

**Method 2 (C's, independent, minute-of-day integers):** `BETWEEN 780 AND 870` → **1547 rows
(17 × 91)**; `>= 780 AND < 870` → **1530 rows (17 × 90)**. **Verified: exact match.**

Two different encodings, same answer. **Use half-open `[780, 870)`.**

Encoding (blueprint convention, `chart/build_0910_chart.py` uses minutes-of-day):
```
13:00 = 13*60 + 0  = 780
14:30 = 14*60 + 30 = 870      window = 90 min = 90 1-min bars = 360 15-sec bars
```
The blueprint's own precedent is `X0_MIN, X1_MIN = 495, 615` (08:15–10:15). The analogous pair
here is **780, 870** — one pair of constants, no second pair.

---

## 3. What to consider BEFORE writing the final plan

Ordered by cost-if-missed. Items 1–3 are decisions; 4–8 are facts to verify.

### 1. What is the section's QUESTION? *(blocker)*
Without it the report is 8 empty chapters. Candidate questions, each measurable in 13:00–14:30:
- post-12:00 **reversal** continuation (does the afternoon extend or retrace the 12:00 move?)
- afternoon **trend persistence** (how long does an 11:00–12:00 direction survive into 13:00+?)
- **round-hour artifact check** at 14:00 (07-09am proved 08:00/09:00 are data artifacts, not
  market events — is 14:00 the same trap?)
- **settlement-block proximity** (the 14:30–14:41 block distorts trailing baselines — does it
  bleed into a 13:00–14:30 window?)

**Pick one. One question, not four.** The blueprint is explicit: a section owns ONE question.

### 2. Is there anything to measure at all? *(kill test, cheap)*
07-09am: 742 spikes → 1 clean signal. Before writing a plan, run the **existing** shared detectors
(spike recurrence, consumption, start-of-hour, structure) over 13:00–14:30 for all 17 dates and
**count what fires**. If nothing fires above threshold, the section has no content and the honest
answer is "not yet" — not "build it anyway".

### 3. Which shared tools are actually reusable here?
`shared/` has 18 modules. Known landmines:
- **`event_phase.py` hardcodes 11:00** (`FLOW_LO/HI=640,660`, `EVENT_MIN=660`) — importing it
  silently measures 10:40–11:27. Must be parameterized before use.
- `consumption.py` **is** clock-free (`detect_event7` takes window params) — safe.
- `volume.py` has **no ratio/threshold** — a caller's `SPIKE_RATIO` stays caller-side.

### 4. 15-second vs 1-minute basis
`bars_15sec` = 360 bars/date × 17 dates for this window. **Available now.** Decide: is the section
1-min (like most sections) or 15s (like 09-10am's opening/London chapters)? This changes the
denominator and every rate in the report. **Do not leave it undecided** — 09-10am's own contract
says "15s is an overlay, never a replacement for the 1-min basis."

### 5. Directory name — must be legal and consistent
Existing: `07-09am_open`, `09-10am_open`, `10-11am_open`, `11-12am_open`, `12-1pm_open`.
- ❌ `1-2:30pm` — **illegal on Windows** (colon)
- ❌ `1-2-30pm_open` — legal but inconsistent (no other section has seconds)
- ✅ **`13-1430_open`** (E) — legal, unambiguous, sortable
- ✅ `1-230pm_open` — legal, matches the "no seconds" convention

**Pick one and put it in the plan as a literal.** Do not let three workers pick three names.

### 6. Does the 4.9 MB overlay lesson apply?
`section_overlay_2026-09-15_avgvol.html` was 4.9 MB and rejected as "a blob of data". The new
section's chart must not repeat it. **Budget the payload now**, before the chart exists.

### 7. Does this section need `render_parts/`?
Only **2 of 5** sections have it (`07-09am`, `09-10am`). It is accretion, not a standard. The
blueprint says copy it; the measurement says don't. **Decide explicitly.**

### 8. The green bar, in advance
Blueprint: **two commands**, `--check` exit 0 **and** `pytest tests/ -q`. Plus: the report must
have **8 chapter headings** and chapters **7 and 8 present even when empty** (parked work +
reading rules). Write the acceptance commands into the plan before the code exists.

---

## 4. Agreement table (what nobody disputes)

| decision | A | B | C | D | E |
|---|---|---|---|---|---|
| build a 1-2:30pm section | ✅ | ✅ | ✅ | ✅ | ✅ |
| read only `replaydata.duckdb` | ✅ | ✅ | ✅ | ✅ | ✅ |
| `bars_1min` is the source | ✅ | ✅ | ✅ | ✅ | ✅ |
| `market_features_30m` too thin (5 cols, no OHLC) | ✅ | ✅ | ✅ | ✅ | ✅ |
| 17 usable dates, 3 rollover excluded | ✅ | ✅ | ✅ | ✅ | ✅ |
| half-open window `[780,870)` | ✅ | — | ✅ (derived) | — | ✅ |
| `--check` as the acceptance gate | ✅ | ✅ | ✅ | ❌ | ✅ |

**So: mostly implementation methods, one real idea gap (the question), and two decisions that must
be made before code (question + directory name + resolution basis).**

---

## 5. What the final plan must contain (checklist for whoever writes it)

1. **The section's question**, stated in one sentence, with the measurement that answers it.
2. **Directory name** as a literal, legal on Windows, consistent with existing sections.
3. **Window as half-open minute-of-day** `[780, 870)` + the 90/360 bar counts as the acceptance number.
4. **Resolution basis** (1-min vs 15s) — decided, not deferred.
5. **Which shared tools** are imported, with `event_phase.py` parameterization called out.
6. **The kill test**: what fires over 17 dates, before any renderer exists.
7. **8 chapters**, with 7 and 8 present even when empty.
8. **Payload budget** for the chart, so the 4.9 MB mistake cannot recur.
9. **Two acceptance commands**: `--check` exit 0, `pytest tests/ -q`.
10. **`render_parts/` decision**: copy or not, with a reason.

**Do not write the plan until items 1, 2 and 4 are answered.** They are one-line answers that
change the shape of everything else.