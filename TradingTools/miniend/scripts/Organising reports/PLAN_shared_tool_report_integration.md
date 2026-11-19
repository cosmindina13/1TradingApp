# Plan — shared-tool report integration (one .md per tool, per section)

**Status:** PROPOSAL · **Date:** 2026-11-19 · **Owner:** coordinator
**Reusable:** YES — step 1–8 is the same procedure for every section. This file is
the playbook; per-section checklists are appended at the bottom as they are done.

---

## 1. The goal, in one sentence

Every shared tool that can produce a report should produce **one `.md` of its own in
each section**, written in the flattened `A · B · C` style, so a reader can open
`reports/<tool>.md` and see everything that tool measures for this section —
instead of the tool's output being trapped inside one section's bespoke report.

**Not** the goal: force a tool to report on events that do not exist in the window.
If a tool's model does not apply here, it gets no file. Say so, do not fake it.

---

## 2. The pattern we are copying (verified, do not re-derive)

`11-12am_open` already does this — 6 reports, one per tool, wired through
`run_section.py`:

| key | stage | outputs |
|---|---|---|
| `opening` | `measure_four_directions.py` | `event_1100_opening.{json,md}` |
| `consumption` | `run_consumption.py` | `event_1100_consumption.{json,md}` |
| `structures` | `run_structures.py` | `event_1100_structures.{json,md}` |
| `smc` | `run_smc.py` | `event_1100_smc.{json,md}` |
| `ladder` | `run_pilot.py` | `event_1100_ladder.json` |
| `ladder_ab` | `run_ab.py` | `event_1100_ladder_vs_pivots.md` |

The contract that makes it work (`run_section.py:55-93`):

```python
STAGES = {key: (module_path, human_label, [outputs it owns])}
EVIDENCE = sorted({json outputs})        # for the freshness gate
REPORTS  = sorted({md outputs})          # for the completeness gate
COMPOSED = {md: renderer_path}           # md built by a composer, not the stage
```

**That is the whole mechanism.** A new tool report = one `STAGES` entry + one
renderer in `renderers/`.

### The report shape to flatten to

`07-09am_large_event_french_market_v4.md` is the reference (rebuilt 2026-11-19):
sections lettered `A B C E G H`, each **one lead line + one table**, prose capped at
**one blockquote per section**, all caveats in the tool docstring. Ratio 1.13:1
prose:table. Copy that, not the old per-day-dump style.

---

## 3. Step-by-step (do in this order — each step is verifiable)

### Step 0 — Inventory (1 call, no writes)
List every `shared/*.py`, its public functions, and whether it already has a CLI
(`if __name__ == "__main__"`). Only **3 of 16** do today:
`market_features.py`, `spike_measurement.py`, `window_registry.py`.
Everything else needs a thin renderer — it has no CLI.

### Step 1 — Qualify (a real decision, not a checkbox)
A tool qualifies for a section iff **all** of:
1. it measures something in this section's window (`shared/window_registry.py`
   answers this — `window_for(section_id)`);
2. the section has bars for that window (`shared/population.usable_sessions`);
3. the tool's model is not structurally blind here (e.g. a DOWN-only tool in a
   window where the session opens UP — see the 07-09 `RESOLVED_UP` blind spot).

Record the verdict per tool as **QUALIFIES / NO WINDOW / BLIND HERE / NEEDS ARG**
with one line of evidence. This table IS the plan's audit trail.

### Step 2 — Find the best existing report for that tool
The tool's richest output is usually already rendered **in another section**.
Copy that file's structure, then re-parameterise the window:

| shared tool | best existing report to copy |
|---|---|
| `consumption` | `11-12am_open/reports/event_1100_consumption.md` |
| `smc_events` | `11-12am_open/reports/event_1100_smc.md` |
| `structure` | `11-12am_open/reports/event_1100_structures.md` |
| `event_phase` | `1-230pm_open/reports/1-230pm.md` |
| `spike_builder` | `07-09am_open/reports/07-09am_spike_measurements.md` |
| `start_of_hour` | `07-09am_open/reports/report_start_of_hour.md` |
| `returns` | *(no report exists yet — build from the module docstring)* |
| `spike_recurrence` | *(no report — build; `find_recurring_windows` is the core)* |
| `event_zigzag` / `window_registry` / `coverage` / `measurements` | *(no report; thin)* |

### Step 3 — Write the renderer (one per tool)
Location: `07-09am_open/renderers/render_shared_<tool>.py`.
Contract, non-negotiable:

