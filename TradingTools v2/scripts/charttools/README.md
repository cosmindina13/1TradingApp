# charttools — the official chart tool

**Status: OFFICIAL as of 2026-11-28.** This tree replaced the previous `charttools`
(now `charttools-old/`, read-only history) via the B3→E restructure. Everything below
describes the shipped tool. Nothing here is a prototype any more.

---

## 1. What it is

A static, browser-based chart for NQ session data: one synchronized pane per trading
session (17 sessions), plus an AVG pane — and a RATIO pane when the payload carries a `ratio`
block (07-09am, 09-10am) — all sharing one x-axis. A **batch** pipeline. There is no backend
at runtime — the page is HTML + vendored ES modules reading one JSON payload.

```
DuckDB (global_processed.duckdb)
      │   build_<section>_payload.py        ← python, run by hand or by run_section.py
      ▼
section payload JSON  (miniend.chart_payload/1)
      │   served over http:// by serve.py   ← no build step, no bundler, no CDN
      ▼
pages/spike_chart.html  ──►  chart/**/*.js   ← 12 modules, 810 lines
      │
      ▼
17 session panes + AVG/RATIO · band grid · spike markers · hover rows
```

**Real data: yes** (genuine 1-minute bars). **Real time: no** — the chain is batch. Adding
liveness means replacing the payload fetch, not the renderer.

## 2. What it contains

| path | lines | what |
|---|---|---|
| `pages/spike_chart.html` | 1,602 | composition root: HTML/CSS/template + **1,335 lines of inline module JS** |
| `chart/core/` | 79 | `ids.js` (17) · `sync-x.js` (62) — shared x-axis |
| `chart/features/` | 534 | `templates.js` 147 · `toolbar.js` 114 · `menu.js` 100 · `save.js` 73 · `bandtip.js` 38 · `create.js` 37 · `lines.js` 25 |
| `chart/panes/` | 197 | `manage.js` 112 · `wire.js` 60 · `helpers.js` 25 |
| `sections/` | — | `registry.json` + per-section payloads and emitters |
| `tools/payload_audit.py` | — | payload self-consistency gate (§5) |
| `contract/` | — | payload schema + `payload_contract.py` |
| `vendor/` | — | Lightweight Charts ESM (**no CDN ever** — cdn.plot.ly is blocked here) |
| `dev/` | — | plans, session logs, `check_*.mjs` suites (168 assertions) |

Read next: **`CONTRACT.md`** (the payload schema) · **`EDITING.md`** (how not to break it) ·
**`SERVE.md`** (running it) · **`TOOLING.md`** (adding tool #2) ·
**`OPERATIONS.md`** (how to run and manage it) ·
**`dev/ARCHITECTURE_long_term.md`** (where this goes next).

## 3. How to run it

```bash
# 1. server (keep it running) — python http.server equivalent, root = scripts/
E:/1TradingApp/.venv/Scripts/python.exe charttools/serve.py
# 2. open in a REAL VISIBLE browser (rAF does not fire in a hidden/headless window)
E:/1TradingApp/.venv/Scripts/python.exe charttools/open_chart.py --section 07-09am_open
```

`open_chart.py` probes for whichever page path the server actually serves, so the launcher
survives folder renames. **Never open the page as `file://`** — the import map and fetches
both break.

## 4. How to build on it — and stay modular

**The one rule:** *the payload is the only contract.* The page knows nothing about DuckDB,
windows or scans; it reads a JSON document that validates against `miniend.chart_payload/1`.
Anything you add must arrive through that contract, or it does not exist.

### Recipe A — add a layer to the existing chart
1. Add the data to the payload in `build_<section>_payload.py` (never to the HTML).
2. Extend `contract/payload_contract.py` so the schema validates it.
3. Draw it in the page/module that owns the matching pane type.
4. **A missing layer must render a visible in-pane NOTE** (`"bands: MISSING in payload"`),
   never an empty chart that reads as a measured zero.
5. Gate: `payload_audit.py --all` + the `dev/check_*.mjs` suite + a visible-browser check.

### Recipe B — add a section
1. `build_<sec>_payload.py` emitting `miniend.chart_payload/1` from `global_processed`.
2. One entry in `sections/registry.json`: `payload_emitter`, `buffer_min`, payload path.
3. Nothing else. The page loads any registered section; no per-section code.

### Recipe C — change the page
Split first, edit second. New behaviour goes in a module under `chart/{core,features,panes}/`;
the page only composes. If your change needs a new global, prefer a getter that reads the
live binding rather than a copied value (`bandtip.js` shows the pattern).

### Recipe D — refactor safely (this is how the restructure was done)
- Collapse duplicates into a **config-driven shared module + thin shims**; never a rewrite.
- Prove it with a **byte hash** of the output before and after (`md5sum`, not `git show` —
  git normalises CRLF and lies).
- Every gate must be **proven capable of failing**: mutate a real literal, see red, restore,
  expect the identical hash.
- Two modules per worker dispatch; three always dies.

## 5. The gates

| gate | command | proves |
|---|---|---|
| payload consistency | `python charttools/tools/payload_audit.py --all` | sessions/series, grid tiles, `band_lookup` keys == bins, markers on axis, goldens |
| module behaviour | `node charttools/dev/check_core.mjs` (and `_features`, `_panes`, `_remaining`, `_band_hover`) | 168 real assertions |
| section end-to-end | `python <section>/run_section.py --check` | reports match evidence |
| browser | open it, drag an axis | x-sync, hover, panes, templates |

**Documented gap:** `chart/panes/wire.js` has no unit coverage — its dependencies are
Lightweight-Charts primitives with no honest fake. It is verified in the browser only.

## 6. What was retired

| retired | why |
|---|---|
| `charttools-old/` (the previous tree) | replaced by this one; kept for rollback reference only |
| `render.py` (766 lines) | a third shell with its own duplicate bootstrap |
| `pages/all_sections.html` (547) | its output; a second implementation of the same chart |
| `m.mjs` (1,780) | dead near-copy of the page JS; 0 references |

Rollback point: tag `pre-charttools-restructure` (`968a19c`).
