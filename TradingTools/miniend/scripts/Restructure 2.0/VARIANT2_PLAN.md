# Variant 2 — Multi-Day Section Analysis with Vertical Lines
**Detailed design plan for the highest-risk part of Restructure 2.0**

---

## 1. Technology Proposal

**Single-file HTML/JS application** (`analysis/variant2.html` + optional `analysis/variant2.js`), running from `file://` with no build step, no server, no Python backend.

### Why pure HTML/JS

| Concern | HTML/JS | Python (Flask/Streamlit) | Decision |
|---------|---------|-------------------------|----------|
| Run from `file://` | ✅ Yes | ❌ Needs server | HTML/JS |
| Read pre-computed JSON | ✅ `fetch()` | ✅ File read | Tie |
| Canvas/SVG overlays | ✅ Native | ❌ Via template | HTML/JS |
| Vertical lines across graphs | ✅ SVG `<line>` or Canvas | ❌ Custom | HTML/JS |
| No build pipeline | ✅ Zero | ❌ venv, deps | HTML/JS |
| User already has Python venv | n/a | ✅ Available | Tie |
| Interactive state (checkboxes, line positions) | ✅ Native DOM | ✅ Native | Tie |

**No build step is the deciding factor.** The user wants to open a file and see graphs, not manage a Flask process. HTML/JS reads JSON directly from disk via `fetch()` (works from `file://` on modern browsers for same-origin files, or via a tiny Python HTTP server if CORS blocks it).

### Fallback if `fetch()` from `file://` is blocked
A 10-line Python HTTP server:
```bash
python -m http.server 8787 --directory E:/1TradingApp/TradingTools/miniend/scripts
```
Then open `http://localhost:8787/1-2pm_open/analysis/variant2.html`

---

## 2. Data Layer

### What already exists (no new infrastructure needed)

Each section already produces per-day JSON:
- `reports/event_1200_events.json` — 17 date keys, per-session measurements
- `reports/event_1200_major_moves.json` — 17 date keys, legs, conclusions
- `findings/<day>_*.json` — per-day evidence (09-10am pattern)

**Variant 2 reads these directly.** No new data layer, no DuckDB queries from the browser.

### What needs to be produced (if not already)

For the 1-2:30pm section (Track 1), each day's evidence JSON should include:
- `bars` — array of `{t, o, h, l, c, v}` for the section window (12:00-13:00 or 13:00-14:30)
- `legs` — detected legs with start/end, direction, pts
- `events` — detected events (opening V, reversal, close)
- `spikes` — volume/structure spikes with minute positions

### Data format per day (suggested)

```json
{
  "session_date": "2026-08-18",
  "section": "1-2pm",
  "window": [780, 870],
  "resolution": "1min",
  "bars": [{"t": 780, "o": 19500, "h": 19525, "l": 19490, "c": 19510, "v": 1200}, ...],
  "legs": [{"start": 782, "end": 795, "direction": "UP", "pts": 25, "minutes": 13}],
  "events": [{"name": "opening_v", "minute": 785, "pts": 15}],
  "spikes": [{"minute": 790, "type": "volume", "ratio": 2.1}]
}
```

**Key principle:** The browser never queries DuckDB. It reads pre-computed JSON. This keeps the frontend dumb and fast.

---

## 3. UI Design

### Layout (single page, vertical stack)

```
┌─────────────────────────────────────────────────────────┐
│ Controls                                                │
│  Section: [1-2pm ▼]  Days: [☐ 08-18] [☐ 08-19] [☐ 08-20] │
│  Vertical lines: [9:50] [10:00] [10:10]  (minutes-of-day) │
│  [Add line] [Remove line] [Measure between lines]        │
└─────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────┐
│ Graph 1: 2026-08-18  (price + volume)                   │
│ ─────────────│─────────────│─────────────               │
│             9:50         10:00         10:10            │
└─────────────────────────────────────────────────────────┘
┌─────────────────────────────────────────────────────────┐
│ Graph 2: 2026-08-19                                     │
│ ─────────────│─────────────│─────────────               │
└─────────────────────────────────────────────────────────┘
...
│ Measurement result: avg spike between lines = +8.5 pts   │
└─────────────────────────────────────────────────────────┘
```

### Key interactions

1. **Day checkboxes** — select which days to show. Unchecking removes that graph.
2. **Section selector** — switch which section's data to display.
3. **Vertical line inputs** — type minute-of-day (e.g., 790 for 13:10) or use presets (9:50, 10:00, 10:10). Lines render as thin colored vertical rules across ALL graphs.
4. **"Measure between lines"** — click two lines (or specify line A and line B), the tool computes average tick movement in that range across all selected days.

---

## 4. Technical Architecture

### File structure

```
TradingTools/miniend/scripts/
├── 1-2pm_open/                          (or whatever the section is named)
│   ├── run_section.py
│   ├── pipelines/
│   ├── renderers/
│   ├── reports/
│   │   ├── event_XXXX_events.json       (already exists)
│   │   └── event_XXXX_major_moves.json  (already exists)
│   └── analysis/
│       ├── variant2.html                (the tool)
│       └── variant2.js                  (logic, separated for clarity)
└── shared/
    └── (existing 17 modules)
```

### HTML structure (sketch)

```html
<!DOCTYPE html>
<html>
<head>
  <title>Variant 2 — Multi-Day Section Analysis</title>
  <style>
    /* CSS for stacked graphs, controls, measurement panel */
  </style>
</head>
<body>
  <div id="controls">
    <select id="sectionSelect"></select>
    <div id="dayCheckboxes"></div>
    <div id="lineControls">
      <input type="number" id="lineMinute" placeholder="minute (e.g. 790)">
      <button id="addLine">Add line</button>
      <button id="measureBtn">Measure between lines</button>
    </div>
    <div id="measurementResult"></div>
  </div>
  <div id="graphs">
    <!-- One SVG per selected day, injected by JS -->
  </div>
  <script src="variant2.js"></script>
</body>
</html>
```

