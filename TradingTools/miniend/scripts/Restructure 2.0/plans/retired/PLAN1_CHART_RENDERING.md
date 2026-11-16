# PLAN 1 of 3 — Chart rendering: the bulk of information, on demand, extensible

**Status: PLAN ONLY. Nothing built.**

**Scope of this plan:** how charts get made — the data→pixels path, how a chart for **any day** is
added on demand, how spike events are overlaid, and **how each of those stays flexible** as more
layers arrive. Not covered here: the vertical-line tool (Plan 2), the technology/persistence/
read-back contract (Plan 3).

**Read with:** `PHASE1_IMPLEMENTATION_PLAN.md` (global layer), `FINAL_PLAN_1-230pm_SECTION.md`
(the first consumer).

---

## 1. What exists today — measured, not assumed

| fact | value | consequence |
|---|---|---|
| `plotly` in project venv | **6.9.0** (`E:/1TradingApp/.venv`) | the existing emitter's dependency is real and installed |
| existing blob | `07-09am_open/reports/section_overlay_2026-09-15_avgvol.html` = **4,935,966 B** | the rejected "blob of data" |
| working precedent | `07-09am.html` = **50,079 B** | a small chart page is achievable |
| emitter modules | `chart/build_section_chart.py`, `chart/build_section1_marks.py` (both `import plotly.graph_objects`) | two emitters, both section-specific |
| **`render_report_html.py`** | **referenced by the blueprint but ABSENT on disk** | the blueprint names a renderer that does not exist — a discrepancy to resolve before copying the blueprint's step 8 |
| `package.json` in repo | **0 files** | no node build chain exists; adding one is a decision, not a default |
| `starlette` + `uvicorn` | **installed** (1.6.0 / 0.52.4) | a local server is nearly free — this matters for Plan 3 |
| `playwright` / `selenium` | **not installed** | no browser automation today |

**Why the blob is 4.9 MB:** plotly inlines *every bar of every day* at full fidelity, plus the
library config. The 50 KB page proves the same library can be small when the payload is bounded.

**The lesson already learned on the output side:** inlining data is not presentation. The input
side has not learned it yet (294 JSON files).

---

## 2. The core design rule: one shell, many chart modules

**Charts must not be files. They must be registered modules that emit a spec.**

```
chart/
  shell.py          # the ONE entrypoint: chart/shell.py <view> [--date ...] -> HTML
  payload.py        # builds the inline payload (bounded, versioned)
  layers/           # additive: spike_events.py, volume_profile.py, order_flow.py, ...
  views/
     section_days.py    # N dates stacked (the main view)
     single_day.py      # one date, wide
  templates/        # user-editable presets (lines, layers on/off) — see Plan 3
```

**Contract each layer must satisfy** (this is what makes it extensible):

```python
# layers/spike_events.py
LAYER = {
    "id": "spike_events",
    "version": 1,
    "requires": ["bars"],           # payload keys it needs
    "produces": ["markers"],        # payload keys it adds
    "default_on": True,
    "draw": draw_spike_markers,     # (ctx, payload) -> None
}
```

**Why a registry and not copy-paste:** the blueprint's port checklist is *copy this section, change
the literals*. That is exactly how five sections diverged into five shapes. A layer registry means a
new layer is **one new file + one line in the registry**, and no existing chart changes.

**Acceptance for the shell:**
```
python chart/shell.py section_days --dates 2026-07-30,2026-08-03 --out /tmp/t.html
# exit 0, payload < 250 KB, no console errors over strict file://
```

---

## 3. The payload — bounded by construction

**Budget: ≤ 250 KB inline, hard fail at 400 KB** (the emitter asserts, the build fails).

Measured budget for the main view: **17 dates × 90 bars ≈ 107 KB** at 1-min, fields trimmed to
`{t, o, h, l, c, v, delta, cvd, imbalance}`. Order flow is included because the store has it
(25 columns, 0 nulls) — see Plan 3.

```
<script id="payload" type="application/json">
{"schema":"miniend.chart/1","generated_at_utc":"...","window":[780,870],
 "days":[{"date":"2026-07-30","bars":[[t,o,h,l,c,v,delta,cvd],...]}, ...],
 "layers":{"spike_events":{"markers":[{"t":790,"kind":"spike","ratio":2.7},...]}}}
</script>
```

