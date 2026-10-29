# 30min_map_prototype — the three-axis section grader

**Status: FEATURE BASIC 1 + ALL-SESSIONS BASELINE. Still not owned by a
section. Still not predictive.**

## The link rule (unchanged, still binding)

> No section may cite this prototype until a claim built on it survives a
> null model. Linking before that would make a coincidence permanent.

The `_prototype` suffix exists to make that structural rather than a
promise.

---

## What this folder now contains

There are **two generations of work here**. Knowing which is which prevents
almost every future confusion.

| | iteration 1 | iteration 2 (current) |
|---|---|---|
| script | `scan_30min_map.py` | `scan_grade_scale.py` |
| renderer | `render_30min_map_report.py` | `render_grade_scale_report.py` |
| authority | `findings/30min_map.json` | `findings/grade_scale.json` |
| report | `reports/30min_map.md` | `reports/grade_scale.md` |
| axes | 1 (net, day-relative) | 3 (`DIR`/`ACT`/`POS`) + raw `path` |
| calibration | per-DAY total | per-CLOCK-BLOCK, leave-one-day-out |
| sub-scores | none | 10-minute |
| result | tempo unsupported | tempo **still** unsupported |

**Iteration 1 is kept, not deleted.** It is the baseline that proves
iteration 2 changed the *measurement* without manufacturing an *edge*. Its
lag-1 reading was 47.9%; iteration 2 reads 51.3%. Both are inside the null.
That comparison is the honest headline of this folder and must not be lost
by deleting the old artifact.

**Do not hand-edit either report.** Edit the renderer and re-run.

---

## Commands

```bash
cd E:/1TradingApp/TradingTools/miniend/scripts/30min_map_prototype

# iteration 2 — the current pipeline
"E:/1TradingApp/.venv/Scripts/python.exe" scan_grade_scale.py
"E:/1TradingApp/.venv/Scripts/python.exe" scan_section_baseline.py
"E:/1TradingApp/.venv/Scripts/python.exe" render_grade_scale_report.py
"E:/1TradingApp/.venv/Scripts/python.exe" render_section_baseline_report.py

# tests — run after ANY change to the grading logic
"E:/1TradingApp/.venv/Scripts/python.exe" -m pytest tests/ -q

# the four completeness questions (mode, bounds, points, coverage)
"E:/1TradingApp/.venv/Scripts/python.exe" probe_grade_completeness.py

# iteration 1 — historical baseline only
"E:/1TradingApp/.venv/Scripts/python.exe" scan_30min_map.py
"E:/1TradingApp/.venv/Scripts/python.exe" render_30min_map_report.py
```

**Order matters.** `scan_section_baseline.py` reads
`findings/grade_scale.json`, so the grader must run first. Both renderers
read JSON only and never query DuckDB.

---

## Source data

- `bars_1min` in `E:/1TradingApp/TradingTools/data/replaydata.duckdb`
- instrument `NQ`, 07:00–13:00 UTC, 30-min blocks, 12 per day

**`path` follows the project contract**: `sum(high − low)` per bar, from
`tools/build_market_features.py:65`. A close-to-close sum is a *different*
quantity and is not interchangeable with it. This bit us once — the first
implementation produced 210.8pt where the contract gives 415.2pt for the
same block.

---

## The three axes — never fuse them

| axis | range | measures | denominator |
|---|---|---|---|
| `DIR` | −3…+3 | which way: net vs that block's own median \|net\| | block's median \|net\| |
| `ACT` | 0…3 | how much fight: high-low range vs that block's own median range | block's median range |
| `POS` | −3…+3 | where it ended: close vs the **session's own open**, in units of that block's own median range | block's median range |
| `path` | raw | sum of per-bar (high − low) | — |
| `efficiency` | raw | net ÷ range, and \|net\| ÷ path | — |

A block can be **quiet and displaced**, or **loud with no direction**.
Fusing the axes destroys exactly the distinction the grader exists to draw.

### The `POS` trap, and why it is fixed this way

The first `POS` compared each close against the **absolute cross-day median
close**. Sep 15 trades far from the rest of the sample, so the ratio pinned
at `−3` on **all 12 blocks** — a saturated axis carrying zero information.
A saturated axis is worse than no axis, because it looks like data.

It is now measured against **the session's own opening level**. Each day is
normalised to itself, and denominating in the block's own median range keeps
a slow-but-drifted block visible.

