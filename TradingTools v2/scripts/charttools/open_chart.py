"""Start the chart server if it is not already running, then open the spike chart page in a browser.

One shot: `python charttools/open_chart.py --section 07-09am_open`
- If the server is already up on the port, it is reused (no duplicate).
- If it is down, serve.py is spawned detached (survives this process) and we wait for it.
- Then the page is opened in the real browser window.

Pass --no-start to only open the browser against an already-running server.
"""

import argparse
import os
import socket
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

# Reuse serve.py's default port so the launcher targets the running server.
DEFAULT_PORT = 8765
DEFAULT_SECTION = "07-09am_open"


def find_free_port() -> int:
    """Bind to port 0 and return the port the OS assigned (then close it)."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


# serve.py sits next to this launcher.
SERVE_PY = Path(__file__).resolve().parent / "serve.py"


def server_up(port: int) -> bool:
    """True only when the server answers 200 on / (a banner is not proof)."""
    import urllib.error
    import urllib.request
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=1) as r:
            return r.status == 200
    except (urllib.error.URLError, OSError, ValueError):
        return False


def ensure_server(port: int, timeout: float = 15.0) -> bool:
    """Start serve.py detached if the port is not answering; wait until it is."""
    if server_up(port):
        return True
    kwargs = {}
    if os.name == "nt":
        # Detached: no console window, keeps running after this process exits.
        kwargs["creationflags"] = (
            subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
        )
    subprocess.Popen(
        [sys.executable, str(SERVE_PY), "--port", str(port)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        **kwargs,
    )
    deadline = time.time() + timeout
    while time.time() < deadline:
        if server_up(port):
            return True
        time.sleep(0.3)
    return server_up(port)


#: The page path depends on whether the folder swap has happened yet, so ask the server
#: instead of guessing: the prototype path first, then the post-swap canonical one.
PAGE_CANDIDATES = (
    "/charttools-prototype/pages/spike_chart.html",
    "/charttools/pages/spike_chart.html",
)


def resolve_page(port: int) -> str:
    """Return the first candidate page the running server actually serves."""
    import urllib.error
    import urllib.request
    for path in PAGE_CANDIDATES:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}{path}", timeout=2) as r:
                if r.status == 200:
                    return path
        except urllib.error.HTTPError:
            continue          # server up but path 404 -> try the next candidate
        except (urllib.error.URLError, OSError):
            break             # server not up: stop trying
    return PAGE_CANDIDATES[-1]   # canonical (last) candidate as the fallback


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--section", default=DEFAULT_SECTION)
    ap.add_argument("--port", type=int, default=DEFAULT_PORT,
                    help="Target port (default: %(default)s, i.e. the running server)")
    ap.add_argument("--any-port", action="store_true",
                    help="Use a freshly found free port instead of the server port")
    ap.add_argument("--no-start", action="store_true",
                    help="Do not start the server; only open the browser against a running one")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--json", action="store_true",
                    help="With --dry-run, print a JSON object instead of the bare URL")
    args = ap.parse_args(argv)

    if args.any_port:
        port = find_free_port()
    else:
        port = args.port

    # Start the server first (unless dry-run / --no-start), so ?section= can fetch.
    if not args.dry_run and not args.no_start:
        if not ensure_server(port):
            print(f"open_chart: server did not come up on port {port} "
                  f"within 15s — start it manually: python {SERVE_PY}", file=sys.stderr)
            return 1

    url = f"http://127.0.0.1:{port}{resolve_page(port)}?section={args.section}"

    if args.dry_run:
        if args.json:
            import json
            print(json.dumps({"url": url, "port": port, "section": args.section}))
        else:
            print(url)
        return 0

    webbrowser.open(url)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
