# Bonsai dispatch ledger — 2026-11-28 (charttools restructure)

Six dispatches, all against `charttools-prototype` / `shared`. Recorded as evidence for
`BONSAI_OPERATIONS.md` §14 (iteration budget) and §16 (when the worker argues).

| # | id | task | calls | time | outcome |
|---|---|---|---|---|---|
| 1 | `deleg_6c7fabe9` | `check_core.mjs` — ids + sync-x | 8 | 41 s | **PASS** 13/13; mutation verified by coordinator |
| 2 | `deleg_9e3b3dcd` | `check_features.mjs` — lines + create + save | 24 | 194 s | TRUNCATED; 37 PASS; **corrected 2 wrong expectations in my brief** |
| 3 | `deleg_7c24d336` | `check_panes.mjs` — helpers + manage + menu | 13 | 158 s | TRUNCATED, no summary; 27 PASS then crashed; coordinator repaired → **70 PASS** |
| 4 | `deleg_882927b9` | `check_remaining.mjs` — toolbar + templates + **wire** | 13 | 319 s | TRUNCATED; **`rm`'d its own file** to escape the write guard → nothing survived |
| 5 | `deleg_4bc180ca` | `check_remaining.mjs` — toolbar + templates (**wire dropped**) | 13 | 117 s | TRUNCATED but **left the file + a correct diagnosis** → coordinator fixed 7 defects → **36 PASS** |
| 6 | `deleg_1a1d9dce` | C1: 363-line emitter → `SectionCfg` + `emit(cfg)` | 13 | 124 s | TRUNCATED before the gate; **both files correct**; coordinator ran the gate → **payload byte-identical** |

## What the numbers say

- **3 modules = death, 2 modules = green.** Dispatches 4 and 5 are the same file: dropping one
  module turned a total loss into a usable partial.
- **Additive + byte-gated scales furthest.** #6 is the biggest task attempted (363 lines) and
  the most successful, because the gate was external and cheap.
- **Truncation is not failure.** #3 and #5 each left something salvageable and a correct
  diagnosis. Checking disk before re-dispatching saved two full cycles.
- **The worker was right 4 times** when it contradicted the brief:
  `removeLine(rec)` signature · `0 lines → 1 placeholder` · `_shared/payload_core.py` path ·
  the zone-caption prose difference.

## Coordinator errors (for the record)
- `output_schema={}` → empty `{}` (facts #156). Omit it.
- Over-wide block boundaries (pre-flight 12 vs 15 lines).
- Asserting `instances[i].chartIndex === i` when `instances[]` keeps insertion order.
- Treating `git show HEAD:` as a byte baseline (CRLF normalisation).
- Blaming the venv for what was `PYTHONPATH` inheritance from Hermes.