```python
"""<tool> report for 07-09am — what it measures, why this window, what it cannot see."""
import sys; from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent))        # for `shared`
from shared import <tool>                            # noqa: E402

OUT = HERE.parent / "reports" / "shared_<tool>.md"

def build(rows, sessions) -> list[str]:
    L = ["# <tool> — 07-09am", ""]
    # ONE lead line, then one table per lettered section. No prose beyond 1 blockquote.
    return L

def main() -> int:
    ...  # load population, call the tool, write OUT, print the path
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
```

**Rules learned the hard way (all of these cost a turn this session):**
- **Render after every edit batch.** Four of five breakages were editing without
  running the renderer. `python renderers/<file>.py` must print `wrote ...` EXIT=0.
- **One blockquote max per section.** Long caveats go in the module docstring.
- **Never `write_file` over a file whose contents you haven't just read** — it
  silently discards functions (`spike()` was lost this way).
- **`None` is dropped, never zeroed.** Use `shared.measurements.summary_stats`.
- **Assert your own tooling before trusting it.** An "unused import" regex gave a
  false positive (the line carried `# noqa`) and I deleted a live import.

### Step 4 — Flatten
Convert the copied report from per-day rows to per-phase distributions, exactly as
done for A/B/E/G/H:
- group by the tool's own category label (`phase`, `state`, `outcome`, `bucket`)
- one row per category, cells are **means over that category's own sessions**
- keep per-column `n` in the header when denominators differ
- per-day rows stay in the JSON, referenced by path in one line
- **do not flatten if the tool's output is already a distribution** — forcing it
  adds noise (your instruction: don't force it)

### Step 5 — Verify (3 gates, all must pass)
```bash
python renderers/render_shared_<tool>.py          # exit 0, prints path
python -m pytest shared/tests/ <section>/tests/ -q
# and a data cross-check: every denominator the report states vs the JSON
```
The cross-check matters — it caught 12/12 pass on 07-09, and the one apparent
failure was a bug in my *check*, not the report. **Always read the failure before
believing it.**

### Step 6 — Wire into `run_section.py`
Add one `STAGES` entry + register the `.md` in `REPORTS`. If the section has a
freshness gate, the tool's JSON must be in `EVIDENCE`.

### Step 7 — Update the two index docs
`docs/REPORT_INDEX.md` (row + question routing) and `docs/LIST_OF_TOOLS.md`
(renderer line count, parts table). **These went stale silently last time** —
check them every time a report's shape or size changes.

### Step 8 — Tell the user what changed, with numbers
lines / bytes / prose:table before → after, and the verify commands that passed.

---

## 4. 07-09am specific plan (first section, the pilot)

### What already exists (4 reports)

| report | bytes | produced by | shared tool |
|---|---:|---|---|
| `07-09am_large_event_french_market_v4.md` | 16,014 | `render_tools_report.py` | (multi — A/B/C/E/G/H) |
| `07-09am_spike_measurements.md` | 27,915 | `render_report.py` | `spike_builder` |
| `report_start_of_hour.md` | 8,663 | `render_start_of_hour_report.py` | `start_of_hour` |
| `events_general.md` | 4,097 | `render_all_sections_report.py` | (cross-section) |

### The gap — shared tools with NO report here

07-09 imports only **3** shared modules (`smc_events`, `spike_recurrence`,
`start_of_hour`). Everything else is unrepresented.

| # | tool | verdict | effort | why |
|---|---|---|---|---|
| 1 | `window_registry` | **QUALIFIES** | **XS** | Has a CLI (`--check`, `--sql`). Emits the window catalog — the denominators every other report assumes. ⚠️ **CAVEAT: it declares 07-09am as 07:00–09:00, but the pre-London report measures 06:45–07:50. That is a real mismatch to resolve, not a tool to adopt blindly** — see §4a. |
| 2 | `coverage` | **QUALIFIES** | **XS** | Pure data-quality view; no market model, cannot be "blind". One table: expected vs observed vs missing per day. |
| 3 | `spike_recurrence` | **QUALIFIES** | **S** | 17 usable days; `find_recurring_windows(per_session, cfg)` takes no clock — the caller slices. Already imported but never rendered. |
| 4 | `smc_events` | **QUALIFIES** | **S** | Already imported (`build_legs`). `analyse(bars, window, box_pct)` **takes the window as an argument** — no edit needed. 11-12am `event_1100_smc.md` is a direct template. |
| 5 | `consumption` | **QUALIFIES** | **M** | `detect_event7(bars, scan_lo, scan_hi, search_lo, search_hi, pre_lo, pre_hi, res_lo, res_hi, ...)` — **fully parameterised in minutes**, so 06:45–07:50 is just an argument. `grade_wipe` (HELD/PARTIAL/FULL) is the vocabulary 07-09's aftermath currently reinvents. |
| 6 | `structure` + `event_zigzag` | **QUALIFIES** | **M** | Both are `bars`-only (`detect_legs(bars, cfg)` / `detect_zigzag(bars, cfg)`) — slice the bars, done. Reporting them here documents the two-engine split instead of hiding it. |
| 7 | `event_phase` | **QUALIFIES** (was NEEDS ARG — **corrected**) | **S** | `decompose(bars, windows, cfg)` takes the windows from the caller. The hardcoded `FLOW_LO=640` lives in `PhaseWindows` **defaults**, not the function — pass `PhaseWindows(...)` for 06:45 and it works. |
| 8 | `market_features` | **QUALIFIES — I WAS WRONG, see §4b** | **M** | It is a **30m/1h feature measurer over 06:00–13:30**, and 07-09am owns **four of its 30m windows** (`07:00-07:30`, `07:30-08:00`, `08:00-08:30`, `08:30-09:00`) plus the `europe_open` and `london_open` regimes. It is *the* section product, not a miss. |
| 9 | `returns` | **NO WINDOW** | — | `return_to_origin(bars, origin_idx, peak_idx, stop_idx, tol_pts)` needs a *located* event with an origin and a stop. 07-09's tool has a peak but no stop concept. Does not apply. |
| 10 | `trend` | **NO WINDOW** | — | 30m/1h trend; 06:45–07:50 is 65 min — one bar of it. |

**So: 7 new files, 2 already exist, 2 no-go.** Suggested order by value/effort:
`window_registry` (resolve the clock mismatch first) → `coverage` →
`spike_recurrence` → `smc_events` → `event_phase` → `consumption` →
`structure` + `event_zigzag` → `market_features` (defer).

### Naming
`reports/shared_<tool>.md` — the `shared_` prefix makes "this is a shared-tool
report" visible in a directory listing and sorts them together. (11-12am uses
`event_<hhmm>_<tool>.md`; keep that convention *within* 11-12am, but 07-09's
existing files are already named differently, so introduce the prefix here and
note it as the convention going forward.)

