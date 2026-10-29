# 30-minute grader — a CANDIDATE INPUT, not an adopted signal

**Status: AS-BUILT | as-of 2026-10-26** — documented, deliberately **NOT adopted**. Added 2026-09-15.

This section reads a new artifact from
`../30min_map_prototype/`. **Nothing here is used by any current scanner
or filter, and nothing here may be quoted as an edge.** This file exists so
that whoever writes the *next* filter knows the data exists, what it says,
and what it is forbidden to say.

---

## 1. The link rule — why this file is mostly "do not"

`../30min_map_prototype/` carries its own binding rule:

> No section may reference it until a claim built on it survives a null
> model.

That rule is **still in force.** This section has not satisfied it and does
not claim to have. So:

| permitted | **NOT permitted** |
|---|---|
| reading `net_ratio` to ask "was 08:00 ordinary today?" | calling 08:00's internal flip a "signal" |
| using `DIR`/`ACT` as a *condition* on a new filter | reporting a grade as a *prediction* |
| using the baseline as a reference table | using it as evidence the market does something |
| re-slice the JSON in a new experiment | cite any of it in a published verdict |

**If a future report cites these grades as a finding, that rule was broken.**

---

## 2. What arrived

Source: `../30min_map_prototype/findings/grade_scale.json` (per-session) and
`findings/section_baseline.json` (population).

Grid **07:00–13:00 UTC**, 30-min blocks. **This section's four blocks —
07:00, 07:30, 08:00, 08:30 — are all present and were verified against the
JSON.** No rescan is needed to read them.

Population: **17 sessions**, identical to this section's. Every session is
graded leave-one-day-out against the other 16, so a day never contributes to
its own ruler.

### Three axes, never fused

| axis | range | for this section it answers |
|---|---|---|
| `DIR` | −3…+3 | which way, vs that block's own median \|net\| |
| `ACT` | 0…3 | how much fight, vs that block's own median range |
| `POS` | −3…+3 | where it ended, vs the **session's own open** |
| `path` | raw | sum of per-bar (high − low) — this section's churn |

---

## 3. This section's baseline — the actual numbers

| block | med \|net\| | med range | med path | `DIR` mean | up | down | flat | `ACT` mean | internal flip |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 07:00 | 15.5 | 56.0 | 313.8 | +0.235 | 8/17 | 7/17 | 2/17 | 0.824 | 7/17 (41%) |
| 07:30 | 24.2 | 44.2 | 266.2 | +0.294 | 8/17 | 5/17 | 4/17 | 1.176 | 9/17 (53%) |
| 08:00 | 25.2 | 59.8 | 362.8 | +0.294 | 9/17 | 5/17 | 3/17 | 1.000 | **13/17 (76%)** |
| 08:30 | 21.0 | 48.2 | 312.8 | **−0.765** | 5/17 | **10/17** | 2/17 | 1.000 | 7/17 (41%) |

Denominator **17** on every cell.

### What this does and does not say about 07–09am

**Says nothing predictive.** The grader's own continuation test across all
12 blocks reads **51.3% (61/119)** against a null p95 of **56.7%** — inside
noise. Iteration 1 of the same question read 47.9%. Better measurement did
not produce an edge.

**`DIR` means are near zero and splits hover around half**, except 08:30 at
−0.765 (10 down / 5 up / 2 flat). At n=17 that is not established — it is
the shape to *test*, not to rely on.

**08:00's 76% internal sign-flip is the most interesting number here and
the least usable.** The first and last 10-minute sub-scores point opposite
ways in 13/17 sessions. A single 30-min net cannot express that. **But
adjacent sub-scores inside one block are not independent samples and no
null has been run.** It is a hypothesis.

**Churn is high everywhere.** `path` runs 266–363pt median against a
44–60pt range — roughly 5–7×. Almost nothing in this section is a clean
one-way move, which is consistent with this section's own finding that the
median significant leg gives back 100% of its range.

