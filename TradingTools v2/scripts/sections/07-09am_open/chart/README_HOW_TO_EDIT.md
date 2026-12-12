# 07-09am section overlay chart — how to edit it

**Read this before touching any chart script here.** The `.html` files in `../reports/` are **generated artifacts**. Never edit one by hand: the next run
overwrites it and the edit vanishes silently.

---

## 1. Which scripts generate these charts

**Two scripts, chained.** There is no single generator.

```
pipelines/scan_07_09am.py   (measurement — writes findings/07-09am_scan.json)
        ↓  findings JSON is the source of truth
render_parts/report_parts_main/* + renderers/render_report.py   (writes reports/07-09am_spike_measurements.md)
        ↓  the .md section 1 table is the published result
─────────────────────────────────────────────────────────────
build_section_chart.py     ← the base FIGURE builder (writes nothing)
report_parser.py     ← section-1 .md parser (imported by both)
        ↓
build_section1_marks.py    ← wraps build_section_chart and modifies its output
        ↓
../reports/section_overlay_*.html
```

### The chain in detail

| Script | Role | Writes |
|---|---|---|
| `scan_07_09am.py` | measures spikes/breaks/consumption | `findings/07-09am_scan.json` |
| `render_report.py` + `report_parts_main/` | renders the published report | `reports/07-09am_spike_measurements.md` |
| `build_section_chart.py` | **the base figure — ONE session. Pure: returns `(focus, fig)`, writes no file.** Price, volume, ratio, recurrence and the spike markers all come from `--date`. | `chart/section_overlay_<date>.html` |
| `report_parser.py` | **parser only** — `parse_section1()` reads section 1 of the `.md` into dicts. No plotting, no `main()`. | (only imported) |
| `build_section1_marks.py` | **wrapper** — builds the base figure then replaces panels, then swaps **panels 2 and 3 only** for cross-session aggregates. Price/markers/recurrence stay single-session. | `chart/section_overlay_2026-09-15_avgvol.html` |

### What is single-session and what is cross-session

This is the part that gets misread, so it is stated explicitly:

| Panel | `_avgvol` (the wrapper) | `_original` (the base) |
|---|---|---|
| price line | **one session** | one session |
| red spike markers | **one session** | one session |
| recurrence | **one session** | one session |
| volume | **mean over all 17 sessions** | one session |
| spike ratio | **max / median / min over all 17** | one session |

So the two scripts are **not** "single day vs all sessions". The wrapper is one
chart whose price panels are one session and whose volume/ratio panels are the
whole population.

`build_section1_marks.py` imports the other two:

```python
import build_section_chart as B
from report_parser import parse_section1
```

---

## 2. How to run them

Always use the project venv. Bare `python` fails on `duckdb`/`numpy`.

```bash
cd "E:/1TradingApp/TradingTools/miniend/scripts/07-09am_open/chart"
E:/1TradingApp/.venv/Scripts/python.exe build_section1_marks.py
```

**One command only.** `build_section_chart.py` has no CLI and is not run on its
own — it is a library the wrapper imports. It used to write a superseded
single-session `.html` as a side effect; that is gone, so the base artifact can
no longer reappear beside the finished chart.

---

## 3. THE EDITING RULES — read these before any change

### Rule 1 — never edit the `.html`

They are 4.7 MB self-contained files (Plotly JS is inlined). Any hand edit is
destroyed on the next run. Change the script, re-run, and open the result.

### Rule 2 — there is exactly ONE chart

The base chart is a build step, not a deliverable. Only
`section_overlay_<date>_avgvol.html` is written, by `build_section1_marks.py`.
The superseded single-session `section_overlay_<date>.html` was removed
2026-10-10. If one reappears, something is writing it again — check whether
`build()` grew a `write_html()`.

### Rule 3 — one authoritative data source per field

The spike hover box is built from **one** customdata row:

```
0 spike clock (UTC)   1 range       2 n/days     3 up-first
4 consumed            5 H/P/F       6 give-back  7 lag
```

All eight come from `07-09am_spike_measurements.md` section 1.

**Do not append a second column set.** An earlier version appended section-1
fields on top of `build_section_chart`'s own 8 columns and the template then
mixed indexes across both — a clock time appeared where a grade belonged
(`H/P/F: 08:12`). Rebuild the row instead.

### Rule 4 — a mean cannot represent a rare event

Spikes are rare by definition, so neither the mean nor the median of the
per-session ratio can ever show one. Measured at 08:47:

```
per-session ratios: 0.08 0.17 0.39 ... 1.87 7.04
mean of those                    = 1.11      ← useless
loudest session                  = 7.04      ← the real spike
```