### Grade bounds — `DIR` is NOT ±1

`DIR mean` in the baseline report is a mean of `−3…+3` grades, so its own
bound is `−3…+3`. Measured per-day means run **−1.083 … +1.000**. A `±1`
reading is a typical *size*, not a ceiling. Nothing is clamped.

### Completeness (measured, `probe_grade_completeness.py`)

| axis | counts over 204 block-days | missing rungs |
|---|---|---|
| `DIR` | −3=36 −2=12 −1=33 0=39 +1=31 +2=16 +3=37 | none |
| `ACT` | 0=69 1=87 2=26 3=22 | none |
| `POS` | −3=9 −2=15 −1=39 0=78 +1=41 +2=21 **+3=1** | none |

Every rung is reachable. **`POS +3` fired once in 204** — `POS` is the
weakest axis and is documented as secondary. `POS 0` occupies 78/204
because most blocks finish within a few percent of the session open, which
is expected for a 30-minute window.

`DIR 0` is **not** a catch-all bucket: it is the modal grade in only 2/12
blocks, and occurs 39/204 = 19.1% against 14.3% under uniformity.

### Points per grade

`DIR` is relative, so "high" is a different number of points per block. The
baseline report §2b prints every band in points. Summary:

| block | med \|net\| | `±3` high means |
|---|---:|---|
| 09:00 | 32.0 | >48.0 pt |
| 12:00 | 18.2 | >27.4 pt |
| 11:00 | 12.8 | >19.1 pt |

A "high" at 11:00 is 19pt; at 09:00 it is 48pt. Same grade, 2.5× the points.

---

## Transitions

| category | meaning |
|---|---|
| `REVERSAL` | sign flipped — direction turned around |
| `DIE` | signed → 0, the move expired |
| `BUILD` | 0 → signed, direction appeared |
| `UNCHANGED` | same signed score, magnitude held |
| `DECEL` | same sign, smaller magnitude — slowing |
| `ACCEL` | same sign, bigger magnitude — strengthening |

**Two probe bugs were fixed to make these honest.** Equal scores must read
`UNCHANGED` (`+3 → +3` is not `ACCEL`); a sign flip must read `REVERSAL`
(`−1 → +2` is not `DECEL`). Both first versions were confidently wrong in
the direction that would have inflated a signal. `transition()` now has a
`return` on every path and a test pinning totality.

---

## Calibration

Every session is scored with medians from **the other 16 sessions only**.
Not just the focus day — every day. A day that contributes to its own ruler
measures itself with a ruler it helped draw.

**17 valid sessions · 16 ruler-days each · 3 skipped.**

The skipped days (2026-07-31, 2026-08-05, 2026-08-11) are **overnight
rollover days** — 300 bars at 00:00–04:59, no intraday session. They are
**not missing data** and must never be reported as such.

---

## Results

### Continuation — still no edge

| | iteration 1 | iteration 2 |
|---|---|---|
| lag-1 same direction | 47.9% | **51.3%** (61/119) |
| null median | 49.2% | 48.4% |
| null p95 | 54.7% | 56.7% |

Better measurement, better nulls, **no tempo**. The null rotates each day's
grade sequence by a random non-zero offset, preserving within-day
autocorrelation and the day's overall direction while destroying
block-to-block alignment. The bar is 50%, not 0%.

### No block has a directional character

Every `DIR` mean sits near zero (−0.765…+0.765) and positive/negative
splits hover around half. At n=17 that is noise wearing a costume. Nothing
justifies treating any 30-min block as reliably directional.

### The strongest regularity is internal, not directional

| block | internal sign flip |
|---|---:|
| **08:00** | **13/17 (76%)** |
| 11:00 | 12/17 (71%) |
| 09:00 | 6/17 (35%) |

08:00 starts and ends its 10-min sub-scores pointing **opposite ways in 76%
of sessions** — something a single 30-min net cannot express at all.

**This is descriptive only.** Adjacent sub-scores inside one block are not
independent samples. It needs a rotate-by-day null before anyone calls it
real. That test has not been run.

---

## How a section will import this

This is the part to read before touching an isolated section area.

### What a section may take

