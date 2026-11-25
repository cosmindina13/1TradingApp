# 07-09am close — state at 2026-11-25

## Done
- Chart UI complete: pane add/remove + drag reorder, legend box, hover tooltips
  (line-style swatches), AVG + RATIO panes, state panel hidden, window 06:45-09:15
  (150 bars) with buffer spikes, artifact bands excluded.
- Committed `0512a9b` (8 files).
- Docs: charttools/README §4b + POTENTIAL_CHANGES.md (4 revisit items).
- shared_features checked: zero chart code -> nothing to move (per user rule).

## close_audit.py is GLOBAL (no --section) — user protocol now:
manual 8-layer pass -> fix -> only then add --section to the tool.

## Manual pass found + fixed
- section.meta.json regenerated (was window 420-540/120, chart legacy_plotly).
- registry.json updated: window_min [405,555], bars 150, chart.status
  payload_emitter, source build_0700_payload.py.
- My own L2 check was wrong: index is docs/REPORT_INDEX.md (exists), not
  reports/REPORT_INDEX.md.

## OPEN — RESOLVED 2026-11-25 (option a)
`buffer_min` added to the registry contract. 07-09am: window_min [420,540]
(core ownership), buffer_min 15, bars_per_date 150 (120 + 2*15).
check_registry.py judges contiguity + the 420..870 clock on the CORE window and
validates bars == span + 2*buffer. REGISTRY OK. Future sections add buffer_min
the same way; the Variant-1 premise is preserved.

## Uncommitted
charttools/sections/registry.json, charttools/sections/check_registry.py,
07-09am_open/section.meta.json, charttools/dev/CLOSE_STATE.md