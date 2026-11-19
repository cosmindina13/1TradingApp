# 09–10am — V2 MIGRATION PLAN (executable)

**NOTE: plan record — module names below are PROPOSALS from planning time.** Several were never created under those names (the shipped tree is described in `INVENTORY.md`).

**Date:** 2026-11-05
**Companion:** `docs/V2_DESIGN.md` (the design + locked decisions)
**Section:** `E:/1TradingApp/TradingTools/miniend/scripts/09-10am_open`
**Venv:** `E:/1TradingApp/.venv/Scripts/python.exe`
**STATUS: COMPLETE 2026-11-07.** All phases (A–E) were implemented; the migration is the current tree. Kept as the record.

---

## Ground rules (all phases)

1. **No detector-window widening.** A buffer zone is a NEW module; never resize an existing detector. Every published rate is `/17` on a fixed window.
2. **No threshold-value changes.** `SPIKE_RATIO=1.3` stays caller-side in `analyze_context_diagnostics.py` / `volume_context.py`.
3. **Reports are generated, never hand-edited.** Fix the generator, re-run it.
4. **Byte-identity is the acceptance for any refactor.** Snapshot the evidence JSON before, `diff` after.
5. **Do not delete until the replacement is wired AND output is proven identical.** Delete in the SAME commit as the replacement.
6. **No git commit or push.** Leave everything uncommitted for the coordinator.
7. `replaydata.duckdb` is the NQ source. Times are UTC, literal, never converted.

## Acceptance command (run after EVERY phase, not just at the end)

```bash
cd E:/1TradingApp/TradingTools/miniend/scripts/09-10am_open
E:/1TradingApp/.venv/Scripts/python.exe run_section.py --check     # must exit 0
E:/1TradingApp/.venv/Scripts/python.exe -m pytest tests/ -q        # must stay 27 passed
```

A phase that does not run these is **NOT done**.

---

## Phase A — D6 + the two shared imports  (worker: `dex`)

**A1. Delete the local 30-min volume ratio join.**
`pipelines/analyze_context_diagnostics.py:100-102` re-divides `market_features_30m.volume_average` ÷ `market_regime_baselines_30m.mean_volume`. `shared/volume.py` already owns that. Replace the local join with the shared call; keep every emitted field name and semantics (`baseline_ratio`, `high_volume_candidate`, `baseline_mean`, `baseline_median`, `baseline_count`, `volume_summary`, `volume_windows`).
⚠️ Preserve `baseline_count = None` on a missing baseline (shared returns `0`).

**A2. Import `shared/measurements`.** Kill the inline net/range/path math at:
- `tools/event_0919_drop_scanner.py:185`
- `tools/event_leg_segmenter.py:208`

**A3. Import `shared/coverage`.** Kill the hand-rolled coverage block at `pipelines/build_event_data.py:78`.

**Acceptance A:** `event_data/context_diagnostics.json` byte-identical to the pre-change snapshot; both reports byte-identical; `--check` exit 0; pytest 27.

---

## Phase B — Promote the normalizer  (worker: `traderwork`)

**B1.** Move `utility_price_normalizer.py` → `scripts/shared/price_normalizer.py` (import, not copy — keep the file content, fix imports).
**B2.** Repoint the 09–10am callers (`pipelines/build_event_data.py` 15-sec surge path) at `shared.price_normalizer`.
**B3.** Wire `tools/event_london_opening.py` to call the same normalizer for its surge measurement, so the module has **2 consumers** (the FEATURE_MATRIX bar).
**B4.** Delete the section-root `utility_price_normalizer.py` only after B2+B3 pass.

**Status 2026-11-17:** B1-B4 completed; the promoted module was itself later retired - `normalize_surge` moved verbatim into `shared/measurements.py`, and the old file is archived in `shared/.retired/20261117_price_normalizer/`.

**Acceptance B:** 15-sec normalized-surge output unchanged; London-open report block unchanged; `--check` 0; pytest 27.

---

## Phase C — Merge pipelines + legs  (worker: `crouton`, 1M ctx, multi-file refactor)

**C1.** `pipelines/analyze_context_diagnostics.py` + `pipelines/build_spike_recurrence.py` → **one** `pipelines/volume_context.py`. Keep `SPIKE_RATIO` caller-side.
**C2.** `tools/event_directional_run_counter.py` + `tools/event_leg_segmenter.py` → **one** `tools/legs.py`, with the two threshold sets (15-tick and 20-tick) as **caller-supplied parameters**. Do not collapse the thresholds into one value.
**C3.** Repoint `tools/event_0915_1000_patterns.py` to read legs from `legs.py` instead of re-segmenting.
**C4.** Update `run_section.py` `STAGES` to the new module names.

**Acceptance C:** `part2` sustained-legs and phase tables **numerically identical** to the current report; `--check` 0; pytest 27.

---

## Phase D — Merge renderers → 8 chapters  (worker: `crouton`)

**D1.** `renderers/compose_all_days_report.py` + `compose_secondary_report.py` (+ `compose_event_report.py` as a per-session mode) → **one** `renderers/compose_report.py`, thin orchestrator.
**D2.** Create `render_parts/report_parts_v2/` — one module per chapter, `ORDER` in the orchestrator (the 07–09am rule: parts = wording, `common.py` = numbers, `ORDER` = order).
**D3.** Collapse to the **8 chapters** in `V2_DESIGN.md` §4:
`1 Scope & Coverage · 2 09:00 Opening · 3 Legs & Phase · 4 09:19 Drop · 5 Volume & Spikes · 6 Cross-event · 7 Parked/Low-confidence · 8 Reading Rules & Limits`
**D4.** Output **ONE** report: `reports/09-10am.md` (+ keep the `event_data/reports/` mirror). Keep `part1/part2` available as legacy aliases until the coordinator approves removal.
**D5.** Update `run_section.py` `RENDERERS`.

**Acceptance D:** the 8 chapters are present; every number traceable to the same evidence JSON as before; no chapter is empty; `--check` 0; pytest 27.

---

## Phase E — Buffer zone + BOX/FLAG census  (worker: `traderwork`)

**E1.** New `pipelines/build_context_buffer.py` → `event_data/context_buffer.json`, window **08:45–10:15** UTC, read-only context. **Must not touch any detector window or denominator.**
**E2.** Add it as an optional `run_section.py` stage (`--only buffer`), pulling nothing into the 8 chapters unless a chapter explicitly cites it.
**E3.** Create `docs/BOX_FLAG_VARIANTS.md` — a census skeleton listing every BOX/FLAG implementation found across sections, with path + window + threshold + known defect. **Do not repair, do not delete.**

**Acceptance E:** `context_buffer.json` exists with 17 complete sessions; existing reports unchanged; `--check` 0; pytest 27.

---

## Worker assignment (supervisor)

| Phase | Worker | Why |
|---|---|---|
| A | `dex` | mechanical, byte-identity discipline |
| B | `traderwork` | needs judgement on the 2-consumer wiring |
| C | `crouton` | multi-file refactor, 1M ctx |
| D | `crouton` | biggest refactor, many files |
| E | `traderwork` | spec + doc writing |

Run phases **sequentially**; never two workers editing the same file. If a worker hits its step cap, re-delegate the remainder using `progress.md`.

## Final REVIEW must include

`DONE/PARTIAL/BLOCKED`, the per-phase byte-diff result, the exact acceptance output from the LAST phase, and an explicit list of what was deleted vs kept.
