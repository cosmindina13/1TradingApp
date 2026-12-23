# TOOLING.md — the matrices, and how to add tool #2

Two matrices, two different jobs:

1. **Tool × state-key matrix** — can two tools be on screen at once? (a *load-time*
   collision check, not documentation)
2. **Section × capability matrix** — which windows are wired, and what each needs

---

## 1. Tool × state-key matrix

Every tool declares what it adds to `miniend.state/1`. Two tools that write the same
key collide, and the collision must be a **load-time error**, not a mystery.

| tool | `state_keys` | `owns` | `requires` (payload keys) | `measure` | status |
|---|---|---|---|---|---|
| `lines` | `lines`, `measure` | `x_cursor` | `minutes`, `series[].close`, `series[].volume` | `measure_interval` | ✅ shipped |
| `save` | — | — | `state` | — | ✅ shipped (helper, not a tool) |
| `templates` | — | — | `lines` | — | ✅ shipped (helper, not a tool) |
| *e.g. `shade_regime`* | `shading` | — | `series[].close` | *TBD* | not built |
| *e.g. `compare_days`* | `comparison` | `y_scale` | `series[]` | *TBD* | not built |

### Declaration shape (proposed — not yet implemented)

```python
TOOL = {
    "id": "lines",
    "version": 1,
    "model_schema": "miniend.state/1",
    "requires": ["bars", "baselines"],   # payload keys it needs
    "produces": ["lines", "measure"],    # state keys it adds
    "owns": ["x_cursor"],                # exclusive resources
    "measure": measure_lines,            # python, authoritative
}
```

**The `owns` field is the one that matters.** Two tools that both want to own "the x
cursor" must agree on one owner. Declaring it makes the conflict a load-time error
instead of two handlers fighting over the same drag.

**What this buys:** adding a tool is one file + one registry line; no existing tool
changes. The agent reads **one** `state.json` with every active tool's state — no
per-tool protocol.

**What it does not buy:** honesty about scope. Two tools that both want the x cursor
still need a decision; the matrix only forces it to be explicit.

---

## 2. Section × capability matrix

| section | window (UTC) | bars/day | dates | payload | emitter | in chart | notes |
|---|---|---|---|---|---|---|---|
| `1-230pm_open` | 13:00–14:30 | 90 | 17 | ✅ 28,327 B | ✅ `1-230pm_open/chart/build_1230_payload.py` (legacy `build_1230_chart.py` also exists) | ✅ | spike-rich; trailing 1.3× in the *old* plotly chart, `hour_slot` in the new one |
| `12-1pm_open` | 12:00–13:00 | 60 | 17 | ✅ 21,636 B | ✅ `12-1pm_open/chart/build_1200_payload.py` | ✅ | proves the DB read path; `hour_slot` |
| `07-09am_open` | 06:45–09:15 (chart window; section 07:00–09:00) | 150 | 17 | ✅ 79,139 B | ✅ `07-09am_open/chart/build_0700_payload.py` | ✅ | carries `band_grid`, `band_lookup`, `bands` (with `width`), `events`, `ratio` |
| `09-10am_open` | 08:45–10:15 (chart window; section 09:00–10:00) | 90 | 17 | ✅ 47,549 B | ✅ `charttools/sections/09-10am_open/build_0910_payload.py` | ✅ | emitter and payload both live under `charttools/sections/09-10am_open/` |
| `10-11am_open` | 10:00–11:00 | 60 | 17 | ✅ 21,228 B | ✅ `charttools/sections/10-11am_open/build_1010_payload.py` | ✅ | emitter under `charttools/sections/`; payload served from `sections/10-11am_open/chart/` |
| `11-12am_open` | 11:00–12:00 | 60 | 17 | ✅ 125,433 B | ✅ `11-12am_open/chart/build_1110_payload.py` | ✅ | five detector families; largest payload (16 top-level keys) |

All six sections have `chart.status = "payload_emitter"` in `charttools/sections/registry.json`
and are wired into the one page via `SECTION_PAYLOADS` (`spike_chart.html:320-327`). Paths are
relative to `scripts/`; sizes measured from disk 2026-12-23. (07-09am and 09-10am payloads carry
17 sessions plus an `AVG` series entry.)

