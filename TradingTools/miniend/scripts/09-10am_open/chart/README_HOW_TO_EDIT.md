# chart/ — how to edit the 09-10am open chart

- **`build_section_chart.py` is pure.** `build(df, focus, spike_x=1.3) -> (focus, fig, checks)`.
  No file IO, no DB, no writes. Pass it bars; it returns a plotly figure. Unit-testable.
- **`build_0910_chart.py` is the ONLY writer of the chart.** It copies
  `reports/09-10am_chart.html` to `chart/_prev/09-10am_chart.html` before every overwrite,
  loads bars, and writes a self-contained `reports/09-10am_chart.html`
  (`include_plotlyjs=True`). It no longer writes the entry page.
- **`render_report_html.py` is the ENTRY-page renderer.** Registered in `run_section.py` as
  `RENDERERS["report_html"]` (last), it reads `reports/09-10am.md`
  and writes `reports/09-10am.html`. Formatting only.
- **`report_parser.py` is the only parser of `reports/09-10am.md`.** Spike markers and their
  labels come from it, so the chart cannot drift from the report's numbers. The recurring-
  window TABLE was retired (2026-11-07), so the parser now yields 0 rows and the page says so
  instead of reporting a vacuous match — do not re-add parsed window shading.
- Three panels, x axis = minute-of-day, display window `495..615` (08:15-10:15 UTC):
  1. price (1-min close) + spike markers labelled with the owning parsed window;
  2. volume bars + `spike_x` × trailing-30-min mean;
  3. recurrence — how many of the 17 canonical sessions spike at each minute, computed
     live from the bars. No shaded bands: their source table no longer exists.
- Editing style: dark theme constants live in `build_section_chart.build`; x ticks are
  `HH:MM` via `tickvals`/`ticktext`. Change the window by editing `X0_MIN`/`X1_MIN`.
- Detector side: `shared.spike_recurrence.SpikeConfig(30, spike_x, 10, 3)` over full-day
  bars; `shared.population.usable_sessions` supplies the canonical dates.
