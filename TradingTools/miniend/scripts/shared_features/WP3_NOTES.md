# WP3_NOTES — coverage as its own module (`shared_features/coverage.py`)

**WP-3 of `shared_features/PLAN.md`.** Coverage produces **data + an exit code**,
never a Markdown table.

## What the module owns vs what stays a renderer concern

**Owned here (measure + gate):**

- `measure(conn, windows=DEFAULT_WINDOWS_30M, instrument="NQ")` → one payload dict:
  `config` (window list as `[name, start, end]`, `expected_bars_per_session`,
  `completeness_rule`, `rollover_excluded`, `instrument`), `population` (the
  provenance dict from `shared.population.usable_sessions`, plus a `rule` string
  restating it), `per_window` (one row per window), `totals`.
- `gate(payload)` → `list[str]` of problems; empty list == pass.
- `main()` → plain-text summary (one compact line per window, counts with
  denominators, plus one totals line) and an exit code.
- Generalisation to **any** window list: windows come in as data; nothing in the
  module hardcodes the 4 or the 15.

**Renderer concern (WP-5, NOT here):** any Markdown table, any `|` pipe, any
`.md` output, any prose reading of the numbers. Table C of the old section
renderer is a *gate*, so it moved into this module as data; the *page* around it
stays a renderer's job.

**Not this WP either:** writing `section_findings`. That is WP-4's coverage
stage. `--sql` prints the reader's query and says so in the SQL comment; this
module is read-only (`duckdb.connect(..., read_only=True)`) and writes no DuckDB
and no file.

## The exit-code contract

| command | what it does | exit |
|---|---|---|
| `python -m shared_features.coverage` | measure + per-window summary + totals line | 0 pass / 2 fail |
| `python -m shared_features.coverage --check` | measure + gate only, nothing written anywhere | 0 pass / 2 fail |
| `python -m shared_features.coverage --sql` | print the reader's `section_findings` query | 0 |
| `python -m shared_features.coverage --json` | dump the payload as JSON on stdout (gate speaks through the exit code only) | 0 pass / 2 fail |

Matches `07-09am_open/pipelines/coverage_check.py`'s contract: **exit 2 on
failure, exit 0 on pass.** `--check` prints `[coverage] OK -- …` on pass and one
`[coverage] FAIL <problem>` line per problem on failure.

`gate()` fails on exactly: no sessions in the population; any window not
`COMPLETE`; any missing bars; any duplicate bars;
`observed_bars != sessions × expected_bars` (totals and per-window); a window
with **zero** expected bars — a zero denominator is a **BLANK**, never a silent
pass or a `0` rate.

## The population rule, and why the 3 rollover days are excluded, not "missing"

`usable_sessions(conn, "bars_1min", instrument, window_utc=(07:00, 14:30),
min_bars=450)`:

- `window_utc = (first window start, last window end)` = **07:00..14:30** — the
  half-open span of the grid.
- `min_bars = total expected bars across the grid` = 15 × 30 = **450** — a date
  with a short session is dropped as `excluded_incomplete`, never counted as
  missing bars.

The provenance dict records `window_utc`, `min_bars`, `excluded_rollover`,
`excluded_incomplete`, `n_sessions`, `first`, `last` and the `rule` sentence, so
a reader always sees **why** a date is in the denominator.

The 3 rollover days (`2026-07-31`, `2026-08-05`, `2026-08-11`, from
`shared.population.ROLLOVER_SESSIONS`) roll past 00:00 and contain **no
intraday NQ session at all** — they are not sessions for this measurement, so
they are excluded *before* the completeness rule and never reach the
missing-bars count. Counting them as missing would report 450 "missing" bars per
window for data that was never supposed to exist; a silently inflated
denominator is the same lie as a silently deflated one. Rollover days are named
in `population.excluded_rollover` — excluded, visible, never folded into
`missing_bars`.

## The per-window grain

`per_window` has **one row per window** (15 rows for the default grid), not one
row per (window, session) (that would be 255). Per row:

- `expected_bars` — bars one session owes in this window (30 for a 30-minute
  half-open window, from `shared.coverage.expected_timestamps`).
- `sessions` — population size (17 today).
- `expected_total = sessions × expected_bars` — the denominator (510).
- `observed_bars` — actual `bars_1min` rows in that half-open window across the
  population.
- `missing_bars` / `duplicate_bars` — summed from
  `shared.coverage.coverage(rows, day, start, end)` called **per (window,
  session)**; the atom stays the only answer to "was this session complete".
- `status` — `COMPLETE` only if every session's atom status is `COMPLETE` and
  the aggregates agree; `MISSING` if observed is 0; else `PARTIAL`.

## The denominators

- per window: `expected_total = sessions × expected_bars` = 17 × 30 = **510**.
- totals: `expected_bars = Σ expected_total` = 15 × 510 = **7650** =
  `sessions × config.expected_bars_per_session` (17 × 450).
- Every printed rate carries its denominator (`510/510`, `7650/7650`). A zero
  denominator prints as a gate failure (BLANK), never `0`.

## Example run output (self-check, 2026-11-22)

```
$ cd "E:/1TradingApp/TradingTools/miniend/scripts"
$ "E:/1TradingApp/.venv/Scripts/python.exe" -m shared_features.coverage --check ; echo "exit=$?"
[coverage] OK -- 15 windows, 17 sessions, 7650/7650 bars, 0 missing, 0 duplicate
exit=0

$ "E:/1TradingApp/.venv/Scripts/python.exe" -m shared_features.coverage ; echo "exit=$?"
07:00_07:30  COMPLETE  observed 510/510  missing 0  duplicate 0  (17 sessions x 30 bars)
07:30_08:00  COMPLETE  observed 510/510  missing 0  duplicate 0  (17 sessions x 30 bars)
08:00_08:30  COMPLETE  observed 510/510  missing 0  duplicate 0  (17 sessions x 30 bars)
08:30_09:00  COMPLETE  observed 510/510  missing 0  duplicate 0  (17 sessions x 30 bars)
09:00_09:30  COMPLETE  observed 510/510  missing 0  duplicate 0  (17 sessions x 30 bars)
09:30_10:00  COMPLETE  observed 510/510  missing 0  duplicate 0  (17 sessions x 30 bars)
10:00_10:30  COMPLETE  observed 510/510  missing 0  duplicate 0  (17 sessions x 30 bars)
10:30_11:00  COMPLETE  observed 510/510  missing 0  duplicate 0  (17 sessions x 30 bars)
11:00_11:30  COMPLETE  observed 510/510  missing 0  duplicate 0  (17 sessions x 30 bars)
11:30_12:00  COMPLETE  observed 510/510  missing 0  duplicate 0  (17 sessions x 30 bars)
12:00_12:30  COMPLETE  observed 510/510  missing 0  duplicate 0  (17 sessions x 30 bars)
12:30_13:00  COMPLETE  observed 510/510  missing 0  duplicate 0  (17 sessions x 30 bars)
13:00_13:30  COMPLETE  observed 510/510  missing 0  duplicate 0  (17 sessions x 30 bars)
13:30_14:00  COMPLETE  observed 510/510  missing 0  duplicate 0  (17 sessions x 30 bars)
14:00_14:30  COMPLETE  observed 510/510  missing 0  duplicate 0  (17 sessions x 30 bars)
totals  15 windows  17 sessions  observed 7650/7650  missing 0  duplicate 0  COMPLETE
exit=0
```

All 15 windows × 17 sessions × 30 bars are present in the DB; the gate passes
today with no papering-over.
