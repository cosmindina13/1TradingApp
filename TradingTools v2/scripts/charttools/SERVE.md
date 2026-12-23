# SERVE.md — running it, and why it must be http://

Read this when the chart will not open, looks blank, or you cannot tell whether the
tool is actually broken or you are looking at it wrong.

---

## 1. The two commands

```bash
cd E:/1TradingApp/TradingTools v2/scripts

# 1. server (keep this running)
python charttools/serve.py

# 2. open in a REAL browser window
#    http://127.0.0.1:8765/charttools/pages/spike_chart.html
```

Tests need no server:

```bash
python -m pytest charttools/tests/ -q      # 58 passed
```

---

## 2. Why not just double-click the HTML?

Because Chrome blocks ES-module imports of `file://` URLs. Measured, verbatim:

```
Access to script at 'file:///…/lightweight-charts.production.mjs'
from origin 'null' has been blocked by CORS policy:
Cross origin requests are only supported for protocol schemes:
chrome, chrome-experimental-site-token-provider, chrome-extension,
chrome-untrusted, data, http, https, isolated-app.
```

An import map does not help — the **scheme** is rejected before resolution. So any
page built on vendored ESM must be opened over `http://`.

`serve.py` exists to provide that origin. It serves `scripts/` as the root, so URL
paths mirror the on-disk tree exactly:

| URL | file |
|---|---|
| `/` | index of shipped pages |
| `/charttools/pages/spike_chart.html` | the tool |
| `/charttools/dev/probe_range9_real.html` | the x-sync probe |
| `/charttools/vendor/lightweight-charts.production.mjs` | vendored library |
| `/sections/1-230pm_open/chart/1230_chart_payload.json` | section data |
| `POST /api/state` | writes `charttools/state/state.json` |

**Editing `serve.py` requires a restart.** `PAGES` is read at import time, so a
running server keeps the old index until you kill and relaunch it.

---

## 3. THE BIG ONE — requestAnimationFrame only runs in a visible window

LWC applies `setVisibleLogicalRange()` and plugin line moves **inside a
`requestAnimationFrame` chain**. No frames, no updates — silently.

Measured on the **same page, same code, same machine**:

| where it ran | rAF frames / 500 ms | verdict |
|---|---|---|
| Hermes preview pane (`visibilityState: hidden`) | **0** | false DRIFT |
| Chrome `--headless=new` | 0–1 | false DRIFT |
| **real visible Chrome** | **~120** | **correct** |

This produced nine probe files and a wasted fix attempt chasing a bug that did not
exist. **The chart was always correct.**

### The rule

> Canvas behaviour (drag, animation, range changes, line moves) is verified in a
> **visible browser window only**. Headless is for imports, DOM, console errors and
> layout metrics — nothing that moves.

A page in a hidden tab or headless is animation-dead. If a motion test reports failure
there, **the test is invalid**, not the chart.

---

## 4. Driving a visible window from the agent (CDP)

`tools/cdp_probe.py` launches Chrome with a debug port. `tools/cdp_eval.py` reads a
live page back — stdlib only, no dependencies, no npm.

```bash
# 1. launch a VISIBLE chrome with a debug port (background)
"C:/Program Files/Google/Chrome/Application/chrome.exe" \
  --remote-debugging-port=9333 \
  --user-data-dir="C:/Users/cosmin/AppData/Local/Temp/cdp_w5" \
  --no-first-run --window-size=1500,1100 \
  "http://127.0.0.1:8765/charttools/pages/spike_chart.html"

# 2. read it back
python charttools/tools/cdp_eval.py "JSON.stringify(window.__chartState())"
```

Useful expressions:

```javascript
document.title
document.getElementById('log').innerText
document.getElementById('state').innerText
JSON.stringify(window.__chartState())
JSON.stringify(window.__lineSpread())
JSON.stringify(window.__miniend.lines())
```

### Two CDP traps, both learned the hard way

**Trap 1 — stale tabs.** `cdp_eval.py` takes an **explicit tab index** (second arg).
With several tabs open, reading `pages[0]` returns a *stale* tab, so a freshly patched
page looks unpatched. The tool prints which tab it used:

```
[cdp_eval] 4 tabs; using #0: http://127.0.0.1:8765/charttools/pages/spike_chart.html
```

**Trap 2 — the cheerful banner.** `serve.py` prints `miniend chart tools on …`
*before* `uvicorn.run()`. On a port collision it prints the banner and then dies:

```
ERROR: [Errno 10048] error while attempting to bind on address ('127.0.0.1', 8765):
only one usage of each socket address (protocol/network address/port) is normally permitted
```

**A banner does not mean the server is up.** Verify with:

```bash
curl -sS -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8765/
# expect 200; 000 means nothing is listening
```

---

## 5. Symptom → cause

| symptom | cause |
|---|---|
| `Failed to fetch dynamically imported module: file:///…` | opened by double-click instead of `http://…` |
| page loads, panes blank, no console errors | opened headless or in a hidden tab → rAF dead |
| `This site can't be reached` | server is not running (check for the bind error) |
| index shows `[--]` beside a page that exists | stale server process; kill and relaunch |
| edit to `serve.py` has no effect | server needs a restart |
| line drags but nothing moves | you are in a hidden/headless context |
| `Converting circular structure to JSON` | you `JSON.stringify`d a plugin return (a Delegate) |

---

## 6. What the page exposes for testing

Set by `spike_chart.html`; read them via `cdp_eval.py`:

| hook | returns |
|---|---|
| `window.__chartState()` | `{charts, raf, lines[], ranges[]}` |
| `window.__lineSpread()` | per-line per-pane clock reading — the drift test |
| `window.__miniend.lines()` | the current line array |
| `window.__miniend.state()` | the `miniend.state/1` object |
| `window.__miniend.loadTemplate(name)` | loaded line ids, or `null` |
| `window.__miniend.templates()` | available template names |
| `window.__rafCount` | frame counter — **0 means the run is invalid** |

`?selftest=1` runs the built-in line checks and writes a verdict to `#log` and the
console (`LINES_OK 17` / `LINES_DRIFT`).

- `SECTION_PAYLOADS` in `pages/spike_chart.html` lists 6 payload URLs (`/sections/<sec>/chart/<payload>.json`, `/charttools/sections/09-10am_open/0910_chart_payload.json`).
