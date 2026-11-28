"""Launcher for the already-running chart server: opens the spike chart page in a browser."""

import argparse
import socket
import sys
import webbrowser

# Reuse serve.py's default port so the launcher targets the running server.
DEFAULT_PORT = 8765
DEFAULT_SECTION = "07-09am_open"


def find_free_port() -> int:
    """Bind to port 0 and return the port the OS assigned (then close it)."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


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
        except (urllib.error.URLError, OSError):
            break          # server not up: fall through to the canonical path
    return PAGE_CANDIDATES[0]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--section", default=DEFAULT_SECTION)
    ap.add_argument("--port", type=int, default=DEFAULT_PORT,
                    help="Target port (default: %(default)s, i.e. the running server)")
    ap.add_argument("--any-port", action="store_true",
                    help="Use a freshly found free port instead of the server port")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--json", action="store_true",
                    help="With --dry-run, print a JSON object instead of the bare URL")
    args = ap.parse_args(argv)

    if args.any_port:
        port = find_free_port()
    else:
        port = args.port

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
