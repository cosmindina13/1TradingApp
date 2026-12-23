# Plan — integrate leg/structure movement into the spike chart

**Status:** approved for build, AVG pane first. Landed: steps 1–4 (measured 2026-12-23; `state/band_lookup.json` exists, `band.width`/`band.label` rendered at `spike_chart.html:979-980`); step 5 deferred.
**Origin:** `Notes.md` "PLan for integrating the leg movment into the spike chart" + "Revision 1".
**Scope:** `charttools/pages/spike_chart.html`, `charttools/contract/payload_contract.py`,
`07-09am_open/chart/build_0700_payload.py`, plus a new `band_lookup.json`.

---

## 1. What Revision 1 actually asks for

Not a new layer. **Keep the dots, keep the lines** — change their colour and move the
detail into the hover box.

1. Dots (spikes) stay as they are.
2. Vertical band lines stay. Most are already represented by the leg format, so this
   is a restyle, not a rebuild.
3. Thickness becomes a data channel with **exactly 3 classes** — short / medium / long.
4. Dotted end-line only for **clearly defined** events (`kind == "tool"`). Legs show
   estimated length on hover only.
5. Hover box carries: likely shapes + %, median price size, estimated length,
   up/down probability.
6. Later: a dotted box on hover showing estimated length **and** near-maximum length.

## 2. Measured facts this plan rests on

| Fact | Value |
|---|---|
| Bands in 07-09am | 9 (`tool` 2, `both` 3, `signal` 2, `decay` 1, `artifact` 0) |
| Band durations (min) | 1, 2, 3, 5, 6, 6, 6, 20, 65 |
| 3-class split | short 5 / medium 3 / long 2 |
| Spike dots | 200 across 17 sessions (~12/session) |
| SMC named structures | 438 (~26/session) |
| Spike vs SMC location | median 1.0 min apart, 98.5% within 6 min |
| `width` in payload | **absent** — hardcoded `width: 1` at spike_chart.html:708 |
| `label` in payload | present (`"strongest early cluster"`) but **not rendered** — line 709 prints `band.kind` |

> Line numbers in this plan are as of the plan date; current page lines: `width`/`label`
> at `spike_chart.html:979-980`, `AreaSeries` at `:942`.

## 3. Correction to Revision 1

The two `tool` bands (06:45–07:50 pre-London, 06:55–07:15 opening ladder) are
**window definitions, not events**. The 65-minute one would land in the "long" class
beside a real 20-minute cluster and read as the biggest event on the chart.

**Rule: `kind == "tool"` is excluded from thickness.** It keeps `width: 1` and keeps
its dotted end (its end is exact, not estimative).

## 4. Build order

### Step 1 — `band_lookup.json` (data only, no UI)
Join the three reports by 6-minute bin so a band can look itself up.

| Field | Source |
|---|---|
| `shapes` + `pct` | `07-09am_open/reports/shared_smc_events.md` §E1–E3 |
| `median_pts` | `07-09am_open/reports/07-09am_spike_measurements.md` §1–§3 |
| `up_pct` | `07-09am_open/reports/report_start_of_hour.md` §1 / §7b |
| `length_min` | the band's own `end - start` |

Key: `HH:MM` bin label on the **06:45 grid** (25 bins, 06:45 + 6k). Note `07:24` is
*not* on that grid — it is a band start, not a bin label. Output:
`charttools/state/band_lookup.json`.

**Acceptance:** `python charttools/tools/build_band_lookup.py` exits 0 and the JSON
has 25 keys, each with all four fields non-null or explicitly `null`.

### Step 2 — render `band.label` (one word)
`spike_chart.html:709` — `labelText: String(band.kind || 'band')` becomes
`band.label || band.kind`. Biggest visible win, zero new data.

**Acceptance:** the 07-09am chart shows "strongest early cluster", not "both".

### Step 3 — `width` through the contract
`build_0700_payload.py` emits `width` per band (1 for `tool`, 2 for short/medium,
3 for long). `payload_contract.py` learns the field. Renderer reads `band.width || 1`.

**Acceptance:** `python -m pytest charttools/tests -q` (from `scripts/`) exits 0 and the contract test
passes.

### Step 4 — hover enrichment (AVG pane first)
AVG is the busiest pane (cross-day recurrence dots), so if it stays readable there it
stays readable everywhere. Hover reads `band_lookup.json` by minute.

**Acceptance:** hovering a minute in AVG shows all four fields; pane still renders
≥17 panes and the legend is unchanged.

### Step 5 — dotted hover box (deferred)
Estimated length solid, near-maximum dotted. The Ratio pane already draws a band
primitive (`AreaSeries`, spike_chart.html:553) — reuse that recipe.

## 5. Rollout

AVG first. If readable and organised, apply steps 2–4 to the other panes unchanged —
they read the same payload and the same lookup.

## 6. Non-goals

- No second dot layer for SMC (98.5% location agreement makes it noise).
- No span/leg bars across panes (17× mark increase; spans cover 80% of width).
- No change to `shared_smc_events.py` zone bug (parked for the spike comparison).
- No colour flattening to orange — the 5-colour kind scheme is information.