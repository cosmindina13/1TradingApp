# chart/ — how to edit the 09-10am open chart

**This folder does not own a page.** The chart is the GLOBAL tool
(`../charttools/pages/spike_chart.html?section=09-10am_open`). A section contributes a
**payload** and a **layer list**, never HTML, plotly or a page.

| file | role |
|---|---|
| `build_0910_payload.py` | **the only emitter.** Reads `section_findings` from `global_processed.duckdb` and `bars_1min` from `replaydata.duckdb`, writes `0910_chart_payload.json`. `emit(cfg)` is the entry point. |
| `0910_chart_payload.json` | the emitted artifact the global page fetches. Regenerate with `python build_0910_payload.py`; never hand-edit. |

**Deleted 2026-11-27, do not recreate:** `render_report_html.py` (entry page),
`build_0910_chart.py` (chart writer), `build_section_chart.py` (figure builder),
`report_parser.py` (markdown parser) and `_prev/`. Their outputs
`reports/09-10am.html` and `reports/09-10am_chart.html` are gone too. The section
produces **zero html**.

## The payload contract

- Window `X0_MIN=525`, `X1_MIN=615` — 08:45–10:15 UTC, **90 bars** = the 09:00–10:00
  section window plus a 15-minute context buffer each side. `BUFFER_MIN=15`.
- `SECTION_ID = "09-10am_open"`, `PHASE_ANCHOR = "09:00"`.
- `layers: [bands, markers, legEvents, hover, recurrence]`.
- **Bands come from the DB, not from constants**: `DB_BAND_SPECS` names a tool, a pair of
  payload keys and a label, and the emitter reads the first session that yields a usable
  `(lo, hi)` pair. Nothing restates a window here; if a band is wrong, the stored payload
  is wrong, not the emitter.
- Bars are always 1-minute. The 15-second slice is a separate evidence stream
  (`normalized_15s`, nested inside the `london_open` payload) and is **not** drawn.

## Where the layers are actually rendered

`../charttools/pages/spike_chart.html` — one page, one payload fetch keyed by the
`SECTION_PAYLOADS` map. Adding a layer to this section means adding it there and
declaring it in `layers[]` here, not writing a plotly call in this folder.

⚠️ Hover coverage for **09:10–10:15 (66 of 90 bars)** needs charttools step **B1**
(`band_grid` in the payload). Until B1 lands the hover box is empty in that span — that
is a chart-side gap, not a reason to rebuild a local page.

## Layers (2026-11-28 update)

- **AVG**: cross-session mean pseudo-day row, appended last in the payload. It carries the
  recurrence dots where >=2 sessions spiked.
- **ratio block**: cross-day leave-one-out hour-slot spike ratio. `max`/`median`/`min` per
  minute, rendered in its own RATIO pane.
- **leg_events_0910.json**: population leg lines. 9 bins, each covering >=75% of the 17
  sessions. Drawn on AVG only.
- **Band width**: 1/2/3 thickness — tool=1, >15 min=3, else 2. `days/of` = 17 real sessions.
- **band_lookup**: 15 bins, 08:45..10:09, for hover.
- **Regenerate**:
  - `python build_0910_payload.py`
  - `python build_leg_events.py --lo 525 --hi 615 --out state/leg_events_0910.json`