**What a new section needs:** an emitter producing the 10-key payload (see
`EDITING.md` §4). Roughly 250 lines, mostly the `load_bars` query plus the spike mask.
No page changes.

**What it does NOT need:** a new chart page, a new contract, a new server, a new test
file (the shared `test_payload_contract.py` already gates any payload that passes the
same shape).

### Variant 1 (all 6 windows, one window) — the real constraint

The 6 windows abut **gaplessly 07:00→14:30** on the same clock, same 17 dates,
complete bars. Stacked panes with shared x — **not** one continuous chart, which would
flatten the morning.

The blocker is size: **450 × 17 ≈ 448 KB > the 250 KB budget.** So the emitter must
**paginate per section** from day one. Widening the file is not an option; narrowing
the window is. (Today all six windows are served as separate per-section payloads via
`?section=` — see §3.)

---

## 3. Capability × status matrix

| capability | status | where |
|---|---|---|
| N stacked panes, shared x | ✅ | `pages/spike_chart.html` |
| independent y per pane | ✅ | same |
| draggable v-line, synced across panes | ✅ | same |
| line roles (delimiter/marker/reference) | ✅ | same + `CONTRACT.md` §2 |
| 1-minute snap | ✅ | `minuteOf()` clamps to the axis |
| resolved `bar` per line (D16) | ✅ | `stateObject()` |
| no snap-to-extremum (D18) | ✅ | marker snaps to minute like any line |
| save via POST | ✅ | `save()` |
| save via Blob download | ✅ | `save()` fallback |
| template load (replace, not merge) | ✅ | `loadLines()` |
| template save | ✅ | `saveTemplate()` |
| Python measurement | ✅ | `contract/measure.py` |
| payload validation | ✅ | `contract/payload_contract.py` |
| live in-page measurement | ❌ | deliberate: Python is authoritative (D7) |
| reverse channel (agent → page) | ❌ | designed, not built (`commands/*.json`) |
| undo | ❌ | "reload template" is the undo |
| schema `/2` migration | ❌ | no `/1` file in the wild yet |
| all 6 windows in the one page | ✅ | wired via `SECTION_PAYLOADS` (`spike_chart.html:320-327`), one window at a time by `?section=` |
| Variant 1 (6 windows, one combined payload) | ❌ | not built — the six windows load as per-section payloads by `?section=`, no combined file |

---

## 4. The design rule these matrices encode

> **A tool is a plugin over three primitives: model, render, measure.**

Anything that fits that shape is a new file, not a new architecture. Anything that
does not fit is a signal the shape is wrong — and that is worth knowing before adding
the tool, not after.

The corresponding data rule:

> **Store per `(tool, session_date, config_hash)`.** Two windows running the same tool
> with different thresholds get different rows, so the difference is *visible* instead
> of silently merged.

---

## 5. Adding tool #2 — checklist

1. Name the question it answers, and the fields it needs from the payload
2. Declare its `state_keys` and `owns` — check them against §1's matrix for collisions
3. Write `contract/<tool>.py` with a pure `measure_*` function
4. Write `tests/test_<tool>.py` **first** — encode the definitions as tests
5. Add the render step to the page (or a new page in `pages/`)
6. Add its state keys to `stateObject()`
7. Extend `window.__chartState()` so the gate can read it
8. Verify in a **visible** window, `raf > 0`

Do **not** add a new server, a new contract file per tool, or a new page per section.

## The leg-event layer (added 2026-11-26)

A **population** layer, not a per-day one. `tools/build_leg_events.py` finds the
6-minute bins where a named SMC structure started in **>= 75%** of usable sessions
(13 bins for 07-09am) and writes `state/leg_events.json`.

It is drawn **only on the AVG pane** — a population claim does not belong on 17
individual days. Each line carries:

| field | meaning |
|---|---|
| `label` | highest shape clearing 50% of sessions, else `ANY` |
| `colour` | price-size tier by rank (small/medium/large thirds) |
| `avg_len_min` / `max_len_min` | the hover box's solid fill and dotted frame |

Hovering a line draws a full-height band on the chart at 65% opacity.

**Do not** re-add per-day leg lines: they read as per-day facts and lie.

`window.__leg` is a debug handle (`charts`, `events`, `at(minute)`, `moves`).