**Rules that keep it from becoming another blob:**
- One payload, **only the selected window**, only the **checked days**.
- If a view needs more than 400 KB, the fix is **a narrower window**, never a bigger file.
- The emitter **asserts** the budget; it does not warn.

---

## 4. Charts for any day, on demand

| need | mechanism |
|---|---|
| add a date | `--dates` list, or a date picker that re-emits |
| remove a date | splice from `state.days`, re-emit |
| a date with no data | `sessions.usable=false` (07-31 / 08-05 / 08-11) → the date is **shown as absent, not as a zero** |
| a new date appears in the DB | **no code change** — the view reads the population, it is not hardcoded |

**Population comes from the store, never from a constant** — the blueprint's own rule, and the one
that makes "add a day" free.

---

## 5. Spike events as an overlay — and the trap in them

Spikes are **not** just "volume is high". Measured this session:

| minute | vs median | class |
|---|---|---|
| **13:30** | **2.34×** | round hour → **artifact** |
| **14:00** | **1.90×** | round hour → **artifact** |
| 14:29 | 2.20× | settlement ramp → structural |
| 14:25–14:29 body vs ramp | 1.65× median | structural |

07-09am proved 08:00/09:00 were **data artifacts**, and that the fix is a **cross-day hour-slot
baseline** (compare each minute to the same clock hour on other days, leave-one-out). Trailing
baselines collapse the denominator at session boundaries and manufacture perfect spikes.

**Design consequence for the overlay:** each marker carries **which baseline produced it**
(`baseline: "hour_slot" | "trailing"`), and the chart **renders them differently**. A spike that
only exists under a trailing baseline is drawn hollow/dashed; one that survives the hour-slot
baseline is drawn solid. That single field is the difference between a chart you can trust and one
that lies to you at 13:30.

**Layer contract addition:** `LAYER["requires"] = ["bars", "baselines"]`.

---

## 6. Staying flexible as more information arrives

| risk | mitigation |
|---|---|
| one giant file | layer registry + one file per layer |
| renderer drift between sections | the shell is shared; sections pass a **view name**, not code |
| a layer needs a column the payload lacks | `LAYER["requires"]` fails loudly at emit time, not silently in the browser |
| a new chart type (heatmap, profile) | a new **view**, same payload builder |
| 50 dates instead of 17 | payload budget forces pagination by window from day one (measured: 50 × 90 ≈ 315 KB > 250 KB — **this is the one that breaks later**) |
| a layer becomes popular | promote it to `default_on`; nothing else changes |

**The one number to watch:** at 50 dates the payload exceeds the 250 KB budget. So the emitter must
**paginate by window** from the start, not "narrow it later".

---

## 7. Build order (this plan's part)

| # | step | gate |
|---|---|---|
| 1 | `chart/payload.py` — bounded payload builder, versioned schema, budget assert | 17 dates → **< 250 KB**, exit 0 |
| 2 | `chart/shell.py` — view registry, `--dates`, `--out` | renders `single_day` for one date, no console errors |
| 3 | `views/section_days.py` — N dates stacked, shared x, independent y | 17 panes, one x domain |
| 4 | `layers/spike_events.py` — markers with `baseline` field, two visual states | 13:30/14:00 render as artifacts, not as events |
| 5 | 50-date pagination proof | emit 50 dates → either paginates or **fails the budget assert** (both are correct outcomes; silent bloat is not) |

---

## 8. Open questions for this plan

1. **Keep plotly (already installed) or move to a JS lib?** Plotly's Python API is productive, but
   it inlines its bundle and the blob came from it. Plan 3 compares the options with the vendor scan.
2. **Is `chart/render_report_html.py` supposed to exist?** The blueprint names it; it is absent. Either
   the blueprint is stale or the file was retired — resolve before copying step 8.
3. **Which baseline is primary?** Measured case for hour-slot (§5). See Plan 2/3.
4. **Do we need per-session and cross-day views both?** The blueprint says keep both; the 4.9 MB
   failure was the cross-day one done badly.