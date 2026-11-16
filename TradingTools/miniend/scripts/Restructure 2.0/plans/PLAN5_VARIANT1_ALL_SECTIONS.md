# PLAN 5 — Variant 1: all sections in ONE window

**Status: PLAN ONLY. Nothing built.**

**Goal (user's words):** *one window with all the sections in it, so I don't have 5 tabs open.*

**Variant 2** (one section × many days, vertical lines, templates) is planned separately. **This
document is Variant 1 only.**

---

## 1. Why this is the easy one — measured

| check | result |
|---|---|
| do the 6 windows abut with no gap? | **07:00 → 14:30, gapless, 450 min** |
| same clock axis? | **yes** — one x axis, zero conversion |
| same date set? | **yes** — all six use the same 17 usable dates |
| complete bars per section | **120 / 60 / 60 / 60 / 60 / 90 — every date, no gaps** |
| total data | **450 bars × 17 dates = 7,650 bars** |

| section | window | bars/date |
|---|---|---|
| 07-09am | 07:00–09:00 | 120 |
| 09-10am | 09:00–10:00 | 60 |
| 10-11am | 10:00–11:00 | 60 |
| 11-12am | 11:00–12:00 | 60 |
| 12-1pm | 12:00–13:00 | 60 |
| 1-230pm | 13:00–14:30 | 90 |

**So "one window instead of five tabs" is one payload, one x axis, N panes. No new data model.**

---

## 2. The design decision — stacked panes, one continuous chart, or both?

| | **A · stacked panes, shared x** | **B · one continuous chart** |
|---|---|---|
| y scale | each section its own | one scale across 7.5 h |
| 07-09am (97 pt range) vs 13:00–14:30 (141 pt) | each readable | afternoon dwarfs the morning |
| section identity | visually obvious | needs boundary markers |
| matches Variant 2 | ✅ **same component** | ❌ second component |

**Adopt A.** One renderer, two groupings: Variant 2 stacks N *days*, Variant 1 stacks 6 *sections*.
Building B means a second chart type to maintain, and one shared y scale makes the quiet morning look
dead — a chart lying about volatility.

**Open during build:** exact pane heights (equal vs proportional to window length), and whether
section boundaries get a labelled divider.

---

## 3. The payload — the one real constraint

```
450 bars × 17 dates × ~60 B  =   448 KB   → OVER the 250 KB budget
with full order flow (25 cols) = 1,076 KB → far over
```

**So all-sections-in-one-window cannot be a single full-fidelity payload.** Options, decided during
build:

| option | size | cost |
|---|---|---|
| **paginate per section** (lazy-load each pane) | ~90 KB | a little JS |
| trim columns (OHLCV + delta only) | still ~448 KB | loses CVD/imbalance |
| raise the budget to 600 KB | fits | contradicts the rule that killed the 4.9 MB blob |

**Lean: paginate per section.** Panes are independent — pane 3 doesn't need pane 1's data to draw.

**Rule that does not bend:** the emitter **asserts** the budget. It does not warn.

---

## 4. Build steps

| # | step | gate |
|---|---|---|
| 1 | `chart/payload.py` — per-section slices, versioned schema, budget assert | each section slice < 250 KB; total asserted |
| 2 | `chart/shell.py` — view registry, `--sections`, `--date` | renders one section, no console errors over `file://` |
| 3 | `views/all_sections.py` — 6 panes, shared x, independent y | 6 panes; one x domain 07:00–14:30 |
| 4 | section boundary markers + labels | boundaries at 09:00 / 10:00 / 11:00 / 12:00 / 13:00 |
| 5 | lazy per-pane load | initial payload under budget; each pane fills on demand |
| 6 | spike overlay (optional) | markers carry `baseline`; round-hour artifacts render differently |

---

## 5. What this view must NOT do

| trap | why |
|---|---|
| inline every bar of every section at full fidelity | that is exactly the 4.9 MB `section_overlay` failure |
| use one shared y scale | makes the morning look flat; lies about volatility |
| hardcode the section list | a 7th section must appear with **no code change** |
| re-derive section numbers | the section reports own their numbers; this view only *displays* |
| invent a new report | Variant 1 is a navigation surface, not a report |

---

## 6. What is deliberately left to the build phase

Exact pane heights · boundary label styling · column set per pane · whether spikes are on by
default · lazy-load strategy (per pane vs per section on scroll) · colour choices · whether the
section list is a dropdown or a fixed column.

**None of these change the design. All are one-file decisions.**

---

## 7. Acceptance

```
python chart/shell.py all_sections --date 2026-09-15
# exit 0 · 6 panes · shared x 07:00-14:30 · no console errors over strict file://
# initial payload < 250 KB · every section's bars present (120/60/60/60/60/90)
```

**Plus the payload gate:** `payload.json` diff is the test — the canvas has no assertions, so the
payload is the testable artifact.