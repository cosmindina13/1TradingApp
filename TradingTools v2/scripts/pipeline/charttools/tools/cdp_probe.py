"""Can we drive a REAL visible Chrome (rAF alive) from the agent?

WHY: canvas behaviour needs requestAnimationFrame. Measured: the Hermes preview
pane reports visibilityState 'hidden' and 0 rAF frames; --headless=new gives 0-1.
Only a real visible window reaches 122. So any drag/line/animation test needs a
headed browser -- and until now that meant asking the user to read a verdict.

This checks whether Chrome's remote debugging port can give us that window: launch
headed with --remote-debugging-port, then talk CDP over HTTP. If it works, W5's
gate becomes automatable.

Run:  python charttools/tools/cdp_probe.py
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PORT = 9333
URL = "http://127.0.0.1:8765/charttools/dev/probe_range9_real.html"
PROFILE = Path("C:/Users/cosmin/AppData/Local/Temp/cdp_probe_profile")


def http_json(path: str, timeout: float = 5.0):
    with urllib.request.urlopen(f"http://127.0.0.1:{PORT}{path}", timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def main() -> int:
    if not Path(CHROME).exists():
        print(f"FAIL: chrome not found at {CHROME}")
        return 1

    print(f"launching headed chrome on port {PORT} ...")
    proc = subprocess.Popen(
        [
            CHROME,
            f"--remote-debugging-port={PORT}",
            f"--user-data-dir={PROFILE}",
            "--no-first-run",
            "--no-default-browser-check",
            "--window-size=1500,1100",
            "--window-position=0,0",
            URL,
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    version = None
    for _ in range(40):
        time.sleep(0.5)
        try:
            version = http_json("/json/version")
            break
        except Exception:
            continue

    if not version:
        print("FAIL: CDP never came up")
        proc.terminate()
        return 1

    print("CDP UP:", version.get("Browser"))
    targets = http_json("/json/list")
    page = next((t for t in targets if t.get("type") == "page"), None)
    if not page:
        print("FAIL: no page target")
        proc.terminate()
        return 1

    print("page target:", page.get("url"))
    print("webSocketDebuggerUrl:", page.get("webSocketDebuggerUrl"))

    # Can we evaluate in it? (needs a ws client; just proving the endpoint exists
    # and the page loaded is enough to know the approach is viable.)
    print()
    print("RESULT: CDP REACHABLE -- a headed window can be driven from the agent.")
    print("        (websocket evaluation not attempted here; that is the next step)")
    print()
    print("Leaving chrome open so the user can read the verdict on screen.")
    print("Kill it with:  taskkill /IM chrome.exe /FI \"WINDOWTITLE eq *\"" )
    return 0


if __name__ == "__main__":
    sys.exit(main())