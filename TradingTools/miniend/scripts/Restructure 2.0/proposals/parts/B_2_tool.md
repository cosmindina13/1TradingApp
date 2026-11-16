## 3. Analysis tool technology + architecture

**Stack (decision, not a debate):** Python 3 stdlib + DuckDB (`replaydata.duckdb`) for all compute;
static HTML + vanilla JS + SVG (D3 v7 for scales/axes only) for the front end; JSON files as the only
data contract between the two. No web server, no Node, no React/build chain, no Plotly/bokeh —
everything must open over `file://` because that is how the user consumes output today.
Justification: (1) the only consumer is one user on one machine, so client-side interactivity
(line dragging, interval selection) beats server-side rendering and its latency; (2) Python already
owns the ETL path and DuckDB queries, and rewriting that in JS gains nothing; (3) static files are
agent-readable, which is a hard requirement (see (e)); (4) zero build steps means a tool never breaks
because a dependency drifted. All times UTC. All price deltas in **ticks**, never dollars.

**Target shape = the spec's Variant 2:** one section on screen, stacked per-day panes, navigation
panel to add/remove days, vertical lines crossing every pane, line templates saved/loaded from disk.
Variant 1 (all sections listed top-to-bottom) is the degenerate case of the same shell with
`visible_days` fixed to one day per section — build Variant 2 first, Variant 1 falls out.
On the Phase-1 "unify the JSON vs centralize in DuckDB" question: do not force one store. Keep
per-day JSON as the read path for the browser (it is already the working unit — 294 files, 9.6 MB,
182 in `09-10am_open`) and DuckDB as the write-side source of truth; Python regenerates the day
files from DuckDB, the browser never queries DuckDB. That gives the Phase-1 "add a day and it just
appears" property: add the day to DuckDB, rerun the per-day exporter, the manifest and charts
pick it up.

**Data layout the stack assumes (facts, already measured):** 294 JSON files under
`TradingTools/miniend/scripts` (9.6 MB, 182 inside `09-10am_open` alone), one per day per event:
`event_data/normalized/<event>/<YYYY-MM-DD>.json`. Per-day-per-event files are the unit of loading:
a chart pane loads exactly the files it needs, never a monolith. DuckDB
`market_features_30m` (255 rows, 17 dates) holds only the 30m features
(volume_total, net_points, range_points, path_points, efficiency) — no OHLC, no per-minute there;
per-minute comes from `bars_1min` NQ (19,161 rows, max bucket 2026-09-15 23:59) and the
13:00-14:30 UTC window is present on all 17 usable dates (90/90 bars each), so a 1-2:30pm section is
buildable now — no section exists for it yet (built sections: 07-09am, 09-10am, 10-11am, 11-12am,
12-1pm). `baselines` has 15 rows. The one anti-pattern already in the tree that this stack kills:
`07-09am_open/reports/section_overlay_2026-09-15_avgvol.html` is 4.9 MB of data baked into markup
(the blob the user rejected) while `07-09am_open/reports/07-09am.html` is 50 KB — data lives in
JSON, markup stays small.

**(a) Vertical lines shared across per-day stacked charts.** One line-set object, rendered once,
referenced by every pane. All panes share the identical time domain (UTC), so a single SVG overlay
positioned over the stacked-chart column can draw the lines once, on top, instead of duplicating a
line element per pane. Rule: a line is `{id, time_utc, label, color}` — never a pane-relative x
pixel. Panes stay in sync by construction; a dragged line updates one object and one SVG re-render.
No per-pane line lists, ever — that is how drift between "the same" line on two days starts.

**(b) Measuring an interval between lines.** An interval is `{name, t0_utc, t1_utc}` derived from
two lines (or free-drawn and then snapped to lines). On measurement the front end fetches the
already-loaded per-day JSON for each visible day, slices to `[t0, t1]`, and computes per-interval
stats per day: mean/peak of the chosen series, peak timestamp, and tick deltas —
e.g. interval `09:50→10:10`, avg tick spike with the peak marked at 10:00. The peak marker is drawn
at the peak's actual timestamp, not the interval midpoint. Units are ticks: normalize every price
difference by the instrument tick size (NQ = 2.0 points... i.e. 1 tick = 0.5 index points —
whatever the tick table says) **before** display; no dollar formatting anywhere in the tool layer.
Rule: measurement results are computed client-side from data the pane already has; if the needed
per-minute data is not in the day file, the tool requests a Python precompute — never fetches DuckDB
directly from the browser.

**(c) The front end knows which days are ACTUALLY on screen.** The day list is not inferred from
scroll position, canvas bounds, or "whatever loaded" — the shell holds one explicit
`visible_days: [YYYY-MM-DD, ...]` array, populated when the user picks days/section and updated on
every add/remove/scroll-in/scroll-out. That array is the single source of truth for:
which day files are loaded, which days any measurement aggregates over, and what gets written to
the state file in (e). Rule: every aggregation states its day list from `visible_days`, never from
"all files in the folder" — silent inclusion of off-screen days is the failure mode this prevents.

**(d) Persisting/reloading line templates from disk.** Line sets and intervals save to
`<section>/line_templates/<name>.json` next to the data (not localStorage — localStorage is
invisible to the agent and machine-bound). Template file = `{name, created_utc, lines[], intervals[]}`.
Load = pick template from a dropdown, shell applies it to all panes. Save = explicit write of the
current line set. Rule: chart state is a file or it does not exist; there is no in-browser-only
state worth keeping.

**(e) Front end -> file -> agent read-back, no screenshots.** The shell's Save/Export writes
`chart_state.json` (visible_days, active template, current lines/intervals, last measurement
results) beside the HTML. The agent reads that file — it has no screen and never takes screenshots;
the chart's user-visible state is fully encoded in the file. Python can then diff two state files,
re-aggregate over the recorded day list, or regenerate a report the state describes. Rule: if an
agent-facing fact is not in `chart_state.json`, the agent does not know it — so put every
agent-relevant fact in it (day list, intervals, tick-unit stats), and nothing that requires seeing
pixels.

**(f) Scaling to many future tools without one giant file.** One directory per tool, two shared
modules, hard line-count ceiling. Layout:

```
TradingTools/miniend/scripts/Restructure 2.0/tools/
  chart_core.js      # panes, shared line overlay (a), time scales — imported by all tools
  state_io.js        # chart_state.json read/write (e), template load/save (d)
  <tool_name>/       # e.g. open_interval_tool/: index.html + tool.js + tool.py
```

Rules: a tool ships `index.html` + `tool.js` + `tool.py` and imports the shared modules; a tool that
grows past ~400 lines of its own JS must split or shed features into a new tool; no cross-tool
copy-paste of the line overlay or state IO — those live only in the shared modules. The 294-file
JSON scatter and the 4.9 MB HTML blob are the two past failures this structure is sized against:
per-day JSON files scale horizontally, shared core keeps tool #10 as cheap as tool #2.
