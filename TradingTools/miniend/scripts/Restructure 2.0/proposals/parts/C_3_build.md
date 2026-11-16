## 4. Build order

One ordering rule, applied without exception: **each phase retires exactly one risk and
leaves on disk a file a stranger can `ls`.** A phase whose acceptance command proves
something other than its own claim is worse than no phase - it buys false confidence at the
price of a measurement. UTC everywhere; ticks, never dollars.

**Phase 1 - `windows` exists, half-open by construction.**
Retires "a window is a directory". `010_windows.sql` creates `windows(window_id, name,
start_min, end_min, spec_version, retired_at)` with the invariant `start_min < end_min` and
the interval **half-open `[start_min, end_min)`**, so 13:00-14:30 is exactly 90 minutes.

    duckdb data/replaydata.duckdb -c "SELECT count(*) FROM windows;"   # 1530 = 17 x 90

1530 is the number that proves half-open: 17 usable dates x 90. The closed-interval bug is
written into the file as a comment so it is named once and never rediscovered - the same
predicate spelled `BETWEEN 780 AND 870` returns **1547 = 17 x 91**, one extra minute on every
date. 1530 ships; 1547 is the warning, not a second table. A day is a row in `sessions`, a
window is a row here, and neither is a folder.

**Phase 2 - `1-2:30pm_open/` is born on the layer, with no `event_data/`.**
Retires "a new section needs its own JSON tree". The sixth section is a `windows` row plus a
generated shell that reads `bars_1min` through a `section_views` filter. It is born with the
hereditary defect *absent*, not fixed later: 13:00-14:30 UTC already has 90/90 bars on all 17
usable dates, so the section has data on day one and zero files to import.

    find "1-2:30pm_open" -name '*.json' | wc -l        # 0
    grep -c '<h2' "1-2:30pm_open/reports/1-2:30pm.html" # 8

**Why Phase 2 is not Phase 1.** Phase 1 proves the store refuses a double-insert; Phase 2
proves a section is a *view*, not an owner. If these were one phase, the acceptance could pass
on the schema while the section still wrote `event_data/`, which is exactly how `09-10am_open`
reached 182 JSON files. Separating them makes the duplication unreachable rather than
unlikely.

**Phase 3 - the on-screen state contract, before any line is drawn.**
Retires "the agent cannot tell which days carry lines". Ordered here, not later, because line
drawing is meaningless until the tool can state its own visible set. Per D3 the browser writes
**`state/inbox/<section>__<YYYYMMDDTHHMMSSZ>__<hash8>.json`** - never a single "current" file,
which `file://` downloads cannot keep single (the `(1)`, `(2)` suffix is unavoidable). The
agent reads the newest file **whose `hash8` matches the payload it shipped** and refuses
anything else as `STALE_STATE`. Templates live at `Restructure 2.0/templates/<slug>.json`
(D4) and are loaded via `<input type="file">`, saved via `Blob` + `<a download>`.

    # fixture: a known visible set of 5 dates, hash8 = sha256(payload rev)[:8]
    python -c "import glob,json,os; f=max(glob.glob('state/inbox/*.json'), key=os.path.getmtime); d=json.load(open(f)); print(len(d['visible_days'])); assert f.split('__')[-1][:8]==d['payload_hash8']"
    # expected: 5  (then the assert passes silently)

Acceptance is that printed `5` plus the hash8 assert - a number, not a claim. A stale drop
prints `STALE_STATE` and exits non-zero.

