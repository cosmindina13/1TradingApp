# 12–1pm section — tool index

**READ THIS FIRST.** One file to navigate the whole section. Do not read the
scripts to find out what exists.

**All times UTC. Instrument NQ. Data: `replaydata.duckdb`, `bars_1min`.**

---

## Status: 2 tools built. Every named event is measured.

> **Status: SECTION COMPLETE — checkpointed 2026-09-29.**
> Every item in `Events_i_see.md` is addressed. The next work is **live
> testing**, not more historical tuning. See `FUTURE_UPDATES.md`.
> **1–2:30pm is deliberately NOT next** — the existing sections get tested
> first, so the app does not outgrow our understanding of it.

| # | Tool | Status | Answers | Code | Report |
|---|---|---|---|---|---|
| 1 | **event_1200_major_moves** | ✅ built | LARGE 12:00–13:00 moves, which way, and **when one is concluded** (the 40% rule) | `pipelines/run_major_moves.py` | `12-1pm_moves.md` |
| 2 | **event_1200_events** | ✅ built | The named events: opening V, the section reversal, the 12:45 close, the direction-free census, containment | `pipelines/run_events.py` | `12-1pm_events.md` |

**Tests: 11 section tests passing** (measured: `pytest tests` — 11 collected, exit 0). Shared suite count is **unmeasured**: `pytest ../shared/tests` exits non-zero with 2 failures in `test_population.py` (missing `10-11am_open` files, outside this section), so no shared number is claimed here.

### Run both, or any one, with one command

```bash
V="E:/1TradingApp/.venv/Scripts/python.exe"
S="E:/1TradingApp/TradingTools/miniend/scripts"

"$V" "$S/orchestrator/run_reports.py" --list
"$V" "$S/orchestrator/run_reports.py" --section 12-1pm --section 12-1pm-moves
"$V" "$S/orchestrator/run_reports.py" --all            # every section
"$V" "$S/orchestrator/run_reports.py" --all --date 2026-09-15
```

A section that fails is **reported, not fatal** — the others still run.

**⚠️ PROVISIONAL.** Every day measured so far is a *named* example day, which
can falsify a detector but never calibrate one (`docs/EVENT_INVENTORY.md` §11 rule 4).
n = 17, so **no cross-session claim is made yet.**

---

## The build order — and why it is this order

The user set the order explicitly (2026-09-29):

1. **Fundamentals first.** Get the basic measurements working.
2. **Document the LARGE market movements** — the ones with a real chance of
   repeating across multiple days.
3. **The all-days cross-session scan is LAST.** It is the payoff, not the
   setup, and running it before the fundamentals exist produces noise, not
   findings.

So this section deliberately has **no cross-session recurrence analysis
yet**, and no event inventory. Both arrive after the fundamentals are
trusted.

**What was carried over from 11–12am** (learned the hard way there):

| Ruling | Where it comes from |
|---|---|
| **Start coarse.** Two filters worked and disagreed, so the verdict filter (SMC) became the authority and the census became the record. | 11–12am, 2026-09-29 |
| **Name only major events.** Micro-movements never repeat at the same place and time, so there is nothing to validate. | 11–12am, 2026-09-29 |
| **Day-relative yardsticks.** An absolute point threshold fires on a violent afternoon and stays silent on a quiet one. | 11–12am throughout |
| **Percent of the event's own size, never percent of price.** | `../11-12am_open/docs/KNOWN_ISSUES.md` #2 |
| **Publish the ladder, never one chosen value.** | 11–12am rule 5 |
| **A zero is a result.** Never lower a threshold to force a fire. | 11–12am rule 1 |

---

## What counts as a major move

Two independent gates. A leg passes when it clears **both**. There is no
scoring system.

| Gate | Rule | Why |
|---|---|---|
| **Size** | leg travel ≥ a share of *this session's own* 12–1pm range | day-relative; works on a violent and a quiet afternoon |
| **Length** | leg duration ≥ N minutes | a 60pt move in 2 minutes and a 20pt move in 25 are different animals |

Both are published as ladders in the report. **The denominator is never an
absolute point value and never a percentage of price.**

---

## First results (n=17, all named days)

| | |
|---|---|
| Sessions with a complete 12:00–13:00 hour | **17/17** |
| Legs found in 12–1pm | **184** |
| Legs clearing both gates (≥30%, ≥5 min) | **56/184 (30%)** |
| Sessions with ≥1 major move | **17/17** |

**Size ladder** (length fixed at 5 min):

| size ≥ | major legs | sessions with ≥1 |
|---:|---:|---:|
| 20% | 63/184 | 17/17 |
| 30% | 56/184 | 17/17 |
| 40% | 36/184 | 16/17 |
| 50% | 23/184 | 14/17 |

**No cross-session claim is made from any of this.** The tables above are
descriptive: they say what the detector found, not that it will find it again.

### The first thing worth noticing

**Direction splits 8 UP / 9 DOWN by leg points, but `net over hour` reads
positive on 11 of 17 sessions.** Those two numbers disagree often — for
example 2026-08-19 is DOWN by 72.5 leg-points yet finishes the hour **+13.75**,
and 2026-08-06 is UP by 112.5 yet finishes **−18.0**.

That is the same churn signature Event 7 found in 11–12am: the market travels
a long way and ends up near where it started. **It is a hypothesis to test,
not a finding.** Direction is reported both ways precisely so the
disagreement stays visible instead of being averaged away.

---

## How to run