---

## 4. Worked example — 2026-09-15

| block | net | range | path | eff | `DIR` | `ACT` | `POS` | net ratio |
|---|---:|---:|---:|---:|:---:|:---:|:---:|---:|
| 07:00 | −5.75 | 30.00 | 315.00 | −0.19 | −1 | 0 | 0 | −0.33× |
| 07:30 | −18.25 | 36.25 | 272.25 | −0.50 | −1 | 1 | 0 | −0.72× |
| 08:00 | −0.75 | 59.75 | 434.75 | −0.01 | 0 | 1 | 0 | −0.03× |
| 08:30 | −37.50 | 66.75 | 372.25 | −0.56 | **−3** | 2 | −1 | −1.83× |

Note **08:00**: 434.75pt of path for a −0.75pt net, efficiency **−0.01**. A
net-only filter reads that as "nothing happened". It was the section's most
violent indecision. `path` is why the grader keeps it raw.

---

## 5. How to read it — the import recipe

```python
import json, pathlib

GRADER = pathlib.Path("E:/1TradingApp/TradingTools/miniend/scripts"
                      "/30min_map_prototype/findings")

G = json.loads((GRADER / "grade_scale.json").read_text(encoding="utf-8"))
B = json.loads((GRADER / "section_baseline.json").read_text(encoding="utf-8"))

day = "2026-09-15"
MINE = ("07:00", "07:30", "08:00", "08:30")

blocks = {b: G["sessions"][day]["blocks"][b] for b in MINE}
baseline = {b: B["blocks"][b] for b in MINE}

# "was 08:00 ordinary today?"
r = blocks["08:00"]
was_ordinary = abs(r["net_ratio"]) < 1.5

# "what does high mean HERE, in points?"
# DIR high = >1.5 x that block's own median |net|  -> >37.8pt at 08:00
```

### The four rules for anyone using this

1. **Compare to the block's own median.** Never to a cross-block average,
   never to another block's number. `08:00` "high" is >37.8pt; `07:30`
   "high" is >36.4pt; a global cut would misread both.
2. **Do not rescan.** The JSON already holds every block-day. A filter is a
   re-slice, not a rescan.
3. **Read `DIR` beside `ACT` and `path`.** `DIR 0` does not mean flat —
   it means net finished inside a third of that block's own typical move.
4. **Do not narrow the grid and reuse these numbers.** Medians are computed
   per grid, so a 07:00–09:00 re-run produces *different* grades even though
   the block labels overlap.

---

## 6. What is unfinished

- **No null behind the 08:00 flip.** Highest-value open question here.
- **No outcome test.** Nothing has asked what happens *after* a `DIR +3`
  block. That is the obvious next experiment, and it is the only thing that
  could ever justify linking this grader to the section.
- **`POS` is weak.** `+3` fired once in 204 block-days; `0` occupies 78/204.
  Read it as secondary.
- **Rungs are a ladder, not calibration** — chosen so the scale spreads,
  not fitted to an outcome.
- **Day-type variations not built** (quiet/active, trending/reversing).

---

## 7. Related to this section's own findings

| grader fact | this section's finding | relationship |
|---|---|---|
| churn 5–7× everywhere | median leg gives back **100%** of its range | **consistent** — both say movement does not persist |
| `DIR` near zero across blocks | direction off a break is **chance** (BULL 47.1%, BEAR inverted) | **consistent** — both deny a directional prior |
| 08:00 flips internally 76% | best *clock* minute is **chance** (P=0.977) | **consistent** — structure moves, timing does not |

Three independent lines pointing the same way is worth noting. **It is not
evidence for an edge** — it is evidence that the section is genuinely quiet
and directional-less, which is itself a useful thing to know before looking
for a setup here.

---

**Bottom line:** the grader is available as a **condition** for future
filters and a **reference table** for "was today ordinary". It is **not** a
signal, **not** a prediction, and **not yet linked** to this section.