**Phase 4 - one stacked overlay that loads by classic `<script src>` (D1, D2).**
Retires the single-file problem. Emit `analysis/reports/<section>.html` shell (<= 200 KB),
`<section>.manifest.js` (`window.__MANIFEST`), and one `days/<YYYY-MM-DD>.js` per loaded day
(`window.__DAYS["<date>"]`), injected in manifest order. Bars go on a per-pane `<canvas>`; lines,
labels and measurement handles go on **one `<svg>` overlay per pane-stack**, picked through
`pointer-events` - no canvas hit-testing, no per-pane pixel arithmetic. `fetch()` and
`type="module"` are both blocked under `file://`; a classic script is neither, so the page
works on a double-click and HTML size stays O(1) while cost is O(days loaded).

    grep -c '<script src="days/' reports/<section>.html   # 5 for a 5-day view
    wc -c reports/days/*.js                               # each < 20000
    wc -c reports/<section>.html                          # < 200000
    grep -c 'fetch(' reports/<section>.html               # 0

4.9 MB (`section_overlay_2026-09-15_avgvol.html`) is the **reference ceiling**: the blob is what
one file costs when history is inlined. Its 50 KB sibling is the shape we keep.

**Phase 5 - a second consumer kills the blob.**
Retires "the big overlay is the only view that answers the question". Once the shell + sidecars
serve both the human and the agent, the accumulated file has no reader, and deleting it is a
deletion, not a migration. Acceptance is absence:

    find . -type f -size +1M | wc -l    # 0

**Phase 6 - the 294 JSON files: falsify the regeneration, then delete (D5).**
The tree is a **dead export**, not a migration input. No `section_views` import of bars, no
per-file mapping, and no table named after a section.
(a) record `sha256` over sorted `path:content` of all 294 files **before touching anything** -
that checksum is the only falsifier we get; (b) stop the ETL emitting the tree and add
`--export-json` as its only writer; (c) regenerate `event_data/normalized/**` from `bars_1min` +
`windows` and diff per-`(event,date)` rows into `section_views`; (d) acceptance: the
regeneration **reproduces the recorded checksum** on dates whose detector is declarative, and
every file that fails becomes a listed `section_views` row with a `reason` - the failures are
the deliverable, not an error; (e) only then `git rm -r` the tree.

    sha256sum $(find event_data/normalized -name '*.json' | sort) | sha256sum   # recorded first
    # post-regeneration: same digest, or the diff list is the output

**Phase 7 - 45-day rehearsal in a Temp directory.**
Retires "it works at 5 days". Build the whole view into `$TEMP/rehearsal/` and accept
`(45, 0)` - 45 day sidecars written, 0 files over 1 MB - proving the 40-date ceiling A
discovered by breaking is here designed and passed.

## 5. Where I disagree with prior art

- **`RESTRUCTURE_2_0_PLAN.md` makes the section the storage unit.** Every section owns
  `event_data/normalized/**`; that is how 294 files and 9.6 MB appear, 182 of them inside
  `09-10am_open` alone. A section owns *interpretation rows* (`section_views`), and the layer
  owns every number derivable from a bar.
- **`RESTRUCTURE_2_0_PLAN.md` ships one accumulated overlay per section.** The 4.9 MB
  `section_overlay_2026-09-15_avgvol.html` beside its 50 KB sibling is not a size incident, it
  is O(history) delivery: every future date rewrites the same file. It is replaced by a shell
  plus one sidecar per loaded day.
- **`VARIANT2_PLAN.md` answers growth with another precomputed artifact.** Each new axis -
  variant, average-volume baseline, date range - becomes another rendered file to regenerate in
  full. One shell with a manifest key per axis is the same feature at O(days), and it makes the
  variant a row, not a build.
- **`VARIANT2_PLAN.md` leaves the browser with no read-back path.** Static HTML over `file://`
  with no state contract means the agent's only input is what the human retypes; the page is a
  screenshot with extra steps. Phase 3 exists because the agent has no screen.
- **Delivery: not one inline payload, and not `fetch()`.** Inline dies arithmetically - 90 bars
  x ~70 B = 6.3 KB/day, so 39 days fit A's 250 KB gate and day 40 does not. `fetch()` of a
  sibling JSON is "commonly blocked" under `file://` by B's own admission, and an untested load
  path is not a design. Ship the shell + classic-script sidecars: `fetch` is the thing that dies
  on a double-click, so it is never on the load path. Keep `python -m http.server` as a
  debugging contingency only - never a delivery mode the user must start.

## 6. Risks, open questions, what I would verify first

### Unverifiable assumptions

- **Sub-minute truth does not exist.** `bars_1min` is minute buckets, so every detector extremum
  carries `±60s`. Falsifier: the `information_schema` check for a sub-minute column in
  `bars_1min` expecting **0** columns; if 0 and we still print a bare timestamp, we are lying
  about precision.
- **17 usable dates is enough to see dispersion.** The 292-file spread is measured on 20 dates;
  only 17 carry sessions. Falsifier: recompute the per-`(event,date)` interpretation over the 8
  densest dates and over all 17 - if the ordering or sign flips, 17 is not a sample.
- **The 4.9 MB blob is a size problem, not an information problem.** Falsifier: distinct
  line/measurement records per KB. If density is flat, the blob is redundant and deleting it
  loses nothing; if it is dense, one sidecar per day still holds it.
- **Thresholds are section-scoped.** Falsifier: rerun one detector with a single global
  threshold across all five sections and diff the hits; overlap means the section-scoped
  parameter is decoration.
- **The human handshake happens.** The user double-clicks the HTML, drags lines, clicks save.
  There is no screen to check (fact 10); a session with no new file in `state/inbox/` means the
  handshake failed, not that the tool was idle.
- **Classic scripts load under `file://`.** That is why Phase 4 loads by classic `<script src>`
  and never fetches - and it is an assumption until one double-click on a clean profile proves
  it.

### Open questions, each with a deadline and a fallback

1. **Does 45 x 20 KB of classic scripts load without a visible stall?** Classic scripts are
   synchronous. Deadline: Phase 4. Fallback: inject a sidecar only when its pane is first
   scrolled into view - still `<script src>`, still no module, still no fetch.
2. **Is 200 KB a real ceiling or A's 250 KB minus headroom?** Deadline: Phase 4. Fallback: keep
   it as a hard build failure and push any growth into the manifest sidecar; the number is a
   gate we measured, not a number we inherited.
3. **What fraction of the 294 files is declarative?** That is the difference between Phase 6(d)
   reproducing 80% and reproducing 20%. Deadline: before Phase 6(a). Fallback: below 50%, do not
   `git rm` - keep the tree read-only with `--export-json` off and the checksum unmet on the record.
4. **What is the section called: `1-2pm_open`, `1-2:30pm_open`, or `1-3pm_open`?** `dir_name` is
   registry data in `windows`, so the name must never be a literal in code. Deadline: Phase 2
   ships `1-2:30pm_open` (the window with 90/90 bars). Fallback: a rename is one `windows` row
   plus one directory move; acceptance is `grep -rn '1-2:30pm' --include=*.py` returning 0.
5. **Does the state drop survive the `(1)`, `(2)` suffix?** Deadline: Phase 3. Fallback: the
   timestamp plus `hash8` in the filename makes duplicates parseable, so pick max mtime among
   hash-matched files and refuse if two entries share a `rev`.

### What I would verify first

1. **Phase 1's 1530 - and the 1547.** One query each; if 1530 fails, every time range downstream
   is off by a minute and no chart will show it.
2. **Phase 6(a)'s checksum, before any file moves.** `sha256` over sorted `path:content` of the 294
   files. This is the only falsifiable record of what the tree currently *means*; take it first or
   the regeneration is unfalsifiable.
3. **Phase 3's fixture.** 5 dates in `visible_days`, hash8 asserted, one stale file refused. Costs a
   minute; it is the entire agent-to-browser contract.
4. **Phase 4's four greps/wc's.** `fetch(` -> 0 and `<script src="days/` -> 5 are the two that
   separate a working double-click from a page that renders nothing under `file://`.
5. **One real double-click on a clean profile.** No command proves it; it is the only test that
   exercises the origin the user actually has.
6. **Phase 7's `(45, 0)` in a Temp dir.** Cheap, throwaway, and the only honest ceiling test.
