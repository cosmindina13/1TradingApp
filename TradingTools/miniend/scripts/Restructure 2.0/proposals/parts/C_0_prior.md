## 0. Prior proposals — what I adopt, what I refute

Adopted verbatim from A and B:

- **A §2 "A new day with ZERO code change" — drop directory plus `windows` row.**
  A day = a folder under `data/incoming/<YYYY-MM-DD>/`; a window = one insert `('open_6','13:00','14:30')`.
  So `1-2:30pm` is a catalogue row and a coverage query, never a sixth section folder with its own `event_data/`.
- **A §2 "Tables and primary keys" — the table set, the keys, the name rule.**
  The principle is adopted: a store whose only measurement source is the bars, keys that make a double-insert impossible, "no table may be named after a section", and a section writing only its own interpretation rows. The literal names were re-derived in §2 — what survives is `windows`, `section_views`, `event_instances`, `manifest`, plus `load_ledger(source_path, content_hash)` for the one-time import.
  That last sentence is the only thing standing between a designed schema and one chosen by file count.
- **A §2 "Invariants enforced in the schema, not in review".**
  `event_instances` refuses the insert when the date is absent from `sessions` (rollover days are absent rows, so 07-31/08-05/08-11 cannot grow fake instances); `windows` soft-retires by inserting a new spec, never by deleting the row, so old features still resolve; a `section_views` key that does not resolve is a **load failure, not a warning**.
- **B §4 Phase 0 — data-source lock as a gate, not a feature.**
  Exact acceptance `[(19161, datetime(2026, 9, 15, 23, 59))]` with "any other pair = stop", plus `DATA_SOURCE.md` naming the three rollover days as *excluded, not missing*. Cheapest real gate in either document.
- **A §3(d) — the template schema, adopted as the only one.**
  Adopted as file-per-named-set with a `version` field where an unknown higher version is REFUSED, and with the per-day safety concern named as the reason: a level-anchored line silently applies to days that never traded there. But the payload is restated as THIS document's: `{version, kind, name, section, window, origin_date, lines[{id,label,kind,color,t}], created_at, source}`, `t` = UTC time-of-day anchor, `kind ∈ {boundary, peak, reference}`, no `price` and no `scope` — per-day safety is carried by `kind` + `origin_date`. Adopted against B §3(d), which has no per-day scope — B's level-anchored line at 20145.25 would silently apply to days that never traded there.

Where I materially differ, and why:

- **Delivery is neither one inlined blob nor `fetch()`.**
  I ship `<section>/reports/<section>.html` (shell, ≤ 200 KB) plus classic-script sidecars: `<section>/reports/<section>.manifest.js` (`window.__MANIFEST = {rev, section, window, days:[…]}`) and one `<section>/reports/days/<YYYY-MM-DD>.js` per loaded day (`window.__DAYS["<date>"] = {bars, meta}`), injected as `<script src>` in manifest order — the sidecars sit beside the HTML, so the relative `<script src>` path is depth-invariant. The same payload bytes are also written to `<section>/reports/<section>.payload.json` for the agent — a dual write whose byte equality the build asserts. A classic script is neither a fetch nor a module, so it loads under `file://` on a double-click, the HTML stays O(1) in size, and cost is O(days loaded).
  B's "JSON files as the only data contract" (B §3) dies on B's own §5 admission that `fetch()` of a sibling JSON is "commonly blocked" under `file://` — an untested data path is not a design, and `python -m http.server` is a debugging contingency, never a delivery mode the user must start.
  A's inlined blob dies arithmetically on A's own figures: 90 bars × ~70 B = **6.3 KB/day**, so 39 days = 245.7 KB passes and **day 40 = 252.0 KB trips A's 250 KB gate** — exactly the 40 dates A schedules as its Phase 7 rehearsal. A discovers its ceiling instead of designing it.
- **The 294 JSON files are a build product, not a migration input.**
  A §2 "Migration and back-compat" backfills all 294 as "the only moment JSON is read as a source of truth"; B §4 Phase 1 promotes the `09-10am` manifest to "the schema". Both make hand-shaped JSON an authority.
  I load from `bars_1min` (19,161 rows) + `windows` and *regenerate* `event_data/normalized/**`; the sole exception is interpretation no bar can produce (signals, flagged windows), loaded row-by-row into `section_views`.
  Reason: 9.6 MB of hand-shaped JSON has no grain and no keys to validate against, so a provenance-stamped backfill imports unknown semantics and then calls the import ground truth; and a manifest is a file list — it can say a file exists, never what a row means.
- **Render split is hybrid, not one or the other.**
  Bars are uPlot canvases, one per day pane; lines, labels and measurement handles are painted on **one** absolutely-positioned overlay canvas over the whole pane stack — not one per pane, and not SVG. Each pane's x is derived at draw time from the shared UTC time-of-day anchor, so a line is never a per-pane pixel, and dragging it moves it everywhere through one pointer handler on the overlay.
  B's SVG-everything puts ~4 nodes per bar × 90 bars × 50 days ≈ **18,000 elements** in the DOM (arithmetic: 50×90×4) and reflows on every drag frame, and picking must not be hand-rolled per pane.
- **The tick size is a table row, not a constant — and B's number is wrong.**
  One `instrument_spec` row (`NQ, 0.25 pt/tick`), read at export and asserted once, replacing A's `TICKS_PER_POINT` constant: a constant survives one instrument and silently mis-scales the second.
  B §3(b) states "1 tick = 0.5 index points" — a 2× error in the exact unit the user measures direction in. Not stylistic: a 2× unit error has no visual tell on a chart and surfaces only as a tick count that is double.
- **The state round-trip is one canonical file, hashed — not a download pile.**
  A §3(e) writes `state/chart_state.json` through a Blob download and asks the human to move it — but the browser lands it in Downloads with `(1)`, `(2)` suffixes, so "one file, always current, no timestamped pile" is unenforceable with the only write a `file://` page is permitted; B §3(e) asks for a write beside the HTML that a `file://` page cannot perform at all.
  The canonical target is `analysis/state/<section>.state.json`, and the download filename is exactly `<section>.state.json`; the file carries `rev` (monotonic), `generated_at`, `payload_rev` and `payload_hash8` (first 8 hex of sha256 of the payload), and a drop whose `payload_hash8` does not match the shipped payload is refused as STALE — staleness is decided by content hash, not by mtime. The destination path is printed as literal text beside the button. A timestamped-inbox variant (`<section>__<ts>__<hash8>.json`) is an optional history-preserving mode only — never the default.
  Reason: fact 10, the agent has no screen — a state file never dropped is an invisible failure, and a silently stale one is a wrong answer with a plausible timestamp.

VERDICT ON A: partly sound — the data layer is the right layer with the right keys and write rule, but its tool delivery is one inlined blob whose own 250 KB gate breaks at day 40, so it fixes storage and re-creates the growth problem in presentation.

VERDICT ON B: partly sound — it diagnoses discovery more sharply than A and contributes the one gate worth keeping, but its load-bearing read path is self-refuted twice: `fetch()` is blocked under the `file://` origin B itself concedes, and "1 tick = 0.5 index points" is a 2× error in the user's unit.
