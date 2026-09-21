# PLAN — Navigation Consolidation

Date: 2026-09-20 UTC
Entry point: `E:/1TradingApp/architecture/tools/nav.py`

## Goal

Provide one contract-aware navigation command for all active sections while
keeping the canonical architecture entry point, compatibility router, and
domain-specific operational contracts distinct.

## State

- Navigation consolidation is complete.
- `architecture/ARCHITECTURE.md` is the canonical concise navigation entry
  point.
- `project-structure` is the compatibility router; domain skills retain only
  their operational contracts and a pointer to the router.
- Shared path, seed, and event-validator protocols remain under
  `architecture/contracts/`.
- The retired event-contract folder is absent.
- `architecture/tools/nav.py` is the unified resolver and bounded focus-map
  entry point.
- Generated maps and caches are disposable state under `architecture/runtime/`.
- The standalone event validator requires an explicit directory and has no
  repository default.

## Decisions

1. Keep one canonical navigation surface and one resolver configuration source.
2. Keep section-scoped focus maps bounded and cache-derived.
3. For `--all-sections --map`, emit one map per section and return a
   `focus_maps` object keyed by section; do not let one `--output` path
   overwrite four maps.
4. Preserve the singular `focus_map` and `focus_map_reused` fields for
   single-section compatibility.
5. Keep live-session instruction conflicts outside this completed navigation
   task.

## Verified Result

- Unified single-section and all-sections CLI smoke checks returned valid JSON.
- All-sections map generation and per-section cache reuse are covered by
  regression tests.
- Full architecture test suite: `38 passed`.
- Ruff lint: all checks passed.
- Ruff format check: `22 files already formatted`.
- Retired README/event-contract path scans found no stale references.

## Pending

1. Keep navigation maintenance-only unless a real regression appears.
2. Resolve live-session instruction conflicts as a separate bounded task.

## Bugs / Risks

- No duplicate-routing bug remains.
- Concurrent map generation can invalidate a shared section cache; normal
  sequential use reports and handles regeneration correctly.
- Generated focus maps are orientation artifacts, not durable business truth.
