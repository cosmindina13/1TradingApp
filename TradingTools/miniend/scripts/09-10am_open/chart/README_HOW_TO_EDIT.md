# chart/ — how to edit the 09-10am open chart

- **`build_section_chart.py` is pure.** `build(df, focus, spike_x=1.3) -> (focus, fig, checks)`.
  No file IO, no DB, no writes. Pass it bars; it returns a plotly figure. Unit-testable.
- **`build_0910_chart.py` is the ONLY writer.** It copies `reports/09-10am.html` to
  `chart/_prev/09-10am.html` before every overwrite, loads bars, and writes a
  self-contained HTML (`include_plotlyjs=True`). Never write the report from anywhere else.
- **`report_parser.py` is the only reader of the report.** Window shading and spike labels
  come from it, so the chart cannot drift from `reports/09-10am.html`'s numbers.
- Three panels, x axis = minute-of-day, display window `495..615` (08:15-10:15 UTC):
  1. price (1-min close) + spike markers labelled with the owning parsed window;
  2. volume bars + `spike_x` × trailing-30-min mean;
  3. recurrence — how many of the 17 canonical sessions spike at each minute, with the
     9 parsed windows as shaded bands (clamped to the display window).
- Editing style: dark theme constants live in `build_section_chart.build`; x ticks are
  `HH:MM` via `tickvals`/`ticktext`. Change the window by editing `X0_MIN`/`X1_MIN`.
- Detector side: `shared.spike_recurrence.SpikeConfig(30, spike_x, 10, 3)` over full-day
  bars; `shared.population.usable_sessions` supplies the canonical dates.

**Do NOT register this in run_section.py — 07-09am does not register its equivalent chart, and registering it would make --check freshness-check an artifact 07-09am does not check.**
