> **RETIRED 2026-12-23** — moved into `_retired/` (stale/superseded; see TRIM_LOG-20261223.md).
# PLAN — friction capture for the opencode team (build now, review after ~10 runs)

**Why:** the supervisor's REVIEW reports what it *chose* to report. Tool failures, retry loops,
step-cap truncation and silent children are already recorded in `opencode.db` but nobody reads
them. We want ~10 measured retro reports to stack up, then tune the setup from evidence.

**Already built (do NOT rewrite):** `opencode files/oc_retro.py` — deterministic, read-only,
no LLM. Reads `session_message`, counts tool failures / retry loops / BLOCKED / empty answers /
missing REVIEW, prints markdown. Verified working on the 2026-11-05 gap-analysis run
(supervisor: 5 failures, 0 retries, REVIEW yes; 2 children with no REVIEW).

## Deliverables

### D1 — `opencode files/oc-team.sh`: auto-retro after every dispatch
Today it `exec`s opencode, so nothing can run afterwards. Change to:
1. run the sync (unchanged),
2. run opencode, capture its exit code,
3. run `python "opencode files/oc_retro.py" --latest --out .opencode/team/runs/<task-id>/retro.md`
   (the just-finished run is the newest root session — dispatch is sequential),
4. append one row to `opencode files/RETRO_INDEX.md`,
5. `exit` with opencode's exit code (never mask a failure).

`<task-id>`: reuse the run dir the supervisor created if exactly one new dir appeared since
launch; otherwise `retro-<UTCstamp>`. Never fail the dispatch because retro failed — print a
warning and keep the original exit code.

### D2 — `opencode files/RETRO_INDEX.md`: append-only stack
One row per dispatch: `date | task (first 60 chars) | agent | tool calls | failures | retries |
no-REVIEW sessions | retro path`. Header explains it is generated, newest at the bottom.
This is the file we read when 10 have stacked.

### D3 — `.opencode/team/contract.md`: `FRICTION:` line in the REVIEW schema
Add ONE line to the REVIEW block spec: `FRICTION:` — ≤2 lines, only when something actually
struggled (tool that failed, ambiguity that cost steps, missing file). `none` otherwise.
Do not restate the whole schema; edit the existing REVIEW bullet only.

### D4 — `opencode files/oc_retro.py`: `--index-row` mode
Add a flag that prints ONLY the one-line index row (pipe-friendly), so D1 does not have to
re-parse markdown. Keep every existing flag and the current output byte-identical.

## Acceptance (the worker must run these and paste results)
1. `bash -n "opencode files/oc-team.sh"` → exit 0.
2. `python "opencode files/oc_retro.py" --latest --index-row` → exactly one line, 8 pipe-separated fields.
3. `python "opencode files/oc_retro.py" --latest` → still the full markdown report (unchanged shape).
4. A REAL tiny dispatch through the wrapper:
   `OC_MODEL=opencode/deepseek-v4.1-flash-free bash "opencode files/oc-team.sh" "Reply exactly RETRO_SMOKE_OK and nothing else. Do not create files."`
   → exit 0, `.opencode/team/runs/<id>/retro.md` exists, `RETRO_INDEX.md` gained exactly one row.
5. `git status --porcelain` shows ONLY: `opencode files/oc-team.sh`, `opencode files/oc_retro.py`,
   `opencode files/RETRO_INDEX.md`, `.opencode/team/contract.md`.

## Out of scope (hard)
- `opencode.json`, `opencode files/sync_free_agents.py`, `MODEL_NOTES.md`, `WORKERS.md` — config is off-limits.
- Any file under `TradingTools/` — no section code, no reports, no tests.
- No new agent, no new model, no scheduler/timer. Sync stays dispatch-only.
- Do not "improve" the retro signals beyond D4; the signal set is deliberate.

## Later (not this run)
When ~10 rows exist: read `RETRO_INDEX.md`, open the worst 3 retros, and tune
`contract.md` / worker `steps` / brief templates from what the numbers say.
