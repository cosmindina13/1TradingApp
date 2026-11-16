## 4. Build order

Seven phases. Each ships something that runs, and each has a command whose output I compare
against a number written down before starting. A phase is done when the command prints the
expected value, not when it "looks right". Nothing before Phase 5 may modify
`replaydata.duckdb` — the section build is zero-risk, the schema work is not, and schema work
that lands before a single chart exists is unverifiable. Paths are relative to repo root
`E:/1TradingApp` (Windows bash). `$DB` is `TradingTools/data/replaydata.duckdb`.

### Phase 1 — Build the 1-2:30pm section (the zero-risk one)

Smallest shippable artifact: `TradingTools/miniend/scripts/1-2:30pm/` with `run_section.py`,
one markdown report and one report surface, modeled on `12-1pm`, window hard-coded to
13:00-14:30 UTC. No schema work, no shared-loader refactor.

First because **90/90 bars on all 17 usable dates** — there is no data risk to discover here,
so any failure is a code failure, and code failures are cheap. Every other phase can burn a
day on a surprise; this one cannot.

```bash
cd "E:/1TradingApp" && python - <<'PY'
import duckdb
con = duckdb.connect("TradingTools/data/replaydata.duckdb", read_only=True)
print(con.execute("""
  SELECT count(DISTINCT CAST(bucket AS DATE)), min(n), max(n) FROM (
    SELECT CAST(bucket AS DATE) d, count(*) n FROM bars_1min
    WHERE instrument='NQ'
      AND CAST(bucket AS TIME) >= TIME '13:00:00'
      AND CAST(bucket AS TIME) <  TIME '14:30:00'
    GROUP BY 1)
""").fetchone())
PY
ls "TradingTools/miniend/scripts/1-2:30pm" && grep -c "13:00" "TradingTools/miniend/scripts/1-2:30pm"/*.md
```

Exit: prints `(17, 90, 90)`, directory exists, report mentions `13:00`. Anything other than
90/90: STOP, the premise of every later phase is wrong.

### Phase 2 — Freeze the global schema as a migration file (no data yet)

Smallest shippable artifact: `TradingTools/data/migrations/001_core.sql` — `CREATE TABLE` with
explicit primary keys for `window_catalog`, `session_windows`, `window_features`, `section_findings`, plus a seed
`INSERT` for the known windows. Creates a fresh `TradingTools/data/schema_dev.duckdb`; never
touches `replaydata.duckdb`. The schema must be reviewable as text before any row exists.

```bash
cd "E:/1TradingApp" && python -c "import duckdb,pathlib; p='TradingTools/data/schema_dev.duckdb'; pathlib.Path(p).unlink(missing_ok=True); c=duckdb.connect(p); c.execute(open('TradingTools/data/migrations/001_core.sql').read()); print(c.execute(\"SELECT count(*) FROM duckdb_tables()\").fetchone()[0])" && duckdb TradingTools/data/schema_dev.duckdb -c "SELECT table_name FROM duckdb_constraints() WHERE constraint_type='PRIMARY KEY' ORDER BY 1"
```

Exit: table count >= 4 and every date-bearing table has a PK covering
`(instrument, trade_date, window_id)` or equivalent. A table without a PK grows
duplicates on the first re-run.

### Phase 3 — PK-keyed upsert ingest, idempotent by construction

Smallest shippable artifact: `TradingTools/miniend/scripts/etl/load_window.py` reading
`TradingTools/data/incoming/<YYYY-MM-DD>/<instrument>_1min_<YYYY-MM-DD>.csv`, normalizing, then
`INSERT ... ON CONFLICT DO UPDATE`. Plus the `window_catalog` seed so a new window is a row
insert, not a code change.

```bash
cd "E:/1TradingApp" && python TradingTools/miniend/scripts/etl/load_window.py --window 09-10am --date 2026-09-10 && duckdb $DB -c "SELECT count(*) FROM bars_1min" > /tmp/a.txt && python TradingTools/miniend/scripts/etl/load_window.py --window 09-10am --date 2026-09-10 && duckdb $DB -c "SELECT count(*) FROM bars_1min" > /tmp/b.txt && diff /tmp/a.txt /tmp/b.txt && echo IDEMPOTENT
```

