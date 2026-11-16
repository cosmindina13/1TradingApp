# PLAN 3 of 3 — Technology, persistence, measurement recording, and agent read-back

**Status: PLAN ONLY. Nothing built.**

**Scope:** *what do we build it with*, *how is measured data recorded*, *how are line positions saved
as reusable templates*, and *how do we communicate back and forth so the agent can follow along*.
Includes the **vendor scan** the user asked for (existing tools we could adopt instead of building).

> **SUPERSEDED IN PART — see `PLAN4_AGREED_AND_GAPS.md`** (the consolidated, agreed version) and
> `PLAN3_REVISION_MARKET_FIRST.md` (the install-and-test vendor pass). The stack is now the official
> TradingView vertical-line plugin; state and templates share ONE schema; export-first, server later.
> §2's option comparison below is kept for the reasoning, not as the decision.

**Read with:** `PLAN1_CHART_RENDERING.md`, `PLAN2_ANALYSIS_TOOL_LINES.md`.

---

## 1. Vendor scan — what already exists (the "don't build it" pass)

Checked the live ecosystem, not memory. Sizes are gzipped unless stated.

| library | license | size | panes / multi-panel | draggable v-lines | verdict |
|---|---|---|---|---|---|
| **TradingView Lightweight Charts** | Apache-2.0 | **~35 KB** | ✅ **native `panes` API** (`addSeries({pane:n})`, `PaneApi`) | ❌ needs a **plugin** (their issue #1086) | **best fit for many panes + custom line tool** |
| **uPlot** | MIT | ~40 KB | ⚠️ one canvas, axes only; no pane stack | ❌ no annotation layer | fastest (166k pts in 25 ms) but we'd build panes ourselves |
| **Apache ECharts** | Apache-2.0 | ~1 MB | ✅ via `grid` array | ⚠️ `markLine` declarative; drag needs custom mouse code | heavy; great for dashboards, wrong for a file you double-click |
| **Chart.js + crosshair plugin** | MIT | ~70 KB + plugin | ⚠️ no native stack | ⚠️ plugin + custom drag | fine, but less financial-primitive support |
| **Plotly (Python)** | MIT | bundle inlined | ⚠️ subplots, clunky | ⚠️ shapes are static | **already installed (6.9.0)**; produced the 4.9 MB blob |
| **KLineChart** | Apache-2.0 | ~200 KB | ⚠️ single chart | ❌ | finance-specific, no pane stack |
| **Highcharts Stock** | **commercial** | — | ✅ | ❌ | licence cost, excluded |

### What the scan actually establishes

1. **Draggable vertical lines are custom work in every option.** Not one library ships them. So the
   choice is **"which canvas makes custom drawing cheapest"**, not "which library gives us lines".
2. **Lightweight Charts is the only mainstream option with a first-class multi-pane API** — which is
   the user's core layout (N dates stacked, one x domain). 35 KB, Apache-2.0, actively maintained.
3. **Plotly is already here** (6.9.0, project venv) — but it inlines its bundle and produced the
   rejected 4.9 MB blob. Reusing it is the *lowest-friction* option and the *highest-risk* one.
4. **No node toolchain exists in the repo** (0 `package.json`). Adopting a JS lib means either a CDN
   `<script>` (no build step) or introducing npm. **CDN is the low-friction path** and keeps the
   single-file promise.

---

## 2. The three real options, stated fairly

| | **O1 · Plotly only** | **O2 · Lightweight Charts (CDN)** | **O3 · Local server + sidecar files** |
|---|---|---|---|
| what it is | keep the installed plotly, bound the payload | vendor the JS lib via CDN, draw lines ourselves | `starlette`/`uvicorn` (already installed) serves the page; data lives in real JSON files |
| setup cost | **zero** (installed) | one `<script>` tag, no build | a `python -m miniend serve` command |
| payload | inline, budgeted | inline, budgeted | sidecars over `http://` → `fetch()` works |
| draggable lines | shapes are static → **custom JS anyway** | **custom JS**, but a canvas made for it | custom JS |
| panes | subplots (clunky) | **native** | native (LWC) |
| offline double-click | ✅ | ✅ (needs internet once for CDN, or vendor the file) | ❌ requires the server running |
| agent read-back | download `state.json` | download `state.json` | **server writes the file directly** |
| failure mode | blob returns if the budget slips | CDN blocked → blank page | user forgets to start the server |

**Verified constraint that decides a lot (measured in Chrome on this machine):**

```
strict file://                          → fetch() BLOCKED (TypeError: Failed to fetch)
file:// + --allow-file-access-from-files → fetch() BLOCKED
same page over http://127.0.0.1          → fetch() OK
```

**So a sidecar-only design (O3's data path) does not work over `file://`.** Any plan that assumes
`fetch()` of local JSON is dead on the user's actual workflow. That falsifies proposal B's contract.

**Recommendation: O2 for the artifact, with O3 as an optional later phase.** O2 keeps the
double-click promise (the user's existing habit) and gives the only native multi-pane API; O3 is what
you add when live reload and direct state writes are worth a running process. `starlette` +
`uvicorn` are **already installed**, so O3 is cheaper than it sounds — it is a ~40-line module.

---

## 3. How information is recorded (the measurement contract)

**One file, one schema, every tool's state:**

```json
// state/inbox/<timestamp>_state.json     — written by the browser (download), read by the agent
{
  "schema": "miniend.state/1",
  "generated_at_utc": "2026-11-12T04:10:00Z",
  "section": "09-10am",
  "days_visible": ["2026-07-30", "..."],          // what is ACTUALLY on screen
  "window": [780, 870],
  "tools": {
    "lines": {
      "schema": "miniend.lines/1",
      "lines": [{"id":"L1","t":"09:50","role":"delimiter"}, ...],
      "measure": {"between":["L1","L2"], "peak":"L3", "unit":"ticks"}
    }
  },
  "measurements": {
    "m1": {
      "spec": "avg tick spike 09:50-10:10, peak 10:00",
      "unit": "ticks",
      "ticks_before_peak": 61, "ticks_after_peak": 8,
      "side_of_peak": "before",
      "duration_min": 20,
      "order_flow_at_peak": {"delta": 1840, "cvd_slope": 12.5, "imbalance": 0.61},
      "baseline": "hour_slot",
      "inputs": {"days": 17, "bars": 1530}
    }
  }
}
```

**Rules:**
- **Python computes; the browser only records what it was given.** No second implementation.
- **`days_visible` is mandatory** — the agent must never be handed a number computed over days that
  are not on screen (the failure where the user reads one thing and the agent reports another).
- **`inputs` is mandatory** — every measurement states its own denominator (`days`, `bars`). This is
  the project's "count + denominator" rule applied to the tool.
- **`baseline` is mandatory** — so a round-hour artifact can never be reported as a peak.

---

## 4. Saving line positions → reusable templates

**Three layers, in order of durability:**

| layer | where | lifetime | who edits |
|---|---|---|---|
| **in-page** | the chart's `lines[]` | this session | drag |
| **template** | `chart/templates/<name>.json` | until changed | user (download) or agent |
| **preset library** | inlined into the page at emit time | every emit | whoever emits |

**Flow (no server):**
```
user drags lines → clicks Save → browser downloads <name>.json
   → user drops it in chart/templates/
   → next emit inlines it → it appears in the <select>
```

**Flow (with server, optional):** `POST /api/templates` → written straight to disk, no download step.

**Why not `localStorage`:** the agent cannot read it, so the user and the assistant would work from
different truths. **Templates must be files.**

**Template identity:** `(section, name)`. A template may be `global` — meaning "the same shape recurs
across sections" — but that must be **declared in the file**, not inferred.

---

## 5. Communicating back and forth (the part that is easy to get wrong)

**The requirement, verbatim:** *"how to communicate back and forth so you can follow along… not just
an HTML block of information."*

**The three channels, ranked:**

| channel | mechanism | works over `file://`? | verdict |
|---|---|---|---|
| **1. state download** | browser → `Blob` + `a[download]` → `state/inbox/` → agent reads | ✅ | **default** |
| **2. local server** | page `POST`s to `127.0.0.1`; server writes the file | ✅ (needs a running process) | **when it exists** |
| **3. File System Access API** | `showSaveFilePicker` | needs secure context | enhancement only |

**Critical discipline for channel 1:** the download is the **only** write path, so `state.json` must
be **complete and self-describing in one shot** — schema, timestamp, days, window, every tool's state,
every measurement with its inputs. **The agent needs one read, not a conversation.**

**And the reverse channel (agent → user):** the agent writes a **command file** the page can load —
`chart/commands/<id>.json` (`{"action":"add_lines","template":"open_drive_10am"}`). On the next emit
(or with a server, live) the page applies it. **No screenshots, ever.**

---

## 6. The live-reload option (why O3 exists)

If the user wants to drag a line and have the agent *immediately* see it, channel 1 needs a manual
download each time — which is friction the user explicitly flagged. The fix is a server:

```
python -m miniend serve --port 8765     # starlette + uvicorn, ALREADY INSTALLED
  → GET  /chart?section=09-10am&dates=...    serves the page with data
  → POST /api/state                          writes state/inbox/state.json
  → POST /api/templates                      writes chart/templates/<name>.json
```

**Cost:** ~40 lines + a terminal window. **Benefit:** live reload, no download step, templates
round-trip. **Risk:** a second process that must be running — and a tool that dies with its terminal
becomes "broken" at the worst moment.

**So: build channel 1 first (zero dependencies), add O3 only if the download friction is real.**

---

## 7. Build order (this plan's part)

| # | step | gate |
|---|---|---|
| 1 | **Vendor spike** — CDN-load Lightweight Charts in a hand-written HTML, draw 17 panes, one x domain | renders offline-ish; no build step; **< 100 KB total** |
| 2 | custom line overlay (drag) | a line at 10:00 lands at 10:00 on all panes |
| 3 | `state.json` download | file appears; agent reads it; **schema validates** |
| 4 | template inline-select + download | save → re-emit → same lines return |
| 5 | measure endpoint (Python) | same input twice → **byte-identical** |
| 6 | *optional* `miniend serve` | `POST /api/state` writes the file; no download step |

**Kill test for step 1:** if Lightweight Charts via CDN cannot render 17 panes under 100 KB, fall back
to O1 (plotly, already installed) and accept the subplots.

---

## 8. Open questions for this plan

1. **O1 / O2 / O3?** Recommendation: **O2 now, O3 later**. But O1 is the zero-risk choice (nothing to
   install, nothing to vendor) and the only one that cannot break on a CDN.
2. **Vendor the JS file or use a CDN?** Vendoring makes the artifact self-contained (better for a file
   the user opens offline); CDN is simpler to start. **Recommendation: vendor after the spike proves it.**
3. **Is `localStorage` ever acceptable?** No — the agent cannot read it. Recorded as a rejected option.
4. **Should the server be part of the repo or a scratch tool?** If the user adopts live reload, it is
   part of the product; if not, it is a diagnostic. **Decide after the download friction is felt.**
5. **Where does `state/inbox/` live?** Proposed `chart/state/inbox/` (next to the tool), with `archive/`
   so the folder does not grow forever.