# Chart Prototype — Adjustment Plan (2026-11-25)

Source of requirements: `07-09am_open/reports/Notes Proposals.md` (Stuff to fix, items 1-6).
Target artifact: `charttools/pages/spike_chart.html` (926 lines, LWC v5, one chart per session pane).
Hard rules: EDITING.md + SERVE.md — root-relative imports, no JSON.stringify on plugin returns, equality-guard sync, verify in VISIBLE Chrome (raf > 0), `python -m pytest charttools/tests/ -q` must pass after every step.

## Step 0 — 07-09am payload wiring (prerequisite for steps 3 & 5)
- Emitter ALREADY WRITTEN: `07-09am_open/chart/build_0700_payload.py` (window 420-540, shared spike builder, 11 bands, scan-cluster event dots with kind=average/large/unique).
- Run it; gate with `charttools/contract/payload_contract.py` validate_file.
- spike_chart.html: replace the inlined 1-230pm payload (line ~153) with 0700 payload OR add `?section=` loader. Keep 1-230pm working (loader preferred).

## Step 1 — Toolbar: dropdown + remove btn (Notes #1+#2) — EASY
- Replace `#del-line` (Remove last) and `#clear-lines` with: `<select id="line-select">` (last line on top) + `Remove` btn.
- Rebuild select from `lines[]` on every scheduleState; selecting + Remove calls existing `removeLine(rec)` (:534). `lineById` (:388) already supports it.

## Step 2 — Pane add/remove + menu (Notes #3) — MEDIUM
- Per-pane `×` btn in `.pane-head` → `chart.remove()`, splice `charts[]`, re-run sync + `fitAll()`.
- Menu (header): sections (07-09am_open + any payload in chart/) × days newest-first, checkboxes to add panes; "Average" pseudo-day per section (step 5).
- Reorder by drag/drop: HTML5 draggable on `.pane-head`, dragstart/dragover/drop reorders DOM + `charts[]` + re-sync. ~40 lines, no new deps — DO IT (user asked, it's cheap).
- Out of scope (explicit): nothing. Reorder IS included.

## Step 3 — Dot hover tooltips (Notes #4) — MEDIUM
- `subscribeCrosshairMove` on each chart → map time→minute→events for that date → floating div tooltip: time, family, kind, size (mean/max pts from scan cluster), spike ratio.
- Data source: payload `events[]` (already emitted) + `spike_minutes`.

## Step 4 — Colored event dots on 07-09am (Notes #5) — EASY
- Port the bands/events marker layers from `charttools/render.py` (:340-356, already draws per-family markers) into spike_chart.html.
- Colors: family (BOTH/VOL_ONLY/PRICE_ONLY) = shape/hue, kind (average/large/unique) = color. Single-color fallback acceptable per user.

## Step 5 — Average pane per section (Notes #6) — MEDIUM, REUSE EXISTING
- DO NOT rebuild avgvol: `07-09am_open/chart/build_section1_marks.py::cross_session()` (:110) already computes per-clock-minute mean volume across all sessions; extend that idea in build_0700_payload.py to emit `average: {close[], volume[]}` (mean per minute, nulls skipped).
- spike_chart.html: render as extra selectable pane "AVG · N sessions" from the menu.

## Acceptance (run by workers, reported in VERIFIED:)
1. `cd E:/1TradingApp/TradingTools/miniend/scripts && python -m pytest charttools/tests/ -q` → all pass
2. `python 07-09am_open/chart/build_0700_payload.py` → payload written, <400KB
3. Visible Chrome via cdp_eval: `window.__rafCount > 0`, `window.__charts.length` correct, no `FAILED:` in #log
4. `window.__miniend.remove(id)` still works; new `window.__miniend` hooks for pane add/remove/reorder

## Dispatch order (each step = 1 worker brief, --continue same session)
S1: steps 0+1 → S2: step 2 → S3: steps 3+4 → S4: step 5 + final verify.
Scope: ONLY `charttools/pages/spike_chart.html`, `charttools/render.py` (read-only ref), `07-09am_open/chart/build_0700_payload.py`. No commits.

## ROUND 2 — Notes Proposals.md "SOme more, mostly cosmetic changes" (2026-11-25)
R1: move the meta line (`#meta`, the '07-09am_open·NQ·window…' text) to the BOTTOM after the charts.
R2: pane-header stats get colors (spikes count red when high / green when low — meaning per user; bars neutral).
R3: remove the delimiter/marker/reference swatches from the toolbar; add a "Legend" button opening a box listing ALL symbols (vertical/horizontal lines, points, dotted lines, 5 colors) with long descriptions.
R4: newly added panes go to the TOP (charts[] unshift + DOM prepend), not bottom.
R5: AVG pane dots — emitter gives AVG `spike_minutes: []`; replace with the cross-day RECURRENCE minutes (minutes where >=2 sessions spiked, from findings/07-09am_scan.json clusters / shared/spike_recurrence.py logic) so AVG shows dots like the old avgvol report. 07-30's 85 dots are CORRECT (2x-volume day) — do not touch real-day spikes.