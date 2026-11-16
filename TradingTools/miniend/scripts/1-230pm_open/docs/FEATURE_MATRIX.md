# 1-230pm Section — FEATURE_MATRIX

**Feature → owner → shared-vs-local verdict.**

---

| Feature | Owner | Shared vs Local | Verdict | Notes |
|---|---|---|---|---|
| Bar reading | `replaydata.duckdb` (`bars_1min`) | Shared | KEEP | Read-only, NQ only |
| Population | `shared/population.usable_sessions` | Shared | KEEP | 17 sessions, rollover excluded |
| Window literals | `1-230pm_open` (`780, 870`) | Local | KEEP | Section owns its clock |
| Phase decomposition | `shared/event_phase.decompose` | Shared | KEEP | Parameterized — `windows=` required |
| Spike measurement | `shared/spike_builder.build_spike_events` | Shared | KEEP | Cross-day hour-slot baseline |
| Spike recurrence | `shared/spike_recurrence.episodes` | Shared | KEEP | Trailing-baseline (live view) |
| Consumption | `shared/consumption.detect_event7` | Shared | KEEP | HELD / PARTIAL / FULL |
| Volume baseline | `shared/volume.py` | Shared | KEEP | Regime aggregation; SPIKE_RATIO caller-side |
| Structure (SMC) | `shared/smc_events`, `shared/smc_structure` | Shared | KEEP | Calibrated instruments |
| Q1 continuation | `1-230pm_open/pipelines/build_event_data.py` | Local | KEEP | Section's question |
| Report chapters | `1-230pm_open/render_parts/report_parts_v2/c1..c8` | Local | KEEP | 8 chapters, 7+8 mandatory |
| Chart | `1-230pm_open/chart/` | Local | KEEP | Payload < 250 KB |
| Evidence storage | `findings/`, `event_data/normalized/` | Local | KEEP | Per-section evidence |
| Global DB adapter | `core/store.py` (read-only handle) | Shared | PLANNED | Phase 1 — not yet wired |

---

## Local vs Shared Decision Table

**Rule:** `shared/` owns the HOW (a measurement with parameters); the section owns the WHAT and WHEN (window, anchor, threshold, label).

| Situation | Goes to | Test outcome | Example |
|---|---|---|---|
| Shared measurement math | `scripts/shared/` | No perspective, pure parameters | `spike_builder`, `consumption`, `event_phase` |
| Window/anchor-specific scanner | `<section>/tools/` | Yes — the 13:00 anchor is the perspective | (none yet — Q1 is in the pipeline) |
| Stage that writes evidence | `<section>/pipelines/` | n/a — IO boundary, not math | `build_event_data.py` |
| Prose / chapter | `<section>/render_parts/` | n/a — reads evidence, formats only | `c1..c8` |
| Chart builder | `<section>/chart/` | n/a — projection of the report | `build_1230_chart.py` |

---

## What's Missing (Deferred)

| Feature | Why deferred | When |
|---|---|---|
| 15-second overlay | 1-min basis is standard | Future iteration |
| Outcomes companion report | Not needed for one-question section | Revisit if section expands |
| HTML entry page | Chart-only page is sufficient | Phase 4 (analysis tool) |
| Global DB writes | `store_adapter.py` not yet wired | After 12-1pm pilot proves the pattern |