"""capture_nt.py — Capture the NinjaTrader chart window at native resolution.

Captures ONLY the live NinjaTrader chart window (not the whole desktop) at
native pixel resolution, no client-area crop, no downscale. Writes:
  - <stamp>_UTC_raw.png    (NATIVE — what the model processes)
  - <stamp>_UTC_meta.json  (rect, hwnd, dims, UTC timestamp)

Used by `screenshot_and_audit.py`. Run standalone:
  python vision/capture_nt.py [--out DIR]

NT8 quirk: WPF + DirectComposition — must bring window to foreground
before grab (screen-surface BitBlt captures whatever is composited on
top). Timestamps are UTC only — no local/ET/BST.
"""
from __future__ import annotations

import argparse
import json
import time
import os
from datetime import datetime, timezone

import win32gui
import win32ui
import win32con
from PIL import ImageGrab, Image


# Window matchers tried in order; falls back to process name 'NinjaTrader.exe'
def _match_title(title: str, hwnd: int) -> bool:
    t = (title or "").lower()
    # Literal NinjaTrader window
    if "ninjatrader" in t:
        return True
    # NT chart/workspace windows: e.g. "Chart - NQ SEP26", "QNQ 09-26 2000 Vol",
    # "Depth Chart - NQ SEP26". Accept titles that lead with a known NT panel keyword.
    if t.startswith(("chart", "depth chart", "superdom", "workspace", "ninjascript")):
        return True
    return False


def find_nt_window() -> dict | None:
    """Return {hwnd, title, rect} for the most plausible NinjaTrader chart window."""
    candidates = []

    def _cb(hwnd, _):
        if not win32gui.IsWindowVisible(hwnd):
            return
        title = win32gui.GetWindowText(hwnd)
        if not title:
            return
        if _match_title(title, hwnd):
            try:
                rect = win32gui.GetWindowRect(hwnd)
                w, h = rect[2] - rect[0], rect[3] - rect[1]
                if w > 200 and h > 150:  # skip tiny icon windows
                    candidates.append({"hwnd": hwnd, "title": title, "rect": rect})
            except Exception:
                pass

    win32gui.EnumWindows(_cb, None)

    if not candidates:
        return None
    # Prefer the largest window (most likely the main chart)
    candidates.sort(key=lambda c: (c["rect"][2] - c["rect"][0]) * (c["rect"][3] - c["rect"][1]), reverse=True)
    return candidates[0]


def bring_to_front(hwnd: int, settle_ms: int = 600, strict: bool = False) -> bool:
    """MANDATORY before capture — NT must be the topmost, uncovered window.

    NinjaTrader 8 uses WPF + DirectComposition. The only reliable capture path
    is screen-surface BitBlt (NOT PrintWindow — that misses the DirectX bars).
    But screen-surface BitBlt captures whatever is composited on top of NT,
    so we MUST bring NT to the foreground first and let the window manager
    settle the z-order, otherwise the grab picks up the covering window.

    Args:
        strict: if True, return False on any failure. If False (default),
                warn but return True so the caller proceeds — useful when
                running from a different desktop session where
                SetForegroundWindow fails with "handle invalid" but the
                actual grab still works.
    """
    try:
        # Restore if minimized
        if win32gui.IsIconic(hwnd):
            win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
        # Push to top — may fail with "handle invalid" in some desktop
        # sessions (e.g. when launched from a service). Try/continue.
        try:
            win32gui.SetForegroundWindow(hwnd)
        except Exception as e:
            if strict:
                raise
            print(f"  WARN: SetForegroundWindow failed ({e}) — proceeding anyway")
        # Briefly bump the window so the OS actually re-composites it
        try:
            win32gui.ShowWindow(hwnd, win32con.SW_SHOW)
        except Exception:
            pass
        time.sleep(settle_ms / 1000.0)
        return True
    except Exception as e:
        print(f"WARN: bring_to_front failed for hwnd={hwnd}: {e}")
        return strict is False  # in non-strict mode, still proceed


def capture_window(rect, out_dir: str) -> dict:
    """Screenshot the window rect at native resolution and write PNG + JSON meta.

    Saves:
      - <stem>_UTC_raw.png   — full native grab (no client-area crop, no downscale)

    This is what the vision model processes and what we keep. There is
    no small-viewable copy — derive one from this PNG if needed.
    """
    x0, y0, x1, y1 = rect
    os.makedirs(out_dir, exist_ok=True)

    ts_utc = datetime.now(timezone.utc)
    stamp = ts_utc.strftime("%Y%m%d_%H%M%S")

    # Native grab (full rect incl. titlebar/borders) — keep at native res.
    raw = ImageGrab.grab(bbox=(x0, y0, x1, y1), all_screens=True)
    raw_path = os.path.join(out_dir, f"{stamp}_UTC_raw.png")
    raw.save(raw_path, optimize=True)

    meta = {
        "captured_utc": ts_utc.isoformat(),
        "window_rect": list(rect),
        "raw_png": raw_path,
        "raw_size_wh": list(raw.size),
    }
    meta_path = os.path.join(out_dir, f"{stamp}_UTC_meta.json")
    with open(meta_path, "w") as f:
        json.dump(meta, f, indent=2)
    meta["meta_json"] = meta_path
    return meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data/captures")
    args = ap.parse_args()

    win = find_nt_window()
    if not win:
        print("ERROR: no NinjaTrader chart window found. Open a chart and retry.")
        return 1
    print(f"Matched window: {win['title']!r} hwnd={win['hwnd']} rect={win['rect']}")

    # MANDATORY: bring NT to foreground before grabbing. Screen-surface BitBlt
    # captures whatever is composited on top, so an obscuring window would
    # otherwise get baked into the screenshot.
    if not bring_to_front(win["hwnd"]):
        print("ERROR: could not bring NinjaTrader window to foreground.")
        print("       Make sure no other window is covering the chart.")
        return 2

    meta = capture_window(win["rect"], args.out)
    print(f"Captured OK -> {meta['raw_png']} ({meta['raw_size_wh'][0]}x{meta['raw_size_wh'][1]})")


if __name__ == "__main__":
    raise SystemExit(main())