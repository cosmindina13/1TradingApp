# One scan, every section — start-of-hour consolidation (2026-11-28)

**Why:** the start-of-hour pipeline was shared *in logic* but copied *in fact*. Each section carried
its own 279-line scanner and its own 4.8 MB snapshot. 10-11am had already grown a third copy.

## What changed

| before | after |
|---|---|
| scanner copied per section (279 lines × 2) | **one** canonical scanner, `07-09am_open/pipelines/scan_start_of_hour.py` |
| snapshot per section (4.80 + 0.59 + 0.16 MB) | **one** shared snapshot, `scripts/findings/start_of_hour_all.json` |
| each renderer read its own local findings/ | both renderers read the shared snapshot, local path kept as fallback |
| renderer had no anchor scoping | `AVAIL = [x for x in ANCHORS if x in snapshot.summary]` |
| 09-10am scanner copy (created 2026-11-28) | **deleted** — byte-identical duplicate, referenced by nothing |

**Scanner sync rule:** on a **multi-anchor** run it also writes the shared copy.
A single-anchor run never does — a narrow snapshot must never overwrite the wide one.
Guarded by `if len(snap["summary"]) > 1` and proven: a 1-anchor run left the shared hash unchanged.

**Section scope rule:** the shared snapshot carries all 8 anchors, but a section report renders
**only its own**. 09-10am pins `ANCHORS = ["09:00"]`; rendering another section's anchor in a
section report is a scope error.

## Proof of behaviour preservation

| report | baseline sha256 | after merge |
|---|---|---|
| `07-09am_open/reports/report_start_of_hour.md` | `81ad1423…` | `81ad1423…` ✅ |
| `09-10am_open/reports/report_start_of_hour.md` | `181cbb80…` | `181cbb80…` ✅ |

Scope check: 09-10am report contains **0** rows of `07:00` and 7 rows of `09:00`;
07-09am still carries all 8 anchors (`07:00 … 14:00`).

## How to regenerate

```bash
cd E:/1TradingApp/TradingTools/miniend/scripts
E:/1TradingApp/.venv/Scripts/python.exe 07-09am_open/pipelines/scan_start_of_hour.py --all-anchors   # ONE scan, syncs shared
E:/1TradingApp/.venv/Scripts/python.exe 07-09am_open/renderers/render_start_of_hour_report.py
E:/1TradingApp/.venv/Scripts/python.exe 09-10am_open/renderers/render_start_of_hour_report.py
```

## Blockers — CLOSED 2026-11-28

1. **`shared_smc_events.md` §E now exists for 09-10am.** Ported `BINS` / `_bin_of` /
   `_parity_tables` into `09-10am_open/renderers/render_shared_smc_events.py`, anchored at
   **525 (08:45)** — matching that renderer's own `WINDOW_START = time(8, 45)`. Output:
   `## E · Parity with the spike report` with header `08:45, 08:51, … 10:09` (**15 bins**).
2. **`build_band_lookup.py` is parameterised.** New `--reports` and `--spike-report`.
   Default run still produces the byte-identical `band_lookup.json` (`b60716f6…`).
   09-10am build: `state/band_lookup_0910.json`, **15 keys, 08:45 → 10:09, 15/15 bins carry
   shape data** (previously every bin past 09:09 was empty).
   Cross-check is clean: 09:00 event UP `8/17 = 47.1%` vs first-bar UP `8/17 = 47.1%`, diff +0.0 pp.
3. **`09-10am/run_section.py` now has a `render_soh` renderer stage**, reading
   `../findings/start_of_hour_all.json` (the ONE shared snapshot). `--check` → exit 0,
   "reports match evidence".

### Root cause of §7b being missing (was mis-filed as plan item P1)
`render_start_of_hour_report.py:414` had `import summarise_soh as soh` inside a bare
`try/except`, and `summarise_soh.py` exists **only** in `07-09am_open/tools/`. The import failed
and the renderer silently dropped §7a/7b/7c. **P1 was not a design decision — it was a broken
import hidden by a defensive `except`.** Fixed by reusing the single implementation:
`sys.path.insert(0, str(HERE.parent.parent / "07-09am_open" / "tools"))`.
09-10am report went **107 → 279 lines**, §7a/7b/7c present, zero exception notes.

The same pattern exists in exactly **two** places (both copies of this renderer) — swept and both
are now reachable. No other renderer in the tree wraps a module import in a bare `except`.

## Still open

- **`09-10am` payload does not emit `band_grid` yet**, and the page's hover fetch is still
  hardcoded to `../state/band_lookup.json` (07-09am's). The 525-grid data exists on disk and is
  correct; it is not yet wired to the page. That is the remaining half of D3.
- `09-10am_open/findings/start_of_hour_all.json` (580 KB) is now orphaned — the renderer reads the
  shared snapshot. Safe to delete once the `render_soh` stage has run once from a clean tree.

