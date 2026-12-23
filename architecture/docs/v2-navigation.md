---
kind: v2-navigation
status: active
last_audited: 2026-12-20
root: E:/TradingApp
---

# Start here for v2 work

An entry point for any task whose subject is `TradingTools v2/`. It answers "where do I go
first" without scanning the tree, and it feeds step 1 of
`architecture/contracts/AI_NAVIGATION.md` (classify the request, then load the minimum
authority bundle). It routes; it does not restate the map.

## Decision tree

1. **I want to run one section** → `TradingTools v2/scripts/sections/<window>/run_section.py`
   — read that package's `README.md` beside it. `run_section.py` is the ONLY root entrypoint;
   `--check` verifies only and exits 2 on drift, `--reports-only` re-renders from existing
   evidence, `--only <stage>` runs one stage. The six windows, their flags and their stage
   names are tabulated in `architecture/docs/v2-sections.md`.

2. **I want to find where a report is produced** → that section's declared section index:
   `docs/REPORT_INDEX.md` for `07-09am_open` / `09-10am_open` / `10-11am_open`;
   `docs/EVENT_INVENTORY.md` for `11-12am_open` / `12-1pm_open`; `docs/INVENTORY.md` for
   `1-230pm_open`. The output lands in that package's `reports/`, the producer is its
   `renderers/` (or `chart/` for payloads), and the evidence it projects is declared in
   `section.meta.json`.

3. **I want to know what is frozen** → `TradingTools v2/root_manifest.json` (50 nodes,
   `spec` "S1_FINAL.md §2") + the `.role` markers + the P2.4 proof
   `TradingTools v2/tests/test_tree_frozen.py`. Caveat: the manifest does not mention
   `_foundation`, `_loop`, `data`, `docs`, `Plans` or the root files, and `index/`,
   `scripts/docs/`, `scripts/tests/` hold only `.role` today — see
   `architecture/docs/v2-map.md` for the measured state.

4. **I want to know what is NOT built yet** →
   `TradingTools v2/miniend/trading_sessions/plans/NEXT_FEATURES_PLAN.md` (the single
   remaining-work plan; note `miniend/docs/INDEX.md` still names the older
   `Plans/Approved plan (not started)/Trading PRODUCTION/` location, which does not hold it),
   plus the declared-but-empty nodes
   (`TradingTools v2/index/`, `TradingTools v2/scripts/docs/`, `TradingTools v2/scripts/tests/`).
   For contract state read `architecture/STATUS.md`; for open/closed decisions,
   `architecture/PLAN.md`.

5. **I want a per-section contract** → there ISN'T one for v2. Read the contract gap below,
   and use `architecture/docs/v2-sections.md` as the nearest substitute (it carries the
   measured window, stages, census, chart status and promotion state per section).

6. **I want the whole-area map** → `architecture/docs/v2-map.md`.

7. **I want the internal miniend docs (areas / operations / rules)** →
   `TradingTools v2/miniend/docs/INDEX.md` — the documentation home; do not duplicate it.

8. **I want the canonical v2 plan / build spec** →
   `TradingTools v2/Plans/Approved plan (not started)/Trading PRODUCTION/S1_FINAL.md`
   (+ the MANIFEST in the same folder) — point at it, never paraphrase it.

## The contract gap — stated plainly

- ONE thin contract for the six time-window sections now exists (2026-12-20, merged
  2026-12-21): `.hermes/skills/v2-sections/SKILL.md` — a per-window table (window, stages,
  chart_dir) + the run command, derived from `architecture/docs/v2-sections.md`. The six
  per-window skills are shelved at `.hermes/skills/.v1-reference/v2-<window>-open/`.
  What does **not** exist: a single `v2-miniend` owning skill, and **no v2 `## Contract`
  carries a data-authority gate** — the area is still REGISTERED UNADOPTED in
  `architecture/config/contracts.toml` (no schema gate).
- `architecture/config/contracts.toml` registers `[sections."v2-miniend"]` with
  `evidence_dir = ""`, `glob = "*.json"`, an EMPTY `[sections."v2-miniend".ids]`, and a note
  marking it **UNADOPTED** — "v2 realized 2026-12-12 - evidence in DuckDB perf.db + rendered
  MD, no JSON artifacts". `--section v2-miniend` therefore exits 2 by design.
- `architecture/STATUS.md` (2026-12-12) records the same: `--section v2-miniend` =
  **NOT ADOPTED** (registered; v2 evidence is DuckDB rows + rendered MD, no JSON artifacts).
- Consequence for `architecture/contracts/AI_NAVIGATION.md`: step 2's **STOP RULE now
  has a room label to stop on** for the six time-window sections (their `## Contract`
  above). The whole-area `v2-miniend` label still does not exist. Nearest authorities:
  `architecture/docs/v2-map.md`, `architecture/docs/v2-sections.md`,
  `TradingTools v2/miniend/docs/INDEX.md` and the v2 pointer block in
  `architecture/ARCHITECTURE.md`. Climb with a stated question, not with "more context".
- The remedy has begun and stays honest: ONE thin contract for the six window sections
  exists (2026-12-20, merged 2026-12-21, derived from `architecture/docs/v2-sections.md`) at
  `.hermes/skills/v2-sections/SKILL.md` (the six per-window copies are shelved under
  `.hermes/skills/.v1-reference/`).
  The area is STILL UNADOPTED in `architecture/config/contracts.toml` (a v2 evidence family
  must be adopted there before any v2 schema gate can exist). Until then, no v2 JSON
  evidence schema gate exists.

## Routing rules

- v2 work never climbs to v1's `miniend` skill contract for authority; that contract governs
  v1 areas only. The `miniend.*` schema registry is v1's until a v2 section emits evidence
  artifacts.
- Never scan the 1.8 GB tree. Use this tree, then `architecture/tools/focus_map.py` only if a
  bounded fallback is genuinely needed, and cap the result.
- UTC-only times, taken literally. Preserve literals exactly (`11-12am_open`, `12-1pm_open`,
  `1-230pm_open` are the real names).
- `Plans/` is read-only history except as a pointer target.
- `TradingTools v2/data/` is git-ignored output, never an authority.
