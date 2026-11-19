# Retirement Proposal: `shared/price_normalizer.py`

**Status:** APPROVED — worker dispatched 2026-11-17
**Decision:** Move `normalize_surge` into `shared/measurements.py`; retire `price_normalizer.py`.

---

## 1. Why retire (measured, not impression)

279 lines, of which **only one function is load-bearing**:

| Lines | Content | Verdict |
|---|---|---|
| `:56-143` | `normalize_surge()` — 88 lines, pure computation, all windows are arguments | **LIVE** — 3 call sites |
| `:193-226` | `summarize()` | **DEAD** — 0 importers |
| `:229-239` | `_print_table()` | **DEAD** — only `main()` called it |
| `:243-279` | `main()` + argparse + `__main__` | **DEAD** — nothing invokes the CLI |
| `:146-175` | `normalize_sessions()` | **DEAD** — only `main()` |
| `:178-191` | `available_days()` | **DEAD** — only `main()` |
| `:34-42` | `SURGE_DEFAULTS` | **DEAD** — no module imports it |

**~190 of 279 lines (68%) never execute in any pipeline.**

## 2. The correction to my earlier reasoning

My first pass said "keep a thin `price_normalizer.py` adapter because `SURGE_DEFAULTS` is the London window living in `shared/`." That was backwards:

- `SURGE_DEFAULTS` is imported by **nobody** (`grep SURGE_DEFAULTS` → hits only inside `price_normalizer.py` itself).
- Both real callers hard-code their own identical literals — `09-10am_open/pipelines/build_event_data.py:57-60` and `tools/event_london_opening.py:325-326` (`08:58` / `09:15` / `14.0`).
- With `SURGE_DEFAULTS` gone, `normalize_surge` has **no clock knowledge at all** — every window is a keyword argument. It is a pure primitive by the `docs/SECTION_BLUEPRINT.md:68` standard (*"shared/ … No - no perspective, pure parameters"*).

So it belongs in `measurements.py` alongside `segment_metrics`, and no adapter layer is needed.

## 3. What must NOT move

`normalize_sessions`, `available_days`, `summarize`, `_print_table`, `main` — all I/O or dead. `measurements.py` stays I/O-free (no duckdb import). Their one good idea (exclude `>100%` drops from the mean) is already covered by the `summary_stats()` proposal.

## 4. Blast radius (3 call sites + 1 test)

| File | Change |
|---|---|
| `shared/measurements.py` | + `normalize_surge`, `_hhmm`, `_clock` |
| `09-10am/pipelines/build_event_data.py:22,52-53` | import + `NORMALIZER_MODULE`/`NORMALIZER_SOURCE_FILE` strings |
| `09-10am/tools/event_london_opening.py:38` | import |
| `1-230pm/pipelines/build_event_data.py:65` | import |
| `09-10am/tests/test_all_available_days.py:25` | repoint path-loaded module |

## 5. Acceptance

sha256 of `09-10am.md` and `1-230pm.md` identical before/after · 3 test suites green · `--check` exit 0 on both sections · no `price_normalizer` hits in live `.py` · original moved to `shared/.retired/20261117_price_normalizer/`.

## 6. Separate finding (not in scope)

`09-10am_open/tools/event_london_opening.py:324-327` computes `normalized_surge` per session and stores it at `:368` as `measurements.normalized_surge` — **no renderer reads it**. Same dead-computation family as `summarize()`. Worth its own decision later.