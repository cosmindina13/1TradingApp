"""Minimal state sink for the file-write test.

The fallback architecture: if the Hermes preview blocks browser downloads,
the page POSTs state here and Python writes the file. ~60 lines, which is
the whole reason the ROADMAP calls the server "day one, not phase two" if
downloads fail.

Run:  python serve_state.py
Then: open  http://127.0.0.1:8765/file_write_test.html
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.middleware.cors import CORSMiddleware
from starlette.responses import FileResponse, JSONResponse
from starlette.routing import Route

HERE = Path(__file__).resolve().parent
OUT = HERE / "captured_state.json"
PAGE = HERE / "file_write_test.html"


async def receive_state(request):
    """Accept the page's state and write it to disk. Returns the path written."""
    try:
        payload = await request.json()
    except Exception as exc:
        return JSONResponse({"ok": False, "error": f"bad json: {exc}"}, status_code=400)

    payload.setdefault(
        "received_at_utc", datetime.now(timezone.utc).isoformat(timespec="seconds")
    )
    OUT.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return JSONResponse(
        {"ok": True, "path": str(OUT), "bytes": OUT.stat().st_size}
    )


async def serve_page(request):
    """Serve the test page over http:// so it can be opened as a normal link."""
    if not PAGE.exists():
        return JSONResponse({"ok": False, "error": "page missing"}, status_code=404)
    return FileResponse(PAGE, media_type="text/html")


app = Starlette(
    routes=[
        Route("/", serve_page, methods=["GET"]),
        Route("/file_write_test.html", serve_page, methods=["GET"]),
        Route("/api/state", receive_state, methods=["POST"]),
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


if __name__ == "__main__":
    import uvicorn

    print("state sink listening on http://127.0.0.1:8765")
    print(f"  page:  http://127.0.0.1:8765/file_write_test.html")
    print(f"  writes to: {OUT}")
    uvicorn.run(app, host="127.0.0.1", port=8765, log_level="warning")