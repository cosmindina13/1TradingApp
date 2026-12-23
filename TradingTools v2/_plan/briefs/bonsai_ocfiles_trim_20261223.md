Task: TRIM the folder E:/1TradingApp/opencode files/ — retire or delete the stale/duplicate files so only CURRENT material stays. You have permission to MOVE files into _retired/ and to DELETE genuinely useless ones.

OUTPUT: a report at E:/1TradingApp/TradingTools v2/_plan/briefs/bonsai_ocfiles_trim_20261223_REPORT.md — list every file you moved (old path -> new path), deleted (path + why), or kept (path + why).
Also append each decision as you go to E:/1TradingApp/opencode files/_retired/TRIM_LOG-20261223.md (create it).

FACTS (measured by the coordinator 2026-12-23 — trust, do not re-derive):
- The folder currently holds (top level): _retired/ (dir), briefs/ (dir, 4 files), temp/ (dir, ~20 files), COORDINATOR_COST_PLAN.md (33273 B, 2026-10-29), free_agents_state.json (2026-12-19), KNOWN_ISSUES.md (12715 B, 2026-12-23, CURRENT), MODEL_LIMITS.md (2803 B, 2026-11-05), MODEL_NOTES.md (7977 B, 2026-11-12), oc_retro.py, oc-team.sh, opencode_cfg_patch.py, OPENCODE_CHECKPOINT.md (13621 B, 2026-12-04), opencode_proxy.py, ORCAROUTER_FREE_TIER.md (11261 B, 2026-11-22), PLAN_retro_pipeline.md (3672 B, 2026-11-05), README.md (3067 B, 2026-12-23, the NEW index), RETRO_INDEX.md (10337 B, GENERATED), sync_free_agents.py, usage_report.py, USAGE_TRACKING.md (6394 B, 2026-11-16).
- A previous audit (Bonsai, 2026-12-23) already classified per-file staleness. READ IT FIRST: E:/1TradingApp/TradingTools v2/_plan/briefs/bonsai_opencode_files_audit_20261223_REPORT.md (175 lines). Its verdicts: MODEL_LIMITS.md whole table stale (dead slugs glm-5.3-flash-free, beam-free, flint-40b-free, space-bunny-free); MODEL_NOTES.md has dead-slug rows BUT sync_free_agents.py READS it (so dead rows propagate into the generated roster); briefs/ (4) + temp/ (~20 files, Nov 11/12) are superseded scratch; ORCAROUTER_FREE_TIER.md and USAGE_TRACKING.md still valid.
- README.md in the folder classifies files CURRENT / STALE-KNOWN / GENERATED / HISTORICAL. READ IT (42 lines) and KEEP IT IN SYNC: after your changes, README.md must list only files that still exist, and must not point at a moved/deleted one.
- _retired/ already holds 20261029_KNOWN_ISSUES_WORKER.md (moved there today; do NOT touch it).

RULES FOR WHAT MAY BE MOVED/DELETED — be conservative, the goal is TRIM not destruction:
1. DELETE only clearly useless scratch/derivative files: anything under temp/ (they are one-off briefs/dumps from Nov 11/12), and any file with ~0 content (a few bytes/empty). Before deleting, confirm nothing references the filename (grep the repo for the basename; if a hit exists, MOVE to _retired/ instead).
2. MOVE to _retired/ (keeping the file, with a one-line retired note at top if practical): stale-but-historical docs / superseded plans: COORDINATOR_COST_PLAN.md, OPENCODE_CHECKPOINT.md, PLAN_retro_pipeline.md, MODEL_LIMITS.md (it is a dead-slug table; you may MOVE it to _retired/ rather than delete). briefs/ contents -> _retired/briefs/ if superseded (check each: 12-1pm_restructure_brief.md, shared-tool-reports-* — they reference the deleted miniend path).
3. KEEP IN PLACE (do NOT move/delete): README.md, KNOWN_ISSUES.md, RETRO_INDEX.md (generated), MODEL_NOTES.md, ORCAROUTER_FREE_TIER.md, USAGE_TRACKING.md, oc-team.sh, oc_retro.py, sync_free_agents.py, usage_report.py, opencode_proxy.py, opencode_cfg_patch.py, free_agents_state.json, _retired/ (the folder + its existing file).
   IMPORTANT about MODEL_NOTES.md: keep the file (sync_free_agents.py reads it) — but you MAY delete ONLY the dead-slug rows inside it IF you can name a source for "dead" (a slug that no longer appears in E:/1TradingApp/.opencode/team/WORKERS.md and no longer in `opencode models` output). If unsure, leave MODEL_NOTES.md untouched and say so.
4. Do NOT edit any .py/.sh logic, do NOT touch *.duckdb, no git commit/push, do NOT edit opencode.json.
5. Treat "too many md files with barely anything in them" = the temp/ + briefs/ + empty-ish files. Check file sizes before deciding; do not delete a small-but-live doc (e.g. MODEL_LIMITS is small but it is a table, handled by rule 2).

STEPS (one per dispatch, write the report after each):
STEP 1 — inventory: list every file with size + mtime (top level + briefs/ + temp/). Put the table in the REPORT.
STEP 2 — decide: for each file give KEEP / MOVE-> _retired/ / DELETE + one-line reason. Apply rule 1-3.
STEP 3 — act: perform the moves/deletes. After moving, update opencode files/README.md so every listed path still exists.
STEP 4 — verify: run `ls -A "E:/1TradingApp/opencode files"` and `ls -A "E:/1TradingApp/opencode files/_retired"` and quote both; confirm README.md paths all exist (a quick loop: for each path in README.md backticked list, test -e). Report how many files the folder had before/after.

Ergonomics: this is a local folder, cheap to inspect with `ls`/`stat`/`wc -c`. If anything contradicts the facts above, write it in the REPORT and keep that file untouched rather than guessing.
