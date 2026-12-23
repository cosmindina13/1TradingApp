# opencode files/ — index & status

## How to use this folder
1. Read this README first — it says what is live vs stale vs archived.
2. The live worker roster is `.opencode/team/WORKERS.md` (GENERATED — never hand-edit).
3. Worker feedback is `RETRO_INDEX.md` (generated, one row per dispatch; per-run detail in `.opencode/team/runs/<task-id>/retro.md`).
4. Harness config is `opencode.json` at the REPO ROOT (not in this folder): supervisor steps=40, workers steps=20; its supervisor prompt still says "step cap (12 turns)" (stale wording).

## CURRENT — use these
- `README.md` — this index (the map for everything below).
- `KNOWN_ISSUES.md` — coordinator loop/dispatch/infra issues; 4 KI items, maintained to 2026-12-21.
- `ORCAROUTER_FREE_TIER.md` — free-tier notes (2026-11-22), judged still valid.
- `USAGE_TRACKING.md` — usage-tracking notes (2026-11-16), judged still valid.
- `oc-team.sh` — dispatch wrapper: sync agents, run opencode, auto-retro.
- `oc_retro.py` — deterministic, read-only retro report generator.
- `sync_free_agents.py` — generates `.opencode/team/WORKERS.md` from `opencode models` + `MODEL_NOTES.md`.
- `usage_report.py` — usage report tool.
- `opencode_proxy.py` — local opencode proxy.
- `opencode_cfg_patch.py` — config patcher (2026-12-19).
- `free_agents_state.json` — free-agent state (2026-12-19).

## GENERATED — do not hand-edit
- `RETRO_INDEX.md` — worker-feedback index, 60 rows, append-only (written by `oc-team.sh` / `oc_retro.py`).
  (The roster `.opencode/team/WORKERS.md` is also generated, but lives outside this folder.)

## STALE-KNOWN — still referenced, facts inside are old (classification only, not edited)
- `MODEL_NOTES.md` — has dead-slug rows; NOTE: `sync_free_agents.py` READS this file, so dead rows propagate into the generated roster. Kept in place (live); dead rows left untouched (see TRIM_LOG-20261223.md).

## HISTORICAL / ARCHIVED — history only, not a live channel
- `_retired/` — retired files kept for history (moved here 2026-12-23; see TRIM_LOG-20261223.md): `20261029_KNOWN_ISSUES_WORKER.md` (old worker KNOWN_ISSUES; retired 2026-12-23, superseded by `RETRO_INDEX.md` + per-run `retro.md`), `COORDINATOR_COST_PLAN.md` (2026-10-29 snapshot), `MODEL_LIMITS.md` (stale dead-slug table), `OPENCODE_CHECKPOINT.md` (2026-12-04 checkpoint), `PLAN_retro_pipeline.md` (2026-11-05, now implemented in `oc_retro.py` + `oc-team.sh`), and `briefs/` (4 superseded briefs: `12-1pm_restructure_brief.md`, `shared-tool-reports-07-09am-batch1.md`, `shared-tool-reports-07-09am-batch2.md`, `shared-tool-reports-07-09am-batch2-ANSWERS.md`).
- `temp/` — **deleted 2026-12-23**: 23 scratch files from Nov-11/12 (`brief_*.txt`, `fanout*.sh`, `watchdog_*.log`, `fetch_probe.*`, etc.); no live references.

## Not in this folder
- `opencode.json` — at the repo root; harness config (do not edit casually).

## Note
Classification is by measured mtime/content (audit 2026-12-23). Trim completed 2026-12-23: stale docs moved to `_retired/`, `temp/` scratch deleted, superseded `briefs/` moved to `_retired/briefs/` (see TRIM_LOG-20261223.md). `MODEL_NOTES.md` kept in place (live; dead rows left untouched).
