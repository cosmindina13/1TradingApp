# SESSION LOG — Bonsai wave 1, session of 2026-11-28

Testing ground: `E:/1TradingApp-rebuild` (branch `rebuild` @ `fe44cd4`).
Server: `llama-server` :8080, `-c 90112`, 9638 MiB, owned by the coordinator session.

## Runs

| id | child | duration | calls | result | verified by me |
|---|---|---|---|---|---|
| C01 | `sa-0-ebacf981` | 34 s | 9 | 6 sections / 1 emitter (558 lines) — 4/4 exact, **0 false negatives**, `BLOCKED:` used correctly | ✅ own counter |
| C02 | `sa-0-4f3c9c10` | 41 s | **13 (cap)** | emitter path + 334 lines + `X0_MIN, X1_MIN = 405, 555` + 12 `NAMED_WINDOWS` — 4/4 exact, **truncated** | ✅ `wc -l` / `grep -n` |
| C03 | `sa-0-43f30b0d` | 47 s | **13 (cap)** | 8/4/3/5/4/3 = 27 occurrences, **24 distinct, 22 once**, 2 shared — **exact** | ✅ own counter |
| C04a | `sa-0-da93e63b` | **14 s** | **6** | `sections/07-09am_open.json` written, 6 keys, **0 mismatches** vs registry, no truncation | ✅ own diff |

## Limitation ledger (new rows)

| # | limitation | evidence | mitigation |
|---|---|---|---|
| 9 | **Cannot self-terminate on partial absence** — asked for 6 identifiers, 3 absent, kept grepping to step 13 instead of reporting at step ~5 | C02: 13/13 steps, `TRUNCATED`, `BLOCKED:` only at the cap | brief must state which identifiers are *expected absent*; cap the search at 2 commands per identifier |
| 10 | **Coordinator brief bug is the dominant failure so far** — 2 of 2 children were asked for constants that live in `registry.json`, not the emitter | C01 scope too narrow (`charttools/` vs `scripts/`); C02 named 3 identifiers absent from the file | **verify a constant exists before briefing it** — one `grep -rln` before dispatch |

## Corrections to my own briefs (do not repeat)

1. `registry.json` emitter paths are relative to `scripts/`, **not** `charttools/`. Only
   09-10am's emitter was moved into `charttools/` (commit `1f02fa1`).
2. `buffer_min` / `bars_per_date` / `phase_anchor` / `layers` are **not** in
   `07-09am_open/chart/build_0700_payload.py`. They live in `charttools/sections/registry.json`,
   `sections/check_registry.py`, `shared/window_registry.py`. → A2's transcription source is
   **registry.json + the emitter's window/bands**, not the emitter alone.
3. `chart.payload_emitter` is `None` for all six sections — the path is under a different key.
   Find it before writing C04's field-diff gate.

## Coordinator improvements adopted

- One `grep -rln <constant>` across `scripts/` **before** every write brief.
- State expected-absent identifiers explicitly in the brief.
- Review cadence held: 3 children → ledger review (this file).

## Wave-1 review (9 children, 2026-11-28)

**Config set complete: 6/6 written, 0 mismatches, 0 files touched beyond the target.**

| child | steps | time | accuracy |
|---|---|---|---|
| C01 | 9 | 34 s | 4/4 |
| C02 | 13 ⚠️ | 41 s | 4/4 |
| C03 | 13 ⚠️ | 47 s | 6/6 |
| C04a | 6 | 14 s | 6/6 |
| C05 | 6 | 16 s | 6/6 |
| C06 | 5 | 16 s | 6/6 |
| C07 | 5 | 11 s | 6/6 |
| C08 | 5 | 10 s | 6/6 |
| C09 | 6 | 14 s | 6/6 |

**Verdict:** 0 wrong numbers, 0 false negatives, 0 scope violations, 0 unauthorised writes.
Truncation appeared **only** on open-ended search (C02, C03) and never on a closed brief with a
written acceptance command. **Instruction design is the lever; the model is not the bottleneck.**

**Setup changes that paid off (keep):**
1. Interpreter path baked into every brief (`E:/1TradingApp/.venv/Scripts/python.exe`) — killed the
   `python3` WindowsApps-stub and `/c/...` path-mangling failures dead.
2. Pre-written acceptance command → 5-6 steps instead of 13.
3. Named output path + "do not touch any other file" → 6/6 clean.
4. `grep -rln` a constant before briefing it → 0 brief bugs after C02.

**Setup changes still needed:**
5. `.gitignore` negation in the worktree — `TradingTools/miniend/**/*.json` makes every deliverable
   invisible to `git status`/`git diff`, so the L3 ladder is blind.
6. `reports/` mirror — `07-09am --check` exits 2 on staleness.

**Plan-level findings (bigger than the model test):**
- `registry.json` is **stale** vs the emitters: 07-09am `[420,540]` vs emitter `405,555`;
  09-10am `[540,600]` vs plan D1 `[525,615]`. A2's gate would enshrine the stale values.
- `registry.json` carries `buffer_min` for 2/6 sections and `layers`/`phase_anchor` for 0/6.
  **A2 is not executable from the registry alone** — the emitter must be the source and
  `gen_registry.py` (C2) must generate the registry *from* the configs, not the reverse.