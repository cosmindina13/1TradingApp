# CHUNK QUEUE — Bonsai wave 1 (testing ground: `E:/1TradingApp-rebuild`)

**Written:** 2026-11-28 · Companion to `PLAN_restructure.md` + `BONSAI_DELEGATION.md`
**Worktree:** `E:/1TradingApp-rebuild` (branch `rebuild`, based on `fe44cd4` = HEAD; tag
`pre-charttools-restructure` stays the rollback point, it is stale — it predates `1f02fa1`).

## Why the chunks are this small (measured, not vibes)

| constraint | value | source |
|---|---|---|
| context window | 90,112 | `curl /slots` → `n_ctx` |
| fixed overhead per child | ~11.5K (system + tool schema + skills) | BONSAI_DELEGATION §5 row 7 |
| usable for work | **~78K** | subtraction |
| step cap | 13 (`max_iterations`) | `~/.hermes/config.yaml` |
| wall clock | 300 s (`child_timeout_seconds`) | same |
| concurrency | **1** (`max_concurrent_children`) — one GPU slot | same |
| decode | 143 tok/s | BONSAI_DELEGATION §1 |

**Therefore: one child = one file, or one command whose output is the answer.** Never a
multi-file refactor. 300 s at 143 tok/s ≈ 43K tokens of *output* ceiling, and the child
spends most of the wall clock on tool calls, not prose.

## The queue

| id | plan step | type | deliverable | acceptance (child must paste raw output) | risk |
|---|---|---|---|---|---|
| C01 | A2 prep | measure | the 5 `payload_emitter` section names + emitter path + line count | the `grep`/`wc` output | none |
| C02 | A2 prep | measure | 07-09am constants to transcribe (bands, windows, buffer_min, bars_per_date, layers, phase_anchor) | the `sed`/`grep` output | none |
| C03 | A2 prep | measure | registry feature IDs per section, field-for-field | the counter output | none |
| C04 | **A2** | write | `sections/07-09am_open.json` (transcription only) | field-diff vs `registry.json` = empty | low |
| C05 | **A2** | write | `sections/11-12am_open.json` | same | low |
| C06 | **A2** | write | `sections/1-230pm_open.json` | same | low |
| C07 | **A2** | write | `sections/09-10am_open.json` | same | low |
| C08 | **A2** | write | `sections/10-11am_open.json` | same | low |
| C09 | **A4** | measure + 1 file | golden per-layer counts from today's build | every count non-zero | low |
| C10 | **B4** | write | `check_band_hover.mjs`: regex-scrape → real `import` | `node --test` passes, HTML untouched | low |
| C11 | **E2** | write | `open_chart.py` launcher (free port + `webbrowser.open`) | `--dry-run` exits 0, no browser opens | low |
| C12 | **D1** | measure | 09-10am config gap vs the 08:45 grid | the diff output | none |

**Not in wave 1, on purpose:** A1 (touches `shared/` — out of scope, plan §8), A3 (needs
`tsc`), B1/B2/B3 (supervised only), C1 (never unsupervised), C3, D2–D5, E1, E3.

## Dispatch rules for this wave

1. One child at a time. `max_concurrent_children: 1` is a hardware fact, not a preference.
2. Every brief carries the CONTRACT verbatim (see `BONSAI_DELEGATION.md` §2) with
   `SCOPE: E:/1TradingApp-rebuild/TradingTools/miniend/scripts/charttools`.
3. Review after every **2–3** children: append a row to the limitation ledger (§5 of
   `BONSAI_DELEGATION.md`) and to "Tasks already run".
4. A child that burns 13 steps without its gate passing → **decompose smaller**, never
   raise `max_iterations`.
5. Accept numbers, never verdicts (contract rule 6).

## Session-1 target

C01 → C02 → C03 (all read-only) then C04. Four children, four ledger rows, one real file.
That is a full capability map for the price of one transcription.