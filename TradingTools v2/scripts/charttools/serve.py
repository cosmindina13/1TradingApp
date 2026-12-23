"""Shared server + state sink for miniend's browser tools.

WHY THIS EXISTS
---------------
An ES module `import` of a `file://` URL is blocked by Chrome with
"Cross origin requests are only supported for protocol schemes: chrome, ...,
http, https" (measured 2026-11-16, origin 'null'). Vendored ESM therefore cannot
load from a double-clicked page. Serving over http:// is the fix.

WHY IT LIVES HERE (scripts/charttools/, not in a section)
--------------------------------------------------------
This is shared infrastructure for every HTML tool in the tree, not the
1-230pm chart's private server. `scripts/` is the served root, so any page in
any section can import from `shared/` and from a tool's own `vendor/` with no
second server and no second port.

Run:   python charttools/serve.py          # from scripts/, or any cwd
       python charttools/serve.py --port 8765
Then open the printed URL.

URL map — paths mirror the on-disk tree from scripts/:

    /                                                  index of what exists
    /1-230pm_open/chart/vendor_smoke_http.html          W1 vendor gate page
    /1-230pm_open/chart/spike_chart.html                1-230pm analysis chart
    /12-1pm_open/chart/1200_chart.html                  12-1pm chart
    /Restructure 2.0/chart_test/file_write_test.html    file-write regression

POST /api/state -> scripts/charttools/state/state.json (echoes the path).
That is the no-click save path; the Blob download stays as the fallback.
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.middleware.cors import CORSMiddleware
from starlette.responses import HTMLResponse, JSONResponse
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles

TOOLS = Path(__file__).resolve().parent                 # .../miniend/scripts/charttools
SCRIPTS = TOOLS.parent                                  # .../miniend/scripts  (served root)
STATE_DIR = TOOLS / "state"
STATE_FILE = STATE_DIR / "state.json"

#: Pages worth advertising at the index, as (label, path relative to scripts/).
#: charttools/ is SHARED infrastructure: the tool lives here, the section data
#: (payloads) stays in its own section. See charttools/README.md.
PAGES = (
    ("analysis chart — 17 panes, drag to test x-sync", "charttools/pages/spike_chart.html"),
    ("x-sync proof (prints ALIGNED/DRIFT)", "charttools/dev/probe_range9_real.html"),
    ("vendor gate (real NQ candles + draggable line)", "charttools/pages/vendor_smoke_http.html"),
)


async def receive_state(request):
    """Accept the page's state and write it to disk. Returns the path written."""
    try:
        payload = await request.json()
    except Exception as exc:
        return JSONResponse({"ok": False, "error": f"bad json: {exc}"}, status_code=400)

    payload.setdefault(
        "received_at_utc", datetime.now(timezone.utc).isoformat(timespec="seconds")
    )
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return JSONResponse(
        {"ok": True, "path": str(STATE_FILE), "bytes": STATE_FILE.stat().st_size}
    )


async def healthz(request):
    """Liveness probe: always {"ok": true}; does not touch the static mount."""
    return JSONResponse({"ok": True})


async def index(request):
    """Landing page so the root URL says what is actually on disk."""
    rows = []
    for label, rel in PAGES:
        mark = "OK" if (SCRIPTS / rel).exists() else "--"
        rows.append(f'<li>[{mark}] <a href="/{rel}">{label}</a><br><code>/{rel}</code></li>')
    return HTMLResponse(
        "<!doctype html><meta charset='utf-8'><title>miniend chart tools</title>"
        "<style>body{font:14px/1.7 ui-sans-serif,system-ui,sans-serif;padding:24px;"
        "max-width:52rem}code{color:#777}</style>"
        "<h1>miniend chart tools</h1>"
        "<p>server root = <code>" + str(SCRIPTS) + "</code></p>"
        "<ul>" + "".join(rows) + "</ul>"
        "<p>Pages must be opened over <code>http://</code> — Chrome blocks ES module "
        "imports of <code>file://</code> URLs (origin 'null').</p>"
        "<p>State sink: <code>POST /api/state</code></p>"
    )


def build_app() -> Starlette:
    return Starlette(
        routes=[
            Route("/", index, methods=["GET"]),
            Route("/api/state", receive_state, methods=["POST"]),
            Route("/healthz", healthz, methods=["GET"]),
            # whole miniend scripts tree at the root: one origin for every tool
            Mount("/", app=StaticFiles(directory=SCRIPTS, html=True), name="scripts"),
        ],
        middleware=[
            Middleware(
                CORSMiddleware,
                allow_origins=["*"],
                allow_methods=["POST", "GET"],
                allow_headers=["*"],
            )
        ],
    )


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--host", default="127.0.0.1")
    args = ap.parse_args(argv)

    import uvicorn

    base = f"http://{args.host}:{args.port}"
    print(f"miniend chart tools on {base}")
    print(f"  index  : {base}/")
    for label, rel in PAGES:
        print(f"  {label:24s}: {base}/{rel}")
    print(f"  state  : POST {base}/api/state -> {STATE_FILE}")
    print(f"  serving: {SCRIPTS}")
    uvicorn.run(build_app(), host=args.host, port=args.port, log_level="warning")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())