```bash
V="E:/1TradingApp/.venv/Scripts/python.exe"
S="E:/1TradingApp/TradingTools/miniend/scripts"
D="$S/12-1pm_open"

# tool 1 — major 12:00-13:00 moves
cd "$D/event_1200_major_moves" && "$V" run_major_moves.py
"$V" run_major_moves.py 2026-08-18 2026-08-14     # two named days only

# shared engine tests (from 11-12am; this section reuses them)
"$V" -m pytest "$S/shared/tests" -q
```

Reports read **only** `reports/*.json`. They never re-query the market, so
presentation can change without changing measurement.

**Storage contract.** Normalized per-session JSON is the authority. Markdown
is generated output and must never be hand-edited. If a number looks wrong,
fix the measurement that wrote the JSON, then regenerate — never patch the
report by hand.

---

## Layout

```text
12-1pm_open/
├── README.md                    ← this file
├── run_section.py               ← THE one command (--check / --date / --only)
├── FUTURE_UPDATES.md            ← **open items, the checkpoint register**
├── Events_i_see.md              ← the user's observations — AUTHORITATIVE
├── 12-1pm_moves.md              ← tool 1 report (incl. the 40% rule, §6)
├── 12-1pm_events.md             ← tool 2 report
├── docs/EVENT_INVENTORY.md      ← every identifier, window, definition
├── docs/FEATURE_MATRIX.md       ← what exists, what to borrow
├── docs/SECTION_HANDOFF.md      ← what a new maintainer must not break
├── docs/KNOWN_ISSUES.md        ← known defects, family-wide log (sibling of the other docs)
├── renderers/                    markdown half of each tool
│   └── run_major_moves.py
├── archive/.retired/            the pre-split copies (moved, not deleted)
│   ├── run_events.py
│   └── tests/test_events.py
└── reports/                     ← JSON storage; reports rebuild from it
```

Per-section convention, matching the sibling sections: `event_<name>/` for
code, a markdown report at the section root, `reports/event_<name>.json` for
storage.

---

## Reused, never copied

| Module | Provides | Used by |
|---|---|---|
| `shared/smc_events.py` | pivot legs, BOX/V, retrace, direction, ladder count | tool 1 |
| ~~`shared/smc_structure.py`~~ | pyvsmc boundary — swings, BOS/CHOCH | **the next tool** |
| `shared/consumption.py` | Event 7 engine: wide event, wipe %, secondary attempts | **a later tool** |

These are clock-free and instrument-agnostic, which is why they live in
`shared/`. **Do not fork them.** If 12–1pm needs a variant, add a parameter
to the shared module and keep the clock windows local.

---

## What is NOT built yet

Stated plainly so it is never mistaken for a gap in reporting.

| Not built | Why | Arrives when |
|---|---|---|
| **Cross-session recurrence** | Deliberate: the all-days scan is the LAST step | after the fundamentals are trusted |
| ~~Outcome grading — is a major move given back?~~ | ✅ **now built** — the 40% conclusion rule, ladder 40/50/60/67/80, two readings | done |
| ~~Causal triggers — BOS/CHOCH verdicts~~ | ✅ **now used** — `structural_break_delay_bars` measures from the first structural break | done |
| ~~Day-relative containment~~ | ✅ **now built** — a ±10/20/30% of own-range ladder sits beside the absolute ±2/5/10pt one | done (§2.2) |
| **1–2:30pm** | **Deliberately last.** Test the existing sections live first | `FUTURE_UPDATES.md` §5 |
| **12:00 volume event** | **The legacy 11–12am T4 was never implemented.** Do not assume a volume event exists. | only if you ask for it |
| **L2 / book depth** | Data present (1020/1020 rows), user-deferred | only if you lift the deferral |
| **Any recurrence claim** | n=17, every day named | after a random-day scan |

---

## Known limits

1. **No cross-session result.** By design. This is a per-day tool today.
2. **Legs are retrospective.** They describe bars after the fact. SMC
   BOS/CHOCH is the only causal signal available, and it is not wired in yet.
3. **Pure price geometry.** No volume, no news, no session context. The
   day-relative yardstick is the section's own 12–1pm range.
4. **Not a strategy.** It labels bars. It has no opinion about edges, entries
   or direction bias, and neither should anyone read into it.
5. **The 11:40–12:00 lead-in is scanned but not measured.** It is context for
   the pivots, not part of the section.

---

## Rules that must not break

These carry over from 11–12am unchanged:

1. A zero is a result — never lower a threshold to force a fire.
2. Every rate carries numerator **and** denominator.
3. n < 30 means descriptive only. No recurrence claims.
4. Named days falsify; random days calibrate. Never the reverse.
5. Publish the threshold ladder, never one chosen value.
6. Structural artifacts are labelled as such.
7. ≥3 DISTINCT days to justify investigating a pattern.
8. Prices in POINTS, thresholds named with their unit.
9. Half-open windows `[lo, hi)`.
10. Reuse `shared/`, never copy a script folder.

---

## Related

| File | What it holds |
|---|---|
| `../11-12am_open/README.md` | The section this one inherits its rulings from |
| `../11-12am_open/docs/EVENT_INVENTORY.md` | The inventory format to copy once tools exist |
| `../shared/smc_events.py` | The engine this section reuses |

<!-- doc-ref-status: live -->
## Dead reference status

Generated by `tools/apply_doc_ref_status.py`. These referenced files no longer exist.

| reference | status |
|---|---|
| `shared/smc_structure.py` | retired in `c77d549` (2026-11-19) |
