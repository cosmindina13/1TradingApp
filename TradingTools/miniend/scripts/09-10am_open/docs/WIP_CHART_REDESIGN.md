# WIP — 09-10am chart redesign (resume here)

## Status
**In progress.** Charts are being redesigned into a **uniform design across sections**, so the chart is intentionally NOT built yet. Only the HTML/tables side of `reports/09-10am.html` is being stabilized first.

## What stays (do not touch)
- `build_section_chart.py` is pure: `build(df, focus, spike_x=1.3) -> (focus, fig, checks)`. No IO/DB/writes.
- `report_parser.py` is the only parser of `reports/09-10am.md`. Recurring-window TABLE was retired (2026-11-07) → parser yields 0 rows; do NOT re-add parsed window shading.
- Three panels, x axis = minute-of-day, display window `495..615` (08:15–10:15 UTC): price + spike markers; volume bars + spike_x × trailing-30-min mean; recurrence live from bars.

## Proposed changes (not yet implemented)
1. **Move chart above the tables** in `render_report_html.py::build_page()` — currently body order is `[md tables, Chart heading, chart-wrap, toolbar]`; swap to `[Chart heading, chart-wrap, md tables, toolbar]`.
2. **Dark-grey table background** to match the chart wrap (`#08090a` / a `--table-bg` CSS var) so table and chart sections look uniform.
3. **Split chart into its own file** — `09-10am.html` keeps tables/info; chart fragment loads from a standalone file (`reports/09-10am_chart.html` already exists) via `<iframe>`/`<object>` instead of the inline 4.9 MB Plotly blob, so both can be viewed in parallel.
4. **Hover info box** — copy information density from `section_overlay_2026-09-15_avgvol.html` (red-dot hover content), NOT the design (user disliked it).
5. **Recurrence band on top of the main axes** — `build_section_chart.py` already returns the recurring-window band; position it over the main graph rather than below tables.
6. **WIP banner** on the entry page: "Chart section under redesign — uniform cross-section design coming. Tables and data below are current."

## Where the code lives
- Entry page renderer: `chart/render_report_html.py` (`build_page`, `CSS`, `BANNER`, `TOOLBAR`, `JS`)
- Chart builder: `chart/build_section_chart.py` + `chart/build_0910_chart.py` (writes `reports/09-10am_chart.html`)
- Main report (source of tables): `reports/09-10am.md` ← rendered from `render_parts/report_parts_v2/c1..c11.py`
- Section runner: `run_section.py` → `python run_section.py` (EXIT 0) + `pytest tests/` (64 tests) = sign-off bar

## Sign-off
`python run_section.py` must print `[check] OK` / EXIT 0, and `pytest` must be green, before this WIP is closed.