| need | take | from |
|---|---|---|
| "is today ordinary for this clock block?" | `net_ratio`, `range_ratio` vs that block's own median | `findings/grade_scale.json` → `sessions[day]["blocks"][block]` |
| direction + strength | `dir`, `act`, `pos` | same |
| raw numbers | `net`, `range`, `path`, `close`, `efficiency`, `path_efficiency` | same |
| internal shape | `sub_scores[block]` (10-min, 3 per block) | same |
| population reference | medians, distributions, outliers, shape counts | `findings/section_baseline.json` → `blocks[block]` |
| what "high" means in points | the §2b band tables | `reports/section_baseline.md` |

### What a section must NOT do

1. **Do not rescan the bars.** The JSON already holds every block-day. A
   section filter is a re-slice, not a rescan.
2. **Do not grade against a cross-block average.** Use the block's own
   median, always. That is the entire reason this tool exists.
3. **Do not re-use the cross-day absolute `med_close`.** It saturated `POS`
   on the first day it was tried. Session-relative only.
4. **Do not claim the grades are directional or predictive.** They are a
   ruler. `DIR 0` does not mean "flat market", and the continuation
   question is answered *no*.
5. **Do not cite the baseline as an edge** until a claim built on it beats a
   null model.
6. **Do not extend the grid past 13:30** without checking whether that
   rebuilds a closed section's verified artifact.

### Copying data into an isolated section

Sections that want a frozen copy should take a **slice of the JSON**, not
the rungs. Example for a 07:00–09:00 section:

```python
import json
G = json.loads(open("findings/grade_scale.json", encoding="utf-8").read())
day = "2026-09-15"
mine = {
    b: G["sessions"][day]["blocks"][b]
    for b in ("07:00", "07:30", "08:00", "08:30")
}
print(mine["08:00"]["dir"], mine["08:00"]["act"], mine["08:00"]["path"])
# 0 1 434.75  (verified 2026-09-15)
```

**The grid is 07:00–13:00 and fully covers 07:00–09:00.** All four blocks
(07:00, 07:30, 08:00, 08:30) are present — verified. A 07-09am section
can read this JSON directly with no rescan.

**But two things are still the section's job, not the grader's:**

1. **Event-level filtering.** The grader grades 30-min blocks; 07:02–07:05
   and 08:00 volume artifacts live inside a block. The grader cannot see
   them and must not pretend to.
2. **Its own null model.** The 08:00 round-hour volume artifact is a known
   data quirk in that section. Grading 08:00 as `DIR 0 / ACT 1` is correct
   and says nothing about that artifact either way.

**If a section narrows the grid** (e.g. `START_MIN`/`END_MIN` to 07:00–09:00),
it must re-run: medians are computed per grid, so grades from a
07:00–13:00 run are **not** numerically valid for a 07:00–09:00 run even
though the block labels overlap.

---

## Editing rules

1. **Edit the scanner or renderer, never the generated `.md`.** Hand edits
   are wiped by the next render.
2. **Run `pytest tests/` after any change to grading logic.** 29 tests pin
   the edges that only reading the render caught.
3. **Re-render AND read the report.** Exit code 0 proves nothing — the POS
   saturation survived a clean exit.
4. **Publish rungs as a ladder, never a chosen value.**
5. **Every rate carries numerator and denominator.**
6. **Every zero denominator is a blank, not a zero.**
7. **Never state a p-value for the transition table.** Adjacent blocks
   share a day; the pairs are not independent.

### Scratch files — read-only history

`_calib_probe.py`, `_calib_probe2.py`, `_sep15_walk.py` are exploration
history and **contain tests that were invalid by construction**
(`_calib_probe.py` asked whether a block could clear its own median on 14/17
days — impossible). They are kept so the reasoning is auditable. **Do not
cite them and do not re-run them as evidence.**

---

## Limits

- **n=17 sessions.** Every cell rests on 17 observations; each block's
  median rests on 16.
- **Rungs are chosen, not derived.** `DIR`'s top rung is 1.5× because 2.0×
  was measured *unreachable* — 0/15 blocks ever hit it.
- **`ACT` uses high-low range**, which ignores where inside the range price
  travelled. `path` is published beside it for that reason.
- **`POS` mixes trend with displacement** on a strongly trending day.
- **Blocks are half-open on :00/:30.** An event straddling a boundary is
  invisible.
- **Sub-scores are 10-minute buckets**, not continuous.
- **Transitions are descriptive counts**, not independent observations.
- **Nothing here is predictive.**