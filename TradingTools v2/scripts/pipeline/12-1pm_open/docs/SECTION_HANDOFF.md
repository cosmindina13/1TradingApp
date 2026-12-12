# SECTION HANDOFF — `12-1pm_open`

**What a new maintainer must not break.** Written 2026-11-10 (Phase 1), built on the Phase 0
audit (`docs/PHASE0_LOCAL_TOOL_AUDIT.md`). Every line below was re-checked against the source
during Phase 1; where Phase 0 and the code disagreed, the code is quoted.

**Time basis:** UTC, taken literally. **Instrument:** NQ. **Data:** `replaydata.duckdb`, `bars_1min`.
**Population:** 17 usable sessions of 20 candidates. 2026-07-31 / 08-05 / 08-11 are rollover days
with NO_DATA — **excluded, never "missing"**.

---

## 1. The one command

```bash
V="E:/1TradingApp/.venv/Scripts/python.exe"
cd E:/1TradingApp/TradingTools/miniend/scripts/12-1pm_open
"$V" run_section.py --check        # verify only, writes nothing, exit 2 on drift
"$V" run_section.py                # full rebuild + reports + check
"$V" run_section.py --date 2026-08-18
```

`run_section.py` is the only entrypoint (`run_section.py:160-166`). It writes no file; it calls each
stage's `main()` in process (`:76-106`) and then verifies evidence (`:109-156`).

## 2. Both stage tools now have real argparse

`pipelines/run_events.py` and `pipelines/run_major_moves.py` take `--date` (repeatable),
`--window`, `--db` and `--out` (measured: argparse in run_events = **True**, in run_major_moves = **True**).
The old `args = [a for a in sys.argv[1:] if not a.startswith("--")]` filter is gone, so
`--help` no longer triggers a silent full rescan, and `--h` no longer becomes a date.

`run_section.py --help` remains the safe way to see the section's own flags.

## 3. Two detectors, two scan windows

| Tool | Scan | Section it gates on |
|---|---|---|
| `run_events.py:62` | `710,790` = **11:50–13:10** | `:64` `720,780` |
| `run_major_moves.py:59` | `700,780` = **11:40–13:00** | `:60` `720,780` |

They disagree by 20 minutes at the tail **on purpose** (the events study needs a 13:10 tail, the
moves study needs a 11:40 lead-in) but the constants are unrelated literals. Do not "unify" them
without deciding which study loses its context.

The moves tool selects **5 columns, no volume** (`run_major_moves.py:93`) and says so
(`:472` "Pure price geometry"). Any volume idea belongs to the events tool or a new pipeline.

## 4. `--date` routing

`run_section.py` now passes `--date X` to both stages, so
both stages narrow together.

Both stages write **dated** artifacts for a dated run (`12-1pm_events_<stamp>.md`,
`reports/event_1200_events_<stamp>.json`), so a single-day run can never overwrite the
17-session artifact. That was the Step 2 landmine and it is closed.

## 5. Don't break these measurements

- **`REVERSAL_SUCCESS` thresholds the SIDE hold, not the level hold** (`docs/EVENT_INVENTORY.md:51-68`).
  Conflating them read 0/17 on every session.
- **The recovery side comes from the leg, not the touch bar** — deriving it from the touch bar counts
  a rally backwards (`:65-68`).
- **There is no 12:30 gate, and there must not be one.** Two definitions both read 0/17 in opposite
  directions (`docs/EVENT_INVENTORY.md:72-92`; `run_section.py:12-15`). It is a distribution, never a judgement.
- **`HOLD_MIN = 15` is a user decision** (`run_events.py:75`), not an estimate. Do not retune it.
- **Containment is still an absolute-point band** (`shared/returns.py:187`), so it is not comparable
  across a quiet and a violent session. Do not call a quiet day "undecided".

## 6. Known naming defect — do not propagate it

**Corrected 2026-11-12.** The defect is narrower than this section first claimed: `README.md` and
`docs/EVENT_INVENTORY.md` no longer cite it (they say `structural_break_delay_bars`, fixed 2026-11-11);
the only surviving live citation is the heading `FUTURE_UPDATES.md` §2.1, which is a historical
entry name and is left as-is deliberately. The field itself is `structural_break_delay_bars` at
`pipelines/run_events.py:313`. `docs/EVENT_INVENTORY.md` and No such
name exists in the code. The field is **`structural_break_delay_bars`** (`run_events.py:322`), computed
from `smc_events` structures (`:291-306`). ~~`shared/smc_structure.py`~~ is **imported nowhere** in this
section — the only hit is the prose sentence at `run_major_moves.py:468` ("that is the next tool, not
this one"), so any claim that BOS/CHOCH is "wired in" is false.

## 7. Status of the spikes question

There is **no** spike-measurement report here, unlike `09-10am_open`, `10-11am_open` and `07-09am_open`.
Volume is a displayed census column only (`run_events.py:97,624-640`). See
`docs/PHASE0_LOCAL_TOOL_AUDIT.md` §3 before promising one.

**Decision (Phase 1, `docs/PHASE1_TOOL_VERDICTS.md` §7): NOT approved.** The block-6 premise — that
this section already has Event 7 via `shared/consumption.detect_event7` — is **false**: the module is
imported nowhere (one docstring hit, `run_major_moves.py:470`), and the section's consumption
equivalent is the local `_conclude` (`:104`). The recipe, if it is ever approved, is §8 of that file.

## 8. Storage contract

> Normalized per-session JSON is the **authority**. Markdown is generated
> output and must never be hand-edited.

`reports/event_1200_events.json` and `reports/event_1200_major_moves.json` are the authority; both are
17-date-key dicts. `12-1pm_events.md` / `12-1pm_moves.md` are regenerated from them.

<!-- doc-ref-status: live -->
## Dead reference status

Generated by `tools/apply_doc_ref_status.py`. These referenced files no longer exist.

| reference | status |
|---|---|
| `shared/smc_structure.py` | retired in `c77d549` (2026-11-19) |
