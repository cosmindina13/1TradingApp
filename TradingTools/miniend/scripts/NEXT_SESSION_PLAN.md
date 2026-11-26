# Next session — plan

Written 2026-11-26 at the end of a long session. Read this first, then
`charttools/PLAN_leg_integration.md` for the feature history.

---

## 1. Done and verified this session (do not redo)

| Area | State |
|---|---|
| News/sentiment ETL | 6 platforms, central `TradingTools/data/news_sentiment.duckdb`, 4 days |
| `data-sources.json` | news tool + store registered; `nav.py` resolves them |
| `report_start_of_hour` | 2a/2b **promoted from 09-10am**, all 8 anchors, §2b |
| `window_registry` | report **removed**; internal module only, `--check` exit 0 |
| Leg-event layer | 13 lines at ≥75%, AVG-only, labels, price-size colours |
| Hover box | full-height band, 65%, line colour, only on AVG |
| `shared_smc_events` zone bug | **fixed** — 09-10am `OTHER` 41 → 0 |
| `charttools/section.meta.json` | written (tool, not section) |
| `TradingTools/data` | 14 `.bak` files quarantined, 495 MB → 350 MB |

Verification: `pytest shared/tests/` 139 passed · both sections `--check` OK ·
`window_registry --check` exit 0.

---

## 2. The 09-10am restructure (main task)

Plan of record: `09-10am_open/docs/PLAN_flatten_09-10am.md`.

Revision 3.5 settled the chart side: AVG is pane 0, leg lines live only there,
day panes stay clean. The report side is untouched.

Open questions from `Notes.md` still unanswered:

- §2c 15-sec surge — keep local or promote? (denominator is 20, not 17)
- §2d London-open engine — same question
- §7 parked → move to an on-demand tool
- §6 cross-event — descriptive only, not tested for outcomes
- §10 roster — keep per-session, not averaged

---

## 3. `spike_chart.html` restructure

**2007 lines, one module.** It has absorbed ~10 patch rounds this session and
every bug below was a symptom of that.

### Proposal

| Now | After |
|---|---|
| one 2007-line module | `chart/core/` (buildPane, state, init) + `chart/layers/` (bands, markers, spikes, legEvents, hover) |
| `PHASES` duplicated in 2 renderers | `shared/phases.py::phases_for(window)` |
| `KIND_COLOR` / `SIZE_COLOUR` inline | one `palette.js` |
| `window.__leg` debug handle | keep — it is what made the bugs findable |

### Effort

**Roughly 2–3 hours of careful work**, not a quick refactor:

- 2007 lines → ~8 modules, each needing its imports rewired
- the vendored `VerticalLine` primitive must keep working
- `render.py` embeds the figure as JSON — the split must not change the payload
- **every layer needs a browser re-test**, and this file has already produced
  ~10 runtime bugs that `node --check` could not catch

### Recommendation: **next session, not now**

Reasons:

1. This session is already long and the chart is **working** — a refactor now
   risks breaking a green build for no user-visible gain.
3. The 09-10am restructure is the higher-value task and deserves a fresh context.
4. A refactor needs the discipline of a clean start: the last bug was a *greedy
   removal* that deleted two lines I meant to keep. That is a tired-context error.

**Do it as its own session**, with the acceptance bar being a browser check of
every layer, not `node --check`.

---

## 4. Small open items

| Item | Effort |
|---|---|
| **`clean-section` layer 2 — 113 dead doc paths** | docs audit, see below |
| `length_source` (band vs leg_events) not shown in tooltip | 1 line |
| `trending.json` 404 — strike from `FINAL_METRICS.md` | 1 line |
| Quarantine folder (146 MB) — delete when satisfied | 1 command |
| `perf.db` `entry_time` mixed formats (65 time-only / 17 ISO) | small |
| 5 sessions in `perf.db` with 0 trade rows | investigate |

### The 113 dead doc paths (layer 2)

`python tools/close_audit.py` reports **113 dead paths**, all pre-existing and
none introduced by the 2026-11-26 work. They concentrate in three files:

| file | example dead target |
|---|---|
| `docs/FEATURE_MATRIX.md` | `shared/volume.py` (×4) |
| `docs/INVENTORY.md` | `context/late_hour_core.py` (×2), `shared/volume.py` |
| `docs/SECTION_BLUEPRINT.md` | `tools/event_0900_0910_patterns.py` (retired), `reports/09-10am_outcomes.md` |

`shared/volume.py` and `context/late_hour_core.py` **do not exist** — the docs
were written against a planned layout that never landed.

Do this **during** the 09-10am restructure, not before: that work rewrites much
of the same surface, and fixing the paths first would mean doing it twice.

🦝 *Raccoon note: 113 references to files that were never born. The bin is
labelled, the cans just aren't in it.*

---

## 5. Rules that earned their place

- **A browser-only artifact needs a browser check.** `node --check` + `render` +
  `pytest` passed on 10 bugs that only a real page load revealed.
- **Log the count, not the intent.** `leg events: 13 -> 221 lines drawn` is what
  ended a 7-bug hunt.
- **Never swallow an exception.** `catch (e) { /* outside window */ }` hid the
  real bug for four rounds.
- **A greedy removal deletes more than the target.** Re-read after every removal.
- **Population statistics belong on AVG, not on 17 days.**