Exit: prints `IDEMPOTENT`. If the count drifts the upsert is an insert, and the "global
layer" claim from Part 1 is false. This is the most load-bearing command in the plan.

### Phase 4 — One generated export replaces hand-maintained JSON

Smallest shippable artifact: `TradingTools/miniend/scripts/etl/export_slice.py` writing
`state/slices/<section>__<date>.json` from `bars_1min`, plus a `manifest.json` that is
generated and never hand-edited. No page consumes it yet.

```bash
cd "E:/1TradingApp" && python TradingTools/miniend/scripts/etl/export_slice.py --section 1-2:30pm --date 2026-09-10 && ls -l "state/slices/1-2:30pm__2026-09-10.json" && python -c "import json; print(len(json.load(open('state/slices/1-2:30pm__2026-09-10.json'))['bars']))"
```

Exit: prints `90`. 91 means the end bound is inclusive (`<= 14:30` instead of `< 14:30`) —
the classic off-by-one and the one that quietly poisons every downstream count.

### Phase 5 — The renderer: one page, one section, one day

Smallest shippable artifact: one static HTML file, inline JSON for exactly one date, vanilla
JS/Canvas, shared vertical-line model, measurements in TICKS (NQ = 0.25 points/tick). One day
proves the transform; multiple days only prove layout, so multi-day waits.

```bash
cd "E:/1TradingApp" && f="state/pages/1-2:30pm.html" && test -f "$f" && grep -c "TICKS_PER_POINT" "$f" && grep -c "fetch(" "$f"; echo "size=$(wc -c < "$f")"
```

Exit: `TICKS_PER_POINT` present, `fetch(` count `0`, size <= 250000. A `fetch()` here is a
regression, not an improvement; if a fallback is ever added it goes behind a flag and this
check becomes `== 1` with a comment explaining why.

### Phase 6 — Stacked per-day panes, shared line model, saved-state handshake

Smallest shippable artifact: same page extended to N days stacked vertically, one shared
vertical-line model across panes, `state/chart_state.json` written on interaction, and
line-template files the agent can read back with no screenshot.

```bash
cd "E:/1TradingApp" && python -c "import json; print(sorted(json.load(open('state/chart_state.json')).keys()))" && grep -c "selected_template" "state/chart_state.json" && ls "TradingTools/miniend/scripts/Restructure 2.0/templates" | wc -l
```

Exit: JSON parses, contains `selected_template`, templates directory non-empty. If it will not
round-trip through `json.load`, the read-back contract from Part 2 is decorative.

### Phase 7 — Scale rehearsal: 40 dates, then decide

Smallest shippable artifact: a synthetic fan-out of the 17 dates to 40 (shifted dates, rows
marked `synthetic=true`) and a rebuilt page set. Ships no feature — ships two numbers: bytes
per page and seconds to rebuild.

```bash
cd "E:/1TradingApp" && python TradingTools/miniend/scripts/etl/rehearse_scale.py --dates 40 && ls state/pages/*.html | wc -l && du -sh state/pages && time python TradingTools/miniend/scripts/etl/export_slice.py --all
```

Exit: 40 dates of pages, `du -sh` under 50 MB, full export under 90 s. Any single page past
250 KB means the inline-slice decision from Part 2 must be revisited *before* the human has
40 days of habit built on it.

## 5. Where I disagree with prior art

Agreements, one line each:

- **RESTRUCTURE_2_0_PLAN.md — "Track 1: Build Section 1-2:30pm"**: agree, and it goes first;
  90/90 coverage is measured, not hoped for.
- **RESTRUCTURE_2_0_PLAN.md — "Track 2: Global Data Layer (Phases 1-2)"**: agree with the
  destination, disagree on the route (below).
- **VARIANT2_PLAN.md — "1. Technology Proposal" / "Why pure HTML/JS"**: agree. No server, no
  build step, one file you double-click is correct for one human analyst.
- **VARIANT2_PLAN.md — "5. Most Difficult Parts" difficulty 1 (syncing vertical lines)**:
  agree it is the hard part, disagree that it is hard *in itself* — it is one shared model.
- **VARIANT2_PLAN.md — ticks, not dollars**: agree, and it must be enforced in code, not
  convention (the Phase 5 `TICKS_PER_POINT` check).

