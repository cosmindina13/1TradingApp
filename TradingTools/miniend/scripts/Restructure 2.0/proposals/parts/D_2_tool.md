## 3. Analysis tool technology + architecture

### Stack (decisive)
- **Data/query:** Python 3.11 + DuckDB (`replaydata.duckdb`) — deterministic extraction, UTC-only, writes compact per-view artifacts.
- **Front end:** Static `file://` HTML + CSS + ES modules + **uPlot** (canvas, <50 KB) — avoids 4.9 MB Plotly blob failures (`section_overlay_2026-09-15_avgvol.html`) while staying richer than 50 KB static reports.
- **State & interchange:** JSON files on disk (`state/*.json`, `templates/*.json`) — human-viewable, diffable, and directly machine-readable by the agent (no screenshots, no browser automation).
- **Justification:** zero server, fast load for 17 dates × 90 bars (13:00–14:30 UTC), precise tick math in UI, and clean file boundary for agent read-back.

### (a) Vertical lines shared across per-day stacked charts
- One **shared x-axis domain (UTC epoch/ms)** per day view; all stacked panes (price, delta/CVD, volume, etc.) subscribe to the same time scale.
- Vertical markers are stored as UTC timestamps in a single `lines[]` array per day/view; a render pass draws the same x-position in every pane and propagates add/move/delete events to all panes.
- Crosshair/hover uses the same shared x index so alignment is exact at 1-minute bar resolution (90/90 bars for 13:00–14:30 UTC).

### (b) Measuring an interval between lines (avg tick spike 09:50–10:10, peak marked at 10:00)
- User places/adjusts two boundary lines (e.g. 09:50, 10:10 UTC) and one peak line (10:00 UTC); all times stored/interpreted as UTC literals.
- Measurement engine computes in **ticks**, not dollars: `NQ tick = 0.25 points` (1 point = 4 ticks). Display shows `Δticks`, `Δpoints`, bar count/duration, and direction/sign.
- Example metric payload: `interval_start_utc`, `interval_end_utc`, `peak_utc`, `open`, `high`, `low`, `close`, `peak_price`, `spike_ticks`, `retrace_ticks`, `direction`.
- Aggregate view can compute avg tick spike across selected days from saved interval definitions; peak remains an explicit marker, not inferred.

### (c) Front end knowing which days are ACTUALLY on screen
- Front end maintains authoritative viewport state: `visible_days[]`, `date_range`, `window_utc`, zoom/pan, and active panes.
- On every view change (scroll, filter, toggle day, resize stack), it writes `state/viewport.json` atomically (temp + rename) with `generated_at_utc`, `tool`, `visible_days`, and `visible_bar_range`.
- Agent reads `state/viewport.json` to know exactly what the user sees; no screenshot or DOM scraping. A companion `state/selection.json` records focused day/interval/line ids.

### (d) Persisting/reloading line templates from disk
- Templates saved as `templates/<name>.json`: schema version, anchor semantics (absolute UTC or session-relative offsets), line roles/colors/labels, and optional measurement presets.
- Apply flow: load template, map anchors onto chosen day/session, preview, then persist resolved instances to `state/lines_<view>.json`.
- Reload is deterministic: files are the source of truth; UI hydration reads templates + current line state on open. Versioned schema allows additive evolution without breaking old templates.

### (e) Front end -> file -> agent read-back with no screenshots
- Write path (front end): user action -> update in-memory model -> persist `state/viewport.json`, `state/selection.json`, `state/lines_<view>.json`, `state/measurements.json`.
- Read path (agent): read those JSON files directly from disk for current context, exact UTC markers, tick measurements, and visible-day set.
- Optional append-only `state/events.ndjson` provides an audit trail; canonical latest state remains the small JSON documents above for simple, reliable reads over `file://` workflows.

### (f) Scaling to many future tools without one giant file
- **No monolith:** each tool is a folder/module with `tool.json` manifest (id, inputs, windows, outputs) and its own loader/renderer slice.
- Shared core packages: `core/data` (DuckDB queries/export), `core/charts` (synced panes, markers), `core/state` (atomic read/write schema), `core/measure` (tick math, NQ=0.25), `core/transport` (file IO conventions).
- Data artifacts are partitioned (`data/<tool>/<date>/<window>.json` or columnar slices) so adding tools adds files, not bloat to one HTML blob. This directly addresses the prior 4.9 MB single-file rejection.

### Data-source stance for §3 (`bars_1min`)
- `bars_1min` (25 columns: incl `delta`, `cvd`, `spread`, `weighted_mid`, `buy/sell_volume`, `book_imbalance`, `depth`, `liquidity`, `vwap_dev_bps`, `large_trade_count`, `max_trade_size`) is **available but not required for core §3**.
- **§3 core uses OHLCV + timestamp** for stacked price panes, shared vertical lines, tick-interval measurement, viewport/line persistence, and agent read-back — sufficient for direction-in-ticks analysis over 17 usable dates.
- The richer 20 microstructure columns are **deferred to future tool modules** (volume/delta/liquidity panes) via the same shared interfaces; this keeps the initial architecture minimal while explicitly reserving a scaling path without redesign.