### JS module responsibilities

| Module | Responsibility |
|--------|---------------|
| `dataLoader.js` | Fetch JSON for selected section + days, parse bars/legs/events |
| `graphRenderer.js` | Draw price candles/lines + volume bars in SVG per day |
| `lineManager.js` | Track vertical line positions, render across all graphs |
| `measurement.js` | Compute average spike/tick movement between two lines |
| `ui.js` | Wire checkboxes, section selector, line inputs to renderers |

---

## 5. Most Difficult Parts & Approach

### Difficulty 1: Synchronizing vertical lines across multiple graphs

**The problem:** Each graph is a separate SVG. A vertical line at minute 790 must appear at the same horizontal position on every graph, even if graphs have different widths or are added/removed dynamically.

**Approach:**
- Compute `xPosition(minute)` once per graph based on that graph's window `[min, max]` and pixel width
- Store line positions as minute-of-day values (not pixels), re-render on every change
- Use SVG `<line>` elements with `x1=x2=xPosition(minute)` — they scale automatically if the SVG is responsive
- When a day is added/removed, recompute positions for all remaining graphs

### Difficulty 2: Measuring between lines (average tick spike)

**The problem:** User wants "average tick spike at 10:00am" delimited by lines at 9:50 and 10:10, with the peak at 10:00. Need to compute: what's the average max excursion between line A and line B across all selected days?

**Approach:**
- For each selected day, find bars between `minuteA` and `minuteB`
- Compute `max(high) - min(low)` in that range (the spike)
- Also find the minute of the peak (for the "3rd line at peak" feature)
- Average across all days: `sum(spike) / count(days)`
- Display result prominently below the graphs

**Edge cases:**
- Some days may have no data in the range (gap) → skip in average, note it
- Lines outside the section window → clamp or error
- Duplicate day selection → prevented by checkbox state (each day = one checkbox)

### Difficulty 3: Day selection state management

**The problem:** User might select all 17 days → 17 stacked graphs → slow rendering, hard to read. Also "deleted button" to prevent adding the same day twice.

**Approach:**
- Checkbox per day (natural deduplication — a checkbox is either checked or not)
- Max days limit (e.g., 8) with a warning if exceeded
- "Select all" / "Select none" buttons for convenience
- Lazy rendering: only render graphs for checked days

### Difficulty 4: Time axis alignment across different days

**The problem:** Each day's graph spans the same section window (e.g., 12:00-13:00), but price scales differ. A 10pt move on a quiet day looks the same as 10pt on a violent day if auto-scaled.

**Approach:**
- Option A: Auto-scale each graph independently (easiest, but loses cross-day comparability)
- Option B: Fixed Y scale across all graphs (harder, need global min/max across selected days first pass)
- **Recommended:** Option A for MVP, Option B as V2. Add a "shared scale" toggle that computes global min/max across selected days and applies to all graphs.

---

## 6. Phased Implementation Plan

### Phase 1 — MVP (1 section, multiple days, static)

1. Create `analysis/variant2.html` + `analysis/variant2.js`
2. Hardcode section = `1-2pm` (or whatever Track 1 produces)
3. Read all day JSONs from `reports/`
4. Render one SVG per day with price line + volume bars
5. Day checkboxes to show/hide graphs
6. **Gate:** Open HTML, see 3+ days stacked, checkboxes work

### Phase 2 — Vertical lines

7. Add line position inputs (minute-of-day)
8. Render vertical lines as SVG overlays on all graphs
9. Lines update when inputs change
10. **Gate:** Lines appear at correct positions on all graphs simultaneously

### Phase 3 — Measurement between lines

11. "Measure between lines" button
12. Compute average spike in range across selected days
13. Display result panel below graphs
14. **Gate:** Result is a sensible number (e.g., "+8.5 pts average")

### Phase 4 — Section selector + navigation

15. Section dropdown populates from available sections
16. Load correct JSON paths per section
17. "Deleted button" pattern — prevent duplicate day selection (natural with checkboxes)
18. **Gate:** Switch sections, data reloads correctly

---

## 7. What to Decide Before Building

| Decision | Options | Recommendation |
|----------|---------|----------------|
| Section name | `1-2pm_open` vs `1-3pm_open` | Decide in Track 1 |
| JSON per day | Already exists? Or need new stage? | Check Track 1 output |
| Graph type | Line chart vs candlesticks | Line chart for MVP, candlesticks V2 |
| Max days | 5, 8, unlimited | 8 with warning |
| Local file vs HTTP server | `file://` vs `python -m http.server` | Try `file://` first, fallback to server |

---

## 8. What the Workers Can Build Tomorrow

**Dispatch — Variant 2 MVP:**
- Build `analysis/variant2.html` + `variant2.js` for the 1-2:30pm section
- Read existing `reports/event_*_events.json` and `reports/event_*_major_moves.json`
- Render stacked price graphs per day with day checkboxes
- Add vertical line inputs + synchronized rendering
- Add "measure between lines" computation
- `--model opencode/deepseek-v4.1-flash-free` (reasoning + drafting)

**Forbidden:** Don't modify `shared/`, don't change existing report formats, don't add a Python backend unless `file://` fetch fails.

---

The raccoon's drawn the blueprint for the trickiest part. Variant 2 is buildable — the key is keeping the frontend dumb (read JSON, draw SVG) and all the smarts in pre-computed data. 🦝✨
