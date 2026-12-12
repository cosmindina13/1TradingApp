# START-OF-HOUR REPORT — options, deferred decision

**Status: OPEN · written 2026-11-29 · not urgent — decide after a live-session test**
**Owner: user · scope: cross-section (affects 07-09am, 09-10am, 10-11am)**

Do not implement either option until the 10-11am section has been watched through one real
trading session. The question this doc answers is *architectural*, and the evidence for it
is a usage question, not a code question.

---

## 1. The measured situation

| fact | 07-09am | 09-10am | 10-11am |
|---|---|---|---|
`renderers/render_start_of_hour_report.py` | ✅ 465 lines | ✅ 472 lines | ❌ **absent** |
`reports/report_start_of_hour.md` | ✅ | ✅ | ❌ **absent** |
`findings/start_of_hour_*.json` | 1 (aggregate) | 1 (aggregate) | **18** (17 sessions + aggregate) |
`ANCHORS` in the renderer | **8** | **1** (its own) | — |
missing-anchor guard | ❌ iterates `ANCHORS` blindly | ✅ `AVAIL = [x for x in ANCHORS if x in summary]` | — |
`summarise_soh` source | local | **imports the single one in `11-12am_open/tools`** | — |

**The whole diff between the two existing renderers is three things:** the `ANCHORS` list, the
`AVAIL` filter, and one `sys.path` line. ~465 of ~470 lines are identical. That is the
duplication on the table.

**10-11am is not missing data — it is missing a renderer.** Its stage ran (18 findings files,
`start_of_hour` in `meta.stages`); nothing renders them into a report.

**Two different things are being conflated, and the decision hinges on separating them:**

- the **renderer** (code that turns a snapshot into Markdown) — duplication here is pure cost
- the **report** (a section's own window, in that section's `reports/`) — a *scope* object

09-10am's own comment states the rule: *"rendering another section's anchor here would be a
scope error in a section report."* That is the constraint both options must respect or
explicitly break.

---

## 2. Option A — one renderer, three reports

Extract the renderer once, parameterise it by section, render each section's own anchor.

**Shape**

```
shared/start_of_hour_report.py        # or renderers/ at scripts/ root — one file
  --section 07-09am_open | 09-10am_open | 10-11am_open
  reads   findings/start_of_hour_*.json  (or section_findings once G3 lands)
  writes  <section>/reports/report_start_of_hour.md
```

**Files touched:** 1 new shared renderer · 3 section call sites (2 rewired, 1 added) ·
0 deletions of reports.

**Preserves:** the section-scope rule; every section keeps its own report in its own
`reports/`; `--check` freshness gating still works per section; the chart/registry keeps
pointing at a per-section artifact.

**Fixes as a side effect:** 07-09am's missing `AVAIL` guard — today, if the snapshot lacks
one of its 8 anchors, that section renders **silently empty** instead of skipping.

**Costs:** one more shared module to maintain; each section still needs a 1-line call site, so
"add a section" is not zero-touch.

**Breaks / risks:** low. The 09-10am version is already the correct one, so the shared file is
a promotion, not a rewrite. Risk is a `parents[N]` path break on the move — print
`parents[i].name` to confirm.

**Wrong choice if:** you never read a single-section start-of-hour report in isolation, i.e.
the per-section framing carries no value to you.

---

## 3. Option B — one cross-section report

One `report_start_of_hour.md` covering all anchors; delete the per-section ones.

**Shape**

```
shared_features/reports/start_of_hour_all_sections.md
  one table: anchor | section | bars | volume | range | verdict   (5 rows)
```

**Files touched:** 1 new renderer · 3 per-section renderers retired to `.retired/` ·
3 per-section reports retired (moved, never deleted).

**Preserves:** one place to read the whole day's opening behaviour; no duplication anywhere;
the cross-section comparison you cannot get today without opening three files.

**Breaks:** the section-scope rule — a section's `reports/` no longer holds its own
start-of-hour output, so `--check` has nothing to freshness-gate for it, and the section
stops being self-describing. Also breaks the "a section is flat when it holds exactly
`run_section.py` + `README.md` + `section.meta.json`" shape only in spirit, not in fact.

**Costs:** the comparison table is only as good as its columns — a 5-row table with the wrong
columns is worse than three focused reports.

**Wrong choice if:** you read reports *inside* a section while trading that section (the
common case), because you would have to leave the section to see its own hour.

---

## 4. Side by side

| axis | A · one renderer, 3 reports | B · one cross-section report |
|---|---|---|
duplication removed | ✅ all of it | ✅ all of it |
section-scope rule | ✅ kept | ❌ broken |
per-section freshness gate | ✅ works | ❌ nothing to gate |
cross-section comparison | ❌ still 3 files | ✅ one table |
new shared surface | 1 renderer | 1 renderer + 1 report |
blast radius | 1 section's renderer + 2 call sites | 3 sections' reports retired |
reversible | trivially | needs a re-render to undo |
fixes 07-09am silent-empty bug | ✅ | ✅ (renderer retired) |

**Recommendation: A**, because it removes 100% of the duplication *and* keeps the scope rule
you have enforced all along. B's only unique value is the comparison table — and that can be
added later on top of A without undoing anything, whereas B cannot be undone without
re-rendering three reports.

---

## 5. What would flip the recommendation

Choose **B** if, during the live session, you find yourself wanting the 07:00 / 09:00 / 10:00
openings **side by side** more often than you want the current section's opening alone. That
is a real possibility — the whole point of a cross-day, cross-section study is comparison —
but it is a *usage* fact, and only the session can supply it.

**What to watch for in the session (this is the decision test):**

1. Do you open `report_start_of_hour.md` for the section you are trading, or do you want the
   other sections' numbers at the same moment?
2. Do you read it *during* the hour (needs to be in-section, fast) or *after* the close
   (comparison is fine)?
3. Does the 10-11am report, once it exists, answer a question you actually ask — or is
   start-of-hour a 07:00/09:00 phenomenon that 10:00 inherits rather than owns?

Question 3 is the one that could delete the whole feature for 10-11am, and that is a
legitimate outcome worth ruling in or out before writing any renderer.

---

## 6. Status

- [ ] live-session test done (date: ______)
- [ ] option chosen: A / B / neither
- [ ] implemented in the restructure commit, or as its own step

Nothing here is urgent. The 10-11am section is green and idempotent as of 2026-11-29
(`--check` exit 0, two `--reports-only` runs sha256-identical); this is a report-shape
decision, not a defect.

🦝 *Parked, not forgotten. The raccoon buried this one in the yard with a marker on it.*