### 4a. ⚠️ Resolve first: the 07-09am clock is declared two different ways

**Measured, not assumed** (2026-11-19):

```
shared/window_registry.py  →  07-09am_open = 07:00-09:00
07-09am pre-London report  →  measures 06:45-07:50
```

`window_registry` declares the section window as **07:00–09:00**. The pre-London
scanner (`event_french_market_v4.py`) measures **06:45–07:50**. Those are not the
same span, and `window_registry` is the module the plan tells every other report to
trust for denominators.

**This must be answered before Step 1**, because it changes what "the section
window" means for all 7 new reports:

- **Option A** — the registry is right and the pre-London scanner's 06:45–07:50 is
  a *sub-window* that starts 15 min early on purpose (pre-London priming). Then the
  new reports should use 07:00–09:00, and the pre-London report stays as-is with a
  note that it deliberately overhangs.
- **Option B** — the registry is wrong and 07-09am's real window is 06:45–07:50
  (or 06:45–09:00). Then `charttools/sections/registry.json` needs fixing, and
  `window_registry --check` will currently pass on a wrong value.

**Check:** `python -c "from shared import window_registry as W; print(W.window_for('07-09am_open').label)"`
→ `07:00-09:00`. Then ask which is intended. Do not write 6 reports against an
unresolved denominator.

Note this is the *same class* of bug as the `medium`/`large` overlap: a definition
that reads fine and is silently inconsistent with a neighbouring one.

---

## 5. Difficulty / time estimate

| tool | files | renderer LOC | risk | est. |
|---|---|---:|---|---|
| `window_registry` | 1 | ~80 | low (has CLI) | 15 min |
| `coverage` | 1 | ~90 | low | 20 min |
| `spike_recurrence` | 1 | ~120 | low-med (config knobs) | 30 min |
| `smc_events` | 1 | ~140 | med (template exists) | 40 min |
| `consumption` | 1 | ~150 | med (spec locked 2026-09-28) | 45 min |
| `structure` + `event_zigzag` | 1 | ~160 | med-high (two grammars, one page) | 60 min |
| `market_features` | 1 | ~200 | **high** (biggest, least fit) | 90 min+ |
| **total** | **7** | ~940 | | **~5 h** |

