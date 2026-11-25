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

## Manual 8-layer pass — DONE 2026-11-25 (verified on disk, not self-reported)
| layer | state | evidence |
|---|---|---|
| 1 gates | PASS | `run_section.py --check` exit 0 (coverage 17 sessions, 2550/2550 bars, 0 missing); `check_registry.py` REGISTRY OK; `section_meta.py --check` META OK 6/6 |
| 2 docs | PASS | README + docs/REPORT_INDEX.md present; my earlier "REPORT_INDEX missing" was a wrong path (it is docs/, not reports/) |
| 3 metadata | PASS | regenerated: window_min [420,540] core, bars 150, chart payload_emitter, 11 stages, docs missing [] |
| 4 connections | PASS | no dead STAGE/evidence paths |
| 5 parity | PASS (scoped) | the 1 REVIEW is 09-10am's Nov-22 mtime, not this section |
| 6 uncommitted | CLEAN | 2 commits (0512a9b, 72a74a4); only pre-existing news_sentiment edits remain |
| 7 tests | PASS | 65 passed (charttools 58 + section 7) |
| 8 loose ends | named below | |

census `report_files: 12` is CORRECT (10 .md + 2 .html), not drift.
The 2 html (07-09am.html, section_overlay_..._avgvol.html) are NOT dead: still
referenced by build_section1_marks.py, render_report.py, README, REPORT_INDEX.
Left in place — deleting them is a separate call, not a close-time action.

## Uncommitted
(none for this section — both commits landed; registry.json + section.meta.json
are gitignored derived artifacts, regenerate with section_meta.py --write)