Disagreements, each with what the prior art says, what I do, and the failure it prevents:

**1. "What already exists (no new infrastructure needed)" — VARIANT2_PLAN.md §2.**
Says the JSON files plus `market_features_30m` are enough. I build a real schema with explicit
primary keys, `window_catalog`, and a migration file before any page renders. Why:
`market_features_30m` is 255 rows / 17 dates with only `volume_total`, `net_points`,
`range_points`, `path_points`, `efficiency` — **no OHLC, no per-minute**. A chart off that
table is five aggregates cosplaying as a price chart. "No new infrastructure" holds only if
you never need a price; you do.

**2. Pure HTML/JS with a `fetch()` fallback — VARIANT2_PLAN.md §1 "Fallback if `fetch()` from
`file://` is blocked".**
Says keep a fetch fallback for blocked local reads. I inline the slice, hard-fail the build on
any `fetch(`, and make the *exporter* the fallback path. Why: two data paths means two bug
surfaces and a `file://` path that fails differently in every browser. Failure prevented: the
human double-clicks the page on a locked-down machine, gets a blank chart, and concludes the
tool is broken — while the agent's HTTP-based headless check passed.

**3. Inline-all-data per page — the <=250 KB budget treated as a target, not a ceiling.**
Says inline the slice, <=250 KB. I make 250 KB a build-time gate that fails the export, and
shrink the slice before shrinking the day count. Why: 294 JSON files / 9.6 MB already exist,
182 of them inside `09-10am_open` alone, scattered as
`event_data/normalized/<event>/<YYYY-MM-DD>.json` (20 dates x 8+ events). "Inline everything"
is 9.6 MB on one page — 38x the budget. Failure prevented: a page loading in 200 ms at day 17
and 8 s at day 40, discovered only after the habit is built.

**4. Variant 1 (all sections stacked) vs Variant 2 — RESTRUCTURE_2_0_PLAN.md "Track 3: HTML
Analysis Tool (HTML Steps 0-1)".**
Says pick one of two variants; Variant 1 stacks all sections on one page. I ship Variant 2 as
the product and Variant 1 only as a script-generated diagnostic page, never hand-edited. Why:
in Variant 1 a vertical line means "same clock time" across panes with *different windows* —
09:00 in the 09-10am pane and 09:00 in the 1-2:30pm pane are different events. Failure
prevented: a measurement between two lines that compares two different sessions and reports a
plausible, wrong tick count.

**5. Phased plan ordering — VARIANT2_PLAN.md §6 (MVP -> vertical lines -> measurement ->
section selector).**
I order: section build -> schema -> idempotent ingest -> export -> renderer -> stacked panes ->
scale rehearsal, with the section selector second-to-last, not last. Why: the prior order puts
a measurement UI on data whose idempotency was never tested. Failure prevented: the human
measures three days, the second ETL run double-inserts, and every one of those measurements
quietly doubles. Numbers that were wrong yesterday are worse than numbers that were missing.

**6. Section directories owning their own per-day JSON — VARIANT2_PLAN.md §2 "Data format per
day (suggested)".**
I demote `event_data/normalized/**` to input-only; the export writes
`state/slices/<section>__<date>.json` from DuckDB and section directories keep zero data
files. Why: 294 files with no single owner become six dialects of the same date by month
three. Failure prevented: one section tool diverging from the global schema and producing a
subtly wrong chart for exactly one window — a bug that survives review because it looks like
the others.

**7. Day-selection state and time-axis alignment as "most difficult" — VARIANT2_PLAN.md §5
difficulties 3 and 4.**
I treat both as settled design: one `timeToX(t)` derived from `window_catalog` bounds, one
`state/chart_state.json`. Roughly 20 lines total; neither is a research problem. They are hard
only if each pane owns its own axis and its own selection state — centralize the transform
and the difficulty is deleted rather than solved. Failure prevented: six panes with six
slightly different x-scales where a line at 13:45 lands 4 px off in pane 3 and every
measurement silently absorbs the error.

## 6. Risks, open questions, what I would verify first