Panel 3 therefore plots **max / median / min** across sessions, never an
average. Volume is the opposite case: volume is additive, so the mean bar is
meaningful and `mean volume` is correct there.

### Rule 5 — verify the RENDER, not the JSON

Exit code 0 and a well-formed Plotly payload prove nothing about what is drawn.
Several revisions passed every JSON check while the rendered chart was broken
(a secondary axis had collapsed the panel heights and hidden the price line).

**Always screenshot before reporting a change as working:**

```bash
"C:/Program Files/Google/Chrome/Application/chrome.exe" \
  --headless=new --disable-gpu --hide-scrollbars \
  --window-size=1600,1400 --virtual-time-budget=10000 \
  --screenshot="C:/Users/cosmin/AppData/Local/Temp/check.png" \
  "file:///E:/1TradingApp/TradingTools/miniend/scripts/07-09am_open/reports/section_overlay_2026-09-15_avgvol.html"
```

Then look at the PNG.

### Rule 6 — mutate the figure, don't rebuild it

`build_section1_marks.py` does **not** draw its own subplot grid. It captures
the figure `build_section_chart.build()` already made, by temporarily wrapping
`make_subplots`:

```python
B.make_subplots = spy          # capture
try:
    focus_used, _ = B.build(df, focus, spike_x)
finally:
    B.make_subplots = real     # always restore
```

This is what keeps the price panel, the panel heights, the window bands and the
tick labels identical to the original. Building a fresh grid by hand is how the
layout broke.

---

## 4. What each script may and may not touch

`build_section1_marks.py` is currently allowed to change **only**:

| Allowed | Where |
|---|---|
| remove the session's own `volume` trace | `fig.data` filter |
| add the cross-session mean volume bars | panel 2 |
| add the max/median/min ratio range | panel 3 |
| rebuild the SPIKE `customdata` + hover | panel 1 hover only |
| replace the x tick labels (drop the `<n>spk` suffix) | all rows |
| replace the title | layout only |

**Do not add:** a secondary/overlay y-axis, new `vrect` bands, new marker
traces, or edits to `layout.shapes`. All four were tried and broke the layout.

---

## 5. History — read, do not restore

Three earlier approaches were tried and removed:

| Removed | Why |
|---|---|
| `cross_day_panel()` — median across sessions | a mean cannot represent a rare spike (Rule 4) |
| `md_clusters()` | superseded; section 1 lives in the report, parsed by `report_parser.py` |
| the standalone base-chart CLI and its `section_overlay_<date>.html` output | superseded by the wrapper; `build()` is pure |
| the chart half of `build_report_visual.py` | reduced to the parser alone and renamed to `report_parser.py` |

`report_parser.py` is **parser only** now — `parse_section1()`, no plotting and
no `main()`. Do not add a `main()` that writes a second chart; there is one
artifact per session and it is produced by the two build scripts.

---

## 6. Known remaining issue

Panel 2 still carries the base chart's label
`VOLUME (bars) · dashed = spike threshold`, but the `_avgvol` wrapper replaces
those bars with the **cross-session mean**. Confirmed present in the rendered
HTML. Cosmetic only — it does not misstate a number. Fix it in
`build_section_chart.py:277` if you want it gone.

---

## 7. Files in this folder

Scripts only. The **generated `.html` lives in `../reports/`**:

| File | What it is |
|---|---|
| `build_section1_marks.py` | **the only entry point** — builds and writes the chart |
| `build_section_chart.py` | library: the base figure for one session. No CLI, writes nothing |
| `report_parser.py` | library: parses section 1 of the published report |

Generated artifacts (never hand-edit):

| Artifact | What it is |
|---|---|
| `../reports/section_overlay_2026-09-15_avgvol.html` | **the only chart** |

Anything named `section_overlay_median.html`,
`section_overlay_<date>_section1_marks.html` or a bare
`section_overlay_<date>.html` was superseded — if one reappears it
was regenerated by mistake.

---

## 8. Folder layout

Since 2026-10-10 the generated charts sit with the rest of the trading-ready
output in `reports/`, and `chart/` holds **only the scripts**. The scripts reach
their inputs and their output with `Path(__file__).parent.parent`.

```
07-09am_open/
├── chart/     <- 1 entry point + 2 libraries + this README
├── reports/   <- published .md + section_overlay_*.html
└── findings/  <- 07-09am_scan.json (measurements)
```

---

## 9. Data source of truth

Numbers come from `reports/07-09am_spike_measurements.md` section 1, rendered
from `findings/07-09am_scan.json`. If a published number looks wrong, fix it in
the scan/render chain, **not** in the chart scripts — the chart only draws what
the report publishes. `n/days` keeps the report's own denominator (17).