**If it takes too long, stop after `window_registry` + `coverage` + `spike_recurrence`.**
Those three are XS/S, cover the "what window am I in and is the data any good"
base, and are each independently useful. The rest can wait for a second pass.

---

## 6. Definition of done (per section)

- [ ] every QUALIFIES tool has `reports/shared_<tool>.md`, rendered EXIT=0
- [ ] each report: 1 lead line, lettered sections, ≤1 blockquote each
- [ ] per-day rows live in JSON, referenced by path
- [ ] `run_section.py` `STAGES` has one entry per tool; `REPORTS` lists every md
- [ ] `docs/REPORT_INDEX.md` + `docs/LIST_OF_TOOLS.md` current
- [ ] `pytest shared/tests/ <section>/tests/ -q` green
- [ ] a denominator cross-check run (report claims vs JSON), all pass
- [ ] prose:table ≤ ~1.2 : 1

---

## 7. Open questions for the user

1. **Naming** — `shared_<tool>.md` prefix, or match 11-12am's `event_<hhmm>_<tool>.md`?
2. **Two leg grammars on one page** (`structure` + `event_zigzag`) or two files?
3. **`market_features`** — worth 90 min for a window it mostly misses, or skip?
4. **`event_phase`** — leave as NEEDS ARG (module clock is 11:00), or parameterise
   the shared module first (a change that touches every section)?

---

*Playbook version 1 — 2026-11-19. When section 2 starts, append its Step-1
qualification table below this line and do not re-derive steps 0–8.*
---

## 8. DECISIONS TAKEN (2026-11-19, user) — these override §4a and §5

### 8.1 Section windows get a ±15 min buffer

**Rule:** each section's window becomes `[start − 15, end + 15]`, because a major
event usually sits at the **end or the beginning of an hour**, and the buffer is
what lets a reader interpret what happened *around* it.

| section | registry window | **buffered window** | min |
|---|---|---|---|
| 07-09am_open | 07:00–09:00 | **06:45–09:15** | 150 |
| 09-10am_open | 09:00–10:00 | **08:45–10:15** | 90 |
| 10-11am_open | 10:00–11:00 | **09:45–11:15** | 90 |
| 11-12am_open | 11:00–12:00 | **10:45–12:15** | 90 |
| 12-1pm_open | 12:00–13:00 | **11:45–13:15** | 90 |
| 1-230pm_open | 13:00–14:30 | **12:45–14:45** | 120 |

**This resolves §4a.** The pre-London scanner's `06:45–07:50` was not a bug — it
was the **buffered start already being used locally**. The registry's 07:00–09:00
is the *nominal* window; 06:45 is the buffer. Both were right about different
things, and neither said so. **Registry stays 07:00–09:00 (nominal); the buffer is
applied at render/scan time and recorded in each report's header.**

### 8.2 Naming

`reports/shared_<tool>.md` — confirmed.

### 8.3 Two leg grammars in ONE file

`structure` + `event_zigzag` → **`shared_legs.md`**. zigzag gets the **smaller**
section (it is the secondary grammar here); `structure.detect_legs` leads.

### 8.4 `market_features` — correction to §4 (I was wrong)

I claimed it "mostly misses" the 07-09 window. **False**, and I should have checked
before writing it. Measured:

```
market_features = 30m/1h feature measurer, SCOPE 06:00-13:30
15 fixed 30m windows:
  07:00-07:30  europe_open     <-- 07-09am owns this
  07:30-08:00  europe_open     <-- 07-09am owns this
  08:00-08:30  london_open     <-- 07-09am owns this
  08:30-09:00  london_open     <-- 07-09am owns this
  ... 09:00-09:30, 09:30-10:00 (09-10am), etc.
```

**07-09am owns 4 of the 15 windows and 2 of the named regimes.** With the new
buffered window (06:45–09:15) it owns the `pre_european`/`europe_open`/`london_open`
transition entirely. This is the section's *own* product, not a foreign tool.

**Why I got it wrong:** I read "30m/1h" against a 65-minute window and concluded
"one bar". That is the same mistake as the `medium`/`large` overlap — reasoning
about a definition instead of checking the data. `market_features` is now
**priority 3**, not last.

### 8.5 Revised order (supersedes §5's "stop after 3")

1. `window_registry` + `coverage` — the base (fast, XS)
2. **`market_features`** — the section's own product (moved up from last)
3. `spike_recurrence`
4. `smc_events`
5. `event_phase`
6. `consumption`
7. `shared_legs.md` (`structure` + `event_zigzag`, zigzag small)