Phases 1-5 are low risk because they are gated by numbers. Phases 6-7 hold the assumptions,
and most of them are assumptions about *the human*, not the code. Each row: the assumption I
cannot verify from here, and the cheapest experiment that kills it.

| # | Risk | Unverifiable assumption | Cheapest falsifying experiment | Cost |
|---|---|---|---|---|
| 1 | 30-50 day scale | Page bytes grow sub-linearly past 17 dates | `python TradingTools/miniend/scripts/etl/rehearse_scale.py --dates 40` then `du -sh state/pages` and `ls -l state/pages/*.html \| sort -k5 -n \| tail -3`; largest page > 250 KB kills inline slicing | ~30 min |
| 2 | DuckDB single-writer contention | The human's tool and my ETL never write at the same instant | Run `duckdb $DB -c "SELECT count(*) FROM bars_1min"` while their replay export is mid-write; a lock error is the answer. Also `ls -l TradingTools/data/*.wal` | 5 min |
| 3 | `file://` payload limits | 250 KB inline + canvas draws instantly in their real browser | Open the Phase 5 page by double-click (not `http://`) in Edge; chart must draw with `grep -c "fetch(" == 0`. Their default browser is not mine | 10 min |
| 4 | Human uses saved state instead of eyeballing | `state/chart_state.json` actually gets written and read | Stamp `last_modified` on every write; after one real session run `ls -l --time-style=full-iso state/chart_state.json` and compare to their stated session time. No stamp = the handshake is theatre | 1 session |
| 5 | Tick-vs-dollar unit errors | Every surface reports ticks, none silently reports points | `grep -rn "points" state/pages/ \| grep -v "TICKS_PER_POINT"`; any hit that renders a human-visible number is a defect. `net_points`/`range_points` are points, so a join across `market_features_30m` is the likely leak | 15 min |
| 6 | Rollover dates | Excluding 07-31/08-05/08-11 is a rule, not a manual skip | `duckdb $DB -c "SELECT count(*) FROM bars_1min WHERE instrument='NQ' AND CAST(bucket AS DATE) IN (DATE '2026-07-31', DATE '2026-08-05', DATE '2026-08-11')"`; non-zero means "no session" is a judgment baked into code that pretends to be data | 5 min |
| 7 | Section tool diverges from global schema | Six section dirs will not each invent a slice format | `grep -rl "json.load" TradingTools/miniend/scripts --include=*.py \| wc -l` and `ls TradingTools/miniend/scripts/*/event_data/manifest.json \| wc -l`; more than one raw-JSON loader is the divergence already starting | 10 min |
| 8 | Off-by-one window boundary | `13:00-14:30` means 90 bars, not 91 | Phase 4 acceptance on `2026-09-10`; 91 means the end bound is inclusive | 2 min |
| 9 | Spec drift between section builds | The first report's shape is the shape all six keep | `diff <(grep -o "^# .*" "TradingTools/miniend/scripts/12-1pm"/*.md) <(grep -o "^# .*" "TradingTools/miniend/scripts/1-2:30pm"/*.md)`; a diff now beats six bespoke formats | 10 min |

**Verify before writing any of Phases 2-5, in this order:**

1. **The window boundary.** `< 14:30:00` vs `<= 14:30:00` decides whether every count in this
   proposal is 90 or 91. One query, and it invalidates every acceptance number downstream.
2. **That `replaydata.duckdb` is writable by me.** Read-only access is proven; write access is
   not — that is exactly why Phase 2 targets `schema_dev.duckdb`. `ls -l
   TradingTools/data/replaydata.duckdb` plus one `CREATE TABLE ... AS SELECT` against a copy
   answers it in a minute.
3. **Whether the human's workflow is "look at the chart" or "read the numbers."** If the
   chart, Phases 4 and 6 are the product and `chart_state.json` is a nice-to-have; if the
   numbers, the renderer is decoration and the export is the deliverable. I have been assuming
   the chart. It is the largest unverified assumption here and no command can settle it — ask
   before Phase 5, not after Phase 7.
4. **The dates.** `bars_1min` has 19,161 rows, max bucket `2026-09-15 23:59`, but only 17 of
   20 dates carry a session. Any code treating a dateless session as an error fails on those
   three forever; the exclusion rule belongs in `window_catalog`, not in